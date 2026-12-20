"""
College Festival Baseline Dataset & Starting Plan Engine.
Seeds "AURA 2027" at exact specification scale:
  - 5,000 Attendees
  - 50 Volunteers across 8 operational skills
  - 10 Venues (calibrated with 250-seat workshop room VEN-08, 220-seat replacement VEN-09, and 120-seat room VEN-10)
  - 30 Events (5 Completed fixed + 25 Upcoming, including 200-person workshop EVT-016 in VEN-08)
  - INR 5,00,000 Remaining Budget (with INR 1,50,000 Title Sponsor SPN-01 -> 30% drop to INR 3,50,000 on withdrawal)
  - Genuine Google OR-Tools CP-SAT Starting Plan (Schedule v1)
"""
from __future__ import annotations

from dataclasses import asdict
import json
import os
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session

from auth.permissions import ROLE_PERMISSIONS
from auth.security import hash_password
from database.session import Base, engine
from models.entities import (
    Budget,
    Event,
    EventDependency,
    Expense,
    Festival,
    Permission,
    Resource,
    Role,
    RolePermission,
    Schedule,
    ScheduleVersion,
    Sponsor,
    User,
    Venue,
    Volunteer,
    VolunteerSkill,
)
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule
from services.audit_service import record_audit_log
from services.scheduling_service import (
    apply_allocations_in_transaction,
    build_optimization_context_from_db,
    persist_optimization_run,
    serialize_current_schedule_snapshot,
)

DEFAULT_ACCESS_CODE = os.getenv("FESTIVALOS_ACCESS_PASS", "FestOS@2027!")

SKILLS_CATALOG = [
    "Audio/AV",
    "Stage Management",
    "Crowd Control",
    "Tech Support",
    "Medical/First Aid",
    "Accessibility Support",
    "Hospitality",
    "Security",
]

FULL_ACC = ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom", "hearing_assistance"]

VENUES_SEED = [
    # (code, name, type, zone, cap, outdoor, weatherproof, cost, x, z, w, h, d, color, acc_features)
    ("VEN-01", "Convocation Grand Auditorium", "Auditorium", "Central Quad", 1800, False, True, 6500, 0.0, -18.0, 26.0, 14.0, 20.0, "#2563eb", FULL_ACC),
    ("VEN-02", "Horizon Main Outdoor Arena", "Outdoor Arena", "East Grounds", 1500, True, False, 5500, 48.0, -10.0, 28.0, 9.0, 24.0, "#7c3aed", ["wheelchair_access", "ramp", "accessible_restroom"]),
    ("VEN-03", "Turing Innovation Center Hall", "Indoor Hall", "North Tech Park", 1000, False, True, 4800, -24.0, -40.0, 20.0, 12.0, 16.0, "#0ea5e9", FULL_ACC),
    ("VEN-04", "Ramanujan Plenary Theater", "Theater", "Central Quad", 800, False, True, 4000, 22.0, -36.0, 18.0, 11.0, 16.0, "#6366f1", FULL_ACC),
    ("VEN-05", "Cybernetics & Robotics Dome", "Indoor Arena", "North Tech Park", 650, False, True, 3500, 4.0, -46.0, 18.0, 10.0, 18.0, "#06b6d4", ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom"]),
    ("VEN-06", "Starlight Covered Amphitheater", "Amphitheater", "South Cultural Lawn", 900, True, True, 3800, 6.0, 28.0, 24.0, 8.5, 20.0, "#8b5cf6", ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom"]),
    ("VEN-07", "Quantum AI Systems Lab", "Tech Lab", "North Tech Park", 400, False, True, 2500, -46.0, -32.0, 15.0, 9.0, 14.0, "#14b8a6", FULL_ACC),
    ("VEN-08", "Heritage Workshop Hall", "Workshop Hall", "West Academic Block", 250, False, True, 2000, -44.0, 6.0, 16.0, 8.5, 14.0, "#3b82f6", FULL_ACC),
    ("VEN-09", "Nexus Innovation Studio", "Workshop Studio", "East Grounds", 220, False, True, 1700, 44.0, 22.0, 14.0, 8.0, 13.0, "#10b981", FULL_ACC),
    ("VEN-10", "Founders Compact Seminar Room", "Seminar Room", "West Academic Block", 120, False, True, 1200, -38.0, 32.0, 13.0, 7.5, 12.0, "#f59e0b", FULL_ACC),
]

SPONSORS_SEED = [
    # SPN-01 is INR 1,50,000 (exact 30% of INR 5,00,000 remaining budget -> drops to INR 3,50,000 if withdrawn)
    ("SPN-01", "Apex Cloud Systems", "Title", 150000, ["Main Keynote Branding", "Cloud Credits", "Stage LED Banner"], ["EVT-001", "EVT-005", "EVT-028"], "high"),
    ("SPN-02", "NovaChip Semiconductors", "Platinum", 70000, ["Robotics Arena Naming", "Hardware Lab Booth"], ["EVT-006", "EVT-014", "EVT-024"], "high"),
    ("SPN-03", "FinVerse Digital Payments", "Gold", 60000, ["FinTech Pitch Prize"], ["EVT-011", "EVT-020"], "medium"),
    ("SPN-04", "GreenGrid Mobility", "Gold", 40000, ["Sustainability Panel"], ["EVT-015", "EVT-029"], "low"),
    ("SPN-05", "DevGuild Open Source Labs", "Ecosystem", 30000, ["Workshop Mentor Kit", "CTF Leaderboard"], ["EVT-008", "EVT-016", "EVT-019"], "low"),
]

RESOURCES_SEED = [
    ("RES-01", "Line-Array Concert Audio Rig", "Audio", 8, 8, 94, 42, 100, 35000),
    ("RES-02", "4K Laser Venue Projector", "Projectors", 10, 10, 91, 55, 100, 22000),
    ("RES-03", "RTX AI Workstation Cluster", "Computers", 6, 6, 89, 68, 90, 45000),
    ("RES-04", "DMX Intelligent Stage Lighting", "Lighting", 8, 8, 90, 48, 100, 28000),
    ("RES-05", "Modular Acoustic & Seating Kit", "Furniture", 12, 12, 96, 30, 120, 12000),
    ("RES-06", "Wi-Fi 7 High-Density Mesh Node", "Networking", 10, 10, 93, 60, 100, 18000),
    ("RES-07", "Hydraulic Stage Riser Deck", "Stage", 6, 6, 88, 72, 95, 25000),
    ("RES-08", "First-Aid & Safety Station Kit", "Medical", 12, 12, 99, 20, 120, 15000),
    ("RES-09", "Assistive Hearing & Access Kit", "Accessibility", 10, 10, 97, 25, 120, 14000),
]

EVENTS_CATALOG = [
    # Day 1 Morning (Slots < 12 -> Completed & strictly fixed during all updates)
    ("EVT-001", "Inaugural Ceremony & Future Systems Keynote", "Keynote", 5, 1450, 90, 2, 1, ["Audio/AV", "Crowd Control"], {1: 1, 2: 1, 4: 1, 8: 1}, 12000, "Dr. Aris Thorne", "SPK-01", 1, ["wheelchair_access", "accessible_seating"]),
    ("EVT-002", "Robotics Calibration & Safety Briefing", "Robotics", 4, 480, 60, 2, 5, ["Tech Support", "Medical/First Aid"], {2: 1, 8: 1}, 7500, "Prof. Meera Nair", "SPK-02", 2, ["wheelchair_access", "ramp"]),
    ("EVT-003", "Cloud Systems Architecture Bootcamp", "Workshop", 3, 320, 90, 3, 7, ["Tech Support"], {2: 1, 3: 1, 6: 1}, 7000, "Rohan Kulkarni", None, 1, ["wheelchair_access"]),
    ("EVT-004", "Classical Fusion Morning Showcase", "Cultural", 3, 680, 90, 4, 6, ["Audio/AV", "Stage Management"], {1: 1, 4: 1}, 8500, "Ananya Sharma", None, 4, ["wheelchair_access", "accessible_seating"]),
    ("EVT-005", "36-Hour Collegiate Hackathon Kickoff", "Flagship", 5, 850, 90, 5, 3, ["Tech Support", "Hospitality"], {1: 1, 2: 1, 6: 2}, 11000, "Vikramaditya Rao", "SPK-03", 1, ["wheelchair_access", "ramp"]),
    # Day 1 Afternoon & Evening (Upcoming from slot 13+)
    ("EVT-006", "RoboWars Combat Qualifier Rounds", "Robotics", 5, 580, 120, 14, 5, ["Tech Support", "Medical/First Aid", "Security"], {1: 1, 4: 1, 7: 1, 8: 1}, 11500, "Siddharth Verma", None, 2, ["wheelchair_access", "ramp"]),
    ("EVT-007", "Autonomous Systems Plenary Panel", "Keynote", 4, 720, 90, 15, 4, ["Audio/AV", "Hospitality"], {1: 1, 2: 1, 9: 1}, 9500, "Dr. Elena Vance", "SPK-04", 1, ["wheelchair_access", "accessible_seating"]),
    ("EVT-008", "Capture The Flag (CTF) Cyber Arena", "Tech", 4, 340, 120, 15, 7, ["Tech Support", "Security"], {2: 1, 3: 1, 6: 1}, 8500, "Kabir Malhotra", None, 5, ["wheelchair_access", "ramp"]),
    ("EVT-009", "Battle of the Bands — Preliminaries", "Cultural", 4, 1150, 120, 18, 2, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 12500, "Zoya Merchant", None, 4, ["wheelchair_access", "ramp"]),
    ("EVT-010", "Inclusive Interface Design Clinic", "Workshop", 3, 110, 90, 16, 10, ["Accessibility Support", "Hospitality"], {2: 1, 5: 1, 9: 1}, 6000, "Nandini Iyer", "SPK-05", None, ["wheelchair_access", "accessible_seating"]),
    ("EVT-011", "FinTech & Distributed Ledger Pitch", "Tech", 4, 230, 90, 20, 8, ["Audio/AV", "Hospitality"], {2: 1, 6: 1}, 8000, "Arjun Deshmukh", "SPK-06", 3, ["wheelchair_access", "ramp"]),
    # Day 2 (Slots 28..55) — includes Featured Speaker EVT-014 and 200-Person Workshop EVT-016 in VEN-08
    ("EVT-012", "Autonomous Drone Navigation Trials", "Robotics", 4, 820, 120, 30, 6, ["Tech Support", "Medical/First Aid", "Crowd Control"], {1: 1, 6: 1, 8: 1}, 10500, "Capt. Devraj Singh", None, 2, ["wheelchair_access", "ramp"]),
    ("EVT-013", "Interactive Graphics & Simulation Lab", "Workshop", 3, 350, 90, 31, 7, ["Tech Support", "Audio/AV"], {2: 1, 3: 1, 6: 1}, 8000, "Ishaan Chatterjee", "SPK-07", 1, ["wheelchair_access"]),
    ("EVT-014", "Silicon Frontier: Next-Gen AI Accelerators Keynote", "Keynote", 5, 920, 90, 34, 3, ["Audio/AV", "Hospitality", "Security"], {1: 1, 2: 1, 4: 1, 9: 1}, 12500, "Dr. Kenji Takahashi", "SPK-08", 2, ["wheelchair_access", "accessible_seating"]),
    ("EVT-015", "CleanTech & Smart Campus Symposium", "Tech", 3, 210, 90, 30, 8, ["Hospitality", "Accessibility Support"], {2: 1, 5: 1}, 7000, "Priya Sundaram", "SPK-09", 4, ["wheelchair_access", "ramp"]),
    ("EVT-016", "Applied AI & Edge Robotics Workshop (200 Seats)", "Workshop", 4, 200, 120, 38, 8, ["Tech Support", "Audio/AV"], {2: 1, 3: 1, 6: 1}, 7500, "Harshvardhan Joshi", None, 5, ["wheelchair_access", "accessible_seating"]),
    ("EVT-017", "Street Choreography Showdown", "Cultural", 4, 1250, 120, 40, 2, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 12000, "Tanya Kapoor", None, None, ["wheelchair_access", "ramp"]),
    ("EVT-018", "Hackathon Mid-Point Architecture Review", "Flagship", 4, 760, 90, 41, 4, ["Tech Support", "Hospitality"], {2: 1, 6: 1}, 9000, "Vikramaditya Rao", None, 1, ["wheelchair_access", "accessible_seating"]),
    ("EVT-019", "Open-Source Model Evaluation Clinic", "Workshop", 2, 115, 90, 42, 10, ["Tech Support"], {2: 1, 6: 1}, 5500, "Pranav Gupta", None, 5, ["wheelchair_access"]),
    ("EVT-020", "Algorithmic Quantitative Trading Sprint", "Tech", 3, 215, 90, 47, 8, ["Tech Support"], {2: 1, 6: 1}, 7000, "Nikhil Bansal", None, 3, ["wheelchair_access", "ramp"]),
    ("EVT-021", "Indie Acoustic Night", "Cultural", 4, 840, 120, 48, 6, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 5: 1}, 10500, "Ira Sen", None, None, ["wheelchair_access", "accessible_seating"]),
    # Day 3 (Slots 56..83)
    ("EVT-022", "Quantum Fault-Tolerance Colloquium", "Keynote", 3, 360, 90, 58, 7, ["Audio/AV", "Hospitality"], {2: 1, 9: 1}, 7500, "Dr. Kavita Menon", "SPK-10", None, ["wheelchair_access"]),
    ("EVT-023", "Founder Term-Sheet & Seed Clinic", "Workshop", 2, 105, 90, 59, 10, ["Hospitality"], {2: 1, 5: 1}, 5000, "Sameer Parekh", None, 3, ["wheelchair_access", "accessible_seating"]),
    ("EVT-024", "RoboWars Heavyweight Finals", "Robotics", 5, 620, 120, 62, 5, ["Tech Support", "Medical/First Aid", "Security", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 13000, "Siddharth Verma", None, 2, ["wheelchair_access", "ramp"]),
    ("EVT-025", "Collegiate Systems Design Finals", "Tech", 3, 190, 120, 63, 9, ["Tech Support", "Audio/AV"], {1: 1, 3: 1, 6: 1}, 8000, "Harshvardhan Joshi", None, 5, ["wheelchair_access", "accessible_seating"]),
    ("EVT-026", "Stage Drama & Satire Finale", "Cultural", 3, 740, 90, 66, 4, ["Stage Management", "Audio/AV"], {1: 1, 4: 1, 5: 1}, 9000, "Aarav Sengupta", None, None, ["wheelchair_access", "accessible_seating"]),
    ("EVT-027", "Campus Startup Demo Expo", "Tech", 2, 195, 90, 67, 8, ["Hospitality", "Tech Support"], {2: 1, 5: 1, 6: 1}, 6500, "Rhea Choudhury", None, 3, ["wheelchair_access", "ramp"]),
    ("EVT-028", "36H Hackathon Grand Finale & Awards", "Flagship", 5, 960, 120, 70, 3, ["Tech Support", "Audio/AV", "Hospitality", "Accessibility Support"], {1: 1, 2: 1, 4: 1, 6: 1, 9: 1}, 13500, "Vikramaditya Rao", "SPK-03", 1, ["wheelchair_access", "accessible_seating"]),
    ("EVT-029", "Headliner Concert & Cultural Closing", "Flagship", 5, 1650, 120, 76, 1, ["Audio/AV", "Stage Management", "Crowd Control", "Security", "Medical/First Aid"], {1: 2, 4: 2, 7: 1, 8: 2, 9: 1}, 16000, "Festival Cultural Council", "SPK-11", 4, ["wheelchair_access", "ramp"]),
    ("EVT-030", "Valedictory & Honours Ceremony", "Keynote", 2, 720, 60, 77, 4, ["Hospitality", "Audio/AV"], {1: 1, 2: 1}, 6500, "Dean of Student Affairs", None, None, ["wheelchair_access", "accessible_seating"]),
]

DEPENDENCY_CODES: List[Tuple[str, str]] = [
    ("EVT-001", "EVT-007"),
    ("EVT-005", "EVT-018"),
    ("EVT-018", "EVT-028"),
    ("EVT-006", "EVT-024"),
    ("EVT-009", "EVT-029"),
]

VOLUNTEER_FIRST_NAMES = [
    "Aarav", "Diya", "Vihaan", "Ananya", "Reyansh", "Isha", "Advait", "Kavya", "Arjun", "Mira",
    "Kabir", "Saanvi", "Rohan", "Neha", "Siddharth", "Pooja", "Pranav", "Riya", "Karthik", "Tanvi",
    "Aditya", "Shruti", "Nikhil", "Megha", "Harsh", "Nandini", "Varun", "Aditi", "Rahul", "Sneha",
    "Dev", "Kritika", "Yash", "Ira", "Manav", "Zoya", "Akash", "Simran", "Gaurav", "Tara",
    "Kunal", "Bhavya", "Ayaan", "Divya", "Samarth", "Palak", "Ritvik", "Nitya", "Chirag", "Manya",
]

DEPARTMENTS = ["Computer Science", "Electronics", "Mechanical", "Design", "Civil", "Electrical", "Management", "Media Tech"]


def seed_database_if_empty(db: Session) -> bool:
    Base.metadata.create_all(bind=engine)
    if db.query(Festival).count() > 0:
        return False
    _populate_baseline_festival(db)
    return True


def reset_festival_to_baseline(db: Session, actor_username: str = "organizer", actor_role: str = "admin") -> Dict[str, int]:
    """Drops and cleanly rebuilds the baseline festival with a verified OR-Tools CP-SAT starting plan (v1)."""
    db.expunge_all()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    summary = _populate_baseline_festival(db)
    record_audit_log(
        db=db,
        actor_username=actor_username,
        actor_role=actor_role,
        action="STARTING_PLAN_RESET",
        module="planner",
        target_type="festival",
        target_id="AURA-2027",
        summary="Reset festival to verified CP-SAT Starting Plan v1 (INR 5,00,000 remaining, 30/30 events).",
        festival_id=1,
        after_state=summary,
        auto_commit=True,
    )
    return summary


def _populate_baseline_festival(db: Session) -> Dict[str, int]:
    # 1. Roles & Permissions
    all_perm_codes = sorted({p for perms in ROLE_PERMISSIONS.values() for p in perms})
    perm_objs: Dict[str, Permission] = {}
    for code in all_perm_codes:
        p = Permission(code=code, description=f"Permission {code}")
        db.add(p)
        perm_objs[code] = p
    db.flush()

    for r_name in ROLE_PERMISSIONS:
        role_row = Role(name=r_name, description=f"{r_name.title()} role")
        db.add(role_row)
        db.flush()
        for p_code in ROLE_PERMISSIONS[r_name]:
            db.add(RolePermission(role_id=role_row.id, permission_id=perm_objs[p_code].id))

    pw_hash = hash_password(DEFAULT_ACCESS_CODE)
    for uname, fname, rname in [
        ("admin", "Aarav Kulkarni", "admin"),
        ("organizer", "Dr. Maya Krishnan", "organizer"),
        ("finance", "Raghavendra Menon", "finance"),
    ]:
        db.add(User(username=uname, full_name=fname, email=f"{uname}@festivalos.local", hashed_password=pw_hash, role_name=rname))

    # 2. Festival Record (Clock at Slot 12 = Day 1 14:00; 5 morning events already completed)
    fest = Festival(
        code="AURA-2027",
        name="AURA 2027 — Collegiate Festival Planner",
        tagline="5,000 Attendees · 50 Volunteers · 10 Venues · 30 Events · ₹5,00,000 Remaining",
        expected_attendees=5000,
        current_schedule_version=1,
        current_clock_slot=12,
        weather_state="clear",
        time_of_day="day",
        status="live",
    )
    db.add(fest)
    db.flush()

    # 3. Budget (INR 6,50,000 base + INR 3,50,000 sponsors - INR 5,00,000 sunk = exact INR 5,00,000 remaining)
    db.add(Budget(
        festival_id=fest.id,
        initial_base_pool=650000,
        sponsor_contributions=350000,
        sunk_pre_festival_spend=500000,
        contingency_reserve=50000,
        direct_budget_cut=0,
    ))
    db.add(Expense(
        festival_id=fest.id,
        category="Pre-Festival",
        description="Committed pre-festival setup & Day-1 morning completed events",
        amount=500000,
        expense_status="actual",
        approved_by="finance",
    ))

    # 4. Venues (10)
    for code, name, vtype, zone, cap, outdoor, wproof, cost, px, pz, dw, dh, dd, col, acc in VENUES_SEED:
        db.add(Venue(
            festival_id=fest.id,
            code=code,
            name=name,
            venue_type=vtype,
            zone=zone,
            capacity=cap,
            live_occupancy=int(cap * 0.45),
            is_outdoor=outdoor,
            is_weatherproof=wproof,
            status="open",
            base_cost=cost,
            facilities_json=json.dumps(["PA Audio", "Projector", "Wi-Fi"]),
            accessibility_features_json=json.dumps(acc),
            has_backup_power=True,
            has_redundant_network=True,
            pos_x=px,
            pos_y=0.0,
            pos_z=pz,
            dim_w=dw,
            dim_h=dh,
            dim_d=dd,
            color_hex=col,
        ))
    db.flush()

    # 5. Sponsors (5 -> Total INR 3,50,000; SPN-01 = INR 1,50,000)
    for code, name, tier, amt, deliv, ev_codes, risk_lvl in SPONSORS_SEED:
        db.add(Sponsor(
            festival_id=fest.id,
            code=code,
            name=name,
            tier=tier,
            contribution_amount=amt,
            committed_amount=amt,
            deliverables_json=json.dumps(deliv),
            restrictions_json=json.dumps([]),
            associated_event_codes_json=json.dumps(ev_codes),
            status="active",
            dependency_risk_level=risk_lvl,
        ))
    db.flush()

    # 6. Equipment pools (9)
    for code, name, cat, tot, avail, cond, hrs, interval, ucost in RESOURCES_SEED:
        db.add(Resource(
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
        ))
    db.flush()

    # 7. Volunteers (50)
    for idx in range(50):
        fname = VOLUNTEER_FIRST_NAMES[idx % len(VOLUNTEER_FIRST_NAMES)]
        vol = Volunteer(
            festival_id=fest.id,
            code=f"VOL-{idx + 1:03d}",
            name=f"{fname} #{idx + 1:02d}",
            department=DEPARTMENTS[idx % len(DEPARTMENTS)],
            masked_contact=f"+91-XXXXXX-{4100 + idx}",
            personal_phone=f"+91-98201{4100 + idx}",
            is_available=True,
            max_total_slots=24,
            status="active",
        )
        db.add(vol)
        db.flush()
        sk1 = SKILLS_CATALOG[idx % len(SKILLS_CATALOG)]
        sk2 = SKILLS_CATALOG[(idx + 3) % len(SKILLS_CATALOG)]
        sk3 = SKILLS_CATALOG[(idx + 5) % len(SKILLS_CATALOG)]
        for sk_name in sorted({sk1, sk2, sk3}):
            db.add(VolunteerSkill(volunteer_id=vol.id, skill_name=sk_name, proficiency_level=3 + (idx % 3)))
    db.flush()

    # 8. Events (30) + Dependencies (5)
    ev_by_code: Dict[str, Event] = {}
    for idx, (code, name, cat, prio, att, dur, pref_slot, pref_vid, req_skills, req_eq, b_alloc, spk_name, spk_id, spn_idx, acc_reqs) in enumerate(EVENTS_CATALOG):
        is_morning_completed = idx < 5
        ev = Event(
            festival_id=fest.id,
            code=code,
            name=name,
            description=f"{cat} session ({att} expected attendees, Priority P{prio}).",
            category=cat,
            priority=prio,
            expected_attendees=att,
            checked_in_count=att if is_morning_completed else 0,
            required_venue_capacity=att,
            duration_minutes=dur,
            setup_minutes=30,
            teardown_minutes=30,
            preferred_start_slot=pref_slot,
            preferred_venue_id=pref_vid,
            required_volunteers=3 if att >= 800 else 2,
            required_skills_json=json.dumps(req_skills),
            required_equipment_json=json.dumps({str(k): v for k, v in req_eq.items()}),
            budget_allocation=(b_alloc if is_morning_completed else b_alloc + 3200),
            organizer_name=f"{cat} Lead",
            speaker_id=spk_id,
            speaker_name=spk_name if spk_id else None,
            speaker_available=True,
            speaker_strictly_required=bool(spk_id == "SPK-08"),
            sponsor_id=spn_idx,
            accessibility_requirements_json=json.dumps(acc_reqs),
            requires_network=(cat in ("Tech", "Workshop", "Flagship")),
            requires_heavy_power=(cat in ("Robotics", "Flagship", "Cultural")),
            status="Planned",
            earliest_start_slot=0 if is_morning_completed else 13,
        )
        db.add(ev)
        db.flush()
        ev_by_code[code] = ev

    for pre_code, dep_code in DEPENDENCY_CODES:
        db.add(EventDependency(
            festival_id=fest.id,
            prereq_event_id=ev_by_code[pre_code].id,
            dependent_event_id=ev_by_code[dep_code].id,
            dependency_type="finish_to_start",
        ))
    db.flush()

    # 9. Solve Starting Plan (v1) via Google OR-Tools CP-SAT
    ctx = build_optimization_context_from_db(db, festival_id=fest.id, allow_cancellations=False, use_current_clock=False)
    baseline_weights = ObjectiveWeights(
        strategy_code="STARTING_PLAN",
        strategy_name="Feasible Starting Plan (OR-Tools CP-SAT)",
        preferred_venue_bonus=20_000,
        preferred_slot_penalty=4_000,
    )
    opt_out = solve_festival_schedule(ctx, weights=baseline_weights, time_limit_seconds=2.5)
    if opt_out.solver_status not in ("OPTIMAL", "FEASIBLE") or not opt_out.all_constraints_valid:
        raise RuntimeError(
            f"Starting plan CP-SAT solve failed ({opt_out.solver_status}): {opt_out.infeasibility_reasons}"
        )

    persist_optimization_run(db, fest.id, "starting_plan", opt_out)
    alloc_dicts = [asdict(a) for a in opt_out.allocations]
    apply_allocations_in_transaction(
        db=db,
        festival_id=fest.id,
        allocations_dicts=alloc_dicts,
        version_label="v1 — Feasible Starting Plan (30/30 Events Scheduled)",
        trigger_source="starting_plan",
        actor_username="planner",
        set_as_baseline=True,
    )

    # Fix Day-1 morning events (< slot 12) as Completed (immutable during all subsequent updates)
    for idx in range(5):
        ev = ev_by_code[f"EVT-{idx + 1:03d}"]
        ev.status = "Completed"
    db.flush()

    # Refresh v1 snapshot so Completed status is recorded in the v1 baseline snapshot
    sched = db.query(Schedule).filter(Schedule.festival_id == fest.id).first()
    if sched:
        v1 = db.query(ScheduleVersion).filter(ScheduleVersion.schedule_id == sched.id, ScheduleVersion.version_number == 1).first()
        if v1:
            v1.snapshot_json = json.dumps(serialize_current_schedule_snapshot(db, fest.id))

    db.commit()
    return {
        "events": 30,
        "completed_events": 5,
        "venues": 10,
        "volunteers": 50,
        "attendees": 5000,
        "remaining_budget_inr": 500000,
    }
