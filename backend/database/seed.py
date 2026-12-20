"""
Synthetic Festival Seed & Baseline Reset Engine for FESTIVALOS AI.
Seeds "AURA 2027" at exact specification scale:
  - 5,000 Expected Attendees (with scannable synthetic QR registrations & check-ins)
  - 50 Volunteers across 8 skill domains (with confidential PII protection)
  - 10 Realistic Campus Venues with 3D Digital Twin spatial geometry
  - 30 Realistic Events with dependencies, skills, equipment, accessibility & buffers
  - INR 5,00,000 Remaining Operational Budget + 5 Sponsors
  - Genuine OR-Tools CP-SAT Baseline Schedule (Schedule v1)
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
    AccessibilityRequirement,
    AgentRun,
    Approval,
    Attendance,
    AuditLog,
    Budget,
    ConstraintResult,
    Event,
    EventDependency,
    Expense,
    Festival,
    Incident,
    IncidentImpact,
    MaintenanceRecord,
    Notification,
    OptimizationRun,
    Permission,
    RecoveryPlan,
    Registration,
    Resource,
    ResourceReservation,
    Risk,
    Role,
    RolePermission,
    Schedule,
    ScheduleVersion,
    Simulation,
    Sponsor,
    TransportRoute,
    User,
    Venue,
    Volunteer,
    VolunteerShift,
    VolunteerSkill,
)
from scheduler.cpsat_scheduler import ObjectiveWeights, solve_festival_schedule
from services.audit_service import record_audit_log
from services.risk_service import evaluate_predictive_maintenance, refresh_operational_risks
from services.scheduling_service import (
    apply_allocations_in_transaction,
    build_optimization_context_from_db,
    persist_optimization_run,
)

DEMO_ACCESS_CODE = os.getenv("FESTIVALOS_DEMO_PASS", "FestOS@2027!")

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

VENUES_SEED = [
    # (code, name, type, zone, cap, outdoor, weatherproof, cost, x, z, w, h, d, color, acc_features)
    ("VEN-01", "Convocation Grand Auditorium", "Auditorium", "Central Quad", 1800, False, True, 6500, 0.0, -18.0, 26.0, 14.0, 20.0, "#2563eb",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom", "hearing_assistance"]),
    ("VEN-02", "Horizon Main Outdoor Arena", "Outdoor Arena", "East Grounds", 1500, True, False, 5500, 48.0, -10.0, 28.0, 9.0, 24.0, "#7c3aed",
     ["wheelchair_access", "ramp", "accessible_restroom"]),
    ("VEN-03", "Turing Innovation Center Hall", "Indoor Hall", "North Tech Park", 1000, False, True, 4800, -24.0, -40.0, 20.0, 12.0, 16.0, "#0ea5e9",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom", "hearing_assistance"]),
    ("VEN-04", "Ramanujan Plenary Theater", "Theater", "Central Quad", 800, False, True, 4000, 22.0, -36.0, 18.0, 11.0, 16.0, "#6366f1",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom", "hearing_assistance"]),
    ("VEN-05", "Cybernetics & Robotics Dome", "Indoor Arena", "North Tech Park", 650, False, True, 3500, 4.0, -46.0, 18.0, 10.0, 18.0, "#06b6d4",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom"]),
    ("VEN-06", "Starlight Covered Amphitheater", "Amphitheater", "South Cultural Lawn", 900, True, True, 3800, 6.0, 28.0, 24.0, 8.5, 20.0, "#8b5cf6",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom"]),
    ("VEN-07", "Quantum AI Systems Lab", "Tech Lab", "North Tech Park", 400, False, True, 2500, -46.0, -32.0, 15.0, 9.0, 14.0, "#14b8a6",
     ["wheelchair_access", "ramp", "accessible_restroom", "hearing_assistance"]),
    ("VEN-08", "Heritage Seminar Pavilion", "Indoor Hall", "West Academic Block", 320, False, True, 2000, -44.0, 6.0, 16.0, 8.5, 14.0, "#3b82f6",
     ["wheelchair_access", "ramp", "accessible_restroom"]),
    ("VEN-09", "Nexus E-Sports & Media Studio", "Studio", "East Grounds", 240, False, True, 1700, 44.0, 22.0, 14.0, 8.0, 13.0, "#a855f7",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom"]),
    ("VEN-10", "Founders Executive Boardroom", "Workshop Room", "West Academic Block", 160, False, True, 1200, -38.0, 32.0, 13.0, 7.5, 12.0, "#38bdf8",
     ["wheelchair_access", "ramp", "accessible_seating", "accessible_restroom", "hearing_assistance"]),
]

SPONSORS_SEED = [
    ("SPN-01", "Apex Cloud Systems", "Title", 130000, ["Main Keynote Branding", "Hackathon Cloud Credits", "Stage LED Banner"], ["EVT-001", "EVT-005", "EVT-028"], "high"),
    ("SPN-02", "NovaChip Semiconductors", "Platinum", 90000, ["Robotics Arena Naming", "Hardware Lab Booth"], ["EVT-006", "EVT-014", "EVT-024"], "high"),
    ("SPN-03", "FinVerse Digital Payments", "Gold", 60000, ["QR Registration Portal Co-Brand", "FinTech Pitch Prize"], ["EVT-011", "EVT-020"], "medium"),
    ("SPN-04", "GreenGrid Mobility", "Gold", 40000, ["EV Campus Shuttle Branding", "Sustainability Panel"], ["EVT-015", "EVT-029"], "low"),
    ("SPN-05", "DevGuild Open Source Labs", "Ecosystem", 30000, ["Workshop Mentor Swag", "CTF Leaderboard"], ["EVT-008", "EVT-019"], "low"),
]

RESOURCES_SEED = [
    ("RES-01", "Line-Array Concert Audio Rig", "Audio", 8, 8, 94, 42, 100, 35000),
    ("RES-02", "4K Laser Venue Projector", "Projectors", 10, 10, 91, 55, 100, 22000),
    ("RES-03", "RTX AI Workstation Cluster", "Computers", 6, 6, 89, 68, 90, 45000),
    ("RES-04", "DMX Intelligent Stage Lighting", "Lighting", 8, 8, 90, 48, 100, 28000),
    ("RES-05", "Modular Acoustic & Seating Kit", "Furniture", 12, 12, 96, 30, 120, 12000),
    ("RES-06", "Wi-Fi 7 High-Density Mesh Node", "Networking", 10, 10, 93, 60, 100, 18000),
    ("RES-07", "Hydraulic Stage Riser Deck", "Stage", 6, 6, 88, 72, 95, 25000),
    ("RES-08", "Emergency Trauma & AED Medical Kit", "Medical", 12, 12, 99, 20, 120, 15000),
    ("RES-09", "Assistive Hearing & Wheelchair Kit", "Accessibility", 10, 10, 97, 25, 120, 14000),
]

EVENTS_CATALOG = [
    # Day 1 Morning (Completed prior to live clock slot 12 = Day 1 14:00)
    ("EVT-001", "Inaugural Ceremony & Autonomous Future Keynote", "Keynote", 5, 1450, 90, 2, 1, ["Audio/AV", "Crowd Control"], {1: 1, 2: 1, 4: 1, 8: 1}, 12000, "Dr. Aris Thorne", "SPK-01", 1, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-002", "Campus Robotics Safety & Calibration Briefing", "Robotics", 4, 480, 60, 2, 5, ["Tech Support", "Medical/First Aid"], {2: 1, 8: 1}, 7500, "Prof. Meera Nair", "SPK-02", 2, ["wheelchair_access", "ramp"]),
    ("EVT-003", "Full-Stack Cloud Architecture Bootcamp", "Workshop", 3, 320, 90, 3, 7, ["Tech Support"], {2: 1, 3: 1, 6: 1}, 7000, "Rohan Kulkarni", None, 1, ["wheelchair_access", "hearing_assistance"]),
    ("EVT-004", "Classical Fusion & Rhythm Morning Showcase", "Cultural", 3, 680, 90, 4, 6, ["Audio/AV", "Stage Management"], {1: 1, 4: 1}, 8500, "Ananya Sharma", None, 4, ["wheelchair_access", "accessible_seating"]),
    ("EVT-005", "AURA 36-Hour AI Hackathon Kickoff", "Flagship", 5, 850, 90, 5, 3, ["Tech Support", "Networking" if False else "Hospitality"], {1: 1, 2: 1, 6: 2}, 11000, "Vikramaditya Rao", "SPK-03", 1, ["wheelchair_access", "ramp", "accessible_seating"]),
    # Day 1 Afternoon & Evening (Upcoming / Live from slot 13+)
    ("EVT-006", "RoboWars Combat Qualifier Rounds", "Robotics", 5, 580, 120, 14, 5, ["Tech Support", "Medical/First Aid", "Security"], {1: 1, 4: 1, 7: 1, 8: 1}, 11500, "Siddharth Verma", None, 2, ["wheelchair_access", "ramp"]),
    ("EVT-007", "Autonomous Multi-Agent Systems Plenary Panel", "Keynote", 4, 720, 90, 15, 4, ["Audio/AV", "Hospitality"], {1: 1, 2: 1, 9: 1}, 9500, "Dr. Elena Vance", "SPK-04", 1, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-008", "Zero-Day Capture The Flag (CTF) Cyber Arena", "Tech", 4, 340, 120, 15, 7, ["Tech Support", "Security"], {2: 1, 3: 1, 6: 1}, 8500, "Kabir Malhotra", None, 5, ["wheelchair_access", "ramp"]),
    ("EVT-009", "Battle of the Bands — Eastern Preliminaries", "Cultural", 4, 1150, 120, 18, 2, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 12500, "Zoya Merchant", None, 4, ["wheelchair_access", "ramp"]),
    ("EVT-010", "Inclusive Product Design & Accessibility Lab", "Workshop", 3, 140, 90, 16, 10, ["Accessibility Support", "Hospitality"], {2: 1, 5: 1, 9: 1}, 6000, "Nandini Iyer", "SPK-05", None, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-011", "FinTech & Decentralized Systems Founder Pitch", "Tech", 4, 280, 90, 20, 8, ["Audio/AV", "Hospitality"], {2: 1, 6: 1}, 8000, "Arjun Deshmukh", "SPK-06", 3, ["wheelchair_access", "ramp"]),
    # Day 2 (Slots 28..55)
    ("EVT-012", "Autonomous Drone Navigation Trials", "Robotics", 4, 820, 120, 30, 6, ["Tech Support", "Medical/First Aid", "Crowd Control"], {1: 1, 6: 1, 8: 1}, 10500, "Capt. Devraj Singh", None, 2, ["wheelchair_access", "ramp"]),
    ("EVT-013", "Generative 3D Digital Twins Masterclass", "Workshop", 3, 350, 90, 31, 7, ["Tech Support", "Audio/AV"], {2: 1, 3: 1, 6: 1}, 8000, "Ishaan Chatterjee", "SPK-07", 1, ["wheelchair_access", "hearing_assistance"]),
    ("EVT-014", "Silicon Frontier: Next-Gen AI Accelerators Keynote", "Keynote", 5, 920, 90, 34, 3, ["Audio/AV", "Hospitality", "Security"], {1: 1, 2: 1, 4: 1, 9: 1}, 12500, "Dr. Kenji Takahashi", "SPK-08", 2, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-015", "CleanTech & Smart Campus Mobility Symposium", "Tech", 3, 290, 90, 35, 8, ["Hospitality", "Accessibility Support"], {2: 1, 5: 1}, 7000, "Priya Sundaram", "SPK-09", 4, ["wheelchair_access", "ramp"]),
    ("EVT-016", "Valorant & Rocket League Collegiate E-Sports Semi", "Gaming", 3, 210, 120, 36, 9, ["Tech Support", "Audio/AV"], {2: 1, 3: 1, 6: 1}, 7500, "Harshvardhan Joshi", None, 5, ["wheelchair_access", "accessible_seating"]),
    ("EVT-017", "Street Choreography & Hip-Hop Showdown", "Cultural", 4, 1250, 120, 40, 2, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 12000, "Tanya Kapoor", None, None, ["wheelchair_access", "ramp"]),
    ("EVT-018", "AURA Hackathon Mid-Point Architecture Jury", "Flagship", 4, 760, 90, 41, 4, ["Tech Support", "Hospitality"], {2: 1, 6: 1}, 9000, "Vikramaditya Rao", None, 1, ["wheelchair_access", "accessible_seating"]),
    ("EVT-019", "Open-Source LLM Evaluation & Safety Clinic", "Workshop", 2, 145, 90, 42, 10, ["Tech Support"], {2: 1, 6: 1}, 5500, "pranav_g", None, 5, ["wheelchair_access", "hearing_assistance"]),
    ("EVT-020", "Quantitative Algorithmic Trading Challenge", "Tech", 3, 300, 90, 46, 8, ["Tech Support"], {2: 1, 6: 1}, 7000, "Nikhil Bansal", None, 3, ["wheelchair_access", "ramp"]),
    ("EVT-021", "Symphony Under The Stars — Indie Acoustic Night", "Cultural", 4, 840, 120, 48, 6, ["Audio/AV", "Stage Management", "Crowd Control"], {1: 1, 4: 1, 5: 1}, 10500, "Ira Sen", None, None, ["wheelchair_access", "accessible_seating"]),
    # Day 3 (Slots 56..83)
    ("EVT-022", "Quantum Error Correction Research Colloquium", "Keynote", 3, 360, 90, 58, 7, ["Audio/AV", "Hospitality"], {2: 1, 9: 1}, 7500, "Dr. Kavita Menon", "SPK-10", None, ["wheelchair_access", "hearing_assistance"]),
    ("EVT-023", "Venture Venture VC Office Hours & Term-Sheet Clinic", "Workshop", 2, 130, 90, 59, 10, ["Hospitality"], {2: 1, 5: 1}, 5000, "Sameer Parekh", None, 3, ["wheelchair_access", "accessible_seating"]),
    ("EVT-024", "RoboWars Heavyweight Championship Finals", "Robotics", 5, 620, 120, 62, 5, ["Tech Support", "Medical/First Aid", "Security", "Crowd Control"], {1: 1, 4: 1, 7: 1, 8: 1}, 13000, "Siddharth Verma", None, 2, ["wheelchair_access", "ramp", "accessible_seating"]),
    ("EVT-025", "Collegiate E-Sports Grand Championship", "Gaming", 3, 220, 120, 63, 9, ["Tech Support", "Audio/AV"], {1: 1, 3: 1, 6: 1}, 8000, "Harshvardhan Joshi", None, 5, ["wheelchair_access", "accessible_seating"]),
    ("EVT-026", "Theatrical Drama & Social Satire Finale", "Cultural", 3, 740, 90, 66, 4, ["Stage Management", "Audio/AV"], {1: 1, 4: 1, 5: 1}, 9000, "Aarav Sengupta", None, None, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-027", "Campus Startup Demo Day Expo", "Tech", 2, 290, 90, 67, 8, ["Hospitality", "Tech Support"], {2: 1, 5: 1, 6: 1}, 6500, "Rhea Choudhury", None, 3, ["wheelchair_access", "ramp"]),
    ("EVT-028", "AURA 36H Hackathon Grand Finale & Awards", "Flagship", 5, 960, 120, 70, 3, ["Tech Support", "Audio/AV", "Hospitality", "Accessibility Support"], {1: 1, 2: 1, 4: 1, 6: 1, 9: 1}, 13500, "Vikramaditya Rao", "SPK-03", 1, ["wheelchair_access", "accessible_seating", "hearing_assistance"]),
    ("EVT-029", "Starlight Pro-Show & Headliner Concert", "Flagship", 5, 1650, 120, 76, 1, ["Audio/AV", "Stage Management", "Crowd Control", "Security", "Medical/First Aid"], {1: 2, 4: 2, 7: 1, 8: 2, 9: 1}, 16000, "Festival Cultural Council", "SPK-11", 4, ["wheelchair_access", "ramp", "accessible_seating", "hearing_assistance"]),
    ("EVT-030", "Valedictory & Closing Honours Ceremony", "Keynote", 2, 720, 60, 77, 4, ["Hospitality", "Audio/AV"], {1: 1, 2: 1}, 6500, "Dean of Student Affairs", None, None, ["wheelchair_access", "accessible_seating"]),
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
    "Kabir", "Saanvi", "Rohan", "Neha", "Siddharth", "Pooja", "pranav", "Riya", "Karthik", "Tanvi",
    "Aditya", "Shruti", "Nikhil", "Megha", "Harsh", "Nandini", "Varun", "Aditi", "Rahul", "Sneha",
    "Dev", "Kritika", "Yash", "Ira", "Manav", "Zoya", "Akash", "Simran", "Gaurav", "tara",
    "Kunal", "Bhavya", "ayaan", "divya", "samarth", "palak", "ritvik", "nitya", "chirag", "manya",
]

DEPARTMENTS = ["Computer Science", "Electronics", "Mechanical", "Design", "Civil", "Electrical", "Management", "Media Tech"]

TRANSPORT_SEED = [
    ("TRN-01", "Campus EV Shuttle Loop Alpha", "shuttle_loop", 480, 290, ["North Main Gate", "Central Quad"], ["Convocation Auditorium", "Starlight Amphitheater"],
     [[-65, 0, -50], [-25, 0, -25], [0, 0, -10], [8, 0, 25], [45, 0, 15]], True, "low"),
    ("TRN-02", "Tech-to-Arena Express Shuttle Beta", "shuttle_loop", 360, 220, ["North Tech Park", "Turing Hall"], ["Horizon Outdoor Arena", "Nexus Studio"],
     [[-45, 0, -35], [-15, 0, -42], [25, 0, -35], [50, 0, -8]], True, "moderate"),
    ("TRN-03", "North Perimeter Main Parking Zone", "parking_zone", 600, 410, ["North Gate Entry"], ["Shuttle Hub Alpha"],
     [[-65, 0, -52], [-50, 0, -52]], True, "moderate"),
    ("TRN-04", "East Arena Overflow Parking Lot", "parking_zone", 450, 260, ["East Service Road"], ["Horizon Arena West Gate"],
     [[62, 0, -25], [62, 0, 5]], True, "low"),
    ("TRN-05", "Accessibility & Emergency Drop-Off Bay", "parking_zone", 80, 34, ["VIP/Medical Gate"], ["Convocation Ramp", "Turing Step-Free Lobby"],
     [[-12, 0, -12], [12, 0, -12]], True, "low"),
    ("TRN-06", "Central Step-Free Pedestrian Spine", "pedestrian_corridor", 2200, 1180, ["West Academic Block"], ["Central Quad", "East Grounds"],
     [[-48, 0, 4], [-15, 0, 0], [15, 0, 0], [46, 0, 4]], True, "moderate"),
]


def seed_database_if_empty(db: Session) -> bool:
    Base.metadata.create_all(bind=engine)
    if db.query(Festival).count() > 0:
        return False
    _populate_baseline_festival(db)
    return True


def reset_festival_to_baseline(db: Session, actor_username: str = "system", actor_role: str = "admin") -> Dict[str, int]:
    """Drops and cleanly rebuilds the entire synthetic baseline festival with genuine OR-Tools CP-SAT v1 schedule."""
    db.expunge_all()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    summary = _populate_baseline_festival(db)
    record_audit_log(
        db=db,
        actor_username=actor_username,
        actor_role=actor_role,
        action="BASELINE_FESTIVAL_RESET",
        module="judge_mode",
        target_type="festival",
        target_id="AURA-2027",
        summary="Reset complete festival ecosystem to solver-verified Baseline v1 state.",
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

    role_descriptions = {
        "admin": "Full system & security administrator",
        "organizer": "Festival operational planner & recovery approver",
        "finance": "Budget, expense & sponsorship controller",
        "volunteer": "Field shift & QR check-in operator",
        "judge": "Read-only hackathon judge observer",
    }
    for r_name, r_desc in role_descriptions.items():
        role_row = Role(name=r_name, description=r_desc)
        db.add(role_row)
        db.flush()
        for p_code in ROLE_PERMISSIONS[r_name]:
            db.add(RolePermission(role_id=role_row.id, permission_id=perm_objs[p_code].id))

    pw_hash = hash_password(DEMO_ACCESS_CODE)
    demo_users = [
        ("admin", "Aarav Kulkarni (SysAdmin)", "admin@festivalos.local", "admin"),
        ("organizer", "Dr. Maya Krishnan (Chief Convener)", "organizer@festivalos.local", "organizer"),
        ("finance", "Raghavendra Menon (Finance Lead)", "finance@festivalos.local", "finance"),
        ("volunteer", "Diya Deshmukh (Shift Lead)", "volunteer@festivalos.local", "volunteer"),
        ("judge", "Hackathon Jury Panel (Read-Only)", "judge@festivalos.local", "judge"),
    ]
    for uname, fname, email, rname in demo_users:
        db.add(User(username=uname, full_name=fname, email=email, hashed_password=pw_hash, role_name=rname))

    # 2. Festival Master Record (Live Clock at Slot 12 = Day 1 14:00)
    fest = Festival(
        code="AURA-2027",
        name="AURA 2027 — Annual Techno-Cultural & Innovation Convergence",
        tagline="Plan Smarter. Respond Faster. Run Perfect Festivals.",
        expected_attendees=5000,
        current_schedule_version=1,
        current_clock_slot=12,
        weather_state="clear",
        time_of_day="day",
        status="live",
    )
    db.add(fest)
    db.flush()

    # 3. Budget (INR 6,50,000 institutional + INR 3,50,000 sponsors - INR 5,00,000 sunk = exact INR 5,00,000 remaining!)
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
        description="Stage fabrication, campus rigging, artist deposits & Day-1 morning operations",
        amount=500000,
        expense_status="actual",
        approved_by="finance",
    ))

    # 4. Venues (10)
    venue_rows: List[Venue] = []
    for code, name, vtype, zone, cap, outdoor, wproof, cost, px, pz, dw, dh, dd, col, acc in VENUES_SEED:
        v = Venue(
            festival_id=fest.id,
            code=code,
            name=name,
            venue_type=vtype,
            zone=zone,
            capacity=cap,
            live_occupancy=int(cap * 0.35),
            is_outdoor=outdoor,
            is_weatherproof=wproof,
            status="open",
            base_cost=cost,
            facilities_json=json.dumps(["High-Speed Wi-Fi", "Acoustic PA", "Emergency Exits", "CCTV Telemetry"]),
            accessibility_features_json=json.dumps(acc),
            has_backup_power=(zone != "South Cultural Lawn" or True),
            has_redundant_network=True,
            pos_x=px,
            pos_y=0.0,
            pos_z=pz,
            dim_w=dw,
            dim_h=dh,
            dim_d=dd,
            color_hex=col,
        )
        db.add(v)
        venue_rows.append(v)
    db.flush()

    # 5. Sponsors (5 -> Total INR 3,50,000)
    sponsor_rows: List[Sponsor] = []
    for code, name, tier, amt, deliv, ev_codes, risk_lvl in SPONSORS_SEED:
        sp = Sponsor(
            festival_id=fest.id,
            code=code,
            name=name,
            tier=tier,
            contribution_amount=amt,
            committed_amount=amt,
            deliverables_json=json.dumps(deliv),
            restrictions_json=json.dumps(["No competitor logo adjacency on main stage"]),
            associated_event_codes_json=json.dumps(ev_codes),
            status="active",
            dependency_risk_level=risk_lvl,
        )
        db.add(sp)
        sponsor_rows.append(sp)
    db.flush()

    # 6. Resources / Equipment (9 pools)
    for code, name, cat, tot, avail, cond, hrs, interval, ucost in RESOURCES_SEED:
        r = Resource(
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
        db.add(r)
        db.flush()
        db.add(MaintenanceRecord(
            resource_id=r.id,
            record_type="inspection",
            severity="low",
            units_affected=0,
            description=f"Pre-festival calibration & electrical safety sign-off passed ({cond}% health).",
            reported_by="tech_lead",
            status="closed",
        ))

    # 7. Volunteers (50) with 2-3 skills each & protected PII
    for idx in range(50):
        fname = VOLUNTEER_FIRST_NAMES[idx % len(VOLUNTEER_FIRST_NAMES)].title()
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
        is_morning_completed_candidate = idx < 5
        ev = Event(
            festival_id=fest.id,
            code=code,
            name=name,
            description=f"{cat} session at AURA 2027 featuring hands-on college innovation, judged competition, and live audience engagement.",
            category=cat,
            priority=prio,
            expected_attendees=att,
            checked_in_count=int(att * 0.91) if is_morning_completed_candidate else int(att * 0.42),
            required_venue_capacity=att,
            duration_minutes=dur,
            setup_minutes=30,
            teardown_minutes=30,
            preferred_start_slot=pref_slot,
            preferred_venue_id=pref_vid,
            required_volunteers=3 if att >= 800 else 2,
            required_skills_json=json.dumps(req_skills),
            required_equipment_json=json.dumps({str(k): v for k, v in req_eq.items()}),
            budget_allocation=b_alloc,
            organizer_name=f"{cat} Committee Lead",
            speaker_id=spk_id,
            speaker_name=spk_name if spk_id else None,
            speaker_available=True,
            speaker_strictly_required=bool(spk_id == "SPK-08"),
            sponsor_id=spn_idx,
            accessibility_requirements_json=json.dumps(acc_reqs),
            requires_network=(cat in ("Tech", "Workshop", "Gaming", "Flagship")),
            requires_heavy_power=(cat in ("Robotics", "Flagship", "Cultural")),
            status="Planned",
            earliest_start_slot=0 if is_morning_completed_candidate else 13,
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

    # 9. Run genuine Google OR-Tools CP-SAT Solver to generate Baseline Schedule Version 1!
    ctx = build_optimization_context_from_db(db, festival_id=fest.id, allow_cancellations=False, use_current_clock=False)
    baseline_weights = ObjectiveWeights(
        strategy_code="BASELINE",
        strategy_name="Initial CP-SAT Master Schedule",
        preferred_venue_bonus=14_000,
        preferred_slot_penalty=3_500,
    )
    opt_out = solve_festival_schedule(ctx, weights=baseline_weights, time_limit_seconds=6.0)
    if opt_out.solver_status not in ("OPTIMAL", "FEASIBLE") or not opt_out.all_constraints_valid:
        raise RuntimeError(
            f"Baseline CP-SAT solve failed ({opt_out.solver_status}): {opt_out.infeasibility_reasons}"
        )

    persist_optimization_run(db, fest.id, "baseline", opt_out)
    alloc_dicts = [asdict(a) for a in opt_out.allocations]
    apply_allocations_in_transaction(
        db=db,
        festival_id=fest.id,
        allocations_dicts=alloc_dicts,
        version_label="Schedule v1 — OR-Tools CP-SAT Verified Master Baseline",
        trigger_source="baseline_seed",
        actor_username="system",
        set_as_baseline=True,
    )

    # Mark the 5 morning Day-1 events (< slot 12) as Completed (immutable during future crisis recoveries!)
    for idx in range(5):
        ev = ev_by_code[f"EVT-{idx + 1:03d}"]
        ev.status = "Completed"

    # 10. Transport Routes (6) & Accessibility Audits (8)
    for rcode, rname, rtype, cap, load, pick, drop, wpts, wacc, cong in TRANSPORT_SEED:
        db.add(TransportRoute(
            festival_id=fest.id,
            route_code=rcode,
            name=rname,
            route_type=rtype,
            capacity=cap,
            current_load=load,
            pickup_points_json=json.dumps(pick),
            dropoff_points_json=json.dumps(drop),
            waypoints_3d_json=json.dumps(wpts),
            wheelchair_accessible=wacc,
            congestion_level=cong,
            status="active",
        ))

    for i in range(8):
        v_target = venue_rows[i]
        db.add(AccessibilityRequirement(
            festival_id=fest.id,
            code=f"ACC-{i + 1:02d}",
            scope_type="venue_facility" if i < 6 else "campus_route",
            venue_id=v_target.id,
            title=f"Step-Free Ramp & Assistive Access — {v_target.name}",
            features_json=v_target.accessibility_features_json,
            route_waypoints_3d_json=json.dumps([[-12, 0, -12], [v_target.pos_x, 0, v_target.pos_z]]),
            assistance_volunteers_required=2 if v_target.capacity >= 800 else 1,
            compliance_status="verified",
            notes="Verified ramp gradient <= 1:12, tactile paving, and reserved accessible seating.",
        ))

    # 11. Synthetic Attendee Registrations & QR Check-ins (120 scannable demo records representing 5,000 cohort)
    all_events_list = list(ev_by_code.values())
    for r_idx in range(120):
        ev_target = all_events_list[r_idx % len(all_events_list)]
        qr_tok = f"AURA27-QR-{ev_target.code}-{1000 + r_idx}"
        checked = (ev_target.status == "Completed") or (r_idx % 3 != 0)
        reg = Registration(
            festival_id=fest.id,
            event_id=ev_target.id,
            attendee_code=f"ATT-{2001 + r_idx}",
            attendee_name=f"Synthetic Attendee #{r_idx + 1:03d}",
            qr_token=qr_tok,
            requires_accessibility=(r_idx % 12 == 0),
            is_synthetic_demo=True,
            status="checked_in" if checked else "registered",
        )
        db.add(reg)
        db.flush()
        if checked:
            db.add(Attendance(
                registration_id=reg.id,
                event_id=ev_target.id,
                venue_id=ev_target.venue_id,
                check_in_method="qr_scan",
                verified_by="gate_scanner_01",
            ))

    db.add(Notification(
        festival_id=fest.id,
        channel="in_app",
        category="schedule_update",
        severity="info",
        recipient_group="all_organizers",
        title="Baseline Master Schedule v1 Active (OR-Tools CP-SAT Verified)",
        message="All 30 events, 10 venues, 50 volunteers, and 9 equipment pools scheduled with 12/12 hard constraints satisfied. 5 Day-1 morning events completed & locked.",
        delivery_status="delivered",
    ))

    evaluate_predictive_maintenance(db, fest.id)
    refresh_operational_risks(db, fest.id)

    record_audit_log(
        db=db,
        actor_username="system",
        actor_role="admin",
        action="FESTIVAL_INITIALIZED",
        module="core",
        target_type="festival",
        target_id=fest.code,
        summary=f"Initialized AURA 2027 baseline (30 events, 10 venues, 50 volunteers, INR 5,00,000 remaining budget; solver={opt_out.solver_status}).",
        festival_id=fest.id,
    )

    db.commit()
    return {
        "events": 30,
        "completed_events": 5,
        "venues": 10,
        "volunteers": 50,
        "attendees": 5000,
        "remaining_budget_inr": 500000,
    }