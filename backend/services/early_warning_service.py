"""
Explainable Rule-Based Early Warning System (P-002 Section 5).
Detects emerging operational issues BEFORE they escalate into full crises.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from constraints.constraint_builder import TOTAL_SLOTS
from models.entities import (
    Event, EventDependency, Resource, ResourceReservation,
    Sponsor, Venue, Volunteer, VolunteerShift, VolunteerSkill,
)
from services.finance_service import compute_financial_summary


def detect_early_warnings(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    vols = {w.id: w for w in db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()}
    skills_by_vol: Dict[int, set] = {}
    for sk in db.query(VolunteerSkill).all():
        skills_by_vol.setdefault(sk.volunteer_id, set()).add(sk.skill_name)
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    resources = {r.id: r for r in db.query(Resource).filter(Resource.festival_id == festival_id).all()}
    reservations = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)

    ev_map = {e.id: e for e in events}
    shifts_by_ev: Dict[int, List[VolunteerShift]] = {}
    for sh in shifts:
        shifts_by_ev.setdefault(sh.event_id, []).append(sh)

    warnings: List[Dict[str, Any]] = []

    def add(code: str, category: str, severity: str, title: str, evidence: List[str], entities: List[str], action: str):
        warnings.append({
            "warning_code": code, "category": category, "severity": severity,
            "title": title, "evidence": evidence, "affected_entities": entities,
            "recommended_action": action, "detection_method": "explainable_rule",
        })

    # 1. Volunteer staffing & required skill coverage
    for e in events:
        if e.status in ("Completed", "Cancelled"):
            continue
        ev_shifts = shifts_by_ev.get(e.id, [])
        active_vols = [sh.volunteer_id for sh in ev_shifts if sh.volunteer_id in vols and vols[sh.volunteer_id].is_available]
        if len(active_vols) < e.required_volunteers:
            add(f"EW-VOL-{e.code}", "Volunteer Staffing", "high",
                f"Insufficient active volunteers for {e.code} ({e.name})",
                [f"Assigned active volunteers: {len(active_vols)} < required {e.required_volunteers}."],
                [f"event:{e.code}"],
                "Reassign standby volunteers or re-run CP-SAT recovery to restore staffing.")
        covered_skills = set().union(*(skills_by_vol.get(vid, set()) for vid in active_vols)) if active_vols else set()
        req_skills = json.loads(e.required_skills_json or "[]")
        missing_sk = [sk for sk in req_skills if sk not in covered_skills]
        if missing_sk:
            add(f"EW-SKL-{e.code}", "Skill Coverage", "high",
                f"Required skill gap on {e.code}: {', '.join(missing_sk)}",
                [f"Missing skills among active shift staff: {missing_sk}."],
                [f"event:{e.code}"],
                "Assign a volunteer holding the missing skill before event doors open.")

    # 2. Venues approaching capacity
    for v in venues.values():
        if v.status != "open":
            continue
        occ_pct = round((v.live_occupancy / max(1, v.capacity)) * 100.0, 1)
        if occ_pct >= 80.0:
            add(f"EW-CAP-{v.code}", "Venue Capacity", "high" if occ_pct >= 90 else "medium",
                f"{v.name} approaching safe capacity ({occ_pct}%)",
                [f"Live occupancy {v.live_occupancy} / {v.capacity} seats."],
                [f"venue:{v.code}"],
                "Enforce QR gate cap and direct overflow toward adjacent open halls.")
    for e in events:
        if e.status in ("Completed", "Cancelled") or e.venue_id not in venues:
            continue
        v = venues[e.venue_id]
        if v.status == "open":
            ratio = e.expected_attendees / max(1, v.capacity)
            if ratio >= 0.88:
                add(f"EW-SEAT-{e.code}", "Venue Headroom", "medium",
                    f"{e.code} booked at {int(ratio * 100)}% of {v.code} capacity",
                    [f"Expected {e.expected_attendees} attendees in {v.name} (cap {v.capacity})."],
                    [f"event:{e.code}", f"venue:{v.code}"],
                    "Keep overflow seating ready or upgrade venue if registration surges.")

    # 3. Equipment contention / conflicting reservations
    slot_usage: Dict[int, List[int]] = {rid: [0] * TOTAL_SLOTS for rid in resources}
    slot_events: Dict[int, Dict[int, List[str]]] = {rid: {} for rid in resources}
    for rr in reservations:
        ev = ev_map.get(rr.event_id)
        if not ev or ev.status in ("Completed", "Cancelled") or rr.resource_id not in slot_usage:
            continue
        for sl in range(max(0, rr.start_slot), min(TOTAL_SLOTS, rr.end_slot)):
            slot_usage[rr.resource_id][sl] += rr.quantity
            slot_events[rr.resource_id].setdefault(sl, []).append(ev.code)
    for rid, r in resources.items():
        peak = max(slot_usage[rid]) if slot_usage[rid] else 0
        if peak > r.available_quantity:
            peak_slot = slot_usage[rid].index(peak)
            add(f"EW-EQP-{r.code}", "Equipment Contention", "critical",
                f"{r.name} over-reserved at slot {peak_slot} ({peak} > {r.available_quantity} healthy)",
                [f"Concurrent events: {slot_events[rid].get(peak_slot, [])}."],
                [f"equipment:{r.code}"] + [f"event:{c}" for c in slot_events[rid].get(peak_slot, [])],
                "Repair faulted units or re-run CP-SAT to stagger conflicting reservations.")
        elif r.available_quantity > 0 and peak >= r.available_quantity * 0.85 and peak >= 2:
            peak_slot = slot_usage[rid].index(peak)
            add(f"EW-EQP-NEAR-{r.code}", "Equipment Contention", "watch",
                f"{r.name} near full utilization ({peak}/{r.available_quantity} units at slot {peak_slot})",
                [f"Zero spare units at slot {peak_slot}; events: {slot_events[rid].get(peak_slot, [])}."],
                [f"equipment:{r.code}"],
                "Stage backup unit or avoid scheduling additional concurrent events requiring this pool.")

    # 4. Single-sponsor withdrawal feasibility stress test
    for sp in sponsors:
        if sp.status != "active":
            continue
        rem_after = fin["remaining_budget"] - sp.contribution_amount
        if rem_after < fin["planned_remaining_spend"]:
            shortfall = fin["planned_remaining_spend"] - rem_after
            add(f"EW-SPN-{sp.code}", "Sponsor Financial Fragility", "high",
                f"Withdrawal of {sp.name} (INR {sp.contribution_amount:,}) would make planned spending infeasible",
                [f"Remaining ceiling would drop to INR {rem_after:,} vs planned INR {fin['planned_remaining_spend']:,} (shortfall INR {shortfall:,})."],
                [f"sponsor:{sp.code}", "budget:festival_master"],
                "Pre-rehearse a sponsor-withdrawal scenario in What-If Simulation Lab.")

    # 5. Tight recovery time between dependent events (< 4 slots = 2h)
    for d in deps:
        pre = ev_map.get(d.prereq_event_id)
        dep = ev_map.get(d.dependent_event_id)
        if not pre or not dep or dep.status == "Cancelled" or pre.end_slot is None or dep.start_slot is None:
            continue
        gap_slots = dep.start_slot - pre.end_slot
        if gap_slots < 4:
            add(f"EW-DEP-{pre.code}-{dep.code}", "Dependency Recovery Buffer", "high" if gap_slots < 2 else "medium",
                f"Tight recovery buffer ({gap_slots * 30} min) between {pre.code} and dependent {dep.code}",
                [f"{pre.code} ends at slot {pre.end_slot}; {dep.code} starts at slot {dep.start_slot}."],
                [f"event:{pre.code}", f"event:{dep.code}"],
                "Add at least 120 minutes buffer or prepare a fast-track handover protocol.")

    # 6. Accessibility requirements unsatisfied
    for e in events:
        if e.status in ("Completed", "Cancelled") or e.venue_id not in venues:
            continue
        v = venues[e.venue_id]
        req_acc = set(json.loads(e.accessibility_requirements_json or "[]"))
        ven_acc = set(json.loads(v.accessibility_features_json or "[]"))
        missing = sorted(req_acc - ven_acc)
        if missing:
            add(f"EW-ACC-{e.code}", "Accessibility Compliance", "critical",
                f"{e.code} assigned to {v.code} missing required accessibility: {', '.join(missing)}",
                [f"Event requires {sorted(req_acc)}; venue provides {sorted(ven_acc)}."],
                [f"event:{e.code}", f"venue:{v.code}"],
                "Relocate event immediately to a compliant venue (HC-11).")

    sev_rank = {"critical": 0, "high": 1, "medium": 2, "watch": 3}
    warnings.sort(key=lambda w: (sev_rank.get(w["severity"], 4), w["warning_code"]))
    return {
        "total_warnings": len(warnings),
        "by_severity": {s: sum(1 for w in warnings if w["severity"] == s) for s in ("critical", "high", "medium", "watch")},
        "detection_methodology": "Explainable deterministic rule engine inspecting live DB state (predictive ML withheld until historical multi-year training data exists).",
        "warnings": warnings,
    }