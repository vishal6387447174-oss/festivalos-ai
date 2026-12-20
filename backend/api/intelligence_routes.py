"""
Intelligence, Explainability, Crisis Impact Graph, Festival Health Score,
Early Warnings & Internal Hackathon Evaluation API Routes (P-002).
"""
from __future__ import annotations

from typing import Dict, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from auth.security import require_permission
from database.session import get_db
from models.entities import User
from services.early_warning_service import detect_early_warnings
from services.evaluation_service import compute_evaluation_scorecard
from services.explainability_service import build_explainable_briefing
from services.health_service import compute_festival_health
from services.impact_graph_service import build_crisis_impact_graph

router = APIRouter(prefix="/api/intelligence", tags=["Explainable AI, Health, Early Warnings & Evaluation"])


class HealthWeightsRequest(BaseModel):
    weights: Optional[Dict[str, float]] = None


@router.get("/health-score")
def get_festival_health(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return compute_festival_health(db, festival_id=festival_id)


@router.post("/health-score/recalculate")
def recalculate_festival_health(
    payload: HealthWeightsRequest,
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    res = compute_festival_health(
        db, festival_id=festival_id, weights_override=payload.weights, record_snapshot=True, trigger="manual_weights"
    )
    db.commit()
    return res


@router.get("/early-warnings")
def get_early_warnings(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return detect_early_warnings(db, festival_id=festival_id)


@router.get("/impact-graph")
def get_impact_graph(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return build_crisis_impact_graph(db, festival_id=festival_id)


@router.get("/explainable-ai")
def get_explainable_ai(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return build_explainable_briefing(db, festival_id=festival_id)


@router.get("/evaluation")
def get_evaluation_scorecard(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    return compute_evaluation_scorecard(db, festival_id=festival_id)