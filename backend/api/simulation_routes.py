"""
What-If Simulation Laboratory (Section 10) & Digital Rehearsal (Section 26) API Routes.
"""
from __future__ import annotations

import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth.security import require_permission
from database.session import get_db
from models.entities import Simulation, User
from schemas.api_schemas import SimulationRunRequest
from services.simulation_service import (
    promote_simulation_to_recovery_proposal,
    run_isolated_simulation,
)

router = APIRouter(prefix="/api/simulations", tags=["What-If Simulation & Digital Rehearsal"])


@router.get("")
def list_simulations(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    rows = db.query(Simulation).filter(Simulation.festival_id == festival_id).order_by(Simulation.id.desc()).limit(30).all()
    return [
        {
            "id": s.id,
            "sim_code": s.sim_code,
            "name": s.name,
            "mode": s.mode,
            "is_simulated": True,
            "parameters": json.loads(s.scenario_params_json or "{}"),
            "strategies_comparison": json.loads(s.comparison_json or "[]"),
            "contingency_readiness_score": s.contingency_readiness_score,
            "promoted_plan_id": s.promoted_plan_id,
            "created_by": s.created_by,
            "created_at": s.created_at.isoformat(),
        }
        for s in rows
    ]


@router.post("/run")
def run_simulation_endpoint(
    payload: SimulationRunRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("run:simulation")),
    db: Session = Depends(get_db),
):
    return run_isolated_simulation(
        db=db,
        festival_id=festival_id,
        name=payload.name,
        mode=payload.mode,
        params=payload.parameters,
        actor=current_user,
    )


@router.post("/{sim_id}/duplicate")
def duplicate_simulation(
    sim_id: int,
    current_user: User = Depends(require_permission("run:simulation")),
    db: Session = Depends(get_db),
):
    orig = db.query(Simulation).filter(Simulation.id == sim_id).first()
    if not orig:
        raise HTTPException(status_code=404, detail="Simulation not found.")
    dup = Simulation(
        festival_id=orig.festival_id,
        sim_code=f"SIM-{uuid.uuid4().hex[:6].upper()}",
        name=f"{orig.name} (Copy)",
        mode=orig.mode,
        scenario_params_json=orig.scenario_params_json,
        comparison_json=orig.comparison_json,
        sample_allocations_json=orig.sample_allocations_json,
        contingency_readiness_score=orig.contingency_readiness_score,
        is_simulated_only=True,
        created_by=current_user.username,
    )
    db.add(dup)
    db.commit()
    db.refresh(dup)
    return {"id": dup.id, "sim_code": dup.sim_code, "name": dup.name, "is_simulated": True}


@router.post("/{sim_id}/promote")
def promote_simulation(
    sim_id: int,
    current_user: User = Depends(require_permission("write:crisis")),
    db: Session = Depends(get_db),
):
    return promote_simulation_to_recovery_proposal(db=db, sim_id=sim_id, actor=current_user)