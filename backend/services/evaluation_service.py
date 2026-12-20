"""
Authoritative 100-Point Case Score Engine.
Implements the exact rubric:
  - 30 points: Completed / feasible scheduled events (0 credit for any infeasible assignment)
  - 20 points: Budget efficiency
  - 20 points: Resource allocation (capacities, staffing, zero conflicts, volunteer balance)
  - 20 points: Adapting to disruptions (completed events fixed, displaced events recovered safely)
  - 10 points: Consistency between schedule, costs, and change log
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from constraints.constraint_builder import EventAllocationResult, minutes_to_slots, slot_range_label
from validation.schedule_validator import compute_event_feasibility_credits, validate_schedule
from models.entities import Event, Incident, Schedule, ScheduleVersion, Venue, Volunteer, VolunteerShift
from services.finance_service import compute_financial_summary
from services.scheduling_service import build_optimization_context_from_db


def compute_case_score(
    db: Session,
    festival_id: int = 1,
    schedule_rows: Optional[List[Dict[str, Any]]] = None,
    change_log: Optional[List[Dict[str, Any]]] = None,
    total_spend_reported: Optional[int] = None,
    remaining_funds_reported: Optional[int] = None,
    available_budget_reported: Optional[int] = None,
    previous_schedule_map: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    ctx = build_optimization_context_from_db(db, festival_id=festival_id, allow_cancellations=True, use_current_clock=False)
    events_db = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id.asc()).all()
    venues_map = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    vols_db = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    shifts_db = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    incidents_cnt = db.query(Incident).filter(Incident.festival_id == festival_id).count()
    fin = compute_financial_summary(db, festival_id)

    shifts_by_ev: Dict[int, List[int]] = {}
    for sh in shifts_db:
        shifts_by_ev.setdefault(sh.event_id, []).append(sh.volunteer_id)

    # Build current allocation objects from DB to run independent hard-constraint validation
    allocs: List[EventAllocationResult] = []
    for e in events_db:
        dur_s = minutes_to_slots(e.duration_minutes)
        is_sched = e.status not in ("Cancelled", "Planned", "Draft", "Unscheduled") and e.venue_id is not None and e.start_slot is not None
        v = venues_map.get(e.venue_id) if e.venue_id else None
        direct_c = 0 if e.status == "Completed" else ((e.budget_allocation + (v.base_cost if v else 0)) if is_sched else 0)
        allocs.append(
            EventAllocationResult(
                event_id=e.id,
                event_code=e.code,
                event_name=e.name,
                scheduled=is_sched,
                status_after=e.status,
                venue_id=e.venue_id if is_sched else None,
                venue_name=v.name if (is_sched and v) else None,
                start_slot=e.start_slot if is_sched else None,
                end_slot=e.end_slot if is_sched else None,
                occ_start_slot=e.occ_start_slot if is_sched else None,
                occ_end_slot=e.occ_end_slot if is_sched else None,
                time_label=slot_range_label(e.start_slot, dur_s) if (is_sched and e.start_slot is not None) else None,
                assigned_volunteer_ids=shifts_by_ev.get(e.id, []),
                assigned_equipment={int(k): int(val) for k, val in json.loads(e.required_equipment_json or "{}").items()},
                direct_cost=direct_c,
                relocation_penalty_cost=0,
                moved_venue=bool(e.baseline_venue_id and e.venue_id and e.venue_id != e.baseline_venue_id),
                moved_time=bool(e.baseline_start_slot is not None and e.start_slot is not None and e.start_slot != e.baseline_start_slot),
                was_completed_locked=(e.status == "Completed"),
            )
        )

    all_valid, checks = validate_schedule(allocs, ctx)
    credits = compute_event_feasibility_credits(allocs, ctx)

    total_events = max(1, len(events_db))
    valid_credited_events = [e for e in events_db if credits.get(e.id, (False, []))[0]]
    infeasible_assigned = [
        e.code for e in events_db
        if e.status not in ("Cancelled", "Planned", "Draft", "Unscheduled")
        and not credits.get(e.id, (False, []))[0]
    ]

    # 1. Completed Events (30 points) — strictly 0 credit for any infeasible assignment
    total_priority_weight = sum(e.priority for e in events_db) or 1
    credited_priority_weight = sum(e.priority for e in valid_credited_events)
    count_ratio = len(valid_credited_events) / float(total_events)
    prio_ratio = credited_priority_weight / float(total_priority_weight)
    pts_completed = round(30.0 * (0.65 * count_ratio + 0.35 * prio_ratio), 1)

    # 2. Budget Efficiency (20 points)
    avail_budget = available_budget_reported if available_budget_reported is not None else fin["remaining_budget"]
    actual_upcoming_spend = sum(
        (e.budget_allocation + (venues_map[e.venue_id].base_cost if e.venue_id in venues_map else 0))
        for e in events_db
        if e.status not in ("Completed", "Cancelled", "Planned", "Draft", "Unscheduled") and e.venue_id is not None
    )
    spend_val = total_spend_reported if total_spend_reported is not None else actual_upcoming_spend
    rem_val = remaining_funds_reported if remaining_funds_reported is not None else (avail_budget - spend_val)

    if spend_val > avail_budget or avail_budget <= 0:
        pts_budget = 0.0
    else:
        # Reward staying within cap (12 pts) + high priority completion per rupee & healthy buffer (8 pts)
        margin_ratio = max(0.0, (avail_budget - spend_val) / float(avail_budget))
        value_efficiency = min(1.0, prio_ratio / max(0.35, (spend_val / float(max(1, avail_budget)))))
        pts_budget = round(min(20.0, 12.0 + 5.5 * value_efficiency + 2.5 * min(1.0, margin_ratio * 4.0)), 1)

    # 3. Resource Allocation (20 points)
    hc_res_codes = {"HC-01", "HC-02", "HC-03", "HC-04", "HC-05", "HC-06"}
    res_violations = sum(len(c.violations) for c in checks if c.constraint_code in hc_res_codes)
    # Room capacity fit among scheduled events
    fit_ratios: List[float] = []
    for e in valid_credited_events:
        if e.venue_id and e.venue_id in venues_map:
            vcap = max(1, venues_map[e.venue_id].capacity)
            fit_ratios.append(min(1.0, e.expected_attendees / float(vcap)))
    avg_room_fit = (sum(fit_ratios) / len(fit_ratios)) if fit_ratios else 0.0
    assigned_vol_ids = {sh.volunteer_id for sh in shifts_db}
    avail_vol_cnt = max(1, sum(1 for w in vols_db if w.is_available))
    vol_util_ratio = len(assigned_vol_ids) / float(avail_vol_cnt)

    if res_violations > 0:
        pts_resources = round(max(0.0, 10.0 - res_violations * 4.0), 1)
    else:
        pts_resources = round(min(20.0, 14.0 + 3.5 * min(1.0, avg_room_fit / 0.65) + 2.5 * min(1.0, vol_util_ratio / 0.55)), 1)

    # 4. Adapting to Disruptions (20 points)
    hc12_ok = all(c.passed for c in checks if c.constraint_code == "HC-12")
    completed_cnt = sum(1 for e in events_db if e.status == "Completed")
    if not hc12_ok or completed_cnt < 5:
        pts_adaptation = 0.0
    elif incidents_cnt == 0:
        # Starting plan verified & disruption-ready
        pts_adaptation = 20.0 if all_valid else 12.0
    else:
        # Check displaced events (whose baseline venue is closed) that were successfully relocated to valid rooms
        closed_vids = {v.id for v in venues_map.values() if v.status != "open"}
        displaced_upcoming = [e for e in events_db if e.status != "Completed" and e.baseline_venue_id in closed_vids]
        relocated_ok = [e for e in displaced_upcoming if credits.get(e.id, (False, []))[0] and e.venue_id not in closed_vids]
        reloc_rate = (len(relocated_ok) / float(len(displaced_upcoming))) if displaced_upcoming else prio_ratio
        pts_adaptation = round(min(20.0, 11.0 + 5.5 * reloc_rate + 3.5 * prio_ratio), 1)

    # 5. Consistency between Schedule, Costs, and Change Log (10 points)
    if schedule_rows is not None:
        sum_schedule_costs = sum(int(r.get("total_cost_inr", 0)) for r in schedule_rows if r.get("status") != "Completed" and r.get("status") != "Cancelled")
    else:
        sum_schedule_costs = actual_upcoming_spend

    cost_sum_matches = (sum_schedule_costs == spend_val)
    funds_eq_matches = ((avail_budget - spend_val) == rem_val)

    # Verify change log covers every moved/rescheduled/cancelled event vs previous snapshot
    changelog_matches = True
    if change_log is not None and previous_schedule_map is not None and schedule_rows is not None:
        logged_ids = {c.get("event_id") for c in change_log}
        actual_changed_ids = set()
        for r in schedule_rows:
            prev = previous_schedule_map.get(r["event_id"])
            if prev:
                prev_vols = sorted(prev.get("staffing", {}).get("volunteers", []))
                curr_vols = sorted(r.get("staffing", {}).get("volunteers", []))
                staff_diff = (r.get("status") not in ("Completed", "Cancelled")) and (prev_vols != curr_vols)
                if (
                    prev.get("room_id") != r.get("room_id")
                    or prev.get("start_slot") != r.get("start_slot")
                    or prev.get("status") != r.get("status")
                    or staff_diff
                ):
                    actual_changed_ids.add(r["event_id"])
        changelog_matches = actual_changed_ids.issubset(logged_ids)

    pts_consistency = round(
        (3.5 if cost_sum_matches else 0.0)
        + (3.5 if funds_eq_matches else 0.0)
        + (3.0 if (changelog_matches and len(infeasible_assigned) == 0) else 0.0),
        1,
    )

    total_score = round(pts_completed + pts_budget + pts_resources + pts_adaptation + pts_consistency, 1)

    return {
        "total_score": total_score,
        "max_score": 100,
        "all_constraints_satisfied": all_valid and len(infeasible_assigned) == 0,
        "infeasible_assignments": infeasible_assigned,
        "consistency_checks": {
            "schedule_cost_sum_inr": sum_schedule_costs,
            "reported_total_spend_inr": spend_val,
            "schedule_equals_spend": cost_sum_matches,
            "available_budget_inr": avail_budget,
            "reported_remaining_funds_inr": rem_val,
            "budget_minus_spend_equals_remaining": funds_eq_matches,
            "change_log_matches_schedule_diffs": changelog_matches,
        },
        "breakdown": [
            {
                "key": "completed_events",
                "label": "Completed & Feasible Events",
                "earned": pts_completed,
                "max": 30,
                "detail": f"{len(valid_credited_events)}/{total_events} events meet 100% of capacity, staffing, conflict & budget rules ({completed_cnt} completed fixed). Infeasible credit: 0.",
            },
            {
                "key": "budget_efficiency",
                "label": "Budget Efficiency",
                "earned": pts_budget,
                "max": 20,
                "detail": f"Upcoming spend ₹{spend_val:,} within ₹{avail_budget:,} ceiling (₹{rem_val:,} remaining funds).",
            },
            {
                "key": "resource_allocation",
                "label": "Resource Allocation",
                "earned": pts_resources,
                "max": 20,
                "detail": f"{res_violations} conflicts; {round(avg_room_fit * 100, 1)}% avg room seat fit; {len(assigned_vol_ids)}/{avail_vol_cnt} active volunteers utilized.",
            },
            {
                "key": "adapting_to_disruptions",
                "label": "Adapting to Disruptions",
                "earned": pts_adaptation,
                "max": 20,
                "detail": f"Completed events 100% fixed (HC-12={hc12_ok}); {incidents_cnt} disruption update(s) absorbed via CP-SAT.",
            },
            {
                "key": "consistency",
                "label": "Schedule, Cost & Change Log Consistency",
                "earned": pts_consistency,
                "max": 10,
                "detail": f"∑Row Costs == Spend ({cost_sum_matches}) · Budget - Spend == Remaining ({funds_eq_matches}) · Diffs == Change Log ({changelog_matches}).",
            },
        ],
    }


# Keep backward-compatible alias so any internal callers resolve cleanly
def compute_evaluation_scorecard(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    return compute_case_score(db, festival_id=festival_id)
