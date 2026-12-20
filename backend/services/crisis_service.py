"""
Advanced Single & Multi-Crisis Management Service for FESTIVALOS AI.
Handles all 12 incident types (Section 8), calculates direct & cascading dependency impacts,
coordinates the 13-Agent AI Orchestrator, generates up to 3 solver-validated CP-SAT recovery
strategies, and creates Human Approval gates without auto-mutating the festival schedule.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from orchestrator.agent_orchestrator import MultiAgentOrchestrator
from providers.llm_provider import ConfigurableLLMProvider
from recovery.recovery_strategies import generate_recovery_alternatives

from config import settings
from models.entities import (
    AgentRun, Approval, Budget, Event, EventDependency, Festival, Incident,
    IncidentImpact, MaintenanceRecord, Notification, RecoveryPlan, Resource,
    Sponsor, TransportRoute, Venue, Volunteer, VolunteerShift, VolunteerSkill,
)
from services.audit_service import record_audit_log
from services.finance_service import compute_financial_summary
from services.risk_service import refresh_operational_risks
from services.health_service import compute_festival_health
from services.scheduling_service import (
    build_optimization_context_from_db, persist_optimization_run,
)

DEFAULT_EOC_CHECKLIST = [
    {"step": 1, "label": "Confirm incident telemetry & isolate physical safety perimeter", "done": True},
    {"step": 2, "label": "Verify all Completed events remain locked & evaluate cascading dependencies", "done": True},
    {"step": 3, "label": "Review 13-Agent AI analysis & OR-Tools CP-SAT recovery alternatives (A/B/C)", "done": False},
    {"step": 4, "label": "Obtain Organizer/Admin human approval before schedule commit & broadcast", "done": False},
]


def build_ai_operational_snapshot(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    skills = db.query(VolunteerSkill).all()
    res = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).all()
    risks = refresh_operational_risks(db, festival_id)
    routes = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id).all()
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    pending_apps = db.query(Approval).filter(
        Approval.festival_id == festival_id, Approval.status == "pending"
    ).count()
    fin = compute_financial_summary(db, festival_id)

    closed_v_ids = {v.id for v in venues if v.status != "open"}
    sk_map: Dict[int, List[str]] = {}
    for sk in skills:
        sk_map.setdefault(sk.volunteer_id, []).append(sk.skill_name)

    total_checked = sum(e.checked_in_count for e in events)
    congested = [v.name for v in venues if v.status == "open" and v.live_occupancy >= 0.85 * max(1, v.capacity)]

    return {
        "venues": [
            {"id": v.id, "code": v.code, "name": v.name, "capacity": v.capacity, "status": v.status, "is_outdoor": v.is_outdoor, "live_occupancy": v.live_occupancy}
            for v in venues
        ],
        "events": [
            {
                "id": e.id, "code": e.code, "name": e.name, "status": e.status, "priority": e.priority, "venue_id": e.venue_id,
                "at_risk": (e.status not in ("Completed", "Cancelled")) and (
                    e.venue_id in closed_v_ids or (not e.speaker_available and e.speaker_strictly_required)
                ),
                "accessibility_requirements": json.loads(e.accessibility_requirements_json or "[]"),
            }
            for e in events
        ],
        "dependencies": [{"prereq_id": d.prereq_event_id, "dependent_id": d.dependent_event_id} for d in deps],
        "volunteers": [
            {"id": w.id, "code": w.code, "name": w.name, "is_available": w.is_available, "skills": sk_map.get(w.id, []), "personal_phone": w.personal_phone}
            for w in vols
        ],
        "equipment": [
            {"id": r.id, "code": r.code, "name": r.name, "total_quantity": r.total_quantity, "available_quantity": r.available_quantity}
            for r in res
        ],
        "sponsors": [
            {"id": s.id, "code": s.code, "name": s.name, "status": s.status, "contribution_amount": s.contribution_amount}
            for s in sponsors
        ],
        "incidents": [
            {"id": i.id, "code": i.code, "title": i.title, "incident_type": i.incident_type, "severity": i.severity, "status": i.status}
            for i in incidents
        ],
        "risks": [{"risk_code": r.risk_code, "severity": r.severity, "title": r.title} for r in risks],
        "transport_routes": [
            {"route_code": r.route_code, "name": r.name, "status": r.status, "congestion_level": r.congestion_level}
            for r in routes
        ],
        "crowd": {"total_checked_in": total_checked, "total_expected": 5000, "congested_venues": congested},
        "finance": fin,
        "pending_approvals": pending_apps,
    }


def _propagate_cascading_event_impacts(
    db: Session, incident: Incident, directly_affected_event_ids: List[int], festival_id: int,
) -> List[IncidentImpact]:
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    events_map = {e.id: e for e in db.query(Event).filter(Event.festival_id == festival_id).all()}
    adj: Dict[int, List[int]] = {}
    for d in deps:
        adj.setdefault(d.prereq_event_id, []).append(d.dependent_event_id)

    visited = set(directly_affected_event_ids)
    queue = list(directly_affected_event_ids)
    cascading_rows: List[IncidentImpact] = []

    while queue:
        curr = queue.pop(0)
        for nxt in adj.get(curr, []):
            if nxt not in visited and nxt in events_map:
                visited.add(nxt)
                ev = events_map[nxt]
                if ev.status == "Completed":
                    continue
                imp = IncidentImpact(
                    incident_id=incident.id, impact_type="cascading", entity_type="event",
                    entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}", financial_delta=0,
                    description=f"Cascading dependency impact from prerequisite event {events_map[curr].code}.",
                )
                db.add(imp)
                cascading_rows.append(imp)
                queue.append(nxt)
    return cascading_rows

def register_incident_and_apply_physical_shock(
    db: Session,
    festival_id: int,
    incident_spec: Dict[str, Any],
    actor_username: str,
) -> Incident:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    inc_type = incident_spec["incident_type"]
    severity = incident_spec.get("severity", "high")
    params = incident_spec.get("parameters", {}) or {}
    title = incident_spec.get("title") or f"{inc_type.replace('_', ' ').title()} Alert"
    zone = incident_spec.get("location_zone", "Central Campus")
    venue_id = params.get("venue_id") or incident_spec.get("venue_id")

    inc = Incident(
        festival_id=festival_id,
        code=f"INC-{uuid.uuid4().hex[:6].upper()}",
        title=title,
        incident_type=inc_type,
        severity=severity,
        status="open",
        location_zone=zone,
        venue_id=venue_id,
        parameters_json=json.dumps(params),
        response_team=incident_spec.get("response_team", "Festival Crisis & Safety Command"),
        action_checklist_json=json.dumps(DEFAULT_EOC_CHECKLIST),
        escalation_level=2 if severity == "critical" else 1,
        reported_by=actor_username,
    )
    db.add(inc)
    db.flush()

    direct_event_ids: List[int] = []

    if inc_type == "venue_closure":
        target_vid = int(venue_id) if venue_id else None
        venue = db.query(Venue).filter(Venue.id == target_vid, Venue.festival_id == festival_id).first()
        if venue:
            venue.status = "closed"
            venue.live_occupancy = 0
            venue.maintenance_notes = f"Closed under {inc.code}: {title}"
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="venue",
                entity_id=venue.id, entity_label=f"{venue.code}: {venue.name}",
                description=f"Venue {venue.name} (cap {venue.capacity}) closed for upcoming operations.",
            ))
            displaced = db.query(Event).filter(
                Event.festival_id == festival_id, Event.venue_id == venue.id,
                Event.status.notin_(["Completed", "Cancelled"]),
            ).all()
            for ev in displaced:
                direct_event_ids.append(ev.id)
                db.add(IncidentImpact(
                    incident_id=inc.id, impact_type="direct", entity_type="event",
                    entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}",
                    description=f"Upcoming event displaced by {venue.name} closure (Completed events unaffected).",
                ))

    elif inc_type == "sponsor_withdrawal":
        sp_id = params.get("sponsor_id")
        sp_query = db.query(Sponsor).filter(Sponsor.festival_id == festival_id, Sponsor.status == "active")
        sponsor = (
            sp_query.filter(Sponsor.id == int(sp_id)).first()
            if sp_id else sp_query.order_by(Sponsor.contribution_amount.desc()).first()
        )
        if sponsor:
            sponsor.status = "withdrawn"
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="sponsor",
                entity_id=sponsor.id, entity_label=f"{sponsor.code}: {sponsor.name}",
                financial_delta=-sponsor.contribution_amount,
                description=f"Sponsor {sponsor.name} withdrew INR {sponsor.contribution_amount:,} funding.",
            ))

    elif inc_type == "volunteer_shortage":
        shortage_count = int(params.get("count", 10))
        specific_ids = params.get("volunteer_ids")
        q = db.query(Volunteer).filter(Volunteer.festival_id == festival_id, Volunteer.is_available.is_(True))
        if specific_ids:
            targets = q.filter(Volunteer.id.in_([int(x) for x in specific_ids])).all()
        else:
            avail_all = q.order_by(Volunteer.id.desc()).all()
            targets = avail_all[: min(shortage_count, len(avail_all))]
        target_ids = [w.id for w in targets]
        for w in targets:
            w.is_available = False
            w.status = "absent"
        db.add(IncidentImpact(
            incident_id=inc.id, impact_type="direct", entity_type="volunteer",
            entity_id=None, entity_label=f"{len(targets)} Volunteers Unavailable",
            description=f"{len(targets)} volunteer(s) marked unavailable: {[w.code for w in targets[:6]]}.",
        ))
        if target_ids:
            impacted_shifts = db.query(VolunteerShift).filter(
                VolunteerShift.festival_id == festival_id, VolunteerShift.volunteer_id.in_(target_ids),
            ).all()
            seen_ev = set()
            for sh in impacted_shifts:
                ev = db.query(Event).filter(Event.id == sh.event_id).first()
                if ev and ev.status not in ("Completed", "Cancelled") and ev.id not in seen_ev:
                    seen_ev.add(ev.id)
                    direct_event_ids.append(ev.id)
                    db.add(IncidentImpact(
                        incident_id=inc.id, impact_type="cascading", entity_type="event",
                        entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}",
                        description="Event lost assigned shift volunteer(s) and requires skill-verified replacement.",
                    ))

    elif inc_type == "speaker_cancellation":
        ev_id = params.get("event_id")
        ev_q = db.query(Event).filter(Event.festival_id == festival_id, Event.status.notin_(["Completed", "Cancelled"]))
        ev = ev_q.filter(Event.id == int(ev_id)).first() if ev_id else ev_q.filter(Event.speaker_id.isnot(None)).order_by(Event.priority.desc()).first()
        if ev:
            ev.speaker_available = False
            ev.speaker_strictly_required = bool(params.get("strictly_required", True))
            direct_event_ids.append(ev.id)
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="event",
                entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}",
                description=f"Featured speaker '{ev.speaker_name or ev.speaker_id}' cancelled (strictly_required={ev.speaker_strictly_required}).",
            ))

    elif inc_type == "event_delay":
        ev_id = params.get("event_id")
        delay_slots = int(params.get("delay_slots", 4))
        ev_q = db.query(Event).filter(Event.festival_id == festival_id, Event.status.notin_(["Completed", "Cancelled"]))
        ev = ev_q.filter(Event.id == int(ev_id)).first() if ev_id else ev_q.order_by(Event.start_slot.asc()).first()
        if ev:
            base_st = ev.start_slot if ev.start_slot is not None else (festival.current_clock_slot if festival else 12)
            ev.earliest_start_slot = min(80, base_st + delay_slots)
            direct_event_ids.append(ev.id)
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="event",
                entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}",
                description=f"Event earliest start delayed by {delay_slots * 30} minutes to slot >= {ev.earliest_start_slot}.",
            ))

    elif inc_type == "equipment_failure":
        res_id = params.get("resource_id")
        units_failed = int(params.get("units_failed", 2))
        rq = db.query(Resource).filter(Resource.festival_id == festival_id)
        resource = rq.filter(Resource.id == int(res_id)).first() if res_id else rq.first()
        if resource:
            actual_fail = min(resource.available_quantity, max(1, units_failed))
            resource.faulty_quantity += actual_fail
            resource.available_quantity = max(0, resource.available_quantity - actual_fail)
            resource.condition_score = max(35, resource.condition_score - 25)
            resource.maintenance_status = "critical_fault"
            db.add(MaintenanceRecord(
                resource_id=resource.id, record_type="fault_report", severity="high",
                units_affected=actual_fail, description=f"{inc.code}: {actual_fail} unit(s) offline.",
                reported_by=actor_username, status="open",
            ))
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="equipment",
                entity_id=resource.id, entity_label=f"{resource.code}: {resource.name}",
                description=f"{actual_fail}x {resource.name} offline; healthy pool now {resource.available_quantity}/{resource.total_quantity}.",
            ))

    elif inc_type == "severe_weather":
        if festival:
            festival.weather_state = "severe_storm"
        exposed_venues = db.query(Venue).filter(
            Venue.festival_id == festival_id, Venue.is_outdoor.is_(True), Venue.is_weatherproof.is_(False)
        ).all()
        exp_ids = [v.id for v in exposed_venues]
        if exp_ids:
            exp_events = db.query(Event).filter(
                Event.festival_id == festival_id, Event.venue_id.in_(exp_ids), Event.status.notin_(["Completed", "Cancelled"]),
            ).all()
            for ev in exp_events:
                direct_event_ids.append(ev.id)
                db.add(IncidentImpact(
                    incident_id=inc.id, impact_type="direct", entity_type="event",
                    entity_id=ev.id, entity_label=f"{ev.code}: {ev.name}",
                    description="Exposed outdoor event must relocate indoors or cover due to severe storm.",
                ))

    elif inc_type == "power_outage":
        out_zone = params.get("zone", zone)
        if festival:
            zones = set(json.loads(festival.power_outage_zones_json or "[]"))
            zones.add(out_zone)
            festival.power_outage_zones_json = json.dumps(sorted(zones))
        db.add(IncidentImpact(
            incident_id=inc.id, impact_type="direct", entity_type="venue",
            entity_id=None, entity_label=f"Power Grid Zone: {out_zone}",
            description=f"Mains power outage in {out_zone}; non-generator heavy-power venues restricted.",
        ))

    elif inc_type == "internet_outage":
        out_zone = params.get("zone", zone)
        if festival:
            zones = set(json.loads(festival.internet_outage_zones_json or "[]"))
            zones.add(out_zone)
            festival.internet_outage_zones_json = json.dumps(sorted(zones))
        db.add(IncidentImpact(
            incident_id=inc.id, impact_type="direct", entity_type="venue",
            entity_id=None, entity_label=f"Fiber Network Zone: {out_zone}",
            description=f"Campus fiber outage in {out_zone}; network-critical events require 5G-redundant venues.",
        ))

    elif inc_type == "crowd_congestion":
        target_vid = int(venue_id) if venue_id else None
        venue = db.query(Venue).filter(Venue.id == target_vid).first() if target_vid else db.query(Venue).filter(Venue.festival_id == festival_id, Venue.status == "open").first()
        if venue:
            venue.live_occupancy = int(venue.capacity * 0.94)
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="venue",
                entity_id=venue.id, entity_label=f"{venue.code}: {venue.name}",
                description=f"Live crowd density reached 94% ({venue.live_occupancy}/{venue.capacity}); redistribution triggered.",
            ))

    elif inc_type == "transport_disruption":
        route = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id, TransportRoute.status == "active").first()
        if route:
            route.status = "disrupted"
            route.congestion_level = "high"
            db.add(IncidentImpact(
                incident_id=inc.id, impact_type="direct", entity_type="transport",
                entity_id=route.id, entity_label=f"{route.route_code}: {route.name}",
                description=f"Shuttle/corridor {route.name} disrupted; rerouting attendees via backup pedestrian/EV spine.",
            ))

    elif inc_type == "budget_reduction":
        budget = db.query(Budget).filter(Budget.festival_id == festival_id).first()
        fin_before = compute_financial_summary(db, festival_id)
        if "percent" in params:
            cut_amt = int(fin_before["remaining_budget"] * (float(params["percent"]) / 100.0))
        else:
            cut_amt = int(params.get("amount", 75000))
        if budget:
            budget.direct_budget_cut += max(0, cut_amt)
        db.add(IncidentImpact(
            incident_id=inc.id, impact_type="direct", entity_type="budget",
            entity_id=budget.id if budget else 1, entity_label="Festival Operational Budget",
            financial_delta=-cut_amt,
            description=f"Available operational budget reduced by INR {cut_amt:,}.",
        ))

    if direct_event_ids:
        _propagate_cascading_event_impacts(db, inc, direct_event_ids, festival_id)

    db.flush()
    return inc

def execute_crisis_analysis_and_recovery_generation(
    db: Session,
    festival_id: int,
    incident_specs: List[Dict[str, Any]],
    actor_username: str,
    actor_role: str,
) -> Dict[str, Any]:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    created_incidents: List[Incident] = []
    for spec in incident_specs:
        inc = register_incident_and_apply_physical_shock(db, festival_id, spec, actor_username)
        created_incidents.append(inc)

    open_incidents = db.query(Incident).filter(
        Incident.festival_id == festival_id, Incident.status.in_(["open", "mitigating"]),
    ).all()
    open_inc_ids = [i.id for i in open_incidents]

    opt_ctx = build_optimization_context_from_db(db, festival_id=festival_id, allow_cancellations=True)
    rec_bundle = generate_recovery_alternatives(opt_ctx, time_limit_per_strategy_sec=3.5)

    batch_code = f"RBATCH-{uuid.uuid4().hex[:6].upper()}"
    base_ver = festival.current_schedule_version if festival else 1
    persisted_plans: List[RecoveryPlan] = []

    db.query(RecoveryPlan).filter(
        RecoveryPlan.festival_id == festival_id,
        RecoveryPlan.status.in_(["proposed", "pending_approval"]),
    ).update({"status": "superseded"}, synchronize_session=False)

    for plan_out, comp_row in zip(rec_bundle["plans"], rec_bundle["comparison"]):
        opt_run = persist_optimization_run(db, festival_id, "crisis_recovery", plan_out)
        rp = RecoveryPlan(
            festival_id=festival_id,
            optimization_run_id=opt_run.id,
            plan_code=f"PLAN-{plan_out.strategy_code[-1]}-{uuid.uuid4().hex[:6].upper()}",
            batch_code=batch_code,
            incident_ids_json=json.dumps(open_inc_ids),
            strategy_code=plan_out.strategy_code,
            strategy_name=plan_out.strategy_name,
            solver_status=plan_out.solver_status,
            is_proven_optimal=plan_out.is_proven_optimal,
            base_schedule_version=base_ver,
            events_preserved=plan_out.scheduled_count,
            completed_locked=plan_out.completed_locked_count,
            events_moved_venue=plan_out.moved_venue_count,
            events_delayed=comp_row["events_delayed"],
            events_rescheduled_time=plan_out.moved_time_count,
            events_cancelled=plan_out.cancelled_count,
            total_spend=plan_out.total_spend,
            additional_spend=plan_out.additional_recovery_spend,
            remaining_budget=plan_out.remaining_budget,
            venue_utilization_pct=plan_out.venue_utilization_pct,
            volunteer_reassignments=plan_out.volunteer_reassignments,
            equipment_changes=plan_out.equipment_changes,
            disruption_score=comp_row["schedule_disruption_score"],
            all_constraints_valid=plan_out.all_constraints_valid,
            allocations_json=json.dumps([asdict(a) for a in plan_out.allocations]),
            constraint_checks_json=json.dumps([asdict(c) for c in plan_out.constraint_checks]),
            status="pending_approval",
        )
        db.add(rp)
        db.flush()
        comp_row["plan_id"] = rp.id
        comp_row["plan_code"] = rp.plan_code
        persisted_plans.append(rp)

    snapshot = build_ai_operational_snapshot(db, festival_id)
    past_approvals = db.query(Approval).filter(
        Approval.festival_id == festival_id, Approval.status.in_(["approved", "rejected"])
    ).order_by(Approval.id.desc()).limit(10).all()
    past_decisions = [
        {"incident_type": "recovery", "decision_status": a.status, "chosen_strategy": a.title}
        for a in past_approvals
    ]

    llm = ConfigurableLLMProvider(
        provider=settings.llm_provider, api_key=settings.llm_api_key,
        base_url=settings.llm_base_url, model=settings.llm_model,
    )
    orch = MultiAgentOrchestrator(llm_provider=llm)
    ai_res = orch.execute_coordinated_analysis(
        task_type="crisis_analysis",
        operational_snapshot=snapshot,
        past_decisions=past_decisions,
        recovery_comparison=rec_bundle["comparison"],
        requested_by_role=actor_role,
    )

    all_agent_recs = (
        ([ai_res.chief_recommendation] if ai_res.chief_recommendation else [])
        + ai_res.specialist_recommendations
    )
    for arec in all_agent_recs:
        db.add(AgentRun(
            festival_id=festival_id, orchestrator_run_code=ai_res.run_id, task_type="crisis_analysis",
            agent_id=arec.agent_id, agent_name=arec.agent_name, priority_level=arec.priority_level,
            recommendation=arec.recommendation, proposed_actions_json=json.dumps(arec.proposed_actions),
            evidence_json=json.dumps(arec.supporting_evidence), uncertainty_score=arec.uncertainty_score,
            inference_source=arec.inference_source,
            explainability_json=json.dumps({k: getattr(arec, k) for k in ('affected_entities', 'estimated_cost_inr', 'expected_benefit', 'potential_risks', 'confidence_score', 'required_approval_role')}), blocked_by_safety=ai_res.blocked_by_safety,
            requires_human_approval=True,
        ))

    created_approvals: List[Approval] = []
    for rp in persisted_plans:
        app_row = Approval(
            festival_id=festival_id,
            approval_code=f"APR-{uuid.uuid4().hex[:6].upper()}",
            entity_type="recovery_plan",
            entity_id=rp.id,
            title=f"Approve {rp.strategy_name} ({rp.plan_code})",
            summary=(
                f"Preserves {rp.events_preserved} events ({rp.completed_locked} Completed locked), "
                f"moves {rp.events_moved_venue} venue(s), cancels {rp.events_cancelled}, "
                f"total spend INR {rp.total_spend:,} (remaining INR {rp.remaining_budget:,})."
            ),
            requested_by=actor_username,
            required_role="organizer",
            schedule_version_expected=base_ver,
            status="pending",
        )
        db.add(app_row)
        db.flush()
        created_approvals.append(app_row)

    db.add(Notification(
        festival_id=festival_id, channel="in_app", category="approval", severity="critical",
        recipient_group="organizers",
        title=f"Approval Required: {len(persisted_plans)} Crisis Recovery Plan(s) Ready ({batch_code})",
        message=(
            f"{len(open_incidents)} open incident(s) analyzed by 13 AI agents and OR-Tools CP-SAT. "
            "External schedule/venue notifications are HELD pending Organizer/Admin approval."
        ),
        delivery_status="delivered",
        linked_approval_id=created_approvals[0].id if created_approvals else None,
    ))
    db.add(Notification(
        festival_id=festival_id, channel="sms", category="schedule_update", severity="warning",
        recipient_group="volunteers_and_attendees",
        title=f"[HELD] Proposed Recovery Broadcast ({batch_code})",
        message="Staged external SMS/Email broadcast awaiting human Organizer approval.",
        delivery_status="held_pending_approval",
        linked_approval_id=created_approvals[0].id if created_approvals else None,
    ))

    record_audit_log(
        db=db, actor_username=actor_username, actor_role=actor_role,
        action="CRISIS_RECOVERY_PROPOSED", module="crisis_control_room",
        target_type="recovery_batch", target_id=batch_code,
        summary=f"Registered {len(created_incidents)} new incident(s); generated {len(persisted_plans)} validated CP-SAT recovery options awaiting approval.",
        festival_id=festival_id,
        after_state={"batch_code": batch_code, "plans": [p.plan_code for p in persisted_plans]},
    )

    compute_festival_health(db, festival_id=festival_id, record_snapshot=True, trigger='crisis_triggered')
    db.commit()

    impacts = db.query(IncidentImpact).filter(
        IncidentImpact.incident_id.in_(open_inc_ids)
    ).all() if open_inc_ids else []

    return {
        "batch_code": batch_code,
        "base_schedule_version": base_ver,
        "new_incidents": [
            {"id": i.id, "code": i.code, "title": i.title, "incident_type": i.incident_type, "severity": i.severity}
            for i in created_incidents
        ],
        "open_incidents_count": len(open_incidents),
        "impacts": [
            {
                "id": imp.id, "incident_id": imp.incident_id, "impact_type": imp.impact_type,
                "entity_type": imp.entity_type, "entity_label": imp.entity_label,
                "financial_delta": imp.financial_delta, "description": imp.description,
            }
            for imp in impacts
        ],
        "ai_orchestration": ai_res.model_dump(),
        "recovery_plans": [
            {
                "id": p.id, "plan_code": p.plan_code, "strategy_code": p.strategy_code,
                "strategy_name": p.strategy_name, "solver_status": p.solver_status,
                "is_proven_optimal": p.is_proven_optimal, "all_constraints_valid": p.all_constraints_valid,
                "events_preserved": p.events_preserved, "completed_locked": p.completed_locked,
                "events_moved_venue": p.events_moved_venue, "events_delayed": p.events_delayed,
                "events_rescheduled_time": p.events_rescheduled_time, "events_cancelled": p.events_cancelled,
                "total_spend": p.total_spend, "additional_spend": p.additional_spend,
                "remaining_budget": p.remaining_budget, "venue_utilization_pct": p.venue_utilization_pct,
                "volunteer_reassignments": p.volunteer_reassignments, "equipment_changes": p.equipment_changes,
                "disruption_score": p.disruption_score, "status": p.status,
                "approval_id": next((a.id for a in created_approvals if a.entity_id == p.id), None),
                "constraint_checks": json.loads(p.constraint_checks_json),
                "allocations": json.loads(p.allocations_json),
            }
            for p in persisted_plans
        ],
        "comparison": rec_bundle["comparison"],
        "rejected_diagnostics": rec_bundle["rejected_diagnostics"],
    }