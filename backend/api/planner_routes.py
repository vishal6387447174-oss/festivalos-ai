"""
Focused Festival Planner & Sequential Disruption Pipeline API.
Exposes the Starting Plan, Ordered Sequential Updates, All 3 Branches of the Exact Demo Case
(120 vs 220 seats & INR 3.5L), Custom JSON Dataset Import/Export, Multi-Update Trace Export,
Event Input Management (respecting Completed Event immutability), and the 100-Point Case Score.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.seed import reset_festival_to_baseline
from database.session import get_db
from models.entities import Event, EventDependency, ResourceReservation, VolunteerShift
from services.import_service import export_input_dataset, import_custom_dataset
from services.pipeline_service import (
    apply_pipeline_update,
    build_planner_state,
    ensure_replay_continuity,
    run_demo_case,
    run_ordered_updates_sequence,
)

router = APIRouter(prefix="/api/planner", tags=["Festival Planner & Sequential Pipeline"])


class PipelineUpdateRequest(BaseModel):
    update_type: str = Field(
        pattern="^(speaker_cancellation|venue_closures|sponsor_withdrawal|budget_drop|demo_case|volunteer_absence|reoptimize)$"
    )
    parameters: Dict[str, Any] = Field(default_factory=dict)
    prior_updates: List[Dict[str, Any]] = Field(default_factory=list)


class DemoCaseRequest(BaseModel):
    branch: str = Field(default="room_220", pattern="^(room_220|shift_slot|cancel)$")


class PlannerEventCreateRequest(BaseModel):
    code: str = Field(min_length=3, max_length=32)
    name: str = Field(min_length=3, max_length=160)
    category: str = "Workshop"
    priority: int = Field(default=3, ge=1, le=5)
    expected_attendees: int = Field(default=180, ge=10, le=5000)
    duration_minutes: int = Field(default=90, ge=30, le=240)
    required_volunteers: int = Field(default=2, ge=1, le=10)
    required_skills: List[str] = Field(default_factory=lambda: ["Tech Support"])
    budget_allocation: int = Field(default=7000, ge=0, le=200000)
    preferred_venue_id: Optional[int] = None
    preferred_start_slot: Optional[int] = Field(default=24, ge=13, le=80)
    speaker_name: Optional[str] = None
    prior_updates: List[Dict[str, Any]] = Field(default_factory=list)


class PlannerEventUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=160)
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    expected_attendees: Optional[int] = Field(default=None, ge=10, le=5000)
    budget_allocation: Optional[int] = Field(default=None, ge=0, le=200000)
    required_volunteers: Optional[int] = Field(default=None, ge=1, le=10)


@router.get("/state")
def get_planner_state(festival_id: int = 1, db: Session = Depends(get_db)):
    return build_planner_state(db, festival_id=festival_id)


@router.get("/score")
def get_case_score(festival_id: int = 1, db: Session = Depends(get_db)):
    state = build_planner_state(db, festival_id=festival_id)
    return state["case_score"]


@router.get("/input-dataset")
def get_input_dataset(festival_id: int = 1, db: Session = Depends(get_db)):
    return export_input_dataset(db, festival_id=festival_id)


@router.post("/import")
def import_festival_dataset(payload: Dict[str, Any] = Body(...), db: Session = Depends(get_db)):
    try:
        return import_custom_dataset(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Dataset import failed: {exc}") from exc


@router.get("/export-all-updates")
def export_all_updates_bundle(festival_id: int = 1, db: Session = Depends(get_db)):
    state = build_planner_state(db, festival_id=festival_id)
    steps = state.get("pipeline_steps", [])
    return {
        "festival": state.get("festival"),
        "total_versions": len(steps),
        "updates_trace": [
            {
                "version": st.get("version"),
                "label": st.get("label"),
                "update_applied": st.get("update_applied"),
                "solver": st.get("solver"),
                "financials": st.get("financials"),
                "unassigned_volunteers": (st.get("workforce_summary") or {}).get("unassigned_volunteers", []),
                "revised_schedule": st.get("schedule", []),
                "change_log": st.get("change_log", []),
                "case_score": st.get("case_score"),
            }
            for st in steps
        ],
    }


@router.post("/reset")
def reset_starting_plan(db: Session = Depends(get_db)):
    reset_festival_to_baseline(db)
    return build_planner_state(db, festival_id=1)


@router.post("/updates/apply")
def apply_single_update(payload: PipelineUpdateRequest, festival_id: int = 1, db: Session = Depends(get_db)):
    if payload.prior_updates:
        ensure_replay_continuity(db, payload.prior_updates, festival_id=festival_id)
    step_out = apply_pipeline_update(
        db=db,
        update_type=payload.update_type,
        parameters=payload.parameters,
        festival_id=festival_id,
    )
    return {
        "step_output": step_out,
        "state": build_planner_state(db, festival_id=festival_id),
    }


@router.post("/updates/run-ordered-sequence")
def execute_ordered_sequence(festival_id: int = 1, db: Session = Depends(get_db)):
    return run_ordered_updates_sequence(db=db, festival_id=festival_id)


@router.post("/demo-case")
def execute_demo_case(
    branch: str = Query(default="room_220", pattern="^(room_220|shift_slot|cancel)$"),
    payload: Optional[DemoCaseRequest] = Body(default=None),
    festival_id: int = 1,
    db: Session = Depends(get_db),
):
    effective_branch = payload.branch if payload is not None else branch
    return run_demo_case(db=db, branch=effective_branch, festival_id=festival_id)


@router.post("/events", status_code=status.HTTP_201_CREATED)
def add_event_and_replan(payload: PlannerEventCreateRequest, festival_id: int = 1, db: Session = Depends(get_db)):
    if payload.prior_updates:
        ensure_replay_continuity(db, payload.prior_updates, festival_id=festival_id)
    code_up = payload.code.strip().upper()
    if db.query(Event).filter(Event.festival_id == festival_id, Event.code == code_up).first():
        raise HTTPException(status_code=409, detail=f"Event ID {code_up} already exists.")
    ev = Event(
        festival_id=festival_id,
        code=code_up,
        name=payload.name.strip(),
        description=f"{payload.category} session ({payload.expected_attendees} attendees).",
        category=payload.category,
        priority=payload.priority,
        expected_attendees=payload.expected_attendees,
        required_venue_capacity=payload.expected_attendees,
        duration_minutes=payload.duration_minutes,
        setup_minutes=30,
        teardown_minutes=30,
        preferred_start_slot=payload.preferred_start_slot,
        preferred_venue_id=payload.preferred_venue_id,
        required_volunteers=payload.required_volunteers,
        required_skills_json=json.dumps(payload.required_skills),
        required_equipment_json=json.dumps({}),
        budget_allocation=payload.budget_allocation,
        organizer_name="Operations Team",
        speaker_name=payload.speaker_name,
        accessibility_requirements_json=json.dumps(["wheelchair_access"]),
        status="Planned",
        earliest_start_slot=13,
    )
    db.add(ev)
    db.flush()
    step_out = apply_pipeline_update(db, "reoptimize", {}, festival_id=festival_id)
    return {"created_event_id": ev.code, "step_output": step_out, "state": build_planner_state(db, festival_id)}


@router.patch("/events/{event_id}")
def edit_event_and_replan(event_id: int, payload: PlannerEventUpdateRequest, db: Session = Depends(get_db)):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if ev.status == "Completed":
        raise HTTPException(status_code=409, detail=f"Completed event {ev.code} is fixed and cannot be altered.")
    if payload.name is not None:
        ev.name = payload.name.strip()
    if payload.priority is not None:
        ev.priority = payload.priority
    if payload.expected_attendees is not None:
        ev.expected_attendees = payload.expected_attendees
        ev.required_venue_capacity = payload.expected_attendees
    if payload.budget_allocation is not None:
        ev.budget_allocation = payload.budget_allocation
    if payload.required_volunteers is not None:
        ev.required_volunteers = payload.required_volunteers
    db.flush()
    step_out = apply_pipeline_update(db, "reoptimize", {}, festival_id=ev.festival_id)
    return {"updated_event_id": ev.code, "step_output": step_out, "state": build_planner_state(db, ev.festival_id)}


@router.delete("/events/{event_id}")
def remove_event_and_replan(event_id: int, db: Session = Depends(get_db)):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if ev.status == "Completed":
        raise HTTPException(status_code=409, detail=f"Completed event {ev.code} is fixed and cannot be removed.")
    fid = ev.festival_id
    db.query(VolunteerShift).filter(VolunteerShift.event_id == ev.id).delete(synchronize_session=False)
    db.query(ResourceReservation).filter(ResourceReservation.event_id == ev.id).delete(synchronize_session=False)
    db.query(EventDependency).filter(
        (EventDependency.prereq_event_id == ev.id) | (EventDependency.dependent_event_id == ev.id)
    ).delete(synchronize_session=False)
    db.delete(ev)
    db.flush()
    step_out = apply_pipeline_update(db, "reoptimize", {}, festival_id=fid)
    return {"deleted_id": event_id, "step_output": step_out, "state": build_planner_state(db, fid)}
