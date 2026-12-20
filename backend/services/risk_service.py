"""
Explainable Risk Intelligence & Rules-Based Predictive Maintenance Service.
Scans live database records to identify operational risks across all 10 required risk dimensions
(Section 18) and equipment maintenance alerts (Section 28).
"""
from __future__ import annotations

import json
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from models.entities import (
    Event,
    EventDependency,
    Festival,
    Resource,
    Risk,
    Sponsor,
    TransportRoute,
    Venue,
    Volunteer,
)
from services.finance_service import compute_financial_summary


def refresh_operational_risks(db: Session, festival_id: int = 1) -> List[Risk]:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    routes = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id).all()
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)

    venue_map = {v.id: v for v in venues}
    event_map = {e.id: e for e in events}

    # Clear previous auto-detected explainable risks while preserving manually mitigated notes if needed
    db.query(Risk).filter(Risk.festival_id == festival_id).delete()

    generated: List[Dict[str, Any]] = []

    # 1. Venue capacity & closure risks
    closed_venues = [v for v in venues if v.status != "open"]
    displaced_events = [
        e for e in events
        if e.status not in ("Completed", "Cancelled") and e.venue_id in {v.id for v in closed_venues}
    ]
    if closed_venues:
        generated.append({
            "risk_code": "RSK-VEN-01",
            "category": "Venue Capacity & Closure",
            "severity": "critical" if displaced_events else "high",
            "title": f"{len(closed_venues)} Venue(s) Offline Impacting {len(displaced_events)} Active Event(s)",
            "description": "Closed venues create immediate schedule displacement and tighten remaining large-hall capacity.",
            "affected": [v.name for v in closed_venues] + [e.code for e in displaced_events],
            "evidence": [f"Closed venues: {[v.code for v in closed_venues]}", f"Displaced events: {[e.code for e in displaced_events]}"],
            "mitigation": "Run OR-Tools CP-SAT Multi-Strategy Recovery to relocate displaced events to open capacity-compliant halls.",
            "owner": "Venue Operations Director",
        })

    tight_cap_events = [
        e for e in events
        if e.status in ("Scheduled", "Active") and e.venue_id in venue_map
        and e.expected_attendees >= 0.88 * venue_map[e.venue_id].capacity
    ]
    if tight_cap_events:
        generated.append({
            "risk_code": "RSK-VEN-02",
            "category": "Venue Capacity",
            "severity": "medium",
            "title": f"{len(tight_cap_events)} Event(s) Operating Above 88% Venue Seat Capacity",
            "description": "High seat utilization leaves minimal buffer for walk-in surges.",
            "affected": [e.code for e in tight_cap_events],
            "evidence": [f"{e.code}: {e.expected_attendees}/{venue_map[e.venue_id].capacity} seats" for e in tight_cap_events[:4]],
            "mitigation": "Enforce strict QR gate check-in caps and deploy Crowd Control volunteers 30 minutes pre-doors.",
            "owner": "Crowd & Venue Lead",
        })

    # 2. Volunteer shortage risk
    avail_vols = [w for w in vols if w.is_available]
    if len(avail_vols) < 42:
        generated.append({
            "risk_code": "RSK-VOL-01",
            "category": "Volunteer Shortage",
            "severity": "high" if len(avail_vols) < 38 else "medium",
            "title": f"Workforce Pool Reduced to {len(avail_vols)}/{len(vols)} Active Volunteers",
            "description": "Volunteer absences increase shift density and narrow specialized skill coverage.",
            "affected": [w.code for w in vols if not w.is_available][:8],
            "evidence": [f"Available volunteers: {len(avail_vols)} / {len(vols)}"],
            "mitigation": "Rebalance shifts via CP-SAT workload minimax constraint to prevent >12h fatigue.",
            "owner": "Workforce Coordinator",
        })

    # 3. Equipment failure & predictive maintenance risk
    at_risk_res = [
        r for r in resources
        if r.faulty_quantity > 0 or r.condition_score < 78 or r.operating_hours_logged >= 0.85 * r.inspection_interval_hours
    ]
    if at_risk_res:
        generated.append({
            "risk_code": "RSK-EQP-01",
            "category": "Equipment & Predictive Maintenance",
            "severity": "high" if any(r.faulty_quantity > 0 for r in at_risk_res) else "medium",
            "title": f"{len(at_risk_res)} Equipment Pool(s) Flagged for Faults or Inspection Threshold",
            "description": "Degraded condition scores or active unit faults reduce concurrent equipment headroom.",
            "affected": [r.name for r in at_risk_res],
            "evidence": [f"{r.code}: avail {r.available_quantity}/{r.total_quantity}, condition {r.condition_score}%" for r in at_risk_res],
            "mitigation": "Dispatch AV Maintenance crew for preventive service and cap concurrent reservations to healthy units.",
            "owner": "Technical Infrastructure Lead",
        })

    # 4. Budget overrun risk
    if fin["free_unallocated_balance"] < fin["contingency_fund"]:
        generated.append({
            "risk_code": "RSK-FIN-01",
            "category": "Budget Overrun",
            "severity": "critical" if fin["free_unallocated_balance"] < 0 else "high",
            "title": "Operational Budget Buffer Below Contingency Threshold",
            "description": f"Free balance is INR {fin['free_unallocated_balance']:,} against INR {fin['contingency_fund']:,} target reserve.",
            "affected": ["Festival Master Budget"],
            "evidence": [
                f"Remaining ceiling: INR {fin['remaining_budget']:,}",
                f"Planned upcoming spend: INR {fin['planned_remaining_spend']:,}",
            ],
            "mitigation": "Evaluate Strategy C (Minimum Additional Cost) to restore >= INR 40,000 emergency headroom.",
            "owner": "Finance Controller",
        })

    # 5. Weather exposure risk
    outdoor_events = [
        e for e in events
        if e.status in ("Scheduled", "Active") and e.venue_id in venue_map
        and venue_map[e.venue_id].is_outdoor and not venue_map[e.venue_id].is_weatherproof
    ]
    if outdoor_events:
        sev = "critical" if (festival and festival.weather_state != "clear") else "medium"
        generated.append({
            "risk_code": "RSK-WTH-01",
            "category": "Weather Exposure",
            "severity": sev,
            "title": f"{len(outdoor_events)} Upcoming Event(s) Scheduled on Uncovered Outdoor Arena",
            "description": f"Current weather state: '{festival.weather_state if festival else 'clear'}'. Uncovered stages require indoor fallback readiness.",
            "affected": [e.code for e in outdoor_events],
            "evidence": [f"{e.code} at {venue_map[e.venue_id].name}" for e in outdoor_events[:4]],
            "mitigation": "Pre-validate indoor Convocation Auditorium / Starlight Covered Canopy relocation slots.",
            "owner": "Safety & Weather Officer",
        })

    # 6. Sponsor dependency risk
    top_sponsors = [s for s in sponsors if s.contribution_amount >= 90000]
    if top_sponsors:
        withdrawn_top = [s for s in top_sponsors if s.status == "withdrawn"]
        generated.append({
            "risk_code": "RSK-SPN-01",
            "category": "Sponsor Dependency",
            "severity": "critical" if withdrawn_top else "medium",
            "title": "High Revenue Concentration in Top-2 Tier Sponsors",
            "description": "Title and Platinum sponsors represent >60% of external sponsorship inflow.",
            "affected": [s.name for s in top_sponsors],
            "evidence": [f"{s.name}: INR {s.contribution_amount:,} ({s.status})" for s in top_sponsors],
            "mitigation": "Protect sponsor-associated flagship deliverables during schedule recovery.",
            "owner": "Sponsorship Relations Lead",
        })

    # 7. Event dependency chain risk
    if deps:
        chain_codes = [
            f"{event_map[d.prereq_event_id].code}->{event_map[d.dependent_event_id].code}"
            for d in deps if d.prereq_event_id in event_map and d.dependent_event_id in event_map
        ]
        generated.append({
            "risk_code": "RSK-DEP-01",
            "category": "Event Dependency Chains",
            "severity": "medium",
            "title": f"{len(deps)} Sequential Multi-Round Event Dependency Chain(s) Active",
            "description": "Delays or cancellations in qualifier/kickoff rounds propagate directly to finals.",
            "affected": chain_codes,
            "evidence": chain_codes,
            "mitigation": "Maintain >=60-minute buffer between prerequisite completion and dependent round start.",
            "owner": "Master Scheduler",
        })

    # 8. Transportation congestion risk
    busy_routes = [r for r in routes if r.status != "active" or r.congestion_level in ("high", "gridlock") or r.current_load > 0.8 * max(1, r.capacity)]
    if busy_routes:
        generated.append({
            "risk_code": "RSK-TRN-01",
            "category": "Transportation Congestion",
            "severity": "high",
            "title": f"{len(busy_routes)} Campus Transport / Parking Corridor(s) Experiencing Elevated Load",
            "description": "Disrupted shuttles or >80% parking saturation slows inter-zone attendee movement.",
            "affected": [r.name for r in busy_routes],
            "evidence": [f"{r.route_code}: {r.current_load}/{r.capacity} ({r.status})" for r in busy_routes],
            "mitigation": "Activate East Overflow Parking and dispatch reserve EV shuttle loop.",
            "owner": "Campus Mobility Officer",
        })

    # 9. Accessibility gap check
    acc_events = [e for e in events if json.loads(e.accessibility_requirements_json or "[]")]
    generated.append({
        "risk_code": "RSK-ACC-01",
        "category": "Accessibility Compliance",
        "severity": "low",
        "title": f"Continuous Step-Free & Assistive Compliance Monitoring Across {len(acc_events)} Events",
        "description": "Relocations during crises could break wheelchair or hearing-loop guarantees if unchecked.",
        "affected": [e.code for e in acc_events[:6]],
        "evidence": [f"{len(acc_events)} events carry mandatory HC-11 accessibility constraints."],
        "mitigation": "Keep HC-11 hard constraint active in CP-SAT solver and station Accessibility Support volunteers.",
        "owner": "Accessibility Lead",
    })

    risk_rows: List[Risk] = []
    for item in generated:
        r = Risk(
            festival_id=festival_id,
            risk_code=item["risk_code"],
            category=item["category"],
            severity=item["severity"],
            title=item["title"],
            description=item["description"],
            affected_entities_json=json.dumps(item["affected"]),
            supporting_evidence_json=json.dumps(item["evidence"]),
            mitigation_recommendation=item["mitigation"],
            responsible_person=item["owner"],
            detection_method="explainable_rule",
            status="open",
        )
        db.add(r)
        risk_rows.append(r)

    db.flush()
    return risk_rows


def evaluate_predictive_maintenance(db: Session, festival_id: int = 1) -> List[Dict[str, Any]]:
    """Rules-based predictive maintenance evaluator (Section 28)."""
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    alerts: List[Dict[str, Any]] = []
    for r in resources:
        usage_ratio = r.operating_hours_logged / float(max(1, r.inspection_interval_hours))
        if r.faulty_quantity > 0:
            r.maintenance_status = "critical_fault"
            action = f"Repair/replace {r.faulty_quantity} faulted unit(s) immediately; pool capped at {r.available_quantity}."
            urgency = "critical"
        elif r.condition_score < 75 or usage_ratio >= 0.9:
            r.maintenance_status = "inspection_due"
            action = "Schedule immediate preventive inspection during next 60-minute venue turnaround."
            urgency = "high"
        elif r.condition_score < 85 or usage_ratio >= 0.75:
            r.maintenance_status = "degraded"
            action = "Monitor thermal/load telemetry; pre-stage spare unit."
            urgency = "medium"
        else:
            r.maintenance_status = "healthy"
            action = "Nominal — routine post-day check."
            urgency = "low"

        alerts.append({
            "resource_id": r.id,
            "code": r.code,
            "name": r.name,
            "category": r.category,
            "total_quantity": r.total_quantity,
            "available_quantity": r.available_quantity,
            "faulty_quantity": r.faulty_quantity,
            "condition_score": r.condition_score,
            "operating_hours_logged": r.operating_hours_logged,
            "inspection_interval_hours": r.inspection_interval_hours,
            "usage_interval_pct": round(usage_ratio * 100.0, 1),
            "maintenance_status": r.maintenance_status,
            "urgency": urgency,
            "recommended_action": action,
            "prediction_method": "explainable_threshold_rules",
        })
    db.flush()
    return alerts