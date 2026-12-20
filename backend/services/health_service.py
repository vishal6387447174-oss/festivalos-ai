"""
Transparent, Configurable Festival Health Score (P-002 Section 4).
Calculated strictly from documented rules and real database records — never AI-invented.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from models.entities import Event, Festival, HealthSnapshot, Incident, Resource, Venue, Volunteer
from services.finance_service import compute_financial_summary
from services.scheduling_service import detect_live_schedule_conflicts

DEFAULT_HEALTH_WEIGHTS: Dict[str, float] = {
    "schedule_feasibility": 0.18,
    "event_completion_readiness": 0.14,
    "budget_health": 0.14,
    "volunteer_availability": 0.12,
    "venue_availability": 0.12,
    "equipment_readiness": 0.10,
    "crowd_safety_readiness": 0.10,
    "unresolved_crisis_severity": 0.10,
}


def _clamp(v: float) -> int:
    return max(0, min(100, int(round(v))))


def compute_festival_health(
    db: Session,
    festival_id: int = 1,
    weights_override: Optional[Dict[str, float]] = None,
    record_snapshot: bool = False,
    trigger: str = "read",
) -> Dict[str, Any]:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)
    conflicts = detect_live_schedule_conflicts(db, festival_id)

    viol_cnt = conflicts["violation_count"]
    sched_score = _clamp(100 - viol_cnt * 14)

    total_ev = max(1, len(events))
    active_ok = sum(1 for e in events if e.status in ("Completed", "Scheduled", "Active"))
    delayed_ev = sum(1 for e in events if e.status == "Delayed")
    cancelled_ev = sum(1 for e in events if e.status == "Cancelled")
    comp_score = _clamp(((active_ok + 0.75 * delayed_ev) / total_ev) * 100.0)

    free = fin["free_unallocated_balance"]
    cont = max(1, fin["contingency_fund"])
    rem = max(1, fin["remaining_budget"])
    if free >= cont:
        budget_score = 100
    elif free >= 0:
        budget_score = _clamp(60 + 40 * (free / cont))
    else:
        budget_score = _clamp(max(0.0, 50 + (free / rem) * 100.0))

    avail_v = sum(1 for w in vols if w.is_available)
    vol_score = _clamp((avail_v / max(1, len(vols))) * 100.0)

    open_vs = [v for v in venues if v.status == "open"]
    tot_cap = max(1, sum(v.capacity for v in venues))
    open_cap = sum(v.capacity for v in open_vs)
    ven_score = _clamp((len(open_vs) / max(1, len(venues))) * 60.0 + (open_cap / tot_cap) * 40.0)

    tot_eq = max(1, sum(r.total_quantity for r in resources))
    avail_eq = sum(r.available_quantity for r in resources)
    avg_cond = sum(r.condition_score for r in resources) / max(1, len(resources))
    eq_score = _clamp((avail_eq / tot_eq) * 60.0 + avg_cond * 0.40)

    over85 = [v for v in open_vs if v.live_occupancy >= 0.85 * max(1, v.capacity)]
    over95 = [v for v in open_vs if v.live_occupancy >= 0.95 * max(1, v.capacity)]
    storm_pen = 18 if (festival and festival.weather_state == "severe_storm") else (6 if (festival and festival.weather_state == "rain") else 0)
    crowd_score = _clamp(100 - len(over85) * 15 - len(over95) * 20 - storm_pen)

    open_incs = [i for i in incidents if i.status in ("open", "mitigating")]
    sev_weight = {"critical": 22, "high": 14, "medium": 8, "low": 4}
    crisis_score = _clamp(100 - sum(sev_weight.get(i.severity, 10) for i in open_incs))

    weights = dict(DEFAULT_HEALTH_WEIGHTS)
    if weights_override:
        for k, v in weights_override.items():
            if k in weights and v >= 0:
                weights[k] = float(v)
    w_sum = sum(weights.values()) or 1.0
    weights = {k: round(v / w_sum, 4) for k, v in weights.items()}

    raw_cats = [
        ("schedule_feasibility", "Schedule Feasibility", sched_score,
         f"{viol_cnt} hard-constraint violation(s) across 12 rules." if viol_cnt else "All 12 hard constraints satisfied.",
         "Run CP-SAT recovery or planner to eliminate hard-constraint conflicts." if viol_cnt else None),
        ("event_completion_readiness", "Event Completion Readiness", comp_score,
         f"{active_ok}/{len(events)} Completed/Scheduled, {delayed_ev} Delayed, {cancelled_ev} Cancelled.",
         "Evaluate Strategy B (Maximum Event Completion) to rescue cancelled events." if cancelled_ev else None),
        ("budget_health", "Budget Health", budget_score,
         f"Remaining ceiling INR {fin['remaining_budget']:,}; planned INR {fin['planned_remaining_spend']:,}; free buffer INR {free:,}.",
         "Run Strategy C (Minimum Total Cost) or cut non-critical spend to restore contingency reserve." if free < cont else None),
        ("volunteer_availability", "Volunteer Availability", vol_score,
         f"{avail_v}/{len(vols)} volunteers active.",
         "Activate standby reserves or rebalance shifts via CP-SAT workload cap." if avail_v < len(vols) else None),
        ("venue_availability", "Venue Availability", ven_score,
         f"{len(open_vs)}/{len(venues)} venues open ({open_cap:,}/{tot_cap:,} seats).",
         "Relocate events from closed venues via Crisis Recovery." if len(open_vs) < len(venues) else None),
        ("equipment_readiness", "Equipment Readiness", eq_score,
         f"{avail_eq}/{tot_eq} healthy units; average condition {avg_cond:.0f}%.",
         "Repair faulted units in Equipment Management or stagger AV-heavy events." if avail_eq < tot_eq or avg_cond < 85 else None),
        ("crowd_safety_readiness", "Crowd & Safety Readiness", crowd_score,
         f"{len(over85)} venue(s) >=85% occupancy; weather: {festival.weather_state if festival else 'clear'}.",
         "Redistribute ingress queues and move uncovered outdoor events indoors." if (over85 or storm_pen) else None),
        ("unresolved_crisis_severity", "Unresolved Crisis Severity", crisis_score,
         f"{len(open_incs)} open incident(s) ({sum(1 for i in open_incs if i.severity == 'critical')} critical).",
         "Approve a validated recovery plan in Crisis Control Room to resolve open incidents." if open_incs else None),
    ]

    overall = _clamp(sum(score * weights[key] for key, _, score, _, _ in raw_cats))
    cat_map = {key: score for key, _, score, _, _ in raw_cats}

    prev = (
        db.query(HealthSnapshot)
        .filter(HealthSnapshot.festival_id == festival_id)
        .order_by(HealthSnapshot.id.desc())
        .first()
    )
    prev_cats = json.loads(prev.categories_json) if prev else {k: 100 for k in cat_map}
    prev_overall = prev.overall_score if prev else 100

    categories, change_reasons, corrective_actions = [], [], []
    for key, label, score, detail, action in raw_cats:
        delta = score - int(prev_cats.get(key, score))
        categories.append({
            "key": key, "label": label, "score": score, "weight": weights[key],
            "delta_from_previous": delta,
            "status": "healthy" if score >= 85 else ("warning" if score >= 65 else "critical"),
            "evidence": detail,
        })
        if score < 95:
            change_reasons.append(f"{label} at {score}/100 ({delta:+d} vs prior): {detail}")
        if action:
            corrective_actions.append({"category": label, "priority": "critical" if score < 65 else "high", "action": action})

    if not change_reasons:
        change_reasons.append("All 8 health indicators are operating at nominal baseline (>=95/100).")

    if record_snapshot and (prev is None or prev.overall_score != overall or prev_cats != cat_map):
        db.add(HealthSnapshot(
            festival_id=festival_id, overall_score=overall, categories_json=json.dumps(cat_map),
            schedule_version=festival.current_schedule_version if festival else 1, trigger=trigger,
        ))
        db.flush()

    history = (
        db.query(HealthSnapshot).filter(HealthSnapshot.festival_id == festival_id)
        .order_by(HealthSnapshot.id.desc()).limit(12).all()
    )

    return {
        "overall_score": overall,
        "previous_overall_score": prev_overall,
        "delta_from_previous": overall - prev_overall,
        "status": "healthy" if overall >= 85 else ("degraded" if overall >= 65 else "critical"),
        "methodology": "Deterministic weighted composite across 8 documented operational indicators (zero AI-invented scores).",
        "weights": weights,
        "categories": categories,
        "change_reasons": change_reasons,
        "recommended_actions": corrective_actions,
        "history": [
            {"id": h.id, "overall_score": h.overall_score, "schedule_version": h.schedule_version, "trigger": h.trigger, "created_at": h.created_at.isoformat()}
            for h in reversed(history)
        ],
    }