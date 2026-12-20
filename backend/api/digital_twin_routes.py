"""
Intelligent 3D Festival Digital Twin Live Synchronization API (P-001, P-003, P-006).
Feeds Three.js / React Three Fiber AND the 2D Fallback Map from the exact same live SQLAlchemy DB.
Provides Event/Venue/Volunteer/Equipment/Crowd layers, 13-Agent Collaboration Network status,
Proposed vs Approved recovery separation, Before-and-After comparison, and ScheduleVersion Time Travel.
"""
from __future__ import annotations

import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.security import require_permission
from constraints.constraint_builder import minutes_to_slots, slot_range_label
from database.session import get_db
from models.entities import (
    AccessibilityRequirement,
    AgentRun,
    Approval,
    Event,
    EventDependency,
    Festival,
    Incident,
    RecoveryPlan,
    Resource,
    ResourceReservation,
    Risk,
    ScheduleVersion,
    TransportRoute,
    User,
    Venue,
    Volunteer,
    VolunteerShift,
    VolunteerSkill,
)
from services.finance_service import compute_financial_summary

router = APIRouter(prefix="/api/digital-twin", tags=["3D Digital Twin"])


def _compute_venue_operational_state(v: Venue, v_events: list, occ_ratio: float) -> str:
    if v.status == "maintenance":
        return "under_maintenance"
    if v.status != "open":
        return "temporarily_closed"
    if occ_ratio >= 1.0:
        return "over_capacity"
    if occ_ratio >= 0.85:
        return "near_capacity"
    if any(ev["status"] == "Active" for ev in v_events):
        return "in_operation"
    if any(ev["status"] in ("Scheduled", "Delayed") for ev in v_events):
        return "occupied" if v.live_occupancy > 0 else "preparing"
    return "available"


def _slot_to_sim_clock(slot: int) -> str:
    day = (slot // 24) + 1
    rem = slot % 24
    hour = 9 + (rem // 2)
    minute = 30 if (rem % 2) else 0
    return f"Day {day} • {hour:02d}:{minute:02d} (Simulated)"


@router.get("/state")
def get_digital_twin_state(
    festival_id: int = 1,
    schedule_version: int | None = None,
    _user: User = Depends(require_permission("read:all")),
    db: Session = Depends(get_db),
):
    festival = db.query(Festival).filter(Festival.id == festival_id).first()
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).order_by(Venue.id).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.start_slot.asc()).all()
    incidents = db.query(Incident).filter(
        Incident.festival_id == festival_id, Incident.status.in_(["open", "mitigating"])
    ).all()
    all_incidents = db.query(Incident).filter(Incident.festival_id == festival_id).order_by(Incident.id.asc()).all()
    routes = db.query(TransportRoute).filter(TransportRoute.festival_id == festival_id).all()
    acc_reqs = db.query(AccessibilityRequirement).filter(AccessibilityRequirement.festival_id == festival_id).all()
    shifts = db.query(VolunteerShift).filter(VolunteerShift.festival_id == festival_id).all()
    volunteers = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).all()
    vol_skills_rows = db.query(VolunteerSkill).all()
    resources = db.query(Resource).filter(Resource.festival_id == festival_id).all()
    reservations = db.query(ResourceReservation).filter(ResourceReservation.festival_id == festival_id).all()
    risks = db.query(Risk).filter(Risk.festival_id == festival_id).all()
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()
    approvals = db.query(Approval).filter(Approval.festival_id == festival_id).order_by(Approval.id.asc()).all()
    fin = compute_financial_summary(db, festival_id)

    versions = db.query(ScheduleVersion).order_by(ScheduleVersion.version_number.asc()).all()
    active_ver = festival.current_schedule_version if festival else 1
    viewing_ver = schedule_version if schedule_version is not None else active_ver
    snapshot_override = None
    if schedule_version is not None and schedule_version != active_ver:
        sv = next((v for v in versions if v.version_number == schedule_version), None)
        if sv and sv.snapshot_json:
            parsed = json.loads(sv.snapshot_json)
            ev_list = parsed.get("events", []) if isinstance(parsed, dict) else parsed
            snapshot_override = {int(item.get("event_id", item.get("id"))): item for item in ev_list if isinstance(item, dict) and (item.get("event_id") or item.get("id"))}

    last_applied_plan = (
        db.query(RecoveryPlan)
        .filter(RecoveryPlan.festival_id == festival_id, RecoveryPlan.status == "applied")
        .order_by(RecoveryPlan.id.desc())
        .first()
    )
    moved_event_ids = set()
    if last_applied_plan:
        for a in json.loads(last_applied_plan.allocations_json or "[]"):
            if a.get("moved_venue") or a.get("moved_time"):
                moved_event_ids.add(int(a["event_id"]))

    # Direct vs cascading venue/event crisis impacts
    direct_venue_ids = {v.id for v in venues if v.status != "open"} | {inc.venue_id for inc in incidents if inc.venue_id}
    direct_event_ids = {
        e.id for e in events
        if e.status != "Completed" and (
            e.venue_id in direct_venue_ids
            or (e.speaker_id and not e.speaker_available and e.speaker_strictly_required)
        )
    }
    adj: dict[int, list[int]] = {}
    for d in deps:
        adj.setdefault(d.prereq_event_id, []).append(d.dependent_event_id)
    cascading_event_ids = set()
    queue = list(direct_event_ids)
    while queue:
        cur = queue.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in direct_event_ids and nxt not in cascading_event_ids:
                cascading_event_ids.add(nxt)
                queue.append(nxt)
    ev_by_id = {e.id: e for e in events}
    cascading_venue_ids = {
        ev_by_id[eid].venue_id for eid in cascading_event_ids
        if eid in ev_by_id and ev_by_id[eid].venue_id and ev_by_id[eid].venue_id not in direct_venue_ids
    }

    skills_by_vol: dict[int, list[str]] = {}
    for sk in vol_skills_rows:
        skills_by_vol.setdefault(sk.volunteer_id, []).append(sk.skill_name)
    vol_by_id = {w.id: w for w in volunteers}
    assigned_vol_ids = {sh.volunteer_id for sh in shifts}
    vol_slots: dict[int, int] = {}
    vols_per_venue: dict[int, int] = {}
    vol_details_per_venue: dict[int, list[dict]] = {}
    for sh in shifts:
        vol_slots[sh.volunteer_id] = vol_slots.get(sh.volunteer_id, 0) + max(0, sh.end_slot - sh.start_slot)
        if sh.venue_id:
            vols_per_venue[sh.venue_id] = vols_per_venue.get(sh.venue_id, 0) + 1
            w = vol_by_id.get(sh.volunteer_id)
            if w:
                vol_details_per_venue.setdefault(sh.venue_id, []).append({
                    "id": w.id,
                    "code": w.code,
                    "name": w.name,
                    "is_available": w.is_available,
                    "skills": skills_by_vol.get(w.id, []),
                })

    res_by_id = {r.id: r for r in resources}
    equip_per_venue: dict[int, set[str]] = {}
    equip_details_per_venue: dict[int, list[dict]] = {}
    ev_venue = {e.id: e.venue_id for e in events}
    reserved_qty_by_res: dict[int, int] = {}
    for rr in reservations:
        reserved_qty_by_res[rr.resource_id] = reserved_qty_by_res.get(rr.resource_id, 0) + rr.quantity
        vid = ev_venue.get(rr.event_id)
        r = res_by_id.get(rr.resource_id)
        if vid and r:
            equip_per_venue.setdefault(vid, set()).add(r.name)
            equip_details_per_venue.setdefault(vid, []).append({
                "code": r.code,
                "name": r.name,
                "quantity_reserved": rr.quantity,
                "available_quantity": r.available_quantity,
                "faulty_quantity": r.faulty_quantity,
                "status": "faulty" if r.faulty_quantity > 0 else ("available" if r.available_quantity > 0 else "unavailable"),
            })

    events_by_venue: dict[int, list[dict]] = {}
    for e in events:
        ov = snapshot_override.get(e.id) if snapshot_override else None
        eff_vid = ov.get("venue_id") if ov else e.venue_id
        eff_status = ov.get("status") if ov else e.status
        eff_slot = ov.get("start_slot") if ov else e.start_slot
        if eff_vid:
            events_by_venue.setdefault(eff_vid, []).append({
                "id": e.id,
                "code": e.code,
                "name": e.name,
                "category": e.category,
                "priority": e.priority,
                "status": eff_status,
                "expected_attendees": e.expected_attendees,
                "checked_in_count": e.checked_in_count,
                "required_volunteers": e.required_volunteers,
                "budget_allocation": e.budget_allocation,
                "start_slot": eff_slot,
                "time_label": slot_range_label(eff_slot, minutes_to_slots(e.duration_minutes)) if eff_slot is not None else "Unassigned",
                "recently_relocated": e.id in moved_event_ids or (e.baseline_venue_id is not None and e.venue_id != e.baseline_venue_id),
                "crisis_impact": "direct" if e.id in direct_event_ids else ("cascading" if e.id in cascading_event_ids else "nominal"),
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
        occ_ratio = round(v.live_occupancy / float(max(1, v.capacity)), 3)
        v_events = events_by_venue.get(v.id, [])
        has_relocated = any(ev["recently_relocated"] for ev in v_events)
        impact_level = "direct" if v.id in direct_venue_ids else ("cascading" if v.id in cascading_venue_ids else "nominal")
        op_state = _compute_venue_operational_state(v, v_events, occ_ratio)
        venues_3d.append({
            "id": v.id,
            "code": v.code,
            "name": v.name,
            "venue_type": v.venue_type,
            "zone": v.zone,
            "status": v.status,
            "operational_state": op_state,
            "operating_cost": v.base_cost,
            "is_outdoor": v.is_outdoor,
            "is_weatherproof": v.is_weatherproof,
            "capacity": v.capacity,
            "live_occupancy": v.live_occupancy,
            "occupancy_pct": round(occ_ratio * 100.0, 1),
            "is_overcrowded": v.status == "open" and occ_ratio >= 0.85,
            "highlighted_by_recovery": has_relocated,
            "crisis_impact": impact_level,
            "accessibility_features": json.loads(v.accessibility_features_json or "[]"),
            "facilities": json.loads(v.facilities_json or "[]"),
            "volunteer_shifts_assigned": vols_per_venue.get(v.id, 0),
            "assigned_volunteers": vol_details_per_venue.get(v.id, [])[:10],
            "allocated_equipment_types": sorted(equip_per_venue.get(v.id, set())),
            "equipment_items": equip_details_per_venue.get(v.id, [])[:10],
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
        if (e.baseline_venue_id is not None and e.venue_id is not None
                and e.baseline_venue_id != e.venue_id
                and e.baseline_venue_id in venue_pos and e.venue_id in venue_pos):
            event_movements.append({
                "event_id": e.id,
                "event_code": e.code,
                "event_name": e.name,
                "from_venue_id": e.baseline_venue_id,
                "from_venue_code": venue_code_map.get(e.baseline_venue_id),
                "from_venue_name": venue_name_map.get(e.baseline_venue_id),
                "from_pos": venue_pos[e.baseline_venue_id],
                "to_venue_id": e.venue_id,
                "to_venue_code": venue_code_map.get(e.venue_id),
                "to_venue_name": venue_name_map.get(e.venue_id),
                "to_pos": venue_pos[e.venue_id],
                "status": e.status,
                "is_approved": True,
            })

    latest_pending = (
        db.query(RecoveryPlan)
        .filter(RecoveryPlan.festival_id == festival_id, RecoveryPlan.status == "pending_approval")
        .order_by(RecoveryPlan.id.desc())
        .first()
    )
    proposed_recovery_plans = []
    if latest_pending:
        pending_batch = (
            db.query(RecoveryPlan)
            .filter(
                RecoveryPlan.festival_id == festival_id,
                RecoveryPlan.batch_code == latest_pending.batch_code,
                RecoveryPlan.status == "pending_approval",
            )
            .order_by(RecoveryPlan.strategy_code.asc())
            .all()
        )
        for p in pending_batch:
            prop_moves = []
            affected_vids = set()
            for a in json.loads(p.allocations_json or "[]"):
                ev = ev_by_id.get(int(a["event_id"]))
                orig_vid = a.get("original_venue_id") or (ev.venue_id if ev else None)
                new_vid = a.get("venue_id")
                if a.get("scheduled") and orig_vid and new_vid and orig_vid != new_vid and orig_vid in venue_pos and new_vid in venue_pos:
                    affected_vids.add(orig_vid)
                    affected_vids.add(new_vid)
                    prop_moves.append({
                        "event_id": int(a["event_id"]),
                        "event_code": a["event_code"],
                        "event_name": a["event_name"],
                        "from_venue_id": orig_vid,
                        "from_venue_code": venue_code_map.get(orig_vid),
                        "from_venue_name": venue_name_map.get(orig_vid),
                        "from_pos": venue_pos[orig_vid],
                        "to_venue_id": new_vid,
                        "to_venue_code": venue_code_map.get(new_vid),
                        "to_venue_name": venue_name_map.get(new_vid),
                        "to_pos": venue_pos[new_vid],
                        "change_type": a.get("change_type", "moved_venue"),
                        "explanation": a.get("explanation", "Proposed relocation by OR-Tools CP-SAT."),
                        "is_approved": False,
                    })
            proposed_recovery_plans.append({
                "plan_id": p.id,
                "plan_code": p.plan_code,
                "strategy_code": p.strategy_code,
                "strategy_name": p.strategy_name,
                "solver_status": p.solver_status,
                "all_constraints_valid": p.all_constraints_valid,
                "events_preserved": p.events_preserved,
                "events_moved_venue": p.events_moved_venue,
                "events_delayed": p.events_delayed,
                "events_cancelled": p.events_cancelled,
                "volunteer_reassignments": p.volunteer_reassignments,
                "equipment_changes": p.equipment_changes,
                "total_spend": p.total_spend,
                "remaining_budget": p.remaining_budget,
                "disruption_score": p.disruption_score,
                "base_schedule_version": p.base_schedule_version,
                "proposed_affected_venue_ids": sorted(affected_vids),
                "proposed_movements": prop_moves,
            })

    # Latest 13-agent collaboration execution network (real AgentRun rows only)
    latest_ar = (
        db.query(AgentRun)
        .filter(AgentRun.festival_id == festival_id)
        .order_by(AgentRun.id.desc())
        .first()
    )
    ai_agent_network = []
    if latest_ar:
        rows = (
            db.query(AgentRun)
            .filter(AgentRun.festival_id == festival_id, AgentRun.orchestrator_run_code == latest_ar.orchestrator_run_code)
            .order_by(AgentRun.id.asc())
            .all()
        )
        for r in rows:
            ex = json.loads(r.explainability_json or "{}")
            ai_agent_network.append({
                "agent_id": r.agent_id,
                "agent_name": r.agent_name,
                "task_type": r.task_type,
                "priority_level": r.priority_level,
                "status": "blocked" if r.blocked_by_safety else "completed",
                "recommendation": r.recommendation,
                "affected_entities": ex.get("affected_entities", []),
                "inference_source": r.inference_source,
                "created_at": r.created_at.isoformat(),
            })

    # Authentic historical timeline from stored ScheduleVersions, Incidents & Approvals
    recovery_timeline = []
    for sv in versions:
        recovery_timeline.append({
            "kind": "schedule_version",
            "version": sv.version_number,
            "title": sv.label,
            "actor": sv.created_by,
            "trigger_source": sv.trigger_source,
            "timestamp": sv.created_at.isoformat(),
        })
    for inc in all_incidents[-10:]:
        recovery_timeline.append({
            "kind": "incident",
            "code": inc.code,
            "title": f"[{inc.severity.upper()}] {inc.title}",
            "status": inc.status,
            "timestamp": inc.created_at.isoformat(),
        })
    for ap in approvals[-10:]:
        recovery_timeline.append({
            "kind": "approval",
            "title": f"{ap.title} ({ap.status.upper()})",
            "actor": ap.decided_by or "pending",
            "status": ap.status,
            "timestamp": (ap.decided_at or ap.created_at).isoformat(),
        })
    recovery_timeline.sort(key=lambda x: x["timestamp"])

    clock_slot = festival.current_clock_slot if festival else 12

    return {
        "schedule_version": active_ver,
        "viewing_schedule_version": viewing_ver,
        "is_historical_time_travel": bool(snapshot_override is not None),
        "available_versions": [
            {"version_number": sv.version_number, "created_by_role": sv.created_by, "notes": sv.label, "created_at": sv.created_at.isoformat()}
            for sv in versions
        ],
        "weather_state": festival.weather_state if festival else "clear",
        "time_of_day": festival.time_of_day if festival else "day",
        "current_clock_slot": clock_slot,
        "simulation_clock": {
            "slot": clock_slot,
            "label": _slot_to_sim_clock(clock_slot),
            "active_events": sum(1 for e in events if e.status == "Active"),
            "scheduled_events": sum(1 for e in events if e.status == "Scheduled"),
            "completed_events": sum(1 for e in events if e.status == "Completed"),
            "delayed_events": sum(1 for e in events if e.status == "Delayed"),
            "cancelled_events": sum(1 for e in events if e.status == "Cancelled"),
        },
        "telemetry_disclosure": "Crowd density combines verified QR check-in records with clearly-labeled synthetic demo dwell modeling (no live physical IoT sensors claimed).",
        "is_crowd_simulated_demo": True,
        "last_applied_recovery_plan": last_applied_plan.plan_code if last_applied_plan else None,
        "active_volunteers_count": sum(1 for w in volunteers if w.is_available),
        "total_volunteers_count": len(volunteers),
        "volunteer_layer": {
            "total": len(volunteers),
            "assigned": len(assigned_vol_ids),
            "available": sum(1 for w in volunteers if w.is_available),
            "unassigned_available": sum(1 for w in volunteers if w.is_available and w.id not in assigned_vol_ids),
            "absent": sum(1 for w in volunteers if not w.is_available),
            "roster": [
                {
                    "id": w.id,
                    "code": w.code,
                    "name": w.name,
                    "is_available": w.is_available,
                    "assigned": w.id in assigned_vol_ids,
                    "workload_hours": round(vol_slots.get(w.id, 0) * 0.5, 1),
                    "skills": skills_by_vol.get(w.id, []),
                }
                for w in volunteers[:25]
            ],
        },
        "equipment_layer": [
            {
                "id": r.id,
                "code": r.code,
                "name": r.name,
                "category": r.category,
                "total_quantity": r.total_quantity,
                "available_quantity": r.available_quantity,
                "faulty_quantity": r.faulty_quantity,
                "reserved_quantity": reserved_qty_by_res.get(r.id, 0),
                "condition_score": r.condition_score,
                "status": "faulty" if r.faulty_quantity > 0 else ("reserved" if reserved_qty_by_res.get(r.id, 0) > 0 else "available"),
            }
            for r in resources
        ],
        "ai_agent_network": ai_agent_network,
        "recovery_timeline": recovery_timeline,
        "open_risks": [
            {"code": rk.risk_code, "severity": rk.severity, "category": rk.category, "title": rk.title}
            for rk in risks if rk.severity in ("critical", "high")
        ][:8],
        "venues": venues_3d,
        "event_movements": event_movements,
        "proposed_recovery_plans": proposed_recovery_plans,
        "crisis_impacts": {
            "direct_venue_ids": sorted(direct_venue_ids),
            "cascading_venue_ids": sorted(cascading_venue_ids),
            "direct_event_count": len(direct_event_ids),
            "cascading_event_count": len(cascading_event_ids),
            "open_incident_count": len(incidents),
        },
        "before_after_comparison": {
            "baseline_events": 30,
            "approved_preserved": sum(1 for e in events if e.status != "Cancelled"),
            "completed_locked": sum(1 for e in events if e.status == "Completed"),
            "relocated_events": len(event_movements),
            "cancelled_events": sum(1 for e in events if e.status == "Cancelled"),
            "open_venues": sum(1 for v in venues if v.status == "open"),
            "closed_venues": sum(1 for v in venues if v.status != "open"),
            "baseline_budget_inr": 500000,
            "current_remaining_budget_inr": fin["remaining_budget"],
            "planned_spend_inr": fin["planned_remaining_spend"],
        },
        "open_incidents": [
            {
                "id": i.id, "code": i.code, "title": i.title, "incident_type": i.incident_type,
                "severity": i.severity, "location_zone": i.location_zone, "venue_id": i.venue_id, "status": i.status,
            }
            for i in incidents
        ],
        "transport_routes": [
            {
                "id": r.id, "code": r.route_code, "name": r.name, "route_type": r.route_type,
                "capacity": r.capacity, "current_load": r.current_load, "status": r.status,
                "congestion_level": r.congestion_level, "wheelchair_accessible": r.wheelchair_accessible,
                "waypoints_3d": json.loads(r.waypoints_3d_json or "[]"),
            }
            for r in routes
        ],
        "accessibility_routes": [
            {
                "id": ar.id, "code": ar.code, "title": ar.title, "venue_id": ar.venue_id,
                "compliance_status": ar.compliance_status,
                "waypoints_3d": json.loads(ar.route_waypoints_3d_json or "[]"),
                "features": json.loads(ar.features_json or "[]"),
            }
            for ar in acc_reqs
        ],
        "camera_presets": [
            {"id": "overview", "name": "Aerial Overview", "mode": "aerial", "position": [0, 82, 108], "target": [0, 0, -8]},
            {"id": "first_person", "name": "First-Person Walk", "mode": "first_person", "position": [-6, 1.75, 22], "target": [-6, 1.7, -18]},
            {"id": "central_quad", "name": "Central Quad", "mode": "venue", "position": [22, 26, 26], "target": [0, 4, -18]},
            {"id": "north_tech", "name": "North Tech Park", "mode": "venue", "position": [-38, 30, -4], "target": [-18, 4, -40]},
            {"id": "east_arena", "name": "Horizon Arena", "mode": "stage", "position": [84, 30, 24], "target": [48, 4, -10]},
            {"id": "south_cultural", "name": "Starlight Amphitheater", "mode": "venue", "position": [30, 24, 64], "target": [6, 4, 28]},
        ],
    }
