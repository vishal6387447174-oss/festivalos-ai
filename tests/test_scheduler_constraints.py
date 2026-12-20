"""
Tests for OR-Tools CP-SAT Scheduling & All 12 Hard Constraints (Section 7 & Section 35):
- Scheduling
- Venue conflicts
- Capacity constraints
- Volunteer conflicts, staffing & skills
- Equipment conflicts
- Budget limits & infeasibility explanation
- Event dependencies
- Accessibility requirements
- Completed-event immutability
"""
from __future__ import annotations

import copy
from constraints.constraint_builder import (
    EquipmentSpec,
    EventAllocationResult,
    EventSpec,
    OptimizationContext,
    VenueSpec,
    VolunteerSpec,
)
from scheduler.cpsat_scheduler import solve_festival_schedule
from validation.schedule_validator import validate_schedule


def _make_synthetic_ctx() -> OptimizationContext:
    venues = [
        VenueSpec(
            id=1, code="V1", name="Main Hall", capacity=1000, base_cost=5000,
            accessibility_features=["wheelchair_access", "ramp", "accessible_seating", "hearing_assistance"],
        ),
        VenueSpec(
            id=2, code="V2", name="Tech Room", capacity=300, base_cost=2000,
            accessibility_features=["wheelchair_access"],
        ),
    ]
    vols = [
        VolunteerSpec(id=1, code="W1", name="Alice", skills=["Audio/AV", "Tech Support"]),
        VolunteerSpec(id=2, code="W2", name="Bob", skills=["Crowd Control", "Stage Management"]),
        VolunteerSpec(id=3, code="W3", name="Cara", skills=["Audio/AV", "Crowd Control"]),
        VolunteerSpec(id=4, code="W4", name="Dan", skills=["Tech Support", "Security"]),
    ]
    equip = [
        EquipmentSpec(id=1, code="EQ1", name="Audio Rig", category="Audio", total_quantity=1, available_quantity=1),
        EquipmentSpec(id=2, code="EQ2", name="Projector", category="Visual", total_quantity=2, available_quantity=2),
    ]
    events = [
        EventSpec(
            id=1, code="E1", name="Completed Morning Keynote", category="Keynote", priority=5,
            expected_attendees=800, required_venue_capacity=800, duration_minutes=60,
            required_volunteers=2, required_skills=["Audio/AV"], required_equipment={1: 1},
            budget_allocation=10000, accessibility_requirements=["wheelchair_access", "hearing_assistance"],
            status="Completed", baseline_venue_id=1, baseline_start_slot=2, locked_volunteer_ids=[1, 2],
        ),
        EventSpec(
            id=2, code="E2", name="Qualifier Round", category="Tech", priority=4,
            expected_attendees=250, required_venue_capacity=250, duration_minutes=90,
            required_volunteers=2, required_skills=["Tech Support"], required_equipment={1: 1, 2: 1},
            budget_allocation=8000, accessibility_requirements=["wheelchair_access"],
            earliest_start_slot=10,
        ),
        EventSpec(
            id=3, code="E3", name="Grand Finals (Depends on E2)", category="Flagship", priority=5,
            expected_attendees=700, required_venue_capacity=700, duration_minutes=90,
            required_volunteers=2, required_skills=["Audio/AV", "Crowd Control"], required_equipment={1: 1, 2: 1},
            budget_allocation=12000, accessibility_requirements=["wheelchair_access", "accessible_seating"],
            earliest_start_slot=10,
        ),
    ]
    return OptimizationContext(
        events=events,
        venues=venues,
        volunteers=vols,
        equipment=equip,
        dependencies=[(2, 3)],
        available_budget=50000,
        allow_cancellations=False,
    )


def test_cpsat_scheduling_dependencies_capacity_equipment_and_completed_lock():
    ctx = _make_synthetic_ctx()
    out = solve_festival_schedule(ctx)
    assert out.solver_status in ("OPTIMAL", "FEASIBLE")
    assert out.all_constraints_valid is True
    assert out.scheduled_count == 3

    by_id = {a.event_id: a for a in out.allocations}
    # Completed event E1 strictly untouched at venue 1, slot 2
    assert by_id[1].venue_id == 1
    assert by_id[1].start_slot == 2
    assert by_id[1].status_after == "Completed"

    # Capacity & Accessibility: E3 (700 pax + accessible_seating) MUST be placed in Venue 1 (cap 1000), not Venue 2 (cap 300)
    assert by_id[3].venue_id == 1

    # Dependency: E3 must start >= E2 end_slot
    assert by_id[3].start_slot >= by_id[2].end_slot

    # Equipment EQ1 only has quantity 1! So E2 and E3 full buffer windows [occ_start, occ_end) cannot overlap!
    assert by_id[2].occ_end_slot <= by_id[3].occ_start_slot or by_id[3].occ_end_slot <= by_id[2].occ_start_slot


def test_validator_catches_venue_conflict_capacity_overflow_volunteer_and_equipment_conflicts():
    ctx = _make_synthetic_ctx()
    # Craft an intentionally invalid schedule violating capacity, venue overlap, volunteer overlap, and equipment limit
    bad_allocs = [
        EventAllocationResult(
            event_id=1, event_code="E1", event_name="Completed", scheduled=True, status_after="Completed",
            venue_id=1, venue_name="Main Hall", start_slot=2, end_slot=4, occ_start_slot=1, occ_end_slot=5,
            time_label="Day 1", assigned_volunteer_ids=[1, 2], assigned_equipment={1: 1}, was_completed_locked=True,
        ),
        EventAllocationResult(
            event_id=2, event_code="E2", event_name="Qual", scheduled=True, status_after="Scheduled",
            venue_id=2, venue_name="Tech Room", start_slot=14, end_slot=17, occ_start_slot=13, occ_end_slot=18,
            time_label="Day 1", assigned_volunteer_ids=[1, 4], assigned_equipment={1: 1, 2: 1}, direct_cost=10000,
        ),
        EventAllocationResult(
            event_id=3, event_code="E3", event_name="Finals", scheduled=True, status_after="Scheduled",
            # Capacity 700 placed into Venue 2 (cap 300) at SAME overlapping slot 14, same volunteer 1, same equipment 1!
            venue_id=2, venue_name="Tech Room", start_slot=14, end_slot=17, occ_start_slot=13, occ_end_slot=18,
            time_label="Day 1", assigned_volunteer_ids=[1, 2], assigned_equipment={1: 1, 2: 1}, direct_cost=14000,
        ),
    ]
    valid, checks = validate_schedule(bad_allocs, ctx)
    assert valid is False
    failed_codes = {c.constraint_code for c in checks if not c.passed}
    assert "HC-01" in failed_codes  # Capacity violation
    assert "HC-02" in failed_codes  # Venue overlap
    assert "HC-03" in failed_codes  # Volunteer overlap
    assert "HC-04" in failed_codes  # Equipment double-booked
    assert "HC-09" in failed_codes  # Dependency E3 started before E2 ended
    assert "HC-11" in failed_codes  # Venue 2 lacks accessible_seating


def test_budget_limit_infeasibility_returns_clear_explanation():
    ctx = copy.deepcopy(_make_synthetic_ctx())
    ctx.available_budget = 5000  # Too low for mandatory E2 + E3 (> 20,000 INR)
    ctx.allow_cancellations = False
    out = solve_festival_schedule(ctx)
    assert out.solver_status == "INFEASIBLE"
    assert out.is_proven_optimal is False
    assert len(out.infeasibility_reasons) > 0
    assert any("budget" in r.lower() or "expenditure" in r.lower() for r in out.infeasibility_reasons)