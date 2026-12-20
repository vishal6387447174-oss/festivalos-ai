"""
Scheduling Service bridging SQLAlchemy Relational Entities <-> Google OR-Tools CP-SAT Engine.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from constraints.constraint_builder import (
    EquipmentSpec,
    EventAllocationResult,
    EventSpec,
    OptimizationContext,
    OptimizationOutput,
    VenueSpec,
    VolunteerSpec,
    minutes_to_slots,
    slot_range_label,
)
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule
from validation.schedule_validator import validate_schedule

from models.entities import (
    ConstraintResult,
    Event,
    EventDependency,
    Festival,
    OptimizationRun,
    Resource,
    ResourceReservation,
    Schedule,
    ScheduleVersion,
    Venue,
    Volunteer,
    VolunteerShift,
    VolunteerSkill,
)
from services.finance_service import compute_financial_summary


def build_optimization_context_from_db(
    db: Session,
    festival_id: int = 1,
    allow_cancellations: bool = True,
    use_current_clock: bool = True,
) -> OptimizationContext:
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    venues_db = db.query(Venue).filter(Venue.festival_id == festival_id).order_by(Venue.id).all()
    vols_db = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).order_by(Volunteer.id).all()
    skills_db = db.query(VolunteerSkill).all()
    shifts_db = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    res_db = db.query(Resource).filter(Resource.festival_id == festival_id).order_by(Resource.id).all()
    events_db = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id).all()
    deps_db = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    fin = compute_financial_summary(db, festival_id)

    skills_by_vol: Dict[int, List[str]] = {}
    for sk in skills_db:
        skills_by_vol.setdefault(sk.volunteer_id, []).append(sk.skill_name)

    shifts_by_event: Dict[int, List[int]] = {}
    for sh in shifts_db:
        shifts_by_event.setdefault(sh.event_id, []).append(sh.volunteer_id)

    venues = [
        VenueSpec(
            id=v.id,
            code=v.code,
            name=v.name,
            capacity=v.capacity,
            is_outdoor=v.is_outdoor,
            is_weatherproof=v.is_weatherproof,
            status=v.status,
            base_cost=v.base_cost,
            zone=v.zone,
            accessibility_features=json.loads(v.accessibility_features_json or "[]"),
            has_backup_power=v.has_backup_power,
            has_redundant_network=v.has_redundant_network,
            blackout_intervals=[tuple(x) for x in json.loads(v.blackout_intervals_json or "[]")],
        )
        for v in venues_db
    ]

    volunteers = [
        VolunteerSpec(
            id=w.id,
            code=w.code,
            name=w.name,
            skills=skills_by_vol.get(w.id, []),
            is_available=w.is_available,
            max_total_slots=w.max_total_slots,
            unavailable_intervals=[tuple(x) for x in json.loads(w.unavailable_intervals_json or "[]")],
        )
        for w in vols_db
    ]

    equipment = [
        EquipmentSpec(
            id=r.id,
            code=r.code,
            name=r.name,
            category=r.category,
            total_quantity=r.total_quantity,
            available_quantity=r.available_quantity,
        )
        for r in res_db
    ]

    events: List[EventSpec] = []
    for e in events_db:
        req_eq_raw = json.loads(e.required_equipment_json or "{}")
        req_eq = {int(k): int(val) for k, val in req_eq_raw.items() if int(val) > 0}
        base_vid = e.venue_id if e.venue_id is not None else e.baseline_venue_id
        base_slot = e.start_slot if e.start_slot is not None else e.baseline_start_slot
        events.append(
            EventSpec(
                id=e.id,
                code=e.code,
                name=e.name,
                category=e.category,
                priority=e.priority,
                expected_attendees=e.expected_attendees,
                required_venue_capacity=e.required_venue_capacity,
                duration_minutes=e.duration_minutes,
                setup_minutes=e.setup_minutes,
                teardown_minutes=e.teardown_minutes,
                preferred_start_slot=e.preferred_start_slot,
                preferred_venue_id=e.preferred_venue_id,
                required_volunteers=e.required_volunteers,
                required_skills=json.loads(e.required_skills_json or "[]"),
                required_equipment=req_eq,
                budget_allocation=e.budget_allocation,
                speaker_id=e.speaker_id,
                speaker_available=e.speaker_available,
                speaker_strictly_required=e.speaker_strictly_required,
                accessibility_requirements=json.loads(e.accessibility_requirements_json or "[]"),
                requires_network=e.requires_network,
                requires_heavy_power=e.requires_heavy_power,
                status=e.status,
                baseline_venue_id=base_vid,
                baseline_start_slot=base_slot,
                locked_volunteer_ids=shifts_by_event.get(e.id, []),
                earliest_start_slot=e.earliest_start_slot,
            )
        )

    deps = [(d.prereq_event_id, d.dependent_event_id) for d in deps_db]
    severe_weather = bool(festival and festival.weather_state == "severe_storm")
    power_zones = json.loads(festival.power_outage_zones_json or "[]") if festival else []
    net_zones = json.loads(festival.internet_outage_zones_json or "[]") if festival else []
    clock_slot = (festival.current_clock_slot if (festival and use_current_clock) else 0)

    return OptimizationContext(
        events=events,
        venues=venues,
        volunteers=volunteers,
        equipment=equipment,
        dependencies=deps,
        available_budget=fin["remaining_budget"],
        severe_weather=severe_weather,
        power_outage_zones=power_zones,
        internet_outage_zones=net_zones,
        current_clock_slot=clock_slot,
        allow_cancellations=allow_cancellations,
    )


def persist_optimization_run(
    db: Session,
    festival_id: int,
    trigger_type: str,
    out: OptimizationOutput,
) -> OptimizationRun:
    run_row = OptimizationRun(
        festival_id=festival_id,
        run_code=f"OPT-{uuid.uuid4().hex[:8].upper()}",
        trigger_type=trigger_type,
        strategy_code=out.strategy_code,
        solver_status=out.solver_status,
        is_proven_optimal=out.is_proven_optimal,
        objective_value=out.objective_value,
        runtime_ms=out.runtime_ms,
        scheduled_count=out.scheduled_count,
        cancelled_count=out.cancelled_count,
        total_spend=out.total_spend,
        all_constraints_valid=out.all_constraints_valid,
        infeasibility_reasons_json=json.dumps(out.infeasibility_reasons),
    )
    db.add(run_row)
    db.flush()

    for chk in out.constraint_checks:
        db.add(
            ConstraintResult(
                optimization_run_id=run_row.id,
                constraint_code=chk.constraint_code,
                constraint_name=chk.constraint_name,
                passed=chk.passed,
                checked_count=chk.checked_count,
                violations_json=json.dumps(chk.violations),
            )
        )
    db.flush()
    return run_row


def serialize_current_schedule_snapshot(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id).all()
    venues = {v.id: v.name for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    return {
        "events": [
            {
                "id": e.id,
                "code": e.code,
                "name": e.name,
                "status": e.status,
                "venue_id": e.venue_id,
                "venue_name": venues.get(e.venue_id),
                "start_slot": e.start_slot,
                "end_slot": e.end_slot,
                "time_label": slot_range_label(e.start_slot, e.end_slot - e.start_slot)
                if (e.start_slot is not None and e.end_slot is not None)
                else None,
            }
            for e in events
        ]
    }


def apply_allocations_in_transaction(
    db: Session,
    festival_id: int,
    allocations_dicts: List[Dict[str, Any]],
    version_label: str,
    trigger_source: str,
    actor_username: str,
    recovery_plan_id: Optional[int] = None,
    set_as_baseline: bool = False,
) -> ScheduleVersion:
    """
    Atomically applies validated schedule allocations inside the active DB transaction.
    Strictly enforces Completed-event immutability (HC-12) before mutating any row.
    """
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events_by_id = {
        e.id: e for e in db.query(Event).filter(Event.festival_id == festival_id).all()
    }

    # Verify Completed-event immutability invariant before touching anything
    for a in allocations_dicts:
        ev = events_by_id.get(int(a["event_id"]))
        if ev is None:
            raise ValueError(f"Unknown event_id {a['event_id']} in proposed allocation.")
        if ev.status == "Completed":
            if not a.get("scheduled") or a.get("venue_id") != ev.venue_id or a.get("start_slot") != ev.start_slot:
                raise RuntimeError(
                    f"Hard-Constraint HC-12 Violation: Attempted to modify Completed event {ev.code}."
                )

    # Clear upcoming shifts & resource reservations for non-completed events, then rebuild cleanly
    non_completed_ids = [e.id for e in events_by_id.values() if e.status != "Completed"]
    if non_completed_ids:
        db.query(VolunteerShift).filter(
            VolunteerShift.festival_id == festival_id,
            VolunteerShift.event_id.in_(non_completed_ids),
        ).delete(synchronize_session=False)
        db.query(ResourceReservation).filter(
            ResourceReservation.festival_id == festival_id,
            ResourceReservation.event_id.in_(non_completed_ids),
        ).delete(synchronize_session=False)

    for a in allocations_dicts:
        ev = events_by_id[int(a["event_id"])]
        if ev.status == "Completed":
            continue

        if not a.get("scheduled"):
            ev.status = "Cancelled"
            ev.venue_id = None
            ev.start_slot = None
            ev.end_slot = None
            ev.occ_start_slot = None
            ev.occ_end_slot = None
            continue

        ev.venue_id = int(a["venue_id"])
        ev.start_slot = int(a["start_slot"])
        ev.end_slot = int(a["end_slot"])
        ev.occ_start_slot = int(a["occ_start_slot"])
        ev.occ_end_slot = int(a["occ_end_slot"])
        ev.status = a.get("status_after", "Scheduled")

        if set_as_baseline:
            ev.baseline_venue_id = ev.venue_id
            ev.baseline_start_slot = ev.start_slot

        for vol_id in a.get("assigned_volunteer_ids", []):
            db.add(
                VolunteerShift(
                    festival_id=festival_id,
                    volunteer_id=int(vol_id),
                    event_id=ev.id,
                    venue_id=ev.venue_id,
                    start_slot=ev.occ_start_slot,
                    end_slot=ev.occ_end_slot,
                    attendance_status="assigned",
                )
            )

        for eq_id_str, qty in (a.get("assigned_equipment") or {}).items():
            q_int = int(qty)
            if q_int > 0:
                db.add(
                    ResourceReservation(
                        festival_id=festival_id,
                        resource_id=int(eq_id_str),
                        event_id=ev.id,
                        quantity=q_int,
                        start_slot=ev.occ_start_slot,
                        end_slot=ev.occ_end_slot,
                        status="reserved",
                    )
                )

    # Update live venue occupancy telemetry proportionally for active/upcoming window
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    clock = festival.current_clock_slot if festival else 12
    for v in venues:
        if v.status != "open":
            v.live_occupancy = 0
            continue
        active_here = [
            e for e in events_by_id.values()
            if e.venue_id == v.id and e.status in ("Scheduled", "Active", "Delayed")
            and e.occ_start_slot is not None and e.occ_end_slot is not None
            and e.occ_start_slot <= clock + 4 and e.occ_end_slot >= clock
        ]
        if active_here:
            v.live_occupancy = min(v.capacity, max(e.checked_in_count or int(e.expected_attendees * 0.76) for e in active_here))
        else:
            # Ambient campus dwell occupancy on open halls
            v.live_occupancy = int(v.capacity * 0.14)

    sched = db.query(Schedule).filter(Schedule.festival_id == festival_id).first()
    if sched is None:
        sched = Schedule(festival_id=festival_id, active_version_number=1)
        db.add(sched)
        db.flush()
        next_ver = 1
    else:
        existing_vers = db.query(ScheduleVersion).filter(ScheduleVersion.schedule_id == sched.id).count()
        next_ver = existing_vers + 1
        sched.active_version_number = next_ver

    if festival:
        festival.current_schedule_version = next_ver

    db.flush()
    snap = serialize_current_schedule_snapshot(db, festival_id)
    ver_row = ScheduleVersion(
        schedule_id=sched.id,
        version_number=next_ver,
        label=version_label,
        trigger_source=trigger_source,
        recovery_plan_id=recovery_plan_id,
        snapshot_json=json.dumps(snap),
        created_by=actor_username,
    )
    db.add(ver_row)
    db.flush()
    return ver_row


def detect_live_schedule_conflicts(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    """Validate the current live schedule in DB against all 12 hard constraints."""
    ctx = build_optimization_context_from_db(db, festival_id=festival_id, allow_cancellations=True, use_current_clock=False)
    events_db = {e.id: e for e in db.query(Event).filter(Event.festival_id == festival_id).all()}
    venues_db = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    shifts_db = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    res_db = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()

    vols_by_ev: Dict[int, List[int]] = {}
    for sh in shifts_db:
        vols_by_ev.setdefault(sh.event_id, []).append(sh.volunteer_id)
    eq_by_ev: Dict[int, Dict[int, int]] = {}
    for rr in res_db:
        eq_by_ev.setdefault(rr.event_id, {})[rr.resource_id] = rr.quantity

    live_allocs: List[EventAllocationResult] = []
    for e_spec in ctx.events:
        ev = events_db[e_spec.id]
        is_sched = ev.status not in ("Cancelled", "Draft") and ev.venue_id is not None and ev.start_slot is not None
        v_obj = venues_db.get(ev.venue_id) if ev.venue_id else None
        dur_s = minutes_to_slots(ev.duration_minutes)
        direct_cost = (ev.budget_allocation + (v_obj.base_cost if v_obj else 0)) if (is_sched and ev.status != "Completed") else 0
        live_allocs.append(
            EventAllocationResult(
                event_id=ev.id,
                event_code=ev.code,
                event_name=ev.name,
                scheduled=is_sched,
                status_after=ev.status,
                venue_id=ev.venue_id,
                venue_name=v_obj.name if v_obj else None,
                start_slot=ev.start_slot,
                end_slot=ev.end_slot,
                occ_start_slot=ev.occ_start_slot,
                occ_end_slot=ev.occ_end_slot,
                time_label=slot_range_label(ev.start_slot, dur_s) if ev.start_slot is not None else None,
                assigned_volunteer_ids=vols_by_ev.get(ev.id, []),
                assigned_equipment=eq_by_ev.get(ev.id, {}),
                direct_cost=direct_cost,
                relocation_penalty_cost=0,
                was_completed_locked=(ev.status == "Completed"),
            )
        )

    all_ok, checks = validate_schedule(live_allocs, ctx)
    violations_flat = [
        {"constraint_code": c.constraint_code, "constraint_name": c.constraint_name, "violation": v}
        for c in checks
        for v in c.violations
    ]
    return {
        "all_constraints_valid": all_ok,
        "violation_count": len(violations_flat),
        "violations": violations_flat,
        "constraint_checks": [asdict(c) for c in checks],
    }