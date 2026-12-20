"""
Executive Command Center (Section 5), Global Search, and Offline Resilience (Section 27) Routes.
All metrics are computed strictly from live SQLAlchemy records.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from auth.security import require_permission
from constraints.constraint_builder import slot_range_label, minutes_to_slots
from database.session import get_db
from models.entities import (
    AgentRun,
    Approval,
    Attendance,
    AuditLog,
    Event,
    Festival,
    Incident,
    Registration,
    Resource,
    Risk,
    Sponsor,
    User,
    Venue,
    Volunteer,
    VolunteerShift,
)
from schemas.api_schemas import OfflineSyncCheckRequest
from services.finance_service import compute_financial_summary
from services.health_service import compute_festival_health
from services.early_warning_service import detect_early_warnings

router = APIRouter(prefix="/api", tags=["Executive Command & Offline Resilience"])


@router.get("/dashboard/executive")
def executive_dashboard(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    events = db.query(Event).filter(Event.festival_id == festival_id).all()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.desc()).all()
    approvals = db.query(Approval).filter(Approval.festival_id == festival_id).order_by(Approval.id.desc()).all()
    risks = db.query(Risk).filter(Risk.festival_id == festival_id).all()
    agent_runs = db.query(AgentRun).filter(AgentRun.festival_id == festival_id).order_by(AgentRun.id.desc()).limit(8).all()
    audits = db.query(AuditLog).filter(AuditLog.festival_id == festival_id).order_by(AuditLog.id.desc()).limit(12).all()
    fin = compute_financial_summary(db, festival_id)

    closed_venue_ids = {v.id for v in venues if v.status != "open"}
    completed_cnt = sum(1 for e in events if e.status == "Completed")
    delayed_cnt = sum(1 for e in events if e.status == "Delayed")
    cancelled_cnt = sum(1 for e in events if e.status == "Cancelled")
    upcoming_cnt = sum(1 for e in events if e.status in ("Scheduled", "Active", "Planned"))
    at_risk_cnt = sum(
        1 for e in events
        if e.status not in ("Completed", "Cancelled")
        and (
            e.venue_id in closed_venue_ids
            or (not e.speaker_available and e.speaker_strictly_required)
            or (festival and festival.weather_state == "severe_storm" and e.venue_id in {v.id for v in venues if v.is_outdoor and not v.is_weatherproof})
        )
    )

    avail_vols = sum(1 for w in vols if w.is_available)
    open_venues = [v for v in venues if v.status == "open"]
    venue_util_pct = round(
        (sum(v.live_occupancy for v in open_venues) / float(max(1, sum(v.capacity for v in open_venues)))) * 100.0, 1
    )

    tot_equip = sum(r.total_quantity for r in resources)
    avail_equip = sum(r.available_quantity for r in resources)
    equip_avail_pct = round((avail_equip / float(max(1, tot_equip))) * 100.0, 1)

    open_incidents = [i for i in incidents if i.status in ("open", "mitigating")]
    pending_approvals = [a for a in approvals if a.status == "pending"]

    health_report = compute_festival_health(db, festival_id=festival_id)
    health = health_report["overall_score"]
    early_warnings = detect_early_warnings(db, festival_id=festival_id)

    # Charts
    completion_chart = [
        {"name": "Completed", "value": completed_cnt, "fill": "#10b981"},
        {"name": "Scheduled", "value": upcoming_cnt, "fill": "#3b82f6"},
        {"name": "Delayed", "value": delayed_cnt, "fill": "#f59e0b"},
        {"name": "At-Risk", "value": at_risk_cnt, "fill": "#f97316"},
        {"name": "Cancelled", "value": cancelled_cnt, "fill": "#ef4444"},
    ]

    budget_chart = [
        {"name": "Pre-Fest Sunk", "amount": fin["actual_expenditure"]},
        {"name": "Upcoming Events", "amount": fin["event_wise_remaining_cost"]},
        {"name": "Venue Allocations", "amount": fin["venue_wise_remaining_cost"]},
        {"name": "Free Headroom", "amount": max(0, fin["free_unallocated_balance"])},
    ]

    shifts_by_dept: dict = {}
    vol_dept = {w.id: w.department for w in vols}
    for sh in shifts:
        d = vol_dept.get(sh.volunteer_id, "General")
        shifts_by_dept[d] = shifts_by_dept.get(d, 0) + 1
    volunteer_chart = [{"department": k, "shifts": v} for k, v in shifts_by_dept.items()]

    venue_chart = [
        {
            "code": v.code,
            "name": v.name.split(" ")[0] + " " + v.name.split(" ")[-1],
            "capacity": v.capacity,
            "occupancy": v.live_occupancy,
            "status": v.status,
            "utilization_pct": round((v.live_occupancy / float(max(1, v.capacity))) * 100.0, 1),
        }
        for v in venues
    ]

    sev_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for inc in incidents:
        sev_counts[inc.severity] = sev_counts.get(inc.severity, 0) + 1
    incident_chart = [{"severity": k.upper(), "count": v} for k, v in sev_counts.items()]

    return {
        "festival": {
            "id": festival.id,
            "code": festival.code,
            "name": festival.name,
            "tagline": festival.tagline,
            "schedule_version": festival.current_schedule_version,
            "current_clock_slot": festival.current_clock_slot,
            "weather_state": festival.weather_state,
            "time_of_day": festival.time_of_day,
            "last_synced_at": festival.last_synced_at.isoformat(),
        },
        "operational_health_score": health,
        "health_breakdown": health_report,
        "early_warnings_summary": early_warnings,
        "kpis": {
            "total_events": len(events),
            "completed_events": completed_cnt,
            "upcoming_events": upcoming_cnt,
            "delayed_events": delayed_cnt,
            "cancelled_events": cancelled_cnt,
            "at_risk_events": at_risk_cnt,
            "total_attendees": festival.expected_attendees,
            "checked_in_attendees": sum(e.checked_in_count for e in events),
            "volunteer_available": avail_vols,
            "volunteer_total": len(vols),
            "venue_utilization_pct": venue_util_pct,
            "open_venues": len(open_venues),
            "total_venues": len(venues),
            "budget_utilization_pct": fin["budget_utilization_pct"],
            "remaining_budget_inr": fin["remaining_budget"],
            "planned_remaining_spend_inr": fin["planned_remaining_spend"],
            "free_balance_inr": fin["free_unallocated_balance"],
            "equipment_availability_pct": equip_avail_pct,
            "equipment_available_units": avail_equip,
            "equipment_total_units": tot_equip,
            "open_incidents": len(open_incidents),
            "pending_approvals": len(pending_approvals),
        },
        "charts": {
            "event_completion": completion_chart,
            "budget_distribution": budget_chart,
            "volunteer_utilization": volunteer_chart,
            "venue_occupancy": venue_chart,
            "incident_severity": incident_chart,
        },
        "risk_heatmap": [
            {"code": r.risk_code, "category": r.category, "severity": r.severity, "title": r.title, "owner": r.responsible_person}
            for r in risks
        ],
        "ai_recommendations": [
            {
                "id": ar.id,
                "agent_name": ar.agent_name,
                "priority_level": ar.priority_level,
                "recommendation": ar.recommendation,
                "uncertainty_score": ar.uncertainty_score,
                "created_at": ar.created_at.isoformat(),
            }
            for ar in agent_runs
        ],
        "live_activity_timeline": [
            {
                "id": a.id,
                "actor": a.actor_username,
                "role": a.actor_role,
                "action": a.action,
                "module": a.module,
                "summary": a.summary,
                "status": a.status,
                "timestamp": a.created_at.isoformat(),
            }
            for a in audits
        ],
    }


@router.get("/search")
def global_search(
    q: str = Query(default="", max_length=100),
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    term = q.strip().lower()
    if not term:
        return {"query": q, "results": []}

    results = []
    for e in db.query(Event).filter(Event.festival_id == festival_id).all():
        if term in e.name.lower() or term in e.code.lower() or term in e.category.lower():
            results.append({"type": "event", "code": e.code, "title": e.name, "subtitle": f"{e.category} • {e.status}", "route": "/events"})
    for v in db.query(Venue).filter(Venue.festival_id == festival_id).all():
        if term in v.name.lower() or term in v.code.lower() or term in v.zone.lower():
            results.append({"type": "venue", "code": v.code, "title": v.name, "subtitle": f"{v.zone} • Cap {v.capacity} ({v.status})", "route": "/venues"})
    for w in db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all():
        if term in w.name.lower() or term in w.code.lower() or term in w.department.lower():
            results.append({"type": "volunteer", "code": w.code, "title": w.name, "subtitle": f"{w.department} • {w.status}", "route": "/volunteers"})
    for sp in db.query(Sponsor).filter(Sponsor.festival_id == festival_id).all():
        if term in sp.name.lower() or term in sp.code.lower():
            results.append({"type": "sponsor", "code": sp.code, "title": sp.name, "subtitle": f"{sp.tier} • INR {sp.contribution_amount:,}", "route": "/sponsors"})
    for inc in db.query(Incident).filter(Incident.festival_id == festival_id).all():
        if term in inc.title.lower() or term in inc.code.lower() or term in inc.incident_type.lower():
            results.append({"type": "incident", "code": inc.code, "title": inc.title, "subtitle": f"{inc.severity.upper()} • {inc.status}", "route": "/crisis"})
    return {"query": q, "results": results[:25]}


@router.get("/offline/bundle")
def offline_resilience_bundle(
    festival_id: int = 1,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    """Provides cached essential operational schedules, venues & institution-approved emergency procedures (Section 27)."""
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    venues = {v.id: v for v in db.query(Venue).filter(Venue.festival_id == festival_id).all()}
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.start_slot.asc()).all()

    return {
        "festival_code": festival.code if festival else "AURA-2027",
        "schedule_version": festival.current_schedule_version if festival else 1,
        "server_synced_at": datetime.now(timezone.utc).isoformat(),
        "stale_warning_threshold_seconds": 300,
        "cached_schedules": [
            {
                "code": e.code,
                "name": e.name,
                "status": e.status,
                "venue": venues[e.venue_id].name if e.venue_id in venues else "Unassigned",
                "time_label": slot_range_label(e.start_slot, minutes_to_slots(e.duration_minutes)) if e.start_slot is not None else "TBD",
            }
            for e in events
        ],
        "venues": [
            {"code": v.code, "name": v.name, "zone": v.zone, "capacity": v.capacity, "status": v.status}
            for v in venues.values()
        ],
        "approved_emergency_procedures": [
            {"code": "SOP-MED-01", "title": "Campus Medical & AED Triage", "contact": "Campus Health Desk Ext. 112 / Trained Paramedic Unit", "note": "Platform coordinates logistics only; defer immediately to certified emergency responders."},
            {"code": "SOP-EVAC-02", "title": "Indoor Auditorium Step-Free Evacuation", "contact": "Campus Fire & Safety Marshal Ext. 101", "note": "Keep Accessibility Ramps clear; muster at Central Quad Assembly Zone."},
            {"code": "SOP-PWR-03", "title": "Generator Failover & Stage Isolation", "contact": "Electrical Substation Desk Ext. 204", "note": "Isolate DMX/Line-Array mains before diesel backup transfer."},
        ],
    }


@router.post("/offline/sync")
def offline_safe_reconnection_sync(
    payload: OfflineSyncCheckRequest,
    festival_id: int = 1,
    current_user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    """Safe reconnection sync — NEVER silently overwrites newer server schedule versions."""
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    server_ver = festival.current_schedule_version if festival else 1
    version_conflict = payload.client_schedule_version < server_ver

    applied_qr = []
    skipped_qr = []
    for tok in payload.queued_qr_tokens:
        reg = db.query(Registration).filter(Registration.qr_token == tok).first()
        if reg and reg.status != "checked_in":
            reg.status = "checked_in"
            ev = db.query(Event).filter(Event.id == reg.event_id).first()
            if ev:
                ev.checked_in_count += 1
            db.add(Attendance(
                registration_id=reg.id, event_id=reg.event_id,
                venue_id=ev.venue_id if ev else None, check_in_method="offline_sync_qr",
                verified_by=current_user.username,
            ))
            applied_qr.append(tok)
        else:
            skipped_qr.append(tok)
    if applied_qr:
        db.commit()

    return {
        "safe_sync_completed": True,
        "server_schedule_version": server_ver,
        "client_schedule_version": payload.client_schedule_version,
        "newer_server_data_preserved": version_conflict,
        "sync_resolution": (
            f"Server is at newer Schedule v{server_ver} (client had v{payload.client_schedule_version}). "
            "Preserved newer server schedule without overwrite; refreshed client cache."
            if version_conflict
            else f"Client and server aligned at Schedule v{server_ver}."
        ),
        "queued_checkins_applied": applied_qr,
        "queued_checkins_skipped": skipped_qr,
        "fresh_bundle": offline_resilience_bundle(festival_id, current_user, db),
    }