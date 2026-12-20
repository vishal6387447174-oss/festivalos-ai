"""
Lean 3D Campus Spatial API feeding /campus-3d directly from the live CP-SAT Schedule & ScheduleVersion snapshots.
"""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from constraints.constraint_builder import minutes_to_slots, slot_range_label
from database.session import get_db
from models.entities import (
    Event,
    Festival,
    Incident,
    Resource,
    ResourceReservation,
    Schedule,
    ScheduleVersion,
    Venue,
    VolunteerShift,
)

router = APIRouter(prefix="/api/digital-twin", tags=["3D Campus Spatial View"])


@router.get("/state")
def get_digital_twin_state(
    festival_id: int = 1,
    schedule_version: int | None = None,
    db: Session = Depends(get_db),
):
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).order_by(Venue.id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.start_slot.asc()).all()
    incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.asc()).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    resources = {r.id: r.name for r in db.query(Resource).filter(Resource.festival_id == festival_id).all()}
    reservations = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()

    active_ver = festival.current_schedule_version if festival else 1
    viewing_ver = active_ver
    snapshot_override: dict[int, dict] | None = None

    if schedule_version is not None and schedule_version != active_ver:
        sched = db.query(Schedule).filter(Schedule.festival_id == festival_id).first()
        if sched:
            sv = (
                db.query(ScheduleVersion)
                .filter(ScheduleVersion.schedule_id == sched.id, ScheduleVersion.version_number == schedule_version)
                .first()
            )
            if sv:
                viewing_ver = sv.version_number
                raw = json.loads(sv.snapshot_json or "{}")
                snap_events = raw.get("events", []) if isinstance(raw, dict) else raw
                snapshot_override = {int(item["id"]): item for item in snap_events if isinstance(item, dict) and "id" in item}

    vols_per_venue: dict[int, int] = {}
    for sh in shifts:
        if sh.venue_id:
            vols_per_venue[sh.venue_id] = vols_per_venue.get(sh.venue_id, 0) + 1

    ev_venue = {e.id: e.venue_id for e in events}
    equip_per_venue: dict[int, set[str]] = {}
    for rr in reservations:
        vid = ev_venue.get(rr.event_id)
        if vid and rr.resource_id in resources:
            equip_per_venue.setdefault(vid, set()).add(resources[rr.resource_id])

    events_by_venue: dict[int, list[dict]] = {}
    for e in events:
        ov = snapshot_override.get(e.id) if snapshot_override else None
        eff_vid = ov.get("venue_id") if ov else e.venue_id
        eff_status = ov.get("status") if ov else e.status
        eff_slot = ov.get("start_slot") if ov else e.start_slot
        if eff_vid and eff_status != "Cancelled":
            events_by_venue.setdefault(eff_vid, []).append({
                "id": e.id,
                "code": e.code,
                "name": e.name,
                "category": e.category,
                "priority": e.priority,
                "status": eff_status,
                "expected_attendees": e.expected_attendees,
                "start_slot": eff_slot,
                "time_label": slot_range_label(eff_slot, minutes_to_slots(e.duration_minutes)) if eff_slot is not None else "Unassigned",
                "recently_relocated": bool(e.baseline_venue_id is not None and eff_vid != e.baseline_venue_id),
            })

    inc_by_venue: dict[int, list[dict]] = {}
    for inc in incidents:
        if inc.venue_id:
            inc_by_venue.setdefault(inc.venue_id, []).append({
                "id": inc.id, "code": inc.code, "title": inc.title,
                "incident_type": inc.incident_type, "severity": inc.severity, "status": inc.status,
            })

    venues_3d = []
    for v in venues:
        v_events = events_by_venue.get(v.id, [])
        peak_att = max((ev["expected_attendees"] for ev in v_events), default=0)
        occ_val = 0 if v.status != "open" else max(v.live_occupancy, peak_att)
        occ_ratio = min(1.0, round(occ_val / float(max(1, v.capacity)), 3))
        has_relocated = any(ev["recently_relocated"] for ev in v_events)
        venues_3d.append({
            "id": v.id,
            "code": v.code,
            "name": v.name,
            "venue_type": v.venue_type,
            "zone": v.zone,
            "status": v.status,
            "operating_cost": v.base_cost,
            "is_outdoor": v.is_outdoor,
            "is_weatherproof": v.is_weatherproof,
            "capacity": v.capacity,
            "live_occupancy": occ_val,
            "occupancy_pct": round(occ_ratio * 100.0, 1),
            "is_overcrowded": v.status == "open" and occ_ratio >= 0.90,
            "highlighted_by_recovery": has_relocated,
            "crisis_impact": "direct" if v.status != "open" else ("cascading" if has_relocated else "nominal"),
            "accessibility_features": json.loads(v.accessibility_features_json or "[]"),
            "facilities": json.loads(v.facilities_json or "[]"),
            "volunteer_shifts_assigned": vols_per_venue.get(v.id, 0),
            "allocated_equipment_types": sorted(equip_per_venue.get(v.id, set())),
            "position": [v.pos_x, v.pos_y, v.pos_z],
            "dimensions": [v.dim_w, v.dim_h, v.dim_d],
            "color_hex": v.color_hex,
            "events": v_events,
            "active_incidents": inc_by_venue.get(v.id, []),
        })

    venue_pos = {v.id: [v.pos_x, v.pos_y, v.pos_z] for v in venues}
    venue_name_map = {v.id: v.name for v in venues}
    venue_code_map = {v.id: v.code for v in venues}

    event_movements = []
    for e in events:
        ov = snapshot_override.get(e.id) if snapshot_override else None
        eff_vid = ov.get("venue_id") if ov else e.venue_id
        eff_status = ov.get("status") if ov else e.status
        eff_slot = ov.get("start_slot") if ov else e.start_slot
        if (
            eff_status != "Cancelled"
            and e.baseline_venue_id is not None
            and eff_vid is not None
            and e.baseline_venue_id != eff_vid
            and e.baseline_venue_id in venue_pos
            and eff_vid in venue_pos
        ):
            event_movements.append({
                "event_id": e.id,
                "event_code": e.code,
                "event_name": e.name,
                "from_venue_id": e.baseline_venue_id,
                "from_venue_code": venue_code_map.get(e.baseline_venue_id, ""),
                "from_venue_name": venue_name_map.get(e.baseline_venue_id, ""),
                "from_pos": venue_pos[e.baseline_venue_id],
                "to_venue_id": eff_vid,
                "to_venue_code": venue_code_map.get(eff_vid, ""),
                "to_venue_name": venue_name_map.get(eff_vid, ""),
                "to_pos": venue_pos[eff_vid],
                "time_label": slot_range_label(eff_slot, minutes_to_slots(e.duration_minutes)) if eff_slot is not None else "Unscheduled",
            })

    return {
        "festival_code": festival.code if festival else "AURA-2027",
        "viewing_schedule_version": viewing_ver,
        "weather_state": festival.weather_state if festival else "clear",
        "time_of_day": festival.time_of_day if festival else "day",
        "venues": venues_3d,
        "event_movements": event_movements,
    }
