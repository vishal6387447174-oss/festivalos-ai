"""
Genuine Google OR-Tools CP-SAT Festival Scheduling & Optimization Engine.
Enforces all 12 hard constraints and honestly reports OPTIMAL, FEASIBLE, or INFEASIBLE.
"""
from __future__ import annotations

import os as _os
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from ortools.sat.python import cp_model

from constraints.constraint_builder import (
    TOTAL_SLOTS,
    EventAllocationResult,
    EventSpec,
    OptimizationContext,
    OptimizationOutput,
    VenueSpec,
    diagnose_infeasibility,
    get_compatible_venues,
    get_valid_start_slots,
    minutes_to_slots,
    slot_range_label,
)
from validation.schedule_validator import compute_event_feasibility_credits, validate_schedule


@dataclass
class ObjectiveWeights:
    strategy_code: str = "BASELINE"
    strategy_name: str = "Balanced Baseline Optimization"
    base_completion_reward: int = 120_000
    priority_reward_unit: int = 35_000
    attendee_reward_unit: int = 25
    low_priority_scale_pct: int = 100   # e.g. <100 in Strategy C so costly low-priority events yield to budget savings
    venue_move_penalty: int = 4_000
    time_move_penalty: int = 2_500
    slot_shift_penalty: int = 300
    vol_reassign_penalty: int = 400
    spend_penalty_per_inr: int = 1
    extra_spend_penalty_per_inr: int = 1
    workload_max_slot_penalty: int = 350
    preferred_venue_bonus: int = 2_000
    preferred_slot_penalty: int = 300


def _annotate_explanations(
    allocations: List[EventAllocationResult],
    ctx: OptimizationContext,
    venue_map: Dict[int, VenueSpec],
    unsched_reason_hint: Dict[int, str],
    total_spend: int,
) -> None:
    """Attach a deterministic, evidence-based explanation to every allocation (why kept/moved/delayed/cancelled)."""
    ev_map = {e.id: e for e in ctx.events}
    for a in allocations:
        e = ev_map[a.event_id]
        dur_s = minutes_to_slots(e.duration_minutes)
        bv = venue_map.get(e.baseline_venue_id) if e.baseline_venue_id is not None else None
        a.original_venue_id = e.baseline_venue_id
        a.original_venue_name = bv.name if bv else None
        a.original_start_slot = e.baseline_start_slot
        a.original_time_label = slot_range_label(e.baseline_start_slot, dur_s) if e.baseline_start_slot is not None else None

        if a.was_completed_locked:
            a.change_type = "locked_completed"
            a.explanation = "Completed event locked in place (HC-12): venue, time and status are immutable during recovery."
            continue

        if not a.scheduled:
            a.change_type = "cancelled"
            if e.id in unsched_reason_hint:
                a.explanation = f"Cancelled — hard constraint blocks scheduling: {unsched_reason_hint[e.id]}"
            else:
                compat = [v for v in get_compatible_venues(e, ctx)]
                min_cost = e.budget_allocation + (min(v.base_cost for v in compat) if compat else 0)
                a.explanation = (
                    f"Cancelled — not selected by CP-SAT objective. Priority P{e.priority}, minimum cost INR {min_cost:,}, "
                    f"{len(compat)} compatible open venue(s). Keeping it would exceed the remaining budget "
                    f"(INR {ctx.available_budget:,}; plan spends INR {total_spend:,}) or displace higher-value events "
                    f"competing for the same venues, volunteers or equipment."
                )
            continue

        if e.baseline_venue_id is None and e.baseline_start_slot is None:
            a.change_type = "newly_scheduled"
            a.explanation = f"Newly scheduled by CP-SAT at {a.venue_name}, {a.time_label}."
            continue

        reasons: List[str] = []
        if a.moved_venue:
            if bv is None:
                reasons.append(f"assigned to {a.venue_name}")
            elif bv.status != "open":
                req_cap = max(e.expected_attendees, e.required_venue_capacity)
                smaller_open = [
                    f"{v.code} ({v.capacity} seats)"
                    for v in sorted(ctx.venues, key=lambda x: x.capacity)
                    if v.status == "open" and v.capacity < req_cap
                ]
                a.rejected_smaller_rooms = smaller_open
                chosen_v = venue_map.get(a.venue_id)
                chosen_cap = chosen_v.capacity if chosen_v else req_cap
                rej_note = (
                    f"; smaller open room(s) {', '.join(smaller_open)} rejected (capacity < {req_cap} attendees)"
                    if smaller_open else ""
                )
                reasons.append(
                    f"original room {bv.code} {bv.name} ({bv.capacity} seats) closed{rej_note}; "
                    f"relocated to {chosen_v.code if chosen_v else ''} {a.venue_name} ({chosen_cap} seats, affordable & staffed)"
                )
            elif ctx.severe_weather and bv.is_outdoor and not bv.is_weatherproof:
                reasons.append(f"original venue {bv.name} is exposed to severe weather; moved indoors to {a.venue_name}")
            elif bv.capacity < max(e.expected_attendees, e.required_venue_capacity):
                reasons.append(f"original venue {bv.name} no longer fits {max(e.expected_attendees, e.required_venue_capacity)} attendees")
            else:
                reasons.append(f"moved from {bv.name} to {a.venue_name} to resolve venue/equipment/volunteer conflicts created by other disruptions")
        if a.moved_time:
            mins = a.shift_slots_delta * 30
            if e.baseline_start_slot is not None and e.earliest_start_slot > e.baseline_start_slot:
                reasons.append(f"delayed {mins} min because an incident pushed its earliest start to slot {e.earliest_start_slot}")
            elif e.baseline_start_slot is not None and e.baseline_start_slot < ctx.current_clock_slot:
                reasons.append(f"original slot is before the operational clock (slot {ctx.current_clock_slot}); shifted {mins:+d} min")
            else:
                reasons.append(f"shifted {mins:+d} min to fit setup/teardown buffers and shared-resource availability")
        if a.moved_venue and a.moved_time:
            a.change_type = "moved_and_rescheduled"
        elif a.moved_venue:
            a.change_type = "moved_venue"
        elif a.moved_time:
            a.change_type = "rescheduled"
        else:
            a.change_type = "unchanged"
        a.explanation = ("Changed: " + "; ".join(reasons) + ".") if reasons else "Unchanged from the original plan."


def solve_festival_schedule(
    ctx: OptimizationContext,
    weights: Optional[ObjectiveWeights] = None,
    time_limit_seconds: float = 4.0,
) -> OptimizationOutput:
    t0 = time.perf_counter()
    if weights is None:
        weights = ObjectiveWeights()

    model = cp_model.CpModel()
    venue_map: Dict[int, VenueSpec] = {v.id: v for v in ctx.venues}
    avail_vols = [w for w in ctx.volunteers if w.is_available]
    equip_map = {r.id: r for r in ctx.equipment}

    is_sched: Dict[int, cp_model.IntVar] = {}
    start_var: Dict[int, cp_model.IntVar] = {}
    occ_start_var: Dict[int, cp_model.IntVar] = {}
    assign_venue: Dict[Tuple[int, int], cp_model.IntVar] = {}
    assign_vol: Dict[Tuple[int, int], cp_model.IntVar] = {}
    moved_venue_vars: Dict[int, cp_model.IntVar] = {}
    moved_time_vars: Dict[int, cp_model.IntVar] = {}
    abs_shift_vars: Dict[int, cp_model.IntVar] = {}

    venue_intervals: Dict[int, List[cp_model.IntervalVar]] = {v.id: [] for v in ctx.venues}
    vol_intervals: Dict[int, List[cp_model.IntervalVar]] = {w.id: [] for w in avail_vols}
    vol_work_terms: Dict[int, List[cp_model.LinearExpr]] = {w.id: [] for w in avail_vols}
    equip_intervals: Dict[int, List[cp_model.IntervalVar]] = {r.id: [] for r in ctx.equipment}
    equip_demands: Dict[int, List[int]] = {r.id: [] for r in ctx.equipment}
    speaker_intervals: Dict[str, List[cp_model.IntervalVar]] = {}

    # Add fixed venue blackout intervals
    for v in ctx.venues:
        for idx, (b_s, b_e) in enumerate(v.blackout_intervals):
            if b_e > b_s:
                venue_intervals[v.id].append(
                    model.NewFixedSizeIntervalVar(b_s, b_e - b_s, f"vblack_{v.id}_{idx}")
                )

    # Add fixed volunteer unavailability intervals
    for w in avail_vols:
        for idx, (u_s, u_e) in enumerate(w.unavailable_intervals):
            if u_e > u_s:
                vol_intervals[w.id].append(
                    model.NewFixedSizeIntervalVar(u_s, u_e - u_s, f"wblack_{w.id}_{idx}")
                )

    unsched_reason_hint: Dict[int, str] = {}
    spend_terms: List[cp_model.LinearExpr] = []
    extra_recovery_spend_terms: List[cp_model.LinearExpr] = []
    objective_terms: List[cp_model.LinearExpr] = []

    for e in ctx.events:
        setup_s = minutes_to_slots(e.setup_minutes)
        dur_s = minutes_to_slots(e.duration_minutes)
        tear_s = minutes_to_slots(e.teardown_minutes)
        occ_len = setup_s + dur_s + tear_s

        sc = model.NewBoolVar(f"sched_{e.id}")
        is_sched[e.id] = sc
        sv = model.NewIntVar(0, max(0, TOTAL_SLOTS - 1), f"start_{e.id}")
        start_var[e.id] = sv
        osv = model.NewIntVar(0, max(0, TOTAL_SLOTS - 1), f"occs_{e.id}")
        occ_start_var[e.id] = osv

        model.Add(osv == sv - setup_s).OnlyEnforceIf(sc)
        model.Add(osv == 0).OnlyEnforceIf(sc.Not())
        model.Add(sv == 0).OnlyEnforceIf(sc.Not())

        is_completed = e.status == "Completed"
        if is_completed:
            model.Add(sc == 1)
            if e.baseline_start_slot is None or e.baseline_venue_id is None or e.baseline_venue_id not in venue_map:
                # Immediately infeasible model if completed event metadata is corrupt
                model.Add(sc == 0)
            else:
                model.Add(sv == e.baseline_start_slot)
                av = model.NewBoolVar(f"av_{e.id}_{e.baseline_venue_id}")
                assign_venue[(e.id, e.baseline_venue_id)] = av
                model.Add(av == 1)
                v_int = model.NewOptionalFixedSizeIntervalVar(
                    osv, occ_len, av, f"vint_{e.id}_{e.baseline_venue_id}"
                )
                venue_intervals[e.baseline_venue_id].append(v_int)
            continue

        # Non-completed event constraints
        if not ctx.allow_cancellations or e.mandatory:
            model.Add(sc == 1)

        # Check speaker hard requirement
        if not e.speaker_available and e.speaker_strictly_required:
            model.Add(sc == 0)
            unsched_reason_hint[e.id] = f"Required speaker '{e.speaker_id}' cancelled with no authorized substitute."

        # Check equipment availability ceiling
        equip_impossible = False
        for eq_id, req_qty in e.required_equipment.items():
            eq_obj = equip_map.get(eq_id)
            if eq_obj is None or eq_obj.available_quantity < req_qty:
                equip_impossible = True
                eq_name = eq_obj.name if eq_obj else f"Equipment#{eq_id}"
                unsched_reason_hint[e.id] = f"Insufficient {eq_name} ({req_qty} needed)."
                break
        if equip_impossible:
            model.Add(sc == 0)

        # Check staffing & skills feasibility
        if len(avail_vols) < e.required_volunteers:
            model.Add(sc == 0)
            unsched_reason_hint[e.id] = f"Insufficient available volunteers ({e.required_volunteers} needed)."

        for sk in e.required_skills:
            if not any(sk in w.skills for w in avail_vols):
                model.Add(sc == 0)
                unsched_reason_hint[e.id] = f"No available volunteer holds required skill '{sk}'."

        # Compatible venues & valid time slots
        comp_venues = get_compatible_venues(e, ctx)
        ev_venue_vars: List[cp_model.IntVar] = []
        for v in comp_venues:
            v_slots = get_valid_start_slots(e, v, ctx)
            if not v_slots:
                continue
            av = model.NewBoolVar(f"av_{e.id}_{v.id}")
            assign_venue[(e.id, v.id)] = av
            ev_venue_vars.append(av)
            model.AddLinearExpressionInDomain(
                sv, cp_model.Domain.FromValues(v_slots)
            ).OnlyEnforceIf(av)
            v_int = model.NewOptionalFixedSizeIntervalVar(
                osv, occ_len, av, f"vint_{e.id}_{v.id}"
            )
            venue_intervals[v.id].append(v_int)

            # Venue direct cost
            if v.base_cost > 0:
                spend_terms.append(v.base_cost * av)
            if e.preferred_venue_id == v.id and weights.preferred_venue_bonus:
                objective_terms.append(weights.preferred_venue_bonus * av)

        if not ev_venue_vars:
            model.Add(sc == 0)
            if e.id not in unsched_reason_hint:
                unsched_reason_hint[e.id] = (
                    "No open venue meets capacity, accessibility, weather, utility, and time-window constraints."
                )
        else:
            model.Add(sum(ev_venue_vars) == sc)

        # Equipment cumulative reservation intervals
        for eq_id, req_qty in e.required_equipment.items():
            if req_qty > 0 and eq_id in equip_intervals:
                eq_int = model.NewOptionalFixedSizeIntervalVar(
                    osv, occ_len, sc, f"eqint_{e.id}_{eq_id}"
                )
                equip_intervals[eq_id].append(eq_int)
                equip_demands[eq_id].append(req_qty)

        # Speaker non-overlap interval
        if e.speaker_id and e.speaker_available:
            sp_int = model.NewOptionalFixedSizeIntervalVar(
                sv, dur_s, sc, f"spint_{e.id}_{e.speaker_id}"
            )
            speaker_intervals.setdefault(e.speaker_id, []).append(sp_int)

        # Volunteers assignment, non-overlap, minimum staffing, and skill cover
        ev_vol_vars: List[cp_model.IntVar] = []
        locked_set = set(e.locked_volunteer_ids)
        for w in avail_vols:
            aw = model.NewBoolVar(f"aw_{e.id}_{w.id}")
            assign_vol[(e.id, w.id)] = aw
            ev_vol_vars.append(aw)
            model.Add(aw <= sc)
            w_int = model.NewOptionalFixedSizeIntervalVar(
                osv, occ_len, aw, f"wint_{e.id}_{w.id}"
            )
            vol_intervals[w.id].append(w_int)
            vol_work_terms[w.id].append(occ_len * aw)

            if locked_set and w.id not in locked_set and weights.vol_reassign_penalty > 0:
                objective_terms.append(-weights.vol_reassign_penalty * aw)

        if ev_vol_vars:
            model.Add(sum(ev_vol_vars) == e.required_volunteers * sc)
            for sk in e.required_skills:
                sk_vars = [assign_vol[(e.id, w.id)] for w in avail_vols if sk in w.skills]
                if sk_vars:
                    model.Add(sum(sk_vars) >= sc)

        # Event operational expenditure
        spend_terms.append(e.budget_allocation * sc)

        # Disruption tracking relative to baseline schedule (for crisis recovery)
        if e.baseline_venue_id is not None:
            non_base_v_vars = [
                assign_venue[(e.id, v.id)]
                for v in comp_venues
                if (e.id, v.id) in assign_venue and v.id != e.baseline_venue_id
            ]
            mv = model.NewBoolVar(f"mv_venue_{e.id}")
            if non_base_v_vars:
                model.Add(mv == sum(non_base_v_vars))
            else:
                model.Add(mv == 0)
            moved_venue_vars[e.id] = mv
            if ctx.relocation_cost > 0:
                spend_terms.append(ctx.relocation_cost * mv)
                extra_recovery_spend_terms.append(ctx.relocation_cost * mv)
            if weights.venue_move_penalty > 0:
                objective_terms.append(-weights.venue_move_penalty * mv)

        if e.baseline_start_slot is not None:
            same_t = model.NewBoolVar(f"same_t_{e.id}")
            model.Add(sv == e.baseline_start_slot).OnlyEnforceIf(same_t)
            model.Add(sv != e.baseline_start_slot).OnlyEnforceIf(same_t.Not())

            mt = model.NewBoolVar(f"mv_time_{e.id}")
            model.AddBoolAnd([sc, same_t.Not()]).OnlyEnforceIf(mt)
            model.AddBoolOr([sc.Not(), same_t]).OnlyEnforceIf(mt.Not())
            moved_time_vars[e.id] = mt

            diff_t = model.NewIntVar(-TOTAL_SLOTS, TOTAL_SLOTS, f"difft_{e.id}")
            model.Add(diff_t == sv - e.baseline_start_slot).OnlyEnforceIf(sc)
            model.Add(diff_t == 0).OnlyEnforceIf(sc.Not())
            abs_t = model.NewIntVar(0, TOTAL_SLOTS, f"abst_{e.id}")
            model.AddAbsEquality(abs_t, diff_t)
            abs_shift_vars[e.id] = abs_t

            if ctx.reschedule_cost > 0:
                spend_terms.append(ctx.reschedule_cost * mt)
                extra_recovery_spend_terms.append(ctx.reschedule_cost * mt)
            if weights.time_move_penalty > 0:
                objective_terms.append(-weights.time_move_penalty * mt)
            if weights.slot_shift_penalty > 0:
                objective_terms.append(-weights.slot_shift_penalty * abs_t)
        elif e.preferred_start_slot is not None and weights.preferred_slot_penalty > 0:
            pdiff = model.NewIntVar(-TOTAL_SLOTS, TOTAL_SLOTS, f"pdiff_{e.id}")
            model.Add(pdiff == sv - e.preferred_start_slot).OnlyEnforceIf(sc)
            model.Add(pdiff == 0).OnlyEnforceIf(sc.Not())
            pabs = model.NewIntVar(0, TOTAL_SLOTS, f"pabs_{e.id}")
            model.AddAbsEquality(pabs, pdiff)
            objective_terms.append(-weights.preferred_slot_penalty * pabs)

        # Completion reward (scaled for low-priority events when Strategy C trims cost)
        raw_reward = (
            weights.base_completion_reward
            + weights.priority_reward_unit * e.priority
            + weights.attendee_reward_unit * e.expected_attendees
        )
        if e.priority <= 2 and weights.low_priority_scale_pct != 100:
            raw_reward = (raw_reward * weights.low_priority_scale_pct) // 100
        objective_terms.append(raw_reward * sc)

    # Hard Constraint #2: Venue NoOverlap
    for v_id, ints in venue_intervals.items():
        if len(ints) > 1:
            model.AddNoOverlap(ints)

    # Hard Constraint #3: Volunteer NoOverlap & Max Shift Rest Limit
    max_vol_load = model.NewIntVar(0, TOTAL_SLOTS, "max_vol_load")
    for w in avail_vols:
        w_ints = vol_intervals[w.id]
        if len(w_ints) > 1:
            model.AddNoOverlap(w_ints)
        w_terms = vol_work_terms[w.id]
        if w_terms:
            w_load = sum(w_terms)
            model.Add(w_load <= w.max_total_slots)
            model.Add(max_vol_load >= w_load)
    if avail_vols and weights.workload_max_slot_penalty > 0:
        objective_terms.append(-weights.workload_max_slot_penalty * max_vol_load)

    # Hard Constraint #4: Equipment Cumulative Limit
    for eq in ctx.equipment:
        if equip_intervals[eq.id]:
            model.AddCumulative(
                equip_intervals[eq.id],
                equip_demands[eq.id],
                eq.available_quantity,
            )

    # Speaker non-overlap
    for sp_id, sp_ints in speaker_intervals.items():
        if len(sp_ints) > 1:
            model.AddNoOverlap(sp_ints)

    # Hard Constraint #9: Event Dependencies
    event_by_id: Dict[int, EventSpec] = {e.id: e for e in ctx.events}
    for prereq_id, dep_id in ctx.dependencies:
        if prereq_id in is_sched and dep_id in is_sched:
            model.Add(is_sched[dep_id] <= is_sched[prereq_id])
            pre_dur_s = minutes_to_slots(event_by_id[prereq_id].duration_minutes)
            model.Add(
                start_var[dep_id] >= start_var[prereq_id] + pre_dur_s
            ).OnlyEnforceIf([is_sched[prereq_id], is_sched[dep_id]])

    # Hard Constraint #10: Budget Limit
    total_spend_var = model.NewIntVar(0, max(0, ctx.available_budget), "total_spend")
    if spend_terms:
        model.Add(total_spend_var == sum(spend_terms))
    else:
        model.Add(total_spend_var == 0)

    extra_spend_var = model.NewIntVar(0, max(0, ctx.available_budget), "extra_recovery_spend")
    if extra_recovery_spend_terms:
        model.Add(extra_spend_var == sum(extra_recovery_spend_terms))
    else:
        model.Add(extra_spend_var == 0)

    if weights.spend_penalty_per_inr > 0:
        objective_terms.append(-weights.spend_penalty_per_inr * total_spend_var)
    if weights.extra_spend_penalty_per_inr > 0:
        objective_terms.append(-weights.extra_spend_penalty_per_inr * extra_spend_var)

    model.Maximize(sum(objective_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_seconds
    solver.parameters.num_search_workers = max(2, min(4, _os.cpu_count() or 2))
    solver.parameters.random_seed = 42

    raw_status = solver.Solve(model)
    runtime_ms = round((time.perf_counter() - t0) * 1000.0, 2)

    # Strictly report true solver status — never claim FEASIBLE is OPTIMAL
    if raw_status == cp_model.OPTIMAL:
        solver_status = "OPTIMAL"
        is_proven_optimal = True
    elif raw_status == cp_model.FEASIBLE:
        solver_status = "FEASIBLE"
        is_proven_optimal = False
    elif raw_status == cp_model.INFEASIBLE:
        solver_status = "INFEASIBLE"
        is_proven_optimal = False
    else:
        solver_status = "MODEL_INVALID"
        is_proven_optimal = False

    if solver_status not in ("OPTIMAL", "FEASIBLE"):
        reasons = diagnose_infeasibility(ctx)
        return OptimizationOutput(
            solver_status=solver_status,
            is_proven_optimal=False,
            strategy_code=weights.strategy_code,
            strategy_name=weights.strategy_name,
            objective_value=None,
            runtime_ms=runtime_ms,
            allocations=[],
            total_events=len(ctx.events),
            completed_locked_count=sum(1 for e in ctx.events if e.status == "Completed"),
            scheduled_count=0,
            moved_venue_count=0,
            moved_time_count=0,
            cancelled_count=len(ctx.events),
            total_spend=0,
            additional_recovery_spend=0,
            remaining_budget=ctx.available_budget,
            venue_utilization_pct=0.0,
            volunteer_reassignments=0,
            equipment_changes=0,
            unassigned_volunteer_ids=[w.id for w in avail_vols],
            unused_equipment={r.id: r.available_quantity for r in ctx.equipment},
            constraint_checks=[],
            all_constraints_valid=False,
            infeasibility_reasons=reasons,
        )

    # Extract allocations
    allocations: List[EventAllocationResult] = []
    used_vols = set()
    equip_peak_used: Dict[int, List[int]] = {r.id: [0] * TOTAL_SLOTS for r in ctx.equipment}
    total_venue_occ_slots = 0
    vol_reassignments = 0
    equip_changes = 0
    moved_v_cnt = 0
    moved_t_cnt = 0
    cancelled_cnt = 0
    scheduled_cnt = 0
    completed_cnt = 0

    for e in ctx.events:
        setup_s = minutes_to_slots(e.setup_minutes)
        dur_s = minutes_to_slots(e.duration_minutes)
        tear_s = minutes_to_slots(e.teardown_minutes)
        sched_bool = bool(solver.Value(is_sched[e.id]))

        if e.status == "Completed":
            completed_cnt += 1
            scheduled_cnt += 1
            st = e.baseline_start_slot
            en = st + dur_s
            os = st - setup_s
            oe = en + tear_s
            v_obj = venue_map[e.baseline_venue_id]
            total_venue_occ_slots += (oe - os)
            allocations.append(
                EventAllocationResult(
                    event_id=e.id,
                    event_code=e.code,
                    event_name=e.name,
                    scheduled=True,
                    status_after="Completed",
                    venue_id=v_obj.id,
                    venue_name=v_obj.name,
                    start_slot=st,
                    end_slot=en,
                    occ_start_slot=os,
                    occ_end_slot=oe,
                    time_label=slot_range_label(st, dur_s),
                    assigned_volunteer_ids=list(e.locked_volunteer_ids),
                    assigned_equipment=dict(e.required_equipment),
                    direct_cost=0,
                    relocation_penalty_cost=0,
                    moved_venue=False,
                    moved_time=False,
                    shift_slots_delta=0,
                    was_completed_locked=True,
                )
            )
            continue

        if not sched_bool:
            cancelled_cnt += 1
            reason = unsched_reason_hint.get(
                e.id,
                "Deprioritized under tight budget, venue capacity, dependency, or staffing constraints.",
            )
            allocations.append(
                EventAllocationResult(
                    event_id=e.id,
                    event_code=e.code,
                    event_name=e.name,
                    scheduled=False,
                    status_after="Cancelled",
                    venue_id=None,
                    venue_name=None,
                    start_slot=None,
                    end_slot=None,
                    occ_start_slot=None,
                    occ_end_slot=None,
                    time_label=None,
                    direct_cost=0,
                    relocation_penalty_cost=0,
                    unscheduled_reason=reason,
                )
            )
            if e.baseline_venue_id is not None and e.required_equipment:
                equip_changes += len(e.required_equipment)
            continue

        scheduled_cnt += 1
        chosen_vid: Optional[int] = None
        for v in ctx.venues:
            if (e.id, v.id) in assign_venue and solver.Value(assign_venue[(e.id, v.id)]) == 1:
                chosen_vid = v.id
                break
        v_obj = venue_map[chosen_vid]
        st = int(solver.Value(start_var[e.id]))
        en = st + dur_s
        os = st - setup_s
        oe = en + tear_s
        total_venue_occ_slots += (oe - os)

        chosen_vols = [
            w.id
            for w in avail_vols
            if (e.id, w.id) in assign_vol and solver.Value(assign_vol[(e.id, w.id)]) == 1
        ]
        used_vols.update(chosen_vols)
        if e.locked_volunteer_ids:
            vol_reassignments += len(set(chosen_vols) - set(e.locked_volunteer_ids))

        chosen_equip = dict(e.required_equipment)
        for eq_id, q in chosen_equip.items():
            for sl in range(max(0, os), min(TOTAL_SLOTS, oe)):
                equip_peak_used[eq_id][sl] += q

        mv_v = bool(e.baseline_venue_id is not None and chosen_vid != e.baseline_venue_id)
        mv_t = bool(e.baseline_start_slot is not None and st != e.baseline_start_slot)
        shift_delta = (st - e.baseline_start_slot) if e.baseline_start_slot is not None else 0
        if mv_v:
            moved_v_cnt += 1
            if e.required_equipment:
                equip_changes += len(e.required_equipment)
        if mv_t:
            moved_t_cnt += 1

        direct_cost = e.budget_allocation + v_obj.base_cost
        reloc_cost = (ctx.relocation_cost if mv_v else 0) + (ctx.reschedule_cost if mv_t else 0)
        status_after = "Delayed" if (mv_t and shift_delta > 0) else "Scheduled"

        allocations.append(
            EventAllocationResult(
                event_id=e.id,
                event_code=e.code,
                event_name=e.name,
                scheduled=True,
                status_after=status_after,
                venue_id=v_obj.id,
                venue_name=v_obj.name,
                start_slot=st,
                end_slot=en,
                occ_start_slot=os,
                occ_end_slot=oe,
                time_label=slot_range_label(st, dur_s),
                assigned_volunteer_ids=chosen_vols,
                assigned_equipment=chosen_equip,
                direct_cost=direct_cost,
                relocation_penalty_cost=reloc_cost,
                moved_venue=mv_v,
                moved_time=mv_t,
                shift_slots_delta=shift_delta,
                was_completed_locked=False,
            )
        )

    total_spend_val = int(solver.Value(total_spend_var))
    _annotate_explanations(allocations, ctx, venue_map, unsched_reason_hint, total_spend_val)
    extra_spend_val = int(solver.Value(extra_spend_var))
    open_venues_cnt = max(1, sum(1 for v in ctx.venues if v.status == "open"))
    venue_util = round(min(100.0, (total_venue_occ_slots / float(open_venues_cnt * TOTAL_SLOTS)) * 100.0), 1)

    unassigned_vols = [w.id for w in avail_vols if w.id not in used_vols]
    unused_equip = {
        r.id: max(0, r.available_quantity - (max(equip_peak_used[r.id]) if equip_peak_used[r.id] else 0))
        for r in ctx.equipment
    }

    # Run independent deterministic constraint validation & per-event requirement credits
    all_valid, checks = validate_schedule(allocations, ctx)
    credits = compute_event_feasibility_credits(allocations, ctx)
    for a in allocations:
        ok, _ = credits.get(a.event_id, (False, []))
        a.requirements_met = ok

    return OptimizationOutput(
        solver_status=solver_status,
        is_proven_optimal=is_proven_optimal,
        strategy_code=weights.strategy_code,
        strategy_name=weights.strategy_name,
        objective_value=round(float(solver.ObjectiveValue()), 2),
        runtime_ms=runtime_ms,
        allocations=allocations,
        total_events=len(ctx.events),
        completed_locked_count=completed_cnt,
        scheduled_count=scheduled_cnt,
        moved_venue_count=moved_v_cnt,
        moved_time_count=moved_t_cnt,
        cancelled_count=cancelled_cnt,
        total_spend=total_spend_val,
        additional_recovery_spend=extra_spend_val,
        remaining_budget=ctx.available_budget - total_spend_val,
        venue_utilization_pct=venue_util,
        volunteer_reassignments=vol_reassignments,
        equipment_changes=equip_changes,
        unassigned_volunteer_ids=unassigned_vols,
        unused_equipment=unused_equip,
        constraint_checks=checks,
        all_constraints_valid=all_valid,
        infeasibility_reasons=[],
    )