"""
Custom Dataset JSON Exporter & Importer for Dynamic Festival Planner.
Allows judges and organizers to export the 30-event/10-room/50-volunteer template JSON
or upload any custom festival timetable, capacities, volunteer shifts, priorities,
available budget, operating costs, and ordered disruption updates to solve live via OR-Tools CP-SAT.
"""
from __future__ import annotations

from dataclasses import asdict
import json
import math
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from constraints.constraint_builder import OptimizationContext, minutes_to_slots
from database.seed import FULL_ACC, RESOURCES_SEED
from database.session import Base, engine
from models.entities import (
    Budget,
    Event,
    EventDependency,
    Expense,
    Festival,
    Resource,
    Sponsor,
    Venue,
    Volunteer,
    VolunteerShift,
    VolunteerSkill,
)
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule
from services.finance_service import compute_financial_summary
from services.pipeline_service import apply_pipeline_update, build_planner_state
from services.scheduling_service import (
    apply_allocations_in_transaction,
    build_optimization_context_from_db,
    persist_optimization_run,
)

PALETTE_HEX = [
    "#2563eb", "#7c3aed", "#0ea5e9", "#6366f1", "#06b6d4",
    "#8b5cf6", "#14b8a6", "#3b82f6", "#10b981", "#f59e0b",
]


def export_input_dataset(db: Session, festival_id: int = 1) -> Dict[str, Any]:
    """Exports the current festival entities into a clean, self-contained JSON input dataset."""
    fest = db.query(Festival).filter(Festival.id == festival_id).first()
    fin = compute_financial_summary(db, festival_id)
    venues = db.query(Venue).filter(Venue.festival_id == festival_id).order_by(Venue.id.asc()).all()
    venue_code_by_id = {v.id: v.code for v in venues}
    sponsors = db.query(Sponsor).filter(Sponsor.festival_id == festival_id).order_by(Sponsor.id.asc()).all()
    vols = db.query(Volunteer).filter(Volunteer.festival_id == festival_id).order_by(Volunteer.id.asc()).all()
    skills = db.query(VolunteerSkill).all()
    events = db.query(Event).filter(Event.festival_id == festival_id).order_by(Event.id.asc()).all()
    ev_code_by_id = {e.id: e.code for e in events}
    deps = db.query(EventDependency).filter(EventDependency.festival_id == festival_id).all()

    sk_by_vol: Dict[int, List[str]] = {}
    for sk in skills:
        sk_by_vol.setdefault(sk.volunteer_id, []).append(sk.skill_name)

    return {
        "festival_code": fest.code if fest else "CUSTOM-2027",
        "festival_name": fest.name if fest else "Custom Collegiate Festival",
        "attendees": fest.expected_attendees if fest else 5000,
        "available_budget_inr": fin["remaining_budget"],
        "current_clock_slot": fest.current_clock_slot if fest else 12,
        "venues": [
            {
                "code": v.code,
                "name": v.name,
                "venue_type": v.venue_type,
                "zone": v.zone,
                "capacity": v.capacity,
                "operating_cost_inr": v.base_cost,
                "is_outdoor": v.is_outdoor,
                "is_weatherproof": v.is_weatherproof,
                "accessibility_features": json.loads(v.accessibility_features_json or "[]"),
            }
            for v in venues
        ],
        "sponsors": [
            {
                "code": s.code,
                "name": s.name,
                "tier": s.tier,
                "contribution_inr": s.contribution_amount,
                "status": "active",
            }
            for s in sponsors
        ],
        "volunteers": [
            {
                "code": w.code,
                "name": w.name,
                "department": w.department,
                "skills": sorted(sk_by_vol.get(w.id, [])),
                "max_hours": round(w.max_total_slots * 0.5, 1),
                "is_available": True,
            }
            for w in vols
        ],
        "events": [
            {
                "code": e.code,
                "name": e.name,
                "category": e.category,
                "priority": e.priority,
                "expected_attendees": e.expected_attendees,
                "duration_minutes": e.duration_minutes,
                "operating_cost_inr": e.budget_allocation,
                "required_volunteers": e.required_volunteers,
                "required_skills": json.loads(e.required_skills_json or "[]"),
                "preferred_room_code": venue_code_by_id.get(e.baseline_venue_id or e.preferred_venue_id),
                "preferred_start_slot": (
                    e.baseline_start_slot if e.baseline_start_slot is not None else e.preferred_start_slot
                ),
                "speaker_name": e.speaker_name,
                "accessibility_requirements": json.loads(e.accessibility_requirements_json or "[]"),
                "is_completed": (e.status == "Completed"),
            }
            for e in events
        ],
        "dependencies": [
            {
                "prereq_event_code": ev_code_by_id[d.prereq_event_id],
                "dependent_event_code": ev_code_by_id[d.dependent_event_id],
            }
            for d in deps
            if d.prereq_event_id in ev_code_by_id and d.dependent_event_id in ev_code_by_id
        ],
        "updates": [],
    }


def import_custom_dataset(db: Session, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Rebuilds the festival database from a user-provided JSON specification, solves a verified
    Starting Plan (v1) via Google OR-Tools CP-SAT, and optionally processes ordered updates.
    """
    venues_in = payload.get("venues") or []
    vols_in = payload.get("volunteers") or []
    events_in = payload.get("events") or []
    if not venues_in or not vols_in or not events_in:
        raise ValueError("Dataset JSON must include non-empty 'venues', 'volunteers', and 'events' arrays.")

    avail_budget = int(payload.get("available_budget_inr", payload.get("remaining_budget_inr", 500000)))
    attendees_total = int(payload.get("attendees", payload.get("expected_attendees", 5000)))
    clock_slot = int(payload.get("current_clock_slot", 12))
    fest_code = str(payload.get("festival_code", "CUSTOM-2027")).strip()[:32] or "CUSTOM-2027"
    fest_name = str(payload.get("festival_name", "Custom Collegiate Festival")).strip()[:160]

    db.expunge_all()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    fest = Festival(
        code=fest_code,
        name=fest_name,
        tagline=f"{attendees_total:,} Attendees · {len(vols_in)} Volunteers · {len(venues_in)} Venues · {len(events_in)} Events",
        expected_attendees=attendees_total,
        current_schedule_version=1,
        current_clock_slot=clock_slot,
        weather_state="clear",
        time_of_day="day",
        status="live",
    )
    db.add(fest)
    db.flush()

    sponsors_in = payload.get("sponsors")
    if sponsors_in is None:
        default_spn = int(round(avail_budget * 0.30))
        sponsors_in = [
            {
                "code": "SPN-01",
                "name": "Primary Festival Title Sponsor",
                "tier": "Title",
                "contribution_inr": default_spn,
                "status": "active",
            }
        ]

    active_spn_sum = 0
    for idx, s in enumerate(sponsors_in):
        amt = int(s.get("contribution_inr", s.get("contribution_amount", 0)))
        st = str(s.get("status", "active")).lower()
        if st == "active":
            active_spn_sum += amt
        db.add(
            Sponsor(
                festival_id=fest.id,
                code=str(s.get("code", f"SPN-{idx + 1:02d}")).strip().upper(),
                name=str(s.get("name", f"Sponsor {idx + 1}")).strip(),
                tier=str(s.get("tier", "Partner")),
                contribution_amount=amt,
                committed_amount=amt,
                deliverables_json=json.dumps([]),
                restrictions_json=json.dumps([]),
                associated_event_codes_json=json.dumps([]),
                status="active" if st == "active" else "withdrawn",
                dependency_risk_level="medium",
            )
        )
    db.flush()

    # Exact budget invariant: (initial_base_pool + active_spn_sum) - sunk_pre_festival_spend == avail_budget
    db.add(
        Budget(
            festival_id=fest.id,
            initial_base_pool=avail_budget,
            sponsor_contributions=active_spn_sum,
            sunk_pre_festival_spend=active_spn_sum,
            contingency_reserve=max(10000, int(avail_budget * 0.10)),
            direct_budget_cut=0,
        )
    )
    if active_spn_sum > 0:
        db.add(
            Expense(
                festival_id=fest.id,
                category="Pre-Festival",
                description="Pre-festival & completed morning baseline commitments",
                amount=active_spn_sum,
                expense_status="actual",
                approved_by="finance",
            )
        )

    venue_by_code: Dict[str, Venue] = {}
    n_v = max(1, len(venues_in))
    for idx, v in enumerate(venues_in):
        vcode = str(v.get("code") or v.get("room_id") or f"VEN-{idx + 1:02d}").strip().upper()
        cap = max(10, int(v.get("capacity", 200)))
        cost = max(0, int(v.get("operating_cost_inr", v.get("base_cost", 2500))))
        angle = (2.0 * math.pi * idx) / n_v
        radius = 34.0 if idx % 2 == 0 else 46.0
        px = float(v.get("pos_x", round(math.cos(angle) * radius, 1)))
        pz = float(v.get("pos_z", round(math.sin(angle) * radius, 1)))
        acc = v.get("accessibility_features") if v.get("accessibility_features") is not None else FULL_ACC
        v_obj = Venue(
            festival_id=fest.id,
            code=vcode,
            name=str(v.get("name", f"Room {vcode}")).strip(),
            venue_type=str(v.get("venue_type", "Hall")),
            zone=str(v.get("zone", "Main Campus")),
            capacity=cap,
            live_occupancy=int(cap * 0.4),
            is_outdoor=bool(v.get("is_outdoor", False)),
            is_weatherproof=bool(v.get("is_weatherproof", not bool(v.get("is_outdoor", False)))),
            status=str(v.get("status", "open")).lower(),
            base_cost=cost,
            facilities_json=json.dumps(["PA Audio", "Projector", "Wi-Fi"]),
            accessibility_features_json=json.dumps(list(acc)),
            has_backup_power=True,
            has_redundant_network=True,
            pos_x=px,
            pos_y=0.0,
            pos_z=pz,
            dim_w=max(12.0, min(28.0, 11.0 + math.sqrt(cap) * 0.35)),
            dim_h=max(7.5, min(14.0, 7.0 + math.sqrt(cap) * 0.16)),
            dim_d=max(12.0, min(24.0, 10.0 + math.sqrt(cap) * 0.28)),
            color_hex=PALETTE_HEX[idx % len(PALETTE_HEX)],
        )
        db.add(v_obj)
        db.flush()
        venue_by_code[vcode] = v_obj

    for code, name, cat, tot, avail, cond, hrs, interval, ucost in RESOURCES_SEED:
        db.add(
            Resource(
                festival_id=fest.id,
                code=code,
                name=name,
                category=cat,
                total_quantity=tot,
                available_quantity=avail,
                faulty_quantity=0,
                condition_score=cond,
                operating_hours_logged=hrs,
                inspection_interval_hours=interval,
                maintenance_status="healthy",
                unit_replacement_cost=ucost,
            )
        )
    db.flush()

    for idx, w in enumerate(vols_in):
        wcode = str(w.get("code") or f"VOL-{idx + 1:03d}").strip().upper()
        max_hrs = float(w.get("max_hours", 12.0))
        max_slots = max(4, int(round(max_hrs * 2)))
        vol = Volunteer(
            festival_id=fest.id,
            code=wcode,
            name=str(w.get("name", f"Volunteer {idx + 1}")).strip(),
            department=str(w.get("department", "Operations")),
            is_available=bool(w.get("is_available", True)),
            max_total_slots=max_slots,
            status="active" if bool(w.get("is_available", True)) else "absent",
        )
        db.add(vol)
        db.flush()
        w_skills = w.get("skills") or ["General Support", "Tech Support"]
        for sk in sorted({str(x).strip() for x in w_skills if str(x).strip()}):
            db.add(VolunteerSkill(volunteer_id=vol.id, skill_name=sk, proficiency_level=4))
    db.flush()

    ev_by_code: Dict[str, Event] = {}
    completed_codes: List[str] = []
    for idx, e in enumerate(events_in):
        ecode = str(e.get("code") or e.get("event_id") or f"EVT-{idx + 1:03d}").strip().upper()
        is_comp = bool(e.get("is_completed") or str(e.get("status", "")).lower() == "completed")
        if is_comp:
            completed_codes.append(ecode)
        att = max(5, int(e.get("expected_attendees", e.get("attendees", 100))))
        dur = max(30, int(e.get("duration_minutes", 90)))
        prio = max(1, min(5, int(e.get("priority", 3))))
        cost = max(0, int(e.get("operating_cost_inr", e.get("budget_allocation", e.get("cost_inr", 7000)))))
        req_vols = max(1, int(e.get("required_volunteers", 2)))
        req_skills = list(e.get("required_skills") or [])
        acc_reqs = list(e.get("accessibility_requirements") or [])
        pref_rm_code = str(e.get("preferred_room_code") or e.get("room_code") or "").strip().upper()
        pref_vid = venue_by_code[pref_rm_code].id if pref_rm_code in venue_by_code else None
        pref_slot = e.get("preferred_start_slot", e.get("start_slot"))
        pref_slot_int = int(pref_slot) if pref_slot is not None else None
        spk_name = e.get("speaker_name")

        ev_obj = Event(
            festival_id=fest.id,
            code=ecode,
            name=str(e.get("name", f"Event {ecode}")).strip(),
            description=f"{e.get('category', 'General')} session ({att} attendees, P{prio}).",
            category=str(e.get("category", "General")),
            priority=prio,
            expected_attendees=att,
            checked_in_count=att if is_comp else 0,
            required_venue_capacity=int(e.get("required_venue_capacity", att)),
            duration_minutes=dur,
            setup_minutes=int(e.get("setup_minutes", 30)),
            teardown_minutes=int(e.get("teardown_minutes", 30)),
            preferred_start_slot=pref_slot_int,
            preferred_venue_id=pref_vid,
            required_volunteers=req_vols,
            required_skills_json=json.dumps(req_skills),
            required_equipment_json=json.dumps({}),
            budget_allocation=cost,
            organizer_name="Operations Team",
            speaker_id=f"SPK-{idx + 1:02d}" if spk_name else None,
            speaker_name=str(spk_name) if spk_name else None,
            speaker_available=bool(e.get("speaker_available", True)),
            speaker_strictly_required=bool(spk_name),
            accessibility_requirements_json=json.dumps(acc_reqs),
            status="Planned",
            earliest_start_slot=0 if is_comp else max(0, clock_slot + 1),
        )
        db.add(ev_obj)
        db.flush()
        ev_by_code[ecode] = ev_obj

    for dep in (payload.get("dependencies") or []):
        pre_c = str(dep.get("prereq_event_code", "")).strip().upper()
        dep_c = str(dep.get("dependent_event_code", "")).strip().upper()
        if pre_c in ev_by_code and dep_c in ev_by_code and pre_c != dep_c:
            db.add(
                EventDependency(
                    festival_id=fest.id,
                    prereq_event_id=ev_by_code[pre_c].id,
                    dependent_event_id=ev_by_code[dep_c].id,
                    dependency_type="finish_to_start",
                )
            )
    db.flush()

    # Phase 1: If dataset includes pre-completed events, lock their conflict-free placement & shifts first
    if completed_codes:
        full_ctx = build_optimization_context_from_db(db, festival_id=fest.id, allow_cancellations=False, use_current_clock=False)
        comp_set = set(completed_codes)
        comp_events = [es for es in full_ctx.events if es.code in comp_set]
        comp_ids = {es.id for es in comp_events}
        comp_deps = [(a, b) for (a, b) in full_ctx.dependencies if a in comp_ids and b in comp_ids]
        comp_ctx = OptimizationContext(
            events=comp_events,
            venues=full_ctx.venues,
            volunteers=full_ctx.volunteers,
            equipment=full_ctx.equipment,
            dependencies=comp_deps,
            available_budget=10**9,
            current_clock_slot=0,
            allow_cancellations=True,
        )
        comp_out = solve_festival_schedule(
            comp_ctx,
            weights=ObjectiveWeights(
                strategy_code="LOCK_COMPLETED",
                strategy_name="Lock Completed Morning Events",
                preferred_venue_bonus=25_000,
                preferred_slot_penalty=5_000,
            ),
            time_limit_seconds=2.0,
        )
        for al in comp_out.allocations:
            if al.scheduled and al.venue_id is not None and al.start_slot is not None:
                ev_db = db.query(Event).filter(Event.id == al.event_id).first()
                if ev_db:
                    ev_db.status = "Completed"
                    ev_db.venue_id = al.venue_id
                    ev_db.baseline_venue_id = al.venue_id
                    ev_db.start_slot = al.start_slot
                    ev_db.baseline_start_slot = al.start_slot
                    ev_db.end_slot = al.end_slot
                    ev_db.occ_start_slot = al.occ_start_slot
                    ev_db.occ_end_slot = al.occ_end_slot
                    for vid in al.assigned_volunteer_ids:
                        db.add(
                            VolunteerShift(
                                festival_id=fest.id,
                                volunteer_id=vid,
                                event_id=ev_db.id,
                                venue_id=al.venue_id,
                                start_slot=al.occ_start_slot if al.occ_start_slot is not None else al.start_slot,
                                end_slot=al.occ_end_slot if al.occ_end_slot is not None else (al.end_slot or al.start_slot + 2),
                                attendance_status="completed",
                            )
                        )
        db.flush()

    # Phase 2: Solve Starting Plan (v1) across all upcoming events strictly within available_budget_inr
    ctx_v1 = build_optimization_context_from_db(db, festival_id=fest.id, allow_cancellations=True, use_current_clock=False)
    v1_out = solve_festival_schedule(
        ctx_v1,
        weights=ObjectiveWeights(
            strategy_code="CUSTOM_STARTING_PLAN",
            strategy_name="Custom Dataset Starting Plan (OR-Tools CP-SAT)",
            base_completion_reward=140_000,
            priority_reward_unit=40_000,
            preferred_venue_bonus=18_000,
            preferred_slot_penalty=3_500,
        ),
        time_limit_seconds=2.5,
    )
    persist_optimization_run(db, fest.id, "custom_import_starting_plan", v1_out)
    apply_allocations_in_transaction(
        db=db,
        festival_id=fest.id,
        allocations_dicts=[asdict(a) for a in v1_out.allocations],
        version_label=f"v1 — Imported Starting Plan ({v1_out.scheduled_count}/{len(events_in)} Events)",
        trigger_source="custom_import",
        actor_username="planner",
        set_as_baseline=True,
    )
    db.commit()

    # Enrich v1 snapshot and optionally execute ordered updates in sequence
    build_planner_state(db, fest.id)
    processed_steps: List[Dict[str, Any]] = []
    for upd in (payload.get("updates") or []):
        ut = str(upd.get("update_type", "")).strip()
        if ut:
            step_res = apply_pipeline_update(db, ut, upd.get("parameters") or {}, festival_id=fest.id)
            processed_steps.append(step_res)

    return {
        "imported_counts": {
            "venues": len(venues_in),
            "volunteers": len(vols_in),
            "events": len(events_in),
            "completed_fixed": len(completed_codes),
            "updates_executed": len(processed_steps),
        },
        "updates_processed": processed_steps,
        "state": build_planner_state(db, fest.id),
    }
