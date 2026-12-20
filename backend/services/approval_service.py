"""
Human-in-the-Loop Approval & Transactional Recovery Service (Section 34).
Enforces:
  1. Strict RBAC permission verification (`approve:recovery` / `approve:expense`).
  2. Optimistic schedule version lock check (prevents conflicting simultaneous commits).
  3. Fresh independent 12-hard-constraint revalidation before mutation.
  4. Atomic DB transaction with rollback on any error or invariant failure.
  5. Post-commit Notification dispatch across In-App, Email, and SMS adapters.
  6. Complete Decision History & AuditLog recording.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from auth.permissions import role_has_permission
from constraints.constraint_builder import EventAllocationResult
from validation.schedule_validator import validate_schedule

from models.entities import (
    Approval,
    Expense,
    Festival,
    Incident,
    Notification,
    RecoveryPlan,
    User,
)
from services.audit_service import record_audit_log
from services.risk_service import refresh_operational_risks
from services.health_service import compute_festival_health
from services.scheduling_service import (
    apply_allocations_in_transaction,
    build_optimization_context_from_db,
    serialize_current_schedule_snapshot,
)


def decide_recovery_plan_approval(
    db: Session,
    plan_id: int,
    decision: str,  # "approve" | "reject"
    current_user: User,
    decision_notes: str = "",
    expected_schedule_version: Optional[int] = None,
    simulate_failure_after_stage: bool = False,
) -> Dict[str, Any]:
    if not role_has_permission(current_user.role_name, "approve:recovery"):
        record_audit_log(
            db=db,
            actor_username=current_user.username,
            actor_role=current_user.role_name,
            action="RECOVERY_APPROVAL_DENIED",
            module="approvals",
            target_type="recovery_plan",
            target_id=str(plan_id),
            summary=f"Role '{current_user.role_name}' denied recovery approval permission.",
            status="denied",
            auto_commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Role '{current_user.role_name}' is not authorized to approve or reject operational recovery plans.",
        )

    plan = db.query(RecoveryPlan).filter(RecoveryPlan.id == plan_id).first()
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recovery plan not found.")

    festival = db.query(Festival).filter(Festival.id == plan.festival_id).first()
    if festival is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Festival not found.")

    approval_row = (
        db.query(Approval)
        .filter(Approval.entity_type == "recovery_plan", Approval.entity_id == plan.id)
        .order_by(Approval.id.desc())
        .first()
    )

    if plan.status in ("applied", "rejected"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Recovery plan {plan.plan_code} is already '{plan.status}'.",
        )

    now = datetime.now(timezone.utc)

    if decision.lower() == "reject":
        plan.status = "rejected"
        if approval_row:
            approval_row.status = "rejected"
            approval_row.decided_by = current_user.username
            approval_row.decided_role = current_user.role_name
            approval_row.decision_notes = decision_notes or "Rejected by human reviewer."
            approval_row.decided_at = now
        record_audit_log(
            db=db,
            actor_username=current_user.username,
            actor_role=current_user.role_name,
            action="RECOVERY_PLAN_REJECTED",
            module="crisis_control_room",
            target_type="recovery_plan",
            target_id=plan.plan_code,
            summary=f"Rejected recovery plan {plan.plan_code}: {decision_notes}",
            festival_id=festival.id,
        )
        db.commit()
        return {
            "status": "rejected",
            "plan_code": plan.plan_code,
            "schedule_version": festival.current_schedule_version,
        }

    # Optimistic concurrency control: verify schedule version has not drifted
    client_ver = expected_schedule_version if expected_schedule_version is not None else plan.base_schedule_version
    if festival.current_schedule_version != plan.base_schedule_version or client_ver != festival.current_schedule_version:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Schedule version conflict: plan built against v{plan.base_schedule_version} "
                f"(client expected v{client_ver}), but live festival is at v{festival.current_schedule_version}."
            ),
        )

    # Freshly revalidate proposed allocations against all 12 hard constraints on current DB state
    raw_allocs = json.loads(plan.allocations_json)
    alloc_objs = [
        EventAllocationResult(
            event_id=int(a["event_id"]),
            event_code=a["event_code"],
            event_name=a["event_name"],
            scheduled=bool(a["scheduled"]),
            status_after=a["status_after"],
            venue_id=a.get("venue_id"),
            venue_name=a.get("venue_name"),
            start_slot=a.get("start_slot"),
            end_slot=a.get("end_slot"),
            occ_start_slot=a.get("occ_start_slot"),
            occ_end_slot=a.get("occ_end_slot"),
            time_label=a.get("time_label"),
            assigned_volunteer_ids=[int(x) for x in a.get("assigned_volunteer_ids", [])],
            assigned_equipment={int(k): int(v) for k, v in (a.get("assigned_equipment") or {}).items()},
            direct_cost=int(a.get("direct_cost", 0)),
            relocation_penalty_cost=int(a.get("relocation_penalty_cost", 0)),
            moved_venue=bool(a.get("moved_venue", False)),
            moved_time=bool(a.get("moved_time", False)),
            shift_slots_delta=int(a.get("shift_slots_delta", 0)),
            unscheduled_reason=a.get("unscheduled_reason"),
            was_completed_locked=bool(a.get("was_completed_locked", False)),
        )
        for a in raw_allocs
    ]

    ctx = build_optimization_context_from_db(db, festival_id=festival.id, allow_cancellations=True)
    all_valid, checks = validate_schedule(alloc_objs, ctx)
    if not all_valid:
        viol_msgs = [v for c in checks for v in c.violations]
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Proposed recovery plan failed fresh hard-constraint validation.", "violations": viol_msgs},
        )

    before_snap = serialize_current_schedule_snapshot(db, festival.id)

    # Transactional application with explicit rollback guarantee
    try:
        new_ver = apply_allocations_in_transaction(
            db=db,
            festival_id=festival.id,
            allocations_dicts=raw_allocs,
            version_label=f"Approved {plan.strategy_name} ({plan.plan_code})",
            trigger_source="approved_recovery",
            actor_username=current_user.username,
            recovery_plan_id=plan.id,
            set_as_baseline=False,
        )

        if plan.additional_spend > 0:
            db.add(
                Expense(
                    festival_id=festival.id,
                    category="Relocation",
                    description=f"Approved recovery relocation/reschedule cost ({plan.plan_code})",
                    amount=plan.additional_spend,
                    expense_status="committed",
                    approved_by=current_user.username,
                )
            )

        plan.status = "applied"
        # Supersede sibling plans in the same batch
        siblings = db.query(RecoveryPlan).filter(
            RecoveryPlan.batch_code == plan.batch_code,
            RecoveryPlan.id != plan.id,
            RecoveryPlan.status.in_(["proposed", "pending_approval"]),
        ).all()
        sibling_ids = [s.id for s in siblings]
        for s in siblings:
            s.status = "superseded"

        if approval_row:
            approval_row.status = "approved"
            approval_row.decided_by = current_user.username
            approval_row.decided_role = current_user.role_name
            approval_row.decision_notes = decision_notes or f"Approved {plan.strategy_name}"
            approval_row.decided_at = now

        if sibling_ids:
            db.query(Approval).filter(
                Approval.entity_type == "recovery_plan",
                Approval.entity_id.in_(sibling_ids),
                Approval.status == "pending",
            ).update(
                {
                    "status": "rejected",
                    "decided_by": current_user.username,
                    "decided_role": current_user.role_name,
                    "decision_notes": f"Superseded by approved plan {plan.plan_code}",
                    "decided_at": now,
                },
                synchronize_session=False,
            )

        # Mark covered open incidents as recovered
        covered_inc_ids = json.loads(plan.incident_ids_json or "[]")
        if covered_inc_ids:
            db.query(Incident).filter(Incident.id.in_(covered_inc_ids)).update(
                {"status": "recovered", "resolved_at": now},
                synchronize_session=False,
            )

        festival.last_synced_at = now
        refresh_operational_risks(db, festival.id)
        compute_festival_health(db, festival_id=festival.id, record_snapshot=True, trigger='recovery_approved')

        # Allow deterministic transaction rollback testing when requested by test harness
        if simulate_failure_after_stage:
            raise RuntimeError("Simulated mid-transaction failure for atomic rollback verification.")

        after_snap = serialize_current_schedule_snapshot(db, festival.id)
        record_audit_log(
            db=db,
            actor_username=current_user.username,
            actor_role=current_user.role_name,
            action="RECOVERY_PLAN_APPROVED_AND_APPLIED",
            module="crisis_control_room",
            target_type="recovery_plan",
            target_id=plan.plan_code,
            summary=(
                f"Committed {plan.strategy_name} ({plan.plan_code}) -> Schedule v{new_ver.version_number}. "
                f"Preserved {plan.events_preserved} events ({plan.completed_locked} Completed untouched)."
            ),
            festival_id=festival.id,
            before_state={"version": plan.base_schedule_version, "event_count": len(before_snap["events"])},
            after_state={"version": new_ver.version_number, "plan_code": plan.plan_code},
            status="committed",
        )

        # Release held notifications and dispatch post-commit updates!
        db.query(Notification).filter(
            Notification.festival_id == festival.id,
            Notification.delivery_status == "held_pending_approval",
        ).update({"delivery_status": "adapter_logged"}, synchronize_session=False)

        for channel, group, title_prefix in [
            ("in_app", "all_stakeholders", "Schedule Updated"),
            ("email", "attendees_and_speakers", "Email Dispatched"),
            ("sms", "assigned_volunteers", "SMS Shift Alert Dispatched"),
        ]:
            db.add(
                Notification(
                    festival_id=festival.id,
                    channel=channel,
                    category="schedule_update",
                    severity="info",
                    recipient_group=group,
                    title=f"{title_prefix}: {plan.strategy_name} Active (v{new_ver.version_number})",
                    message=(
                        f"Approved by {current_user.username}: {plan.events_moved_venue} venue move(s), "
                        f"{plan.events_rescheduled_time} time update(s), {plan.volunteer_reassignments} shift reassignment(s)."
                    ),
                    delivery_status="delivered" if channel == "in_app" else "adapter_logged",
                    linked_approval_id=approval_row.id if approval_row else None,
                )
            )

        db.commit()
        return {
            "status": "applied",
            "plan_id": plan.id,
            "plan_code": plan.plan_code,
            "strategy_name": plan.strategy_name,
            "previous_schedule_version": plan.base_schedule_version,
            "new_schedule_version": new_ver.version_number,
            "events_preserved": plan.events_preserved,
            "completed_locked": plan.completed_locked,
            "events_moved_venue": plan.events_moved_venue,
            "events_cancelled": plan.events_cancelled,
            "remaining_budget": plan.remaining_budget,
            "notifications_dispatched": 3,
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        record_audit_log(
            db=db,
            actor_username=current_user.username,
            actor_role=current_user.role_name,
            action="RECOVERY_TRANSACTION_ROLLED_BACK",
            module="crisis_control_room",
            target_type="recovery_plan",
            target_id=plan.plan_code,
            summary=f"Transaction rolled back cleanly; Schedule v{festival.current_schedule_version} preserved. Reason: {exc}",
            festival_id=festival.id,
            status="rolled_back",
            auto_commit=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transactional recovery rolled back safely without partial updates: {exc}",
        )