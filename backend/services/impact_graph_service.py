"""
Crisis Impact Graph Builder (P-002 Section 3).
Builds a typed multi-entity graph across Events, Venues, Volunteers, Equipment,
Speakers, Sponsors, and Budget — distinguishing direct vs downstream cascading impacts.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Set
from sqlalchemy.orm import Session

from models.entities import (
    Event, EventDependency, Festival, Incident, IncidentImpact,
    RecoveryPlan, Resource, ResourceReservation, Risk, Sponsor,
    Venue, Volunteer, VolunteerShift,
)
from services.finance_service import compute_financial_summary


def build_crisis_impact_graph(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    reservations = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.desc()).all()
    impacts = db.query(IncidentImpact).all()
    risks = db.query(Risk).filter(Risk.festival_id == festival_id).all()
    plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id).order_by(RecoveryPlan.id.desc()).all()
    fin = compute_financial_summary(db, festival_id)

    active_inc_ids = {i.id for i in incidents if i.status in ("open", "mitigating")}
    relevant_inc_ids = active_inc_ids if active_inc_ids else {i.id for i in incidents[:10]}

    direct_keys: Set[str] = set()
    downstream_keys: Set[str] = set()
    for imp in impacts:
        if imp.incident_id not in relevant_inc_ids:
            continue
        k = f"{imp.entity_type}:{imp.entity_id}" if imp.entity_id is not None else f"{imp.entity_type}:all"
        (direct_keys if imp.impact_type == "direct" else downstream_keys).add(k)

    closed_v_ids = {v.id for v in venues if v.status != "open"}
    for vid in closed_v_ids:
        direct_keys.add(f"venue:{vid}")
    for s in sponsors:
        if s.status == "withdrawn":
            direct_keys.add(f"sponsor:{s.id}")
            downstream_keys.add("budget:1")
    if fin["direct_budget_cut"] > 0:
        direct_keys.add("budget:1")

    absent_vols = [w for w in vols if not w.is_available]
    if absent_vols:
        direct_keys.add("volunteer:pool")
    faulted_res_ids = {r.id for r in resources if r.faulty_quantity > 0}
    for rid in faulted_res_ids:
        direct_keys.add(f"equipment:{rid}")

    ev_by_id = {e.id: e for e in events}
    affected_ev_ids: Set[int] = set()
    for e in events:
        if e.status == "Completed":
            continue
        if (f"event:{e.id}" in direct_keys or e.venue_id in closed_v_ids or
                (not e.speaker_available and e.speaker_strictly_required) or
                e.status in ("Delayed", "Cancelled") or
                (e.baseline_venue_id is not None and e.venue_id != e.baseline_venue_id)):
            affected_ev_ids.add(e.id)
            if f"event:{e.id}" not in direct_keys:
                downstream_keys.add(f"event:{e.id}")

    adj: Dict[int, List[int]] = {}
    for d in deps:
        adj.setdefault(d.prereq_event_id, []).append(d.dependent_event_id)
    q = list(affected_ev_ids)
    while q:
        cur = q.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in affected_ev_ids and nxt in ev_by_id and ev_by_id[nxt].status != "Completed":
                affected_ev_ids.add(nxt)
                downstream_keys.add(f"event:{nxt}")
                q.append(nxt)

    def impact_state(key: str) -> str:
        return "direct" if key in direct_keys else ("downstream" if key in downstream_keys else "nominal")

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []

    nodes.append({
        "id": "budget:1", "entity_type": "budget",
        "label": f"Remaining Budget (INR {fin['remaining_budget']:,})",
        "status": "deficit" if fin["free_unallocated_balance"] < 0 else "healthy",
        "impact": impact_state("budget:1"),
    })

    ev_by_code = {e.code: e for e in events}
    for sp in sponsors:
        nid = f"sponsor:{sp.id}"
        nodes.append({"id": nid, "entity_type": "sponsor", "label": f"{sp.code} {sp.name}", "status": sp.status, "impact": impact_state(nid), "meta": f"INR {sp.contribution_amount:,}"})
        edges.append({"source": nid, "target": "budget:1", "relation": "funds", "impact": "direct" if sp.status == "withdrawn" else "nominal"})
        for ec in json.loads(sp.associated_event_codes_json or "[]"):
            if ec in ev_by_code:
                edges.append({"source": nid, "target": f"event:{ev_by_code[ec].id}", "relation": "sponsors", "impact": "downstream" if sp.status == "withdrawn" else "nominal"})

    for v in venues:
        nid = f"venue:{v.id}"
        nodes.append({"id": nid, "entity_type": "venue", "label": f"{v.code} {v.name}", "status": v.status, "impact": impact_state(nid), "meta": f"Cap {v.capacity}"})

    for r in resources:
        nid = f"equipment:{r.id}"
        nodes.append({"id": nid, "entity_type": "equipment", "label": f"{r.code} {r.name}", "status": r.maintenance_status, "impact": impact_state(nid), "meta": f"{r.available_quantity}/{r.total_quantity}"})

    nodes.append({
        "id": "volunteer:pool", "entity_type": "volunteer",
        "label": f"Workforce Pool ({len(vols) - len(absent_vols)}/{len(vols)} Active)",
        "status": "shortage" if absent_vols else "active",
        "impact": impact_state("volunteer:pool"),
    })

    seen_speakers: Set[str] = set()
    shifts_ev_set = {sh.event_id for sh in shifts}
    for e in events:
        nid = f"event:{e.id}"
        ev_imp = impact_state(nid)
        nodes.append({
            "id": nid, "entity_type": "event", "label": f"{e.code} {e.name}",
            "status": e.status, "impact": ev_imp, "meta": f"P{e.priority} • INR {e.budget_allocation:,}",
        })
        if e.venue_id:
            edges.append({"source": f"venue:{e.venue_id}", "target": nid, "relation": "hosts", "impact": "direct" if e.venue_id in closed_v_ids else ev_imp})
        if e.speaker_id:
            sp_nid = f"speaker:{e.speaker_id}"
            if sp_nid not in seen_speakers:
                seen_speakers.add(sp_nid)
                nodes.append({
                    "id": sp_nid, "entity_type": "speaker", "label": e.speaker_name or e.speaker_id,
                    "status": "cancelled" if not e.speaker_available else "confirmed",
                    "impact": "direct" if not e.speaker_available else "nominal",
                })
            edges.append({"source": sp_nid, "target": nid, "relation": "speaks_at", "impact": "direct" if not e.speaker_available else "nominal"})
        if e.id in shifts_ev_set and (ev_imp != "nominal" or absent_vols):
            edges.append({"source": "volunteer:pool", "target": nid, "relation": "staffs", "impact": "downstream" if absent_vols else "nominal"})
        if e.status != "Completed" and (ev_imp != "nominal" or fin["free_unallocated_balance"] < 0):
            edges.append({"source": "budget:1", "target": nid, "relation": "funds_event", "impact": "downstream" if fin["free_unallocated_balance"] < 0 else "nominal"})

    for rr in reservations:
        if rr.event_id in affected_ev_ids or rr.resource_id in faulted_res_ids:
            edges.append({"source": f"equipment:{rr.resource_id}", "target": f"event:{rr.event_id}", "relation": "equips", "impact": "downstream"})

    for d in deps:
        e_imp = "downstream" if (d.prereq_event_id in affected_ev_ids or d.dependent_event_id in affected_ev_ids) else "nominal"
        edges.append({"source": f"event:{d.prereq_event_id}", "target": f"event:{d.dependent_event_id}", "relation": "depends_on", "impact": e_imp})

    applied_plans = [p for p in plans if p.status == "applied"]
    pending_plans = [p for p in plans if p.status == "pending_approval"]
    recovery_status = (
        "recovered" if (applied_plans and not active_inc_ids) else
        "recovery_pending_approval" if pending_plans else
        "disrupted_unsolved" if active_inc_ids else
        "nominal_baseline"
    )

    return {
        "schedule_version": festival.current_schedule_version if festival else 1,
        "recovery_status": recovery_status,
        "summary": {
            "affected_event_count": len(affected_ev_ids),
            "direct_impact_nodes": sum(1 for n in nodes if n["impact"] == "direct"),
            "downstream_impact_nodes": sum(1 for n in nodes if n["impact"] == "downstream"),
            "open_incidents": len(active_inc_ids),
            "resource_shortages": {
                "closed_venues": [v.code for v in venues if v.status != "open"],
                "absent_volunteers": len(absent_vols),
                "faulted_equipment": [f"{r.code} (-{r.faulty_quantity})" for r in resources if r.faulty_quantity > 0],
                "cancelled_speakers": [e.speaker_name or e.speaker_id for e in events if e.speaker_id and not e.speaker_available],
            },
            "budget_change": {
                "baseline_remaining_inr": 500000,
                "current_remaining_inr": fin["remaining_budget"],
                "delta_inr": fin["remaining_budget"] - 500000,
                "withdrawn_sponsors_inr": fin["withdrawn_sponsor_amount"],
                "direct_budget_cut_inr": fin["direct_budget_cut"],
                "free_balance_inr": fin["free_unallocated_balance"],
            },
            "before_vs_after": {
                "baseline_events_scheduled": 30,
                "current_completed_locked": sum(1 for e in events if e.status == "Completed"),
                "current_scheduled_or_active": sum(1 for e in events if e.status in ("Scheduled", "Active", "Delayed")),
                "current_cancelled": sum(1 for e in events if e.status == "Cancelled"),
                "events_relocated_from_baseline": sum(1 for e in events if e.baseline_venue_id is not None and e.venue_id is not None and e.venue_id != e.baseline_venue_id),
            },
            "remaining_unresolved_risks": [
                {"code": r.risk_code, "severity": r.severity, "title": r.title}
                for r in risks if r.severity in ("critical", "high")
            ],
        },
        "nodes": nodes,
        "edges": edges,
    }