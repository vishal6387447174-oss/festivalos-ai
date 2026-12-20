"""
Crisis Control Room & Recovery Approval API Routes (Sections 8, 9, 34).
"""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.security import get_current_user, require_permission
from database.session import get_db
from models.entities import Approval, Festival, Incident, IncidentImpact, RecoveryPlan, User
from schemas.api_schemas import MultiCrisisTriggerRequest, PlanDecisionRequest
from services.approval_service import decide_recovery_plan_approval
from services.crisis_service import execute_crisis_analysis_and_recovery_generation

router = APIRouter(prefix="/api/crisis", tags=["Crisis Control Room & Recovery"])


@router.get("/overview")
def crisis_overview(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.desc()).all()
    impacts = db.query(IncidentImpact).order_by(IncidentImpact.id.desc()).limit(80).all()
    plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id).order_by(RecoveryPlan.id.desc()).limit(15).all()
    approvals = db.query(Approval).filter(
        Approval.festival_id == festival_id, Approval.entity_type == "recovery_plan"
    ).order_by(Approval.id.desc()).limit(20).all()

    app_by_plan = {a.entity_id: a for a in reversed(approvals)}

    return {
        "schedule_version": festival.current_schedule_version if festival else 1,
        "weather_state": festival.weather_state if festival else "clear",
        "incidents": [
            {
                "id": i.id, "code": i.code, "title": i.title, "incident_type": i.incident_type,
                "severity": i.severity, "status": i.status, "location_zone": i.location_zone,
                "venue_id": i.venue_id, "created_at": i.created_at.isoformat(),
            }
            for i in incidents
        ],
        "impacts": [
            {
                "id": im.id, "incident_id": im.incident_id, "impact_type": im.impact_type,
                "entity_type": im.entity_type, "entity_label": im.entity_label,
                "financial_delta": im.financial_delta, "description": im.description,
            }
            for im in impacts
        ],
        "recovery_plans": [
            {
                "id": p.id, "plan_code": p.plan_code, "batch_code": p.batch_code,
                "strategy_code": p.strategy_code, "strategy_name": p.strategy_name,
                "solver_status": p.solver_status, "is_proven_optimal": p.is_proven_optimal,
                "base_schedule_version": p.base_schedule_version,
                "events_preserved": p.events_preserved, "completed_locked": p.completed_locked,
                "events_moved_venue": p.events_moved_venue, "events_delayed": p.events_delayed,
                "events_rescheduled_time": p.events_rescheduled_time, "events_cancelled": p.events_cancelled,
                "total_spend": p.total_spend, "additional_spend": p.additional_spend,
                "remaining_budget": p.remaining_budget, "venue_utilization_pct": p.venue_utilization_pct,
                "volunteer_reassignments": p.volunteer_reassignments, "equipment_changes": p.equipment_changes,
                "disruption_score": p.disruption_score, "all_constraints_valid": p.all_constraints_valid,
                "status": p.status,
                "approval_status": app_by_plan[p.id].status if p.id in app_by_plan else None,
                "approval_code": app_by_plan[p.id].approval_code if p.id in app_by_plan else None,
                "constraint_checks": json.loads(p.constraint_checks_json or "[]"),
                "allocations": json.loads(p.allocations_json or "[]"),
                "created_at": p.created_at.isoformat(),
            }
            for p in plans
        ],
    }


@router.post("/trigger")
def trigger_crisis_workflow(
    payload: MultiCrisisTriggerRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    specs = [item.model_dump() for item in payload.incidents]
    return execute_crisis_analysis_and_recovery_generation(
        db=db,
        festival_id=festival_id,
        incident_specs=specs,
        actor_username=current_user.username,
        actor_role=current_user.role_name,
    )


@router.post("/plans/{plan_id}/decide")
def decide_recovery_plan(
    plan_id: int,
    payload: PlanDecisionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return decide_recovery_plan_approval(
        db=db,
        plan_id=plan_id,
        decision=payload.decision,
        current_user=current_user,
        decision_notes=payload.decision_notes,
        expected_schedule_version=payload.expected_schedule_version,
    )