"""
Independent Hard-Constraint Validator for FESTIVALOS AI.
Never trusts solver or AI agent outputs blindly — deterministically verifies all
12 hard constraints defined in Section 7 of MASTER_PROMPT.md.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from constraints.constraint_builder import (
    SLOTS_PER_DAY,
    TOTAL_SLOTS,
    ConstraintCheckItem,
    EventAllocationResult,
    EventSpec,
    OptimizationContext,
    minutes_to_slots,
)


def validate_schedule(
    allocations: List[EventAllocationResult],
    ctx: OptimizationContext,
) -> Tuple[bool, List[ConstraintCheckItem]]:
    event_map: Dict[int, EventSpec] = {e.id: e for e in ctx.events}
    venue_map = {v.id: v for v in ctx.venues}
    vol_map = {w.id: w for w in ctx.volunteers}
    equip_map = {r.id: r for r in ctx.equipment}
    alloc_map: Dict[int, EventAllocationResult] = {a.event_id: a for a in allocations}

    hc01_violations: List[str] = []  # Venue capacity & open status
    hc02_violations: List[str] = []  # Venue overlap
    hc03_violations: List[str] = []  # Volunteer overlap & rest/availability
    hc04_violations: List[str] = []  # Equipment double-booking
    hc05_violations: List[str] = []  # Minimum staffing
    hc06_violations: List[str] = []  # Required skills
    hc07_violations: List[str] = []  # Event duration
    hc08_violations: List[str] = []  # Setup & teardown buffers
    hc09_violations: List[str] = []  # Event dependencies
    hc10_violations: List[str] = []  # Budget ceiling
    hc11_violations: List[str] = []  # Accessibility requirements
    hc12_violations: List[str] = []  # Completed-event immutability

    scheduled_allocs = [a for a in allocations if a.scheduled]

    # 12. Completed events must remain unchanged
    completed_events = [e for e in ctx.events if e.status == "Completed"]
    for ce in completed_events:
        ca = alloc_map.get(ce.id)
        if ca is None or not ca.scheduled:
            hc12_violations.append(f"Completed event {ce.code} was unscheduled or cancelled.")
            continue
        if ca.venue_id != ce.baseline_venue_id:
            hc12_violations.append(
                f"Completed event {ce.code} moved from venue {ce.baseline_venue_id} to {ca.venue_id}."
            )
        if ca.start_slot != ce.baseline_start_slot:
            hc12_violations.append(
                f"Completed event {ce.code} shifted from slot {ce.baseline_start_slot} to {ca.start_slot}."
            )
        if ca.status_after != "Completed":
            hc12_violations.append(
                f"Completed event {ce.code} status altered to '{ca.status_after}'."
            )

    # Track per-venue, per-volunteer, and per-slot equipment intervals
    venue_bookings: Dict[int, List[Tuple[int, int, str]]] = {}
    vol_bookings: Dict[int, List[Tuple[int, int, str]]] = {}
    vol_total_slots: Dict[int, int] = {}
    # equip_slot_usage[eq_id][slot] = total qty reserved at slot
    equip_slot_usage: Dict[int, List[int]] = {
        eq.id: [0] * TOTAL_SLOTS for eq in ctx.equipment
    }

    total_remaining_spend = 0

    for a in scheduled_allocs:
        ev = event_map[a.event_id]
        is_completed = ev.status == "Completed"
        setup_s = minutes_to_slots(ev.setup_minutes)
        dur_s = minutes_to_slots(ev.duration_minutes)
        tear_s = minutes_to_slots(ev.teardown_minutes)

        if a.venue_id is None or a.venue_id not in venue_map:
            hc01_violations.append(f"Event {ev.code} assigned invalid venue {a.venue_id}.")
            continue
        venue = venue_map[a.venue_id]

        if a.start_slot is None or a.end_slot is None or a.occ_start_slot is None or a.occ_end_slot is None:
            hc07_violations.append(f"Event {ev.code} missing slot bounds.")
            continue

        # 7. Event duration must be respected
        if (a.end_slot - a.start_slot) != dur_s:
            hc07_violations.append(
                f"Event {ev.code} duration slots {a.end_slot - a.start_slot} != required {dur_s}."
            )

        # 8. Setup and teardown buffers & daily operating boundaries
        expected_occ_start = a.start_slot - setup_s
        expected_occ_end = a.end_slot + tear_s
        if a.occ_start_slot != expected_occ_start or a.occ_end_slot != expected_occ_end:
            hc08_violations.append(
                f"Event {ev.code} occupancy [{a.occ_start_slot}, {a.occ_end_slot}) != expected buffer [{expected_occ_start}, {expected_occ_end})."
            )
        day_idx = a.start_slot // SLOTS_PER_DAY
        day_start = day_idx * SLOTS_PER_DAY
        day_end = day_start + SLOTS_PER_DAY
        if a.occ_start_slot < 0 or a.occ_end_slot > TOTAL_SLOTS or a.occ_start_slot < day_start or a.occ_end_slot > day_end:
            hc08_violations.append(
                f"Event {ev.code} buffer [{a.occ_start_slot}, {a.occ_end_slot}) exceeds Day {day_idx + 1} operating window [{day_start}, {day_end})."
            )
        if not is_completed and a.start_slot < max(ev.earliest_start_slot, ctx.current_clock_slot):
            hc08_violations.append(
                f"Event {ev.code} starts at slot {a.start_slot} before earliest allowed slot {max(ev.earliest_start_slot, ctx.current_clock_slot)}."
            )

        # 1. Venue capacity (and open/weather/utility status for non-completed events)
        req_cap = max(ev.expected_attendees, ev.required_venue_capacity)
        if venue.capacity < req_cap:
            hc01_violations.append(
                f"Event {ev.code} requires capacity {req_cap}, assigned to {venue.name} (capacity {venue.capacity})."
            )
        if not is_completed:
            if venue.status != "open":
                hc01_violations.append(
                    f"Active/future event {ev.code} assigned to non-open venue {venue.name} ({venue.status})."
                )
            if ctx.severe_weather and venue.is_outdoor and not venue.is_weatherproof:
                hc01_violations.append(
                    f"Event {ev.code} assigned to exposed outdoor venue {venue.name} during severe weather."
                )
            for b_s, b_e in venue.blackout_intervals:
                if a.occ_start_slot < b_e and b_s < a.occ_end_slot:
                    hc02_violations.append(
                        f"Event {ev.code} overlaps blackout [{b_s}, {b_e}) at venue {venue.name}."
                    )

        # 11. Accessibility requirements
        if not is_completed:
            missing_acc = set(ev.accessibility_requirements) - set(venue.accessibility_features)
            if missing_acc:
                hc11_violations.append(
                    f"Event {ev.code} missing accessibility features {sorted(missing_acc)} at venue {venue.name}."
                )

        # 2. Venue non-overlap
        for prev_s, prev_e, prev_code in venue_bookings.get(venue.id, []):
            if a.occ_start_slot < prev_e and prev_s < a.occ_end_slot:
                hc02_violations.append(
                    f"Venue {venue.name} double-booked by {prev_code} [{prev_s},{prev_e}) and {ev.code} [{a.occ_start_slot},{a.occ_end_slot})."
                )
        venue_bookings.setdefault(venue.id, []).append((a.occ_start_slot, a.occ_end_slot, ev.code))

        # For non-completed events, validate volunteers, skills, equipment, speaker, and remaining budget
        if not is_completed:
            if not ev.speaker_available and ev.speaker_strictly_required:
                hc06_violations.append(
                    f"Event {ev.code} scheduled despite required speaker '{ev.speaker_id}' cancellation."
                )

            # 5. Minimum staffing
            if len(a.assigned_volunteer_ids) < ev.required_volunteers:
                hc05_violations.append(
                    f"Event {ev.code} has {len(a.assigned_volunteer_ids)} volunteers < required {ev.required_volunteers}."
                )
            if len(set(a.assigned_volunteer_ids)) != len(a.assigned_volunteer_ids):
                hc05_violations.append(f"Event {ev.code} has duplicate volunteer assignments.")

            # 3. Volunteer non-overlap & availability
            assigned_skill_pool = set()
            occ_len = a.occ_end_slot - a.occ_start_slot
            for vid in a.assigned_volunteer_ids:
                vol = vol_map.get(vid)
                if vol is None or not vol.is_available:
                    hc03_violations.append(
                        f"Event {ev.code} assigned unavailable volunteer ID {vid}."
                    )
                    continue
                assigned_skill_pool.update(vol.skills)
                for u_s, u_e in vol.unavailable_intervals:
                    if a.occ_start_slot < u_e and u_s < a.occ_end_slot:
                        hc03_violations.append(
                            f"Volunteer {vol.code} assigned to {ev.code} during unavailable window [{u_s},{u_e})."
                        )
                for prev_s, prev_e, prev_code in vol_bookings.get(vid, []):
                    if a.occ_start_slot < prev_e and prev_s < a.occ_end_slot:
                        hc03_violations.append(
                            f"Volunteer {vol.code} has overlapping shifts: {prev_code} and {ev.code}."
                        )
                vol_bookings.setdefault(vid, []).append((a.occ_start_slot, a.occ_end_slot, ev.code))
                vol_total_slots[vid] = vol_total_slots.get(vid, 0) + occ_len
                if vol_total_slots[vid] > vol.max_total_slots:
                    hc03_violations.append(
                        f"Volunteer {vol.code} workload ({vol_total_slots[vid]} slots) exceeds rest limit ({vol.max_total_slots} slots)."
                    )

            # 6. Required skills
            for sk in ev.required_skills:
                if sk not in assigned_skill_pool:
                    hc06_violations.append(
                        f"Event {ev.code} lacks required skill '{sk}' among assigned volunteers."
                    )

            # 4. Equipment non-double-booking
            for req_eq_id, req_qty in ev.required_equipment.items():
                alloc_qty = a.assigned_equipment.get(req_eq_id, 0)
                if alloc_qty < req_qty:
                    hc04_violations.append(
                        f"Event {ev.code} allocated {alloc_qty} of equipment {req_eq_id} < required {req_qty}."
                    )
                if req_eq_id not in equip_slot_usage:
                    hc04_violations.append(f"Event {ev.code} references unknown equipment {req_eq_id}.")
                    continue
                for sl in range(max(0, a.occ_start_slot), min(TOTAL_SLOTS, a.occ_end_slot)):
                    equip_slot_usage[req_eq_id][sl] += alloc_qty

            # 10. Accumulate remaining expenditure
            total_remaining_spend += a.direct_cost + a.relocation_penalty_cost

    # Verify equipment cumulative limits per slot
    for eq_id, usage_by_slot in equip_slot_usage.items():
        eq = equip_map[eq_id]
        peak = max(usage_by_slot) if usage_by_slot else 0
        if peak > eq.available_quantity:
            peak_slot = usage_by_slot.index(peak)
            hc04_violations.append(
                f"Equipment {eq.name} over-allocated at slot {peak_slot}: {peak} used > {eq.available_quantity} available."
            )

    # 9. Event dependencies
    for prereq_id, dep_id in ctx.dependencies:
        pa = alloc_map.get(prereq_id)
        da = alloc_map.get(dep_id)
        if da and da.scheduled:
            if not pa or not pa.scheduled:
                hc09_violations.append(
                    f"Dependent event {event_map[dep_id].code} scheduled while prerequisite {event_map[prereq_id].code} is unscheduled."
                )
            elif pa.end_slot is not None and da.start_slot is not None and da.start_slot < pa.end_slot:
                hc09_violations.append(
                    f"Dependent event {event_map[dep_id].code} starts at slot {da.start_slot} before prerequisite {event_map[prereq_id].code} ends at slot {pa.end_slot}."
                )

    # 10. Budget limit check
    if total_remaining_spend > ctx.available_budget:
        hc10_violations.append(
            f"Total remaining expenditure INR {total_remaining_spend:,} exceeds available budget INR {ctx.available_budget:,}."
        )

    checks = [
        ConstraintCheckItem("HC-01", "Venue Capacity & Operational Status", len(hc01_violations) == 0, len(scheduled_allocs), hc01_violations),
        ConstraintCheckItem("HC-02", "Venue Non-Overlap", len(hc02_violations) == 0, len(venue_bookings), hc02_violations),
        ConstraintCheckItem("HC-03", "Volunteer Non-Overlap & Rest Limits", len(hc03_violations) == 0, len(vol_bookings), hc03_violations),
        ConstraintCheckItem("HC-04", "Equipment Non-Double-Booking", len(hc04_violations) == 0, len(ctx.equipment), hc04_violations),
        ConstraintCheckItem("HC-05", "Minimum Staffing Requirements", len(hc05_violations) == 0, len(scheduled_allocs), hc05_violations),
        ConstraintCheckItem("HC-06", "Required Skills & Speaker Availability", len(hc06_violations) == 0, len(scheduled_allocs), hc06_violations),
        ConstraintCheckItem("HC-07", "Event Duration Integrity", len(hc07_violations) == 0, len(scheduled_allocs), hc07_violations),
        ConstraintCheckItem("HC-08", "Setup & Teardown Buffers", len(hc08_violations) == 0, len(scheduled_allocs), hc08_violations),
        ConstraintCheckItem("HC-09", "Event Dependencies", len(hc09_violations) == 0, len(ctx.dependencies), hc09_violations),
        ConstraintCheckItem("HC-10", "Budget Constraint", len(hc10_violations) == 0, 1, hc10_violations),
        ConstraintCheckItem("HC-11", "Accessibility Requirements", len(hc11_violations) == 0, len(scheduled_allocs), hc11_violations),
        ConstraintCheckItem("HC-12", "Completed-Event Immutability", len(hc12_violations) == 0, len(completed_events), hc12_violations),
    ]
    all_ok = all(c.passed for c in checks)
    return all_ok, checks

def compute_event_feasibility_credits(
    allocations: List[EventAllocationResult],
    ctx: OptimizationContext,
) -> Dict[int, Tuple[bool, List[str]]]:
    """
    Strictly evaluates every event individually:
    'Count an event only if all its requirements are met. Infeasible assignments earn no completion credit.'
    Returns {event_id: (earned_credit_bool, [failure_reasons])}.
    """
    event_map: Dict[int, EventSpec] = {e.id: e for e in ctx.events}
    venue_map = {v.id: v for v in ctx.venues}
    vol_map = {w.id: w for w in ctx.volunteers}
    alloc_map: Dict[int, EventAllocationResult] = {a.event_id: a for a in allocations}

    # Precompute overlaps across rooms and volunteers + total spend
    scheduled_allocs = [a for a in allocations if a.scheduled]
    total_upcoming_spend = sum(
        (a.direct_cost + a.relocation_penalty_cost)
        for a in scheduled_allocs
        if event_map[a.event_id].status != "Completed"
    )
    budget_exceeded = total_upcoming_spend > ctx.available_budget

    results: Dict[int, Tuple[bool, List[str]]] = {}
    for e in ctx.events:
        a = alloc_map.get(e.id)
        if a is None or not a.scheduled:
            results[e.id] = (False, ["Event is unscheduled / cancelled."])
            continue

        errs: List[str] = []
        setup_s = minutes_to_slots(e.setup_minutes)
        dur_s = minutes_to_slots(e.duration_minutes)
        tear_s = minutes_to_slots(e.teardown_minutes)

        if e.status == "Completed":
            if a.venue_id != e.baseline_venue_id or a.start_slot != e.baseline_start_slot or a.status_after != "Completed":
                errs.append("Completed event was illegally moved or altered.")
            results[e.id] = (len(errs) == 0, errs)
            continue

        if budget_exceeded:
            errs.append(f"Plan spend INR {total_upcoming_spend:,} exceeds budget INR {ctx.available_budget:,}.")
        if a.venue_id is None or a.venue_id not in venue_map:
            errs.append("Invalid or missing room assignment.")
        else:
            v = venue_map[a.venue_id]
            req_cap = max(e.expected_attendees, e.required_venue_capacity)
            if v.status != "open":
                errs.append(f"Assigned room {v.code} is {v.status}.")
            if v.capacity < req_cap:
                errs.append(f"Room capacity {v.capacity} < required {req_cap} attendees.")
            missing_acc = set(e.accessibility_requirements) - set(v.accessibility_features)
            if missing_acc:
                errs.append(f"Missing accessibility: {sorted(missing_acc)}.")

        if a.start_slot is None or a.end_slot is None or a.occ_start_slot is None or a.occ_end_slot is None:
            errs.append("Missing time slot bounds.")
        else:
            if (a.end_slot - a.start_slot) != dur_s:
                errs.append("Duration mismatch.")
            if a.start_slot < max(e.earliest_start_slot, ctx.current_clock_slot):
                errs.append("Scheduled before operational clock / earliest start.")
            # Room conflict check against all other scheduled events
            for other in scheduled_allocs:
                if other.event_id == e.id:
                    continue
                if other.venue_id == a.venue_id and other.occ_start_slot is not None and other.occ_end_slot is not None:
                    if a.occ_start_slot < other.occ_end_slot and other.occ_start_slot < a.occ_end_slot:
                        errs.append(f"Room time conflict with {other.event_code}.")

        if not e.speaker_available and e.speaker_strictly_required:
            errs.append("Required speaker cancelled.")

        if len(a.assigned_volunteer_ids) < e.required_volunteers:
            errs.append(f"Staffing {len(a.assigned_volunteer_ids)} < minimum {e.required_volunteers}.")
        if len(set(a.assigned_volunteer_ids)) != len(a.assigned_volunteer_ids):
            errs.append("Duplicate volunteer assigned.")

        skills_covered = set()
        for vid in a.assigned_volunteer_ids:
            vol = vol_map.get(vid)
            if not vol or not vol.is_available:
                errs.append(f"Volunteer #{vid} unavailable.")
                continue
            skills_covered.update(vol.skills)
            if a.occ_start_slot is not None and a.occ_end_slot is not None:
                for other in scheduled_allocs:
                    if other.event_id == e.id or event_map[other.event_id].status == "Completed":
                        continue
                    if vid in other.assigned_volunteer_ids and other.occ_start_slot is not None and other.occ_end_slot is not None:
                        if a.occ_start_slot < other.occ_end_slot and other.occ_start_slot < a.occ_end_slot:
                            errs.append(f"Volunteer {vol.code} double-booked with {other.event_code}.")

        for sk in e.required_skills:
            if sk not in skills_covered:
                errs.append(f"Missing required volunteer skill '{sk}'.")

        for pre_id, dep_id in ctx.dependencies:
            if dep_id == e.id:
                pa = alloc_map.get(pre_id)
                if not pa or not pa.scheduled or (pa.end_slot is not None and a.start_slot is not None and a.start_slot < pa.end_slot):
                    errs.append(f"Prerequisite event {event_map[pre_id].code} not completed before start.")

        results[e.id] = (len(errs) == 0, errs)
    return results
