"""
What-If Simulation Laboratory (Section 10) & Festival Digital Rehearsal (Section 26) Service.
Strictly isolated from live operational tables: clones OptimizationContext in-memory, runs
genuine Google OR-Tools CP-SAT, clearly marks all outputs `is_simulated = True`, and allows
promoting a scenario into a pending-approval RecoveryPlan proposal without mutating live schedules.
"""
from __future__ import annotations

import copy
from dataclasses import asdict
import json
import uuid
from typing import Any, Dict, List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from recovery.recovery_strategies import generate_recovery_alternatives
from models.entities import Approval, Festival, RecoveryPlan, Simulation, User
from services.audit_service import record_audit_log
from services.scheduling_service import build_optimization_context_from_db


def run_isolated_simulation(
    db: Session,
    festival_id: int,
    name: str,
    mode: str,  # "what_if" | "rehearsal"
    params: Dict[str, Any],
    actor: User,
) -> Dict[str, Any]:
    # Build read-only snapshot context from DB and deep-copy in memory
    base_ctx = build_optimization_context_from_db(db, festival_id=festival_id, allow_cancellations=True)
    ctx = copy.deepcopy(base_ctx)

    # Apply purely in-memory scenario perturbations (zero DB writes to live tables!)
    closed_venue_ids = {int(x) for x in (params.get("closed_venue_ids") or [])}
    for v in ctx.venues:
        if v.id in closed_venue_ids:
            v.status = "closed"

    budget_cut_pct = float(params.get("budget_reduction_pct", 0.0) or 0.0)
    budget_cut_inr = int(params.get("budget_reduction_inr", 0) or 0)
    if budget_cut_pct > 0:
        ctx.available_budget = max(0, int(ctx.available_budget * (1.0 - budget_cut_pct / 100.0)))
    if budget_cut_inr > 0:
        ctx.available_budget = max(0, ctx.available_budget - budget_cut_inr)

    vol_absences = int(params.get("volunteer_absences", 0) or 0)
    if vol_absences > 0:
        marked = 0
        for w in reversed(ctx.volunteers):
            if w.is_available and marked < vol_absences:
                w.is_available = False
                marked += 1

    cancelled_speaker_event_ids = {int(x) for x in (params.get("speaker_cancelled_event_ids") or [])}
    delayed_event_map = {int(k): int(val) for k, val in (params.get("delayed_events_slots") or {}).items()}
    attendance_surge_pct = float(params.get("attendance_increase_pct", 0.0) or 0.0)

    for e in ctx.events:
        if e.status == "Completed":
            continue
        if e.id in cancelled_speaker_event_ids:
            e.speaker_available = False
            e.speaker_strictly_required = True
        if e.id in delayed_event_map:
            base_st = e.baseline_start_slot if e.baseline_start_slot is not None else ctx.current_clock_slot
            e.earliest_start_slot = min(80, base_st + delayed_event_map[e.id])
        if attendance_surge_pct > 0:
            surged = int(e.expected_attendees * (1.0 + attendance_surge_pct / 100.0))
            e.expected_attendees = surged
            e.required_venue_capacity = max(e.required_venue_capacity, surged)

    equip_shortages = {int(k): int(val) for k, val in (params.get("equipment_shortages") or {}).items()}
    for eq in ctx.equipment:
        if eq.id in equip_shortages:
            eq.available_quantity = max(0, eq.available_quantity - equip_shortages[eq.id])

    if params.get("severe_weather"):
        ctx.severe_weather = True

    rec = generate_recovery_alternatives(ctx, time_limit_per_strategy_sec=3.0)
    plans = rec["plans"]
    comparison = rec["comparison"]

    # Calculate Digital Rehearsal Contingency Readiness Score (0..100)
    if plans:
        best_preserved = max(p.scheduled_count for p in plans)
        preservation_ratio = best_preserved / float(max(1, len(ctx.events)))
        budget_ok = 1.0 if any(p.remaining_budget >= 20000 for p in plans) else 0.7
        readiness = min(100, max(10, int(round(preservation_ratio * 85 + budget_ok * 15))))
    else:
        readiness = 15

    lead_allocs = [asdict(a) for a in plans[0].allocations] if plans else []

    sim_row = Simulation(
        festival_id=festival_id,
        sim_code=f"SIM-{uuid.uuid4().hex[:6].upper()}",
        name=name,
        mode=mode,
        scenario_params_json=json.dumps(params),
        comparison_json=json.dumps(comparison),
        sample_allocations_json=json.dumps(lead_allocs),
        contingency_readiness_score=readiness,
        is_simulated_only=True,
        created_by=actor.username,
    )
    db.add(sim_row)
    record_audit_log(
        db=db,
        actor_username=actor.username,
        actor_role=actor.role_name,
        action="SIMULATION_EXECUTED",
        module="what_if_simulation" if mode == "what_if" else "digital_rehearsal",
        target_type="simulation",
        target_id=sim_row.sim_code,
        summary=f"Executed isolated {mode} simulation '{name}' (readiness {readiness}/100; live schedule untouched).",
        festival_id=festival_id,
    )
    db.commit()
    db.refresh(sim_row)

    return {
        "id": sim_row.id,
        "sim_code": sim_row.sim_code,
        "name": sim_row.name,
        "mode": sim_row.mode,
        "is_simulated": True,
        "simulation_notice": "SIMULATED OUTPUT — Live festival schedule and operational records remain completely unchanged.",
        "parameters": params,
        "simulated_available_budget": ctx.available_budget,
        "contingency_readiness_score": readiness,
        "strategies_comparison": comparison,
        "lead_strategy_allocations": lead_allocs,
        "rejected_diagnostics": rec["rejected_diagnostics"],
        "created_at": sim_row.created_at.isoformat(),
    }


def promote_simulation_to_recovery_proposal(
    db: Session,
    sim_id: int,
    actor: User,
) -> Dict[str, Any]:
    """Promotes a simulated scenario's lead validated plan into a RecoveryPlan proposal requiring human approval."""
    sim = db.query(Simulation).filter(Simulation.id == sim_id).first()
    if sim is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Simulation not found.")

    comp_list = json.loads(sim.comparison_json or "[]")
    allocs = json.loads(sim.sample_allocations_json or "[]")
    if not comp_list or not allocs:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Simulation produced no feasible validated plan to promote.",
        )

    festival = db.query(Festival).filter(Festival.id == sim.festival_id).first()
    base_ver = festival.current_schedule_version if festival else 1
    lead = comp_list[0]
    batch_code = f"SIMPROMO-{uuid.uuid4().hex[:5].upper()}"

    rp = RecoveryPlan(
        festival_id=sim.festival_id,
        plan_code=f"PLAN-SIM-{uuid.uuid4().hex[:6].upper()}",
        batch_code=batch_code,
        incident_ids_json="[]",
        strategy_code=lead["strategy_code"],
        strategy_name=f"[Promoted Sim] {lead['strategy_name']}",
        solver_status=lead["solver_status"],
        is_proven_optimal=bool(lead["is_proven_optimal"]),
        base_schedule_version=base_ver,
        events_preserved=int(lead["events_completed_or_scheduled"]),
        completed_locked=int(lead["completed_events_locked"]),
        events_moved_venue=int(lead["events_moved_venue"]),
        events_delayed=int(lead["events_delayed"]),
        events_rescheduled_time=int(lead["events_rescheduled_time"]),
        events_cancelled=int(lead["events_cancelled"]),
        total_spend=int(lead["total_expenditure_inr"]),
        additional_spend=int(lead["additional_expenditure_inr"]),
        remaining_budget=int(lead["remaining_budget_inr"]),
        venue_utilization_pct=float(lead["venue_utilization_pct"]),
        volunteer_reassignments=int(lead["volunteer_reassignments"]),
        equipment_changes=int(lead["equipment_changes"]),
        disruption_score=int(lead["schedule_disruption_score"]),
        all_constraints_valid=True,
        allocations_json=json.dumps(allocs),
        constraint_checks_json="[]",
        status="pending_approval",
    )
    db.add(rp)
    db.flush()

    app_row = Approval(
        festival_id=sim.festival_id,
        approval_code=f"APR-{uuid.uuid4().hex[:6].upper()}",
        entity_type="recovery_plan",
        entity_id=rp.id,
        title=f"Approve Promoted Simulation '{sim.name}' ({rp.plan_code})",
        summary=f"Promoted from {sim.sim_code}: preserves {rp.events_preserved} events, spend INR {rp.total_spend:,}.",
        requested_by=actor.username,
        required_role="organizer",
        schedule_version_expected=base_ver,
        status="pending",
    )
    db.add(app_row)
    sim.promoted_plan_id = rp.id

    record_audit_log(
        db=db,
        actor_username=actor.username,
        actor_role=actor.role_name,
        action="SIMULATION_PROMOTED_TO_PROPOSAL",
        module="what_if_simulation",
        target_type="recovery_plan",
        target_id=rp.plan_code,
        summary=f"Promoted simulation {sim.sim_code} to pending-approval proposal {rp.plan_code}.",
        festival_id=sim.festival_id,
    )
    db.commit()
    return {
        "promoted_plan_id": rp.id,
        "plan_code": rp.plan_code,
        "approval_id": app_row.id,
        "approval_code": app_row.approval_code,
        "status": "pending_approval",
    }