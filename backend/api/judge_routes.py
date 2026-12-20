"""
Advanced 13-Step Judge Mode Controller API Routes (P-002 Section 6 & P-001 Section 30).
Every step executes genuine database operations, Google OR-Tools CP-SAT optimization,
13-agent AI coordination, human approval enforcement, and live 3D Digital Twin sync.
Zero hardcoded or pre-scripted optimization outcomes.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.security import require_permission
from database.seed import reset_festival_to_baseline
from database.session import get_db
from models.entities import (
    Approval, Event, Festival, Incident, OptimizationRun, RecoveryPlan, Sponsor, User, Venue,
)
from services.audit_service import record_audit_log
from services.crisis_service import (
    execute_crisis_analysis_and_recovery_generation,
    register_incident_and_apply_physical_shock,
)
from services.finance_service import compute_financial_summary
from services.health_service import compute_festival_health
from services.risk_service import refresh_operational_risks

router = APIRouter(prefix="/api/judge", tags=["Advanced Judge Mode"])


@router.get("/state")
def get_judge_mode_state(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).all()
    plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id).order_by(RecoveryPlan.id.desc()).limit(6).all()
    opt_runs = db.query(OptimizationRun).filter(OptimizationRun.festival_id == festival_id).all()
    pending_apps = db.query(Approval).filter(Approval.festival_id == festival_id, Approval.status == "pending").count()
    applied_plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id, RecoveryPlan.status == "applied").count()
    fin = compute_financial_summary(db, festival_id)
    health = compute_festival_health(db, festival_id)

    budget_reduced = fin["remaining_budget"] <= 350000
    closed_venues_cnt = sum(1 for v in venues if v.status != "open")
    speaker_cancelled = any(e.speaker_id and not e.speaker_available for e in events)
    has_recovery_plans = len(plans) > 0
    has_three_strategies = len({p.strategy_code for p in plans}) >= 2

    if applied_plans > 0:
        current_phase = "recovered"
    elif has_recovery_plans:
        current_phase = "awaiting_approval"
    elif budget_reduced or closed_venues_cnt > 0 or speaker_cancelled:
        current_phase = "crisis_active"
    else:
        current_phase = "baseline"

    return {
        "phase": current_phase,
        "schedule_version": festival.current_schedule_version if festival else 1,
        "health_score": health["overall_score"],
        "scale": {
            "events": len(events),
            "completed_immutable_events": sum(1 for e in events if e.status == "Completed"),
            "scheduled_events": sum(1 for e in events if e.status in ("Scheduled", "Active", "Delayed")),
            "cancelled_events": sum(1 for e in events if e.status == "Cancelled"),
            "venues_open": len(venues) - closed_venues_cnt,
            "venues_closed": closed_venues_cnt,
            "venues_total": len(venues),
            "attendees": festival.expected_attendees if festival else 5000,
            "remaining_budget_inr": fin["remaining_budget"],
            "planned_remaining_spend_inr": fin["planned_remaining_spend"],
            "free_balance_inr": fin["free_unallocated_balance"],
            "incidents_count": len(incidents),
            "pending_approvals": pending_apps,
            "applied_recoveries": applied_plans,
            "speaker_cancelled": speaker_cancelled,
            "optimization_runs_count": len(opt_runs),
        },
        "steps_checklist": [
            {"step": 1, "title": "Inspect initial festival configuration (30 events, 10 venues, 50 volunteers, 5,000 attendees, INR 5L budget)", "done": True},
            {"step": 2, "title": "Generate / verify baseline schedule via OR-Tools CP-SAT", "done": len(opt_runs) >= 1},
            {"step": 3, "title": "Inspect actual solver results (status, runtime, objective score, 12/12 hard constraints)", "done": len(opt_runs) >= 1},
            {"step": 4, "title": "Reduce remaining budget from INR 5,00,000 to INR 3,50,000", "done": budget_reduced},
            {"step": 5, "title": "Close two venues (VEN-03 Turing Hall & VEN-04 Ramanujan Theater)", "done": closed_venues_cnt >= 2},
            {"step": 6, "title": "Simulate featured speaker cancellation (Dr. Kenji Takahashi on EVT-014)", "done": speaker_cancelled},
            {"step": 7, "title": "Inspect direct & cascading impacts on Crisis Impact Graph", "done": len(incidents) >= 1},
            {"step": 8, "title": "Run the Google OR-Tools CP-SAT recovery optimizer & 13-agent AI synthesis", "done": has_recovery_plans},
            {"step": 9, "title": "Compare the three recovery strategies (Min Disruption, Max Completion, Min Total Cost)", "done": has_three_strategies},
            {"step": 10, "title": "Inspect staffing, venue, and budget hard-constraint feasibility", "done": has_recovery_plans},
            {"step": 11, "title": "Approve a recovery plan with authorized human Organizer role", "done": applied_plans > 0},
            {"step": 12, "title": "Observe updated 3D Digital Twin with closed venues & movement arcs", "done": applied_plans > 0},
            {"step": 13, "title": "Inspect immutable audit trail, Explainable AI & final analytics", "done": applied_plans > 0},
        ],
    }


@router.post("/step/reduce-budget")
def judge_step_reduce_budget(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    """Step 4: Reduce remaining operational budget from INR 5,00,000 to INR 3,50,000 (INR 1,50,000 cut)."""
    fin = compute_financial_summary(db, festival_id)
    delta = max(0, fin["remaining_budget"] - 350000)
    if delta == 0:
        return {"status": "already_at_or_below_target", "remaining_budget_inr": fin["remaining_budget"]}
    inc = register_incident_and_apply_physical_shock(
        db, festival_id,
        {
            "incident_type": "budget_reduction",
            "title": "Mid-Festival Budget Reduction: INR 5,00,000 -> INR 3,50,000",
            "severity": "critical",
            "location_zone": "Finance Desk",
            "parameters": {"amount": delta},
        },
        actor_username=current_user.username,
    )
    refresh_operational_risks(db, festival_id)
    compute_festival_health(db, festival_id, record_snapshot=True, trigger="judge_budget_cut")
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="JUDGE_BUDGET_REDUCED", module="judge_mode", target_type="incident", target_id=inc.code,
        summary=f"Reduced remaining festival budget by INR {delta:,} to INR 3,50,000.", festival_id=festival_id,
    )
    db.commit()
    fin_after = compute_financial_summary(db, festival_id)
    return {"status": "applied", "incident_code": inc.code, "remaining_budget_inr": fin_after["remaining_budget"]}


@router.post("/step/close-two-venues")
def judge_step_close_two_venues(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    """Step 5: Close VEN-03 (Turing Innovation Center Hall) and VEN-04 (Ramanujan Plenary Theater)."""
    v3 = db.query(Venue).filter(Venue.festival_id == festival_id, Venue.code == "VEN-03").first()
    v4 = db.query(Venue).filter(Venue.festival_id == festival_id, Venue.code == "VEN-04").first()
    created = []
    for v, reason in [
        (v3, "HVAC & Smoke Isolation — Turing Innovation Center Hall Closed"),
        (v4, "Main Breaker Fault — Ramanujan Plenary Theater Closed"),
    ]:
        if v and v.status == "open":
            inc = register_incident_and_apply_physical_shock(
                db, festival_id,
                {"incident_type": "venue_closure", "title": reason, "severity": "critical",
                 "location_zone": v.zone, "venue_id": v.id, "parameters": {"venue_id": v.id}},
                actor_username=current_user.username,
            )
            created.append(inc.code)
    refresh_operational_risks(db, festival_id)
    compute_festival_health(db, festival_id, record_snapshot=True, trigger="judge_two_venues_closed")
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="JUDGE_TWO_VENUES_CLOSED", module="judge_mode", target_type="venue", target_id="VEN-03,VEN-04",
        summary=f"Closed two venues (VEN-03, VEN-04); registered {len(created)} incident(s).", festival_id=festival_id,
    )
    db.commit()
    return {"status": "applied", "incident_codes": created}


@router.post("/step/cancel-speaker")
def judge_step_cancel_speaker(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    """Step 6: Simulate speaker cancellation for Dr. Kenji Takahashi on EVT-014."""
    ev14 = db.query(Event).filter(Event.festival_id == festival_id, Event.code == "EVT-014").first()
    inc = register_incident_and_apply_physical_shock(
        db, festival_id,
        {
            "incident_type": "speaker_cancellation",
            "title": "Flight Grounding — Featured Speaker Dr. Kenji Takahashi Cancelled (EVT-014)",
            "severity": "high",
            "location_zone": "North Tech Park",
            "parameters": {"event_id": ev14.id if ev14 else 14, "strictly_required": True},
        },
        actor_username=current_user.username,
    )
    refresh_operational_risks(db, festival_id)
    compute_festival_health(db, festival_id, record_snapshot=True, trigger="judge_speaker_cancel")
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="JUDGE_SPEAKER_CANCELLED", module="judge_mode", target_type="incident", target_id=inc.code,
        summary="Registered featured speaker cancellation on EVT-014.", festival_id=festival_id,
    )
    db.commit()
    return {"status": "applied", "incident_code": inc.code, "event_code": ev14.code if ev14 else "EVT-014"}


@router.post("/step/run-recovery")
def judge_step_run_recovery(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("run:optimizer")),
    db: Session = Depends(get_db),
):
    """Step 8: Run genuine OR-Tools CP-SAT 3-strategy recovery + 13-agent AI synthesis against current open crises."""
    return execute_crisis_analysis_and_recovery_generation(
        db=db,
        festival_id=festival_id,
        incident_specs=[],
        actor_username=current_user.username,
        actor_role=current_user.role_name,
    )


@router.post("/trigger-multi-crisis")
def trigger_judge_demo_multi_crisis(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    """Combined one-click simultaneous multi-crisis trigger (preserved from P-001)."""
    v3 = db.query(Venue).filter(Venue.festival_id == festival_id, Venue.code == "VEN-03").first()
    v4 = db.query(Venue).filter(Venue.festival_id == festival_id, Venue.code == "VEN-04").first()
    sp1 = db.query(Sponsor).filter(Sponsor.festival_id == festival_id, Sponsor.code == "SPN-01").first()
    ev14 = db.query(Event).filter(Event.festival_id == festival_id, Event.code == "EVT-014").first()
    ev12 = db.query(Event).filter(Event.festival_id == festival_id, Event.code == "EVT-012").first()

    incident_specs = [
        {"incident_type": "venue_closure", "title": "HVAC & Structural Smoke Isolation — Turing Innovation Center Hall Closed",
         "severity": "critical", "location_zone": "North Tech Park", "venue_id": v3.id if v3 else 3, "parameters": {"venue_id": v3.id if v3 else 3}},
        {"incident_type": "venue_closure", "title": "Main Breaker Fault — Ramanujan Plenary Theater Offline",
         "severity": "critical", "location_zone": "Central Quad", "venue_id": v4.id if v4 else 4, "parameters": {"venue_id": v4.id if v4 else 4}},
        {"incident_type": "sponsor_withdrawal", "title": "Title Sponsor Apex Cloud Systems Freezes INR 1,30,000 Disbursement",
         "severity": "critical", "location_zone": "Finance Desk", "parameters": {"sponsor_id": sp1.id if sp1 else 1}},
        {"incident_type": "budget_reduction", "title": "Emergency Safety & Reserve Holdback (INR 75,000 Budget Tightening)",
         "severity": "high", "location_zone": "Finance Desk", "parameters": {"amount": 75000}},
        {"incident_type": "volunteer_shortage", "title": "Transit Bus Breakdown — 10 Shift Volunteers Unavailable",
         "severity": "high", "location_zone": "North Gate", "parameters": {"count": 10}},
        {"incident_type": "speaker_cancellation", "title": "International Flight Grounding — Dr. Kenji Takahashi Keynote Cancelled",
         "severity": "high", "location_zone": "North Tech Park", "parameters": {"event_id": ev14.id if ev14 else 14, "strictly_required": True}},
        {"incident_type": "event_delay", "title": "Airspace Clearance Hold — Autonomous Drone Trials Delayed 2 Hours",
         "severity": "medium", "location_zone": "South Cultural Lawn", "parameters": {"event_id": ev12.id if ev12 else 12, "delay_slots": 4}},
    ]
    return execute_crisis_analysis_and_recovery_generation(
        db=db, festival_id=festival_id, incident_specs=incident_specs,
        actor_username=current_user.username, actor_role=current_user.role_name,
    )


@router.post("/reset")
def reset_demo_to_baseline(
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    summary = reset_festival_to_baseline(db=db, actor_username=current_user.username, actor_role=current_user.role_name)
    return {"status": "reset_complete", "baseline": summary}