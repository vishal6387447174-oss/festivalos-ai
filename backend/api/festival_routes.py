"""
Core Festival Operations API Routes covering Events, Venues, Volunteers, Equipment,
Budget/Expenses, Sponsors, Crowd/QR Check-in, Transport, Accessibility, Risks, EOC,
Notifications, Decision History, Audit Trail, and System Prompt Registry.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.permissions import role_has_permission
from auth.security import require_permission
from config import PROJECT_ROOT, settings
from constraints.constraint_builder import minutes_to_slots, slot_range_label
from database.session import get_db
from models.entities import (
    AccessibilityRequirement,
    AgentRun,
    Approval,
    Attendance,
    AuditLog,
    Event,
    EventDependency,
    Expense,
    Festival,
    Incident,
    MaintenanceRecord,
    Notification,
    RecoveryPlan,
    Registration,
    Resource,
    ResourceReservation,
    Risk,
    Sponsor,
    TransportRoute,
    User,
    Venue,
    Volunteer,
    VolunteerShift,
    VolunteerSkill,
)
from schemas.api_schemas import (
    EnvironmentUpdateRequest,
    EventCreateRequest,
    EventUpdateRequest,
    ExpenseCreateRequest,
    QRCheckInRequest,
    RegistrationCreateRequest,
)
from services.audit_service import record_audit_log
from services.finance_service import compute_financial_summary
from services.risk_service import evaluate_predictive_maintenance, refresh_operational_risks

router = APIRouter(prefix="/api", tags=["Festival Core Operations"])


@router.get("/festivals")
def list_festivals(_user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    rows = db.query(Festival).all()
    return [
        {
            "id": f.id, "code": f.code, "name": f.name, "tagline": f.tagline,
            "expected_attendees": f.expected_attendees,
            "schedule_version": f.current_schedule_version,
            "current_clock_slot": f.current_clock_slot,
            "weather_state": f.weather_state,
            "time_of_day": f.time_of_day,
            "status": f.status,
        }
        for f in rows
    ]


@router.patch("/festivals/{festival_id}/environment")
def update_festival_environment(
    festival_id: int,
    payload: EnvironmentUpdateRequest,
    current_user: User = Depends(require_permission("write:venues")),
    db: Session = Depends(get_db),
):
    fest = db.query(Festival).filter(Festival.id == festival_id).first()
    if not fest:
        raise HTTPException(status_code=404, detail="Festival not found.")
    if payload.weather_state is not None:
        fest.weather_state = payload.weather_state
    if payload.time_of_day is not None:
        fest.time_of_day = payload.time_of_day
    if payload.current_clock_slot is not None:
        fest.current_clock_slot = payload.current_clock_slot
    fest.last_synced_at = datetime.now(timezone.utc)
    refresh_operational_risks(db, festival_id)
    db.commit()
    return {"status": "updated", "weather_state": fest.weather_state, "time_of_day": fest.time_of_day, "current_clock_slot": fest.current_clock_slot}


@router.get("/events")
def list_events(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id.asc()).all()
    venues = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    sponsors = {s.id: s.name for s in db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all()}
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    ev_codes = {e.id: e.code for e in events}

    prereqs_of: dict = {}
    dependents_of: dict = {}
    for d in deps:
        prereqs_of.setdefault(d.dependent_event_id, []).append(ev_codes.get(d.prereq_event_id))
        dependents_of.setdefault(d.prereq_event_id, []).append(ev_codes.get(d.dependent_event_id))

    vols_per_ev: dict = {}
    for sh in shifts:
        vols_per_ev.setdefault(sh.event_id, []).append(sh.volunteer_id)

    items = []
    for e in events:
        v = venues.get(e.venue_id)
        dur_s = minutes_to_slots(e.duration_minutes)
        items.append({
            "id": e.id,
            "code": e.code,
            "name": e.name,
            "description": e.description,
            "category": e.category,
            "priority": e.priority,
            "expected_attendees": e.expected_attendees,
            "checked_in_count": e.checked_in_count,
            "required_venue_capacity": e.required_venue_capacity,
            "duration_minutes": e.duration_minutes,
            "setup_minutes": e.setup_minutes,
            "teardown_minutes": e.teardown_minutes,
            "preferred_start_slot": e.preferred_start_slot,
            "required_volunteers": e.required_volunteers,
            "assigned_volunteer_ids": vols_per_ev.get(e.id, []),
            "required_skills": json.loads(e.required_skills_json or "[]"),
            "required_equipment": json.loads(e.required_equipment_json or "{}"),
            "budget_allocation": e.budget_allocation,
            "organizer_name": e.organizer_name,
            "speaker_id": e.speaker_id,
            "speaker_name": e.speaker_name,
            "speaker_available": e.speaker_available,
            "speaker_strictly_required": e.speaker_strictly_required,
            "sponsor_name": sponsors.get(e.sponsor_id),
            "accessibility_requirements": json.loads(e.accessibility_requirements_json or "[]"),
            "status": e.status,
            "immutable_completed": e.status == "Completed",
            "venue_id": e.venue_id,
            "venue_name": v.name if v else "Unassigned",
            "venue_status": v.status if v else None,
            "start_slot": e.start_slot,
            "end_slot": e.end_slot,
            "occ_start_slot": e.occ_start_slot,
            "occ_end_slot": e.occ_end_slot,
            "time_label": slot_range_label(e.start_slot, dur_s) if e.start_slot is not None else "Unscheduled",
            "day": (e.start_slot // 28 + 1) if e.start_slot is not None else None,
            "prerequisites": prereqs_of.get(e.id, []),
            "dependents": dependents_of.get(e.id, []),
            "relocated_from_baseline": (e.baseline_venue_id is not None and e.venue_id is not None and e.venue_id != e.baseline_venue_id),
        })
    return {
        "events": items,
        "dependencies": [
            {"id": d.id, "prereq_id": d.prereq_event_id, "prereq_code": ev_codes.get(d.prereq_event_id), "dependent_id": d.dependent_event_id, "dependent_code": ev_codes.get(d.dependent_event_id)}
            for d in deps
        ],
    }


@router.post("/events", status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:events")),
    db: Session = Depends(get_db),
):
    if db.query(Event).filter(Event.festival_id == festival_id, Event.code == payload.code).first():
        raise HTTPException(status_code=409, detail=f"Event code {payload.code} already exists.")
    ev = Event(
        festival_id=festival_id,
        code=payload.code,
        name=payload.name,
        description=payload.description,
        category=payload.category,
        priority=payload.priority,
        expected_attendees=payload.expected_attendees,
        required_venue_capacity=payload.expected_attendees,
        duration_minutes=payload.duration_minutes,
        setup_minutes=payload.setup_minutes,
        teardown_minutes=payload.teardown_minutes,
        preferred_start_slot=payload.preferred_start_slot,
        preferred_venue_id=payload.preferred_venue_id,
        required_volunteers=payload.required_volunteers,
        required_skills_json=json.dumps(payload.required_skills),
        required_equipment_json=json.dumps(payload.required_equipment),
        budget_allocation=payload.budget_allocation,
        organizer_name=payload.organizer_name,
        speaker_name=payload.speaker_name,
        speaker_id=payload.speaker_id,
        accessibility_requirements_json=json.dumps(payload.accessibility_requirements),
        status="Planned",
        earliest_start_slot=13,
    )
    db.add(ev)
    db.flush()
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="EVENT_CREATED", module="events", target_type="event", target_id=ev.code,
        summary=f"Created event {ev.code}: {ev.name} (status=Planned; run CP-SAT Planner to allocate venue/volunteers).",
        festival_id=festival_id,
    )
    db.commit()
    db.refresh(ev)
    return {"id": ev.id, "code": ev.code, "name": ev.name, "status": ev.status}


@router.patch("/events/{event_id}")
def update_event(
    event_id: int,
    payload: EventUpdateRequest,
    current_user: User = Depends(require_permission("write:events")),
    db: Session = Depends(get_db),
):
    ev = db.query(Event).filter(Event.id == event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    if ev.status == "Completed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Completed event {ev.code} is immutable and cannot be modified or rescheduled.",
        )
    if payload.name is not None:
        ev.name = payload.name
    if payload.priority is not None:
        ev.priority = payload.priority
    if payload.expected_attendees is not None:
        ev.expected_attendees = payload.expected_attendees
        ev.required_venue_capacity = payload.expected_attendees
    if payload.budget_allocation is not None:
        ev.budget_allocation = payload.budget_allocation
    if payload.status is not None:
        ev.status = payload.status
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="EVENT_UPDATED", module="events", target_type="event", target_id=ev.code,
        summary=f"Updated event {ev.code}.", festival_id=ev.festival_id,
    )
    db.commit()
    return {"id": ev.id, "code": ev.code, "status": ev.status}


@router.get("/venues")
def list_venues(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).order_by(Venue.id.asc()).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    out = []
    for v in venues:
        assigned = [e for e in events if e.venue_id == v.id and e.status != "Cancelled"]
        acc = json.loads(v.accessibility_features_json or "[]")
        suitability = min(100, 55 + len(acc) * 7 + (8 if not v.is_outdoor else 0) + (6 if v.has_backup_power else 0))
        alternatives = [
            {"id": alt.id, "code": alt.code, "name": alt.name, "capacity": alt.capacity}
            for alt in venues
            if alt.id != v.id and alt.status == "open" and alt.capacity >= int(v.capacity * 0.75)
        ]
        out.append({
            "id": v.id, "code": v.code, "name": v.name, "venue_type": v.venue_type, "zone": v.zone,
            "capacity": v.capacity, "live_occupancy": v.live_occupancy,
            "occupancy_pct": round((v.live_occupancy / float(max(1, v.capacity))) * 100.0, 1),
            "is_outdoor": v.is_outdoor, "is_weatherproof": v.is_weatherproof, "status": v.status,
            "base_cost": v.base_cost, "facilities": json.loads(v.facilities_json or "[]"),
            "accessibility_features": acc, "has_backup_power": v.has_backup_power,
            "has_redundant_network": v.has_redundant_network, "maintenance_notes": v.maintenance_notes,
            "suitability_score": suitability, "assigned_event_count": len(assigned),
            "assigned_events": [{"code": e.code, "name": e.name, "status": e.status, "start_slot": e.start_slot} for e in assigned],
            "alternative_venues": alternatives[:3],
        })
    return out


@router.get("/volunteers")
def list_volunteers(
    festival_id: int = 1,
    current_user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    can_view_pii = role_has_permission(current_user.role_name, "view:pii")
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).order_by(Volunteer.id.asc()).all()
    skills = db.query(VolunteerSkill).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    events = {e.id: e.code for e in db.query(Event).filter(Event.festival_id == festival_id).all()}

    sk_map: dict = {}
    for sk in skills:
        sk_map.setdefault(sk.volunteer_id, []).append(sk.skill_name)

    sh_map: dict = {}
    for sh in shifts:
        sh_map.setdefault(sh.volunteer_id, []).append({
            "event_id": sh.event_id, "event_code": events.get(sh.event_id),
            "start_slot": sh.start_slot, "end_slot": sh.end_slot, "hours": round((sh.end_slot - sh.start_slot) * 0.5, 1),
        })

    items = []
    for w in vols:
        w_shifts = sh_map.get(w.id, [])
        tot_slots = sum(s["end_slot"] - s["start_slot"] for s in w_shifts)
        w_skills = sk_map.get(w.id, [])
        # Suggest skill-matched replacement if absent
        replacements = []
        if not w.is_available:
            for cand in vols:
                if cand.is_available and set(w_skills).issubset(set(sk_map.get(cand.id, []))):
                    replacements.append(cand.code)
                    if len(replacements) >= 3:
                        break
        items.append({
            "id": w.id, "code": w.code, "name": w.name, "department": w.department,
            "contact_display": w.personal_phone if can_view_pii else w.masked_contact,
            "pii_protected": not can_view_pii,
            "is_available": w.is_available, "status": w.status,
            "skills": w_skills,
            "assigned_shifts": w_shifts,
            "workload_hours": round(tot_slots * 0.5, 1),
            "max_rest_compliant_hours": round(w.max_total_slots * 0.5, 1),
            "replacement_suggestions": replacements,
        })
    return items

@router.patch("/volunteers/{vol_id}/toggle-availability")
def toggle_volunteer_availability(
    vol_id: int,
    current_user: User = Depends(require_permission("write:volunteers")),
    db: Session = Depends(get_db),
):
    w = db.query(Volunteer).filter(Volunteer.id == vol_id).first()
    if not w:
        raise HTTPException(status_code=404, detail="Volunteer not found.")
    w.is_available = not w.is_available
    w.status = "active" if w.is_available else "absent"
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="VOLUNTEER_AVAILABILITY_UPDATED", module="volunteers", target_type="volunteer",
        target_id=w.code, summary=f"Volunteer {w.code} availability set to {w.is_available}.",
        festival_id=w.festival_id,
    )
    db.commit()
    return {"id": w.id, "code": w.code, "is_available": w.is_available, "status": w.status}


@router.get("/resources")
def list_resources(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    alerts = evaluate_predictive_maintenance(db, festival_id)
    reservations = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()
    logs = db.query(MaintenanceRecord).order_by(MaintenanceRecord.id.desc()).limit(30).all()
    db.commit()

    res_cnt: dict = {}
    for rr in reservations:
        res_cnt[rr.resource_id] = res_cnt.get(rr.resource_id, 0) + 1

    for a in alerts:
        a["active_reservation_windows"] = res_cnt.get(a["resource_id"], 0)

    return {
        "inventory": alerts,
        "maintenance_records": [
            {
                "id": m.id, "resource_id": m.resource_id, "record_type": m.record_type,
                "severity": m.severity, "units_affected": m.units_affected,
                "description": m.description, "reported_by": m.reported_by,
                "status": m.status, "created_at": m.created_at.isoformat(),
            }
            for m in logs
        ],
    }


@router.post("/resources/{resource_id}/repair")
def repair_resource(
    resource_id: int,
    current_user: User = Depends(require_permission("write:resources")),
    db: Session = Depends(get_db),
):
    r = db.query(Resource).filter(Resource.id == resource_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Resource not found.")
    repaired = r.faulty_quantity
    r.available_quantity = r.total_quantity
    r.faulty_quantity = 0
    r.condition_score = min(100, max(90, r.condition_score + 20))
    r.maintenance_status = "healthy"
    db.add(MaintenanceRecord(
        resource_id=r.id, record_type="repair", severity="low",
        units_affected=repaired, description=f"Restored {repaired} faulted unit(s) to full service.",
        reported_by=current_user.username, status="closed",
    ))
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="RESOURCE_REPAIRED", module="equipment", target_type="resource",
        target_id=r.code, summary=f"Repaired {repaired} unit(s) of {r.name}.", festival_id=r.festival_id,
    )
    db.commit()
    return {"status": "repaired", "code": r.code, "available_quantity": r.available_quantity}


@router.get("/finance/summary")
def finance_summary(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    summary = compute_financial_summary(db, festival_id)
    expenses = db.query(Expense).filter(Expense.festival_id == festival_id).order_by(Expense.id.desc()).all()
    summary["expenses"] = [
        {
            "id": ex.id, "category": ex.category, "description": ex.description,
            "amount": ex.amount, "status": ex.expense_status,
            "approved_by": ex.approved_by, "created_at": ex.created_at.isoformat(),
        }
        for ex in expenses
    ]
    return summary


@router.post("/finance/expenses", status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: ExpenseCreateRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:budget")),
    db: Session = Depends(get_db),
):
    ex = Expense(
        festival_id=festival_id,
        event_id=payload.event_id,
        venue_id=payload.venue_id,
        category=payload.category,
        description=payload.description,
        amount=payload.amount,
        expense_status="pending_approval",
    )
    db.add(ex)
    db.flush()
    db.add(Approval(
        festival_id=festival_id,
        approval_code=f"APR-EXP-{uuid.uuid4().hex[:5].upper()}",
        entity_type="expense",
        entity_id=ex.id,
        title=f"Approve Expense INR {ex.amount:,}: {ex.description}",
        summary=f"Category: {ex.category} | Amount: INR {ex.amount:,}",
        requested_by=current_user.username,
        required_role="finance",
        schedule_version_expected=1,
        status="pending",
    ))
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="EXPENSE_LOGGED", module="budget", target_type="expense", target_id=str(ex.id),
        summary=f"Logged expense INR {ex.amount:,} ({ex.category}) pending finance approval.",
        festival_id=festival_id,
    )
    db.commit()
    return {"id": ex.id, "amount": ex.amount, "status": ex.expense_status}


@router.post("/finance/expenses/{expense_id}/approve")
def approve_expense(
    expense_id: int,
    current_user: User = Depends(require_permission("approve:expense")),
    db: Session = Depends(get_db),
):
    ex = db.query(Expense).filter(Expense.id == expense_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Expense not found.")
    ex.expense_status = "committed"
    ex.approved_by = current_user.username
    db.query(Approval).filter(Approval.entity_type == "expense", Approval.entity_id == ex.id).update(
        {"status": "approved", "decided_by": current_user.username, "decided_role": current_user.role_name},
        synchronize_session=False,
    )
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="EXPENSE_APPROVED", module="budget", target_type="expense", target_id=str(ex.id),
        summary=f"Approved expense INR {ex.amount:,}: {ex.description}.", festival_id=ex.festival_id,
    )
    db.commit()
    return {"id": ex.id, "status": ex.expense_status, "approved_by": ex.approved_by}


@router.get("/sponsors")
def list_sponsors(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    fin = compute_financial_summary(db, festival_id)
    rows = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).order_by(Sponsor.contribution_amount.desc()).all()
    return [
        {
            "id": s.id, "code": s.code, "name": s.name, "tier": s.tier,
            "contribution_amount": s.contribution_amount, "committed_amount": s.committed_amount,
            "deliverables": json.loads(s.deliverables_json or "[]"),
            "restrictions": json.loads(s.restrictions_json or "[]"),
            "associated_event_codes": json.loads(s.associated_event_codes_json or "[]"),
            "status": s.status, "dependency_risk_level": s.dependency_risk_level,
            "withdrawal_budget_after_inr": max(0, fin["remaining_budget"] - (s.contribution_amount if s.status == "active" else 0)),
        }
        for s in rows
    ]


@router.get("/crowd/intelligence")
def crowd_intelligence(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    regs_count = db.query(Registration).filter(Registration.festival_id == festival_id).count()
    att_count = db.query(Attendance).count()

    congested = []
    underutilized = [v for v in venues if v.status == "open" and v.live_occupancy < 0.45 * v.capacity]
    venue_metrics = []
    for v in venues:
        pct = round((v.live_occupancy / float(max(1, v.capacity))) * 100.0, 1)
        is_cong = v.status == "open" and pct >= 82.0
        if is_cong:
            alt_names = [u.name for u in underutilized if u.capacity >= int(v.capacity * 0.5)][:2]
            congested.append({
                "venue_code": v.code, "venue_name": v.name, "occupancy_pct": pct,
                "recommendation": f"Redirect overflow queues & lounge dwell toward {', '.join(alt_names) or 'Central Quad Plaza'}.",
            })
        venue_metrics.append({
            "id": v.id, "code": v.code, "name": v.name, "zone": v.zone, "status": v.status,
            "capacity": v.capacity, "live_occupancy": v.live_occupancy, "utilization_pct": pct,
            "overcapacity_warning": pct >= 90.0,
        })

    return {
        "data_source_disclosure": "Attendance combines QR-verified registration check-ins with synthetic demo cohort modeling (future IoT gate sensor adapter ready; no live hardware sensors claimed).",
        "expected_festival_attendance": 5000,
        "event_cumulative_checkins": sum(e.checked_in_count for e in events),
        "qr_demo_registrations": regs_count,
        "qr_demo_checked_in": att_count,
        "no_show_rate_pct": round(((regs_count - att_count) / float(max(1, regs_count))) * 100.0, 1),
        "venue_occupancy": venue_metrics,
        "congestion_alerts": congested,
    }


@router.get("/registrations")
def list_registrations(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    regs = db.query(Registration).filter(Registration.festival_id == festival_id).order_by(Registration.id.desc()).limit(60).all()
    ev_map = {e.id: f"{e.code} - {e.name}" for e in db.query(Event).filter(Event.festival_id == festival_id).all()}
    return [
        {
            "id": r.id, "attendee_code": r.attendee_code, "attendee_name": r.attendee_name,
            "college_org": r.college_org, "event_id": r.event_id, "event_label": ev_map.get(r.event_id),
            "qr_token": r.qr_token, "requires_accessibility": r.requires_accessibility,
            "is_synthetic_demo": r.is_synthetic_demo, "status": r.status,
        }
        for r in regs
    ]


@router.post("/registrations", status_code=status.HTTP_201_CREATED)
def register_attendee(
    payload: RegistrationCreateRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("write:checkin")),
    db: Session = Depends(get_db),
):
    ev = db.query(Event).filter(Event.id == payload.event_id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found.")
    qr_tok = f"AURA27-QR-{ev.code}-{uuid.uuid4().hex[:6].upper()}"
    reg = Registration(
        festival_id=festival_id,
        event_id=ev.id,
        attendee_code=f"ATT-{uuid.uuid4().hex[:5].upper()}",
        attendee_name=payload.attendee_name,
        college_org=payload.college_org,
        qr_token=qr_tok,
        requires_accessibility=payload.requires_accessibility,
        is_synthetic_demo=True,
        status="registered",
    )
    db.add(reg)
    db.commit()
    db.refresh(reg)
    return {"id": reg.id, "attendee_code": reg.attendee_code, "qr_token": reg.qr_token, "status": reg.status}


@router.post("/registrations/qr-checkin")
def qr_checkin(
    payload: QRCheckInRequest,
    current_user: User = Depends(require_permission("write:checkin")),
    db: Session = Depends(get_db),
):
    reg = db.query(Registration).filter(Registration.qr_token == payload.qr_token.strip()).first()
    if not reg:
        raise HTTPException(status_code=404, detail="QR token not recognized.")
    if reg.status == "checked_in":
        raise HTTPException(status_code=409, detail=f"Attendee {reg.attendee_code} already checked in.")
    ev = db.query(Event).filter(Event.id == reg.event_id).first()
    venue = db.query(Venue).filter(Venue.id == ev.venue_id).first() if (ev and ev.venue_id) else None
    if venue and venue.live_occupancy >= venue.capacity:
        raise HTTPException(status_code=409, detail=f"Venue {venue.name} has reached maximum safe capacity ({venue.capacity}).")

    reg.status = "checked_in"
    if ev:
        ev.checked_in_count += 1
    if venue:
        venue.live_occupancy = min(venue.capacity, venue.live_occupancy + 1)

    db.add(Attendance(
        registration_id=reg.id, event_id=reg.event_id,
        venue_id=venue.id if venue else None, check_in_method="qr_scan",
        verified_by=current_user.username,
    ))
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="QR_CHECKIN_VERIFIED", module="registration", target_type="registration",
        target_id=reg.attendee_code, summary=f"QR Check-in verified for {reg.attendee_name} ({ev.code if ev else ''}).",
    )
    db.commit()
    return {"status": "checked_in", "attendee_code": reg.attendee_code, "attendee_name": reg.attendee_name, "event_code": ev.code if ev else None}


@router.get("/transport")
def list_transport(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    rows = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id).all()
    return [
        {
            "id": r.id, "route_code": r.route_code, "name": r.name, "route_type": r.route_type,
            "capacity": r.capacity, "current_load": r.current_load,
            "load_pct": round((r.current_load / float(max(1, r.capacity))) * 100.0, 1),
            "pickup_points": json.loads(r.pickup_points_json or "[]"),
            "dropoff_points": json.loads(r.dropoff_points_json or "[]"),
            "waypoints_3d": json.loads(r.waypoints_3d_json or "[]"),
            "wheelchair_accessible": r.wheelchair_accessible,
            "congestion_level": r.congestion_level, "status": r.status,
        }
        for r in rows
    ]


@router.get("/accessibility")
def list_accessibility(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    reqs = db.query(AccessibilityRequirement).filter(AccessibilityRequirement.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    v_names = {v.id: v.name for v in venues}
    return {
        "infrastructure_audits": [
            {
                "id": a.id, "code": a.code, "scope_type": a.scope_type, "title": a.title,
                "venue_name": v_names.get(a.venue_id), "features": json.loads(a.features_json or "[]"),
                "assistance_volunteers_required": a.assistance_volunteers_required,
                "compliance_status": a.compliance_status, "notes": a.notes,
            }
            for a in reqs
        ],
        "event_mandates": [
            {
                "code": e.code, "name": e.name, "status": e.status,
                "venue_name": v_names.get(e.venue_id, "Unassigned"),
                "required_features": json.loads(e.accessibility_requirements_json or "[]"),
            }
            for e in events
        ],
    }


@router.get("/risks")
def list_risks(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    risks = refresh_operational_risks(db, festival_id)
    db.commit()
    return [
        {
            "id": r.id, "risk_code": r.risk_code, "category": r.category, "severity": r.severity,
            "title": r.title, "description": r.description,
            "affected_entities": json.loads(r.affected_entities_json or "[]"),
            "supporting_evidence": json.loads(r.supporting_evidence_json or "[]"),
            "mitigation_recommendation": r.mitigation_recommendation,
            "responsible_person": r.responsible_person, "detection_method": r.detection_method,
            "status": r.status,
        }
        for r in risks
    ]


@router.get("/eoc/overview")
def eoc_overview(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.desc()).all()
    return {
        "responder_disclaimer": "FESTIVALOS AI coordinates institutional logistics and checklists only — always dispatch certified Campus Emergency, Fire, and Paramedic Responders for life-safety events.",
        "emergency_contacts": [
            {"unit": "Campus Paramedic & Ambulance Trauma Unit", "ext": "Ext. 112 / +91-112-CAMPUS", "location": "Central Medical Post"},
            {"unit": "University Fire & Structural Safety Marshal", "ext": "Ext. 101", "location": "North Gate Command"},
            {"unit": "Campus Security & Perimeter Control", "ext": "Ext. 100", "location": "Main Control Room"},
            {"unit": "High-Voltage & Generator Grid Desk", "ext": "Ext. 204", "location": "Substation Alpha"},
        ],
        "incidents": [
            {
                "id": i.id, "code": i.code, "title": i.title, "incident_type": i.incident_type,
                "severity": i.severity, "status": i.status, "location_zone": i.location_zone,
                "response_team": i.response_team, "escalation_level": i.escalation_level,
                "checklist": json.loads(i.action_checklist_json or "[]"),
                "created_at": i.created_at.isoformat(),
                "resolved_at": i.resolved_at.isoformat() if i.resolved_at else None,
            }
            for i in incidents
        ],
    }


@router.post("/eoc/incidents/{incident_id}/escalate")
def escalate_eoc_incident(
    incident_id: int,
    current_user: User = Depends(require_permission("write:eoc")),
    db: Session = Depends(get_db),
):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found.")
    inc.escalation_level = min(4, inc.escalation_level + 1)
    record_audit_log(
        db=db, actor_username=current_user.username, actor_role=current_user.role_name,
        action="INCIDENT_ESCALATED", module="eoc", target_type="incident", target_id=inc.code,
        summary=f"Escalated {inc.code} to Tier {inc.escalation_level}.", festival_id=inc.festival_id,
    )
    db.commit()
    return {"id": inc.id, "code": inc.code, "escalation_level": inc.escalation_level}


@router.get("/notifications")
def list_notifications(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter(Notification.festival_id == festival_id).order_by(Notification.id.desc()).limit(50).all()
    return [
        {
            "id": n.id, "channel": n.channel, "category": n.category, "severity": n.severity,
            "recipient_group": n.recipient_group, "title": n.title, "message": n.message,
            "delivery_status": n.delivery_status, "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.post("/notifications/mark-all-read")
def mark_notifications_read(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    db.query(Notification).filter(Notification.festival_id == festival_id).update({"is_read": True}, synchronize_session=False)
    db.commit()
    return {"status": "ok"}


@router.get("/decisions/history")
def decision_history(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    approvals = db.query(Approval).filter(Approval.festival_id == festival_id).order_by(Approval.id.desc()).all()
    plans = db.query(RecoveryPlan).filter(RecoveryPlan.festival_id == festival_id).order_by(RecoveryPlan.id.desc()).all()
    ai_runs = db.query(AgentRun).filter(AgentRun.festival_id == festival_id, AgentRun.agent_id == "chief_operations_agent").order_by(AgentRun.id.desc()).limit(20).all()
    return {
        "approvals": [
            {
                "id": a.id, "approval_code": a.approval_code, "entity_type": a.entity_type,
                "entity_id": a.entity_id, "title": a.title, "summary": a.summary,
                "requested_by": a.requested_by, "required_role": a.required_role,
                "status": a.status, "decided_by": a.decided_by, "decided_role": a.decided_role,
                "decision_notes": a.decision_notes,
                "created_at": a.created_at.isoformat(),
                "decided_at": a.decided_at.isoformat() if a.decided_at else None,
            }
            for a in approvals
        ],
        "recovery_plans": [
            {
                "id": p.id, "plan_code": p.plan_code, "batch_code": p.batch_code,
                "strategy_code": p.strategy_code, "strategy_name": p.strategy_name,
                "solver_status": p.solver_status, "is_proven_optimal": p.is_proven_optimal,
                "events_preserved": p.events_preserved, "events_moved_venue": p.events_moved_venue,
                "events_cancelled": p.events_cancelled, "total_spend": p.total_spend,
                "remaining_budget": p.remaining_budget, "status": p.status,
                "created_at": p.created_at.isoformat(),
            }
            for p in plans
        ],
        "chief_ai_syntheses": [
            {
                "id": r.id, "run_code": r.orchestrator_run_code, "priority_level": r.priority_level,
                "recommendation": r.recommendation, "uncertainty_score": r.uncertainty_score,
                "inference_source": r.inference_source, "created_at": r.created_at.isoformat(),
            }
            for r in ai_runs
        ],
    }


@router.get("/audit-logs")
def list_audit_logs(festival_id: int = 1, _user: User = Depends(require_permission("read:all")), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).limit(100).all()
    return [
        {
            "id": l.id, "actor_username": l.actor_username, "actor_role": l.actor_role,
            "action": l.action, "module": l.module, "target_type": l.target_type,
            "target_id": l.target_id, "summary": l.summary, "status": l.status,
            "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]


@router.get("/system/settings")
def system_settings(_user: User = Depends(require_permission("read:all"))):
    prompt_file = PROJECT_ROOT / "prompt.md"
    prompt_text = prompt_file.read_text(encoding="utf-8") if prompt_file.exists() else ""
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "database_engine": "PostgreSQL" if "postgres" in settings.database_url else "SQLite (PostgreSQL-ready via DATABASE_URL)",
        "optimization_solver": "Google OR-Tools CP-SAT",
        "llm_provider_mode": settings.llm_provider,
        "llm_api_key_configured": bool(settings.llm_api_key),
        "email_adapter": settings.email_provider,
        "sms_adapter": settings.sms_provider,
        "sensor_adapter_status": "Disconnected (synthetic + QR check-in mode active; zero false real-time sensor claims)",
        "prompt_registry_present": prompt_file.exists(),
        "prompt_registry_preview": prompt_text[:2500],
    }