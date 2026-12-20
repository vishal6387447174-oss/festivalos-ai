"""
Intelligent Scheduling & Optimization Engine Routes (Section 7).
Exposes OR-Tools CP-SAT execution, live 12-hard-constraint conflict checking,
schedule version history, and optimization run diagnostics.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from auth.security import require_permission
from database.session import get_db
from models.entities import ConstraintResult, OptimizationRun, Schedule, ScheduleVersion, User
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule
from services.audit_service import record_audit_log
from services.scheduling_service import (
    apply_allocations_in_transaction,
    build_optimization_context_from_db,
    detect_live_schedule_conflicts,
    persist_optimization_run,
)

router = APIRouter(prefix="/api/optimization", tags=["Optimization Engine (OR-Tools CP-SAT)"])


@router.get("/conflicts")
def check_schedule_conflicts(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return detect_live_schedule_conflicts(db, festival_id)


@router.post("/run")
def run_cpsat_planner(
    festival_id: int = 1,
    apply_immediately: bool = Query(default=False, description="Only allowed when no active crises require separate recovery approval"),
    current_user: User = Depends(require_permission("run:optimizer")),
    db: Session = Depends(get_db),
):
    ctx = build_optimization_context_from_db(db, festival_id=festival_id, allow_cancellations=True)
    out = solve_festival_schedule(
        ctx,
        weights=ObjectiveWeights(strategy_code="PLANNER_OPT", strategy_name="CP-SAT Master Planner Optimization"),
        time_limit_seconds=4.5,
    )
    run_row = persist_optimization_run(db, festival_id, "planner_run", out)
    applied_version = None

    if apply_immediately and out.solver_status in ("OPTIMAL", "FEASIBLE") and out.all_constraints_valid:
        ver_row = apply_allocations_in_transaction(
            db=db,
            festival_id=festival_id,
            allocations_dicts=[asdict(a) for a in out.allocations],
            version_label=f"Planner CP-SAT Re-Optimization ({run_row.run_code})",
            trigger_source="cpsat_replan",
            actor_username=current_user.username,
        )
        applied_version = ver_row.version_number

    record_audit_log(
        db=db,
        actor_username=current_user.username,
        actor_role=current_user.role_name,
        action="OPTIMIZER_EXECUTED",
        module="festival_planner",
        target_type="optimization_run",
        target_id=run_row.run_code,
        summary=f"OR-Tools CP-SAT finished: status={out.solver_status}, scheduled={out.scheduled_count}/{out.total_events}, valid={out.all_constraints_valid}, runtime={out.runtime_ms}ms.",
        festival_id=festival_id,
    )
    db.commit()

    return {
        "run_code": run_row.run_code,
        "solver_status": out.solver_status,
        "is_proven_optimal": out.is_proven_optimal,
        "runtime_ms": out.runtime_ms,
        "objective_value": out.objective_value,
        "scheduled_count": out.scheduled_count,
        "completed_locked_count": out.completed_locked_count,
        "cancelled_count": out.cancelled_count,
        "total_spend": out.total_spend,
        "remaining_budget": out.remaining_budget,
        "venue_utilization_pct": out.venue_utilization_pct,
        "all_constraints_valid": out.all_constraints_valid,
        "infeasibility_reasons": out.infeasibility_reasons,
        "applied_schedule_version": applied_version,
        "constraint_checks": [asdict(c) for c in out.constraint_checks],
        "allocations": [asdict(a) for a in out.allocations],
    }


@router.get("/versions")
def list_schedule_versions(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    sched = db.query(Schedule).filter(Schedule.festival_id == festival_id).first()
    if not sched:
        return []
    vers = db.query(ScheduleVersion).filter(ScheduleVersion.schedule_id == sched.id).order_by(ScheduleVersion.version_number.desc()).all()
    return [
        {
            "version_number": v.version_number,
            "label": v.label,
            "trigger_source": v.trigger_source,
            "recovery_plan_id": v.recovery_plan_id,
            "created_by": v.created_by,
            "created_at": v.created_at.isoformat(),
        }
        for v in vers
    ]


@router.get("/runs")
def list_optimization_runs(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    runs = db.query(OptimizationRun).filter(OptimizationRun.festival_id == festival_id).order_by(OptimizationRun.id.desc()).limit(25).all()
    out = []
    for r in runs:
        checks = db.query(ConstraintResult).filter(ConstraintResult.optimization_run_id == r.id).all()
        out.append({
            "id": r.id,
            "run_code": r.run_code,
            "trigger_type": r.trigger_type,
            "strategy_code": r.strategy_code,
            "solver_status": r.solver_status,
            "is_proven_optimal": r.is_proven_optimal,
            "runtime_ms": r.runtime_ms,
            "objective_value": r.objective_value,
            "scheduled_count": r.scheduled_count,
            "cancelled_count": r.cancelled_count,
            "total_spend": r.total_spend,
            "all_constraints_valid": r.all_constraints_valid,
            "infeasibility_reasons": json.loads(r.infeasibility_reasons_json or "[]"),
            "constraints": [
                {"code": c.constraint_code, "name": c.constraint_name, "passed": c.passed, "violations": json.loads(c.violations_json or "[]")}
                for c in checks
            ],
            "created_at": r.created_at.isoformat(),
        })
    return out