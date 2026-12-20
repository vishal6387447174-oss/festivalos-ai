"""
Lean SQLAlchemy Relational Schema for FESTIVALOS Dynamic Festival Planner.
Contains strictly the tables used by the OR-Tools CP-SAT scheduler, sequential disruption pipeline,
100-point case scorer, and 3D campus relocation view.
"""
from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Festival(Base):
    __tablename__ = "festivals"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False)
    name = Column(String(160), nullable=False)
    tagline = Column(String(220), default="", nullable=False)
    expected_attendees = Column(Integer, default=5000, nullable=False)
    current_schedule_version = Column(Integer, default=1, nullable=False)
    current_clock_slot = Column(Integer, default=12, nullable=False)
    weather_state = Column(String(40), default="clear", nullable=False)
    time_of_day = Column(String(20), default="day", nullable=False)
    power_outage_zones_json = Column(Text, default="[]", nullable=False)
    internet_outage_zones_json = Column(Text, default="[]", nullable=False)
    status = Column(String(40), default="live", nullable=False)
    last_synced_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Venue(Base):
    __tablename__ = "venues"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    venue_type = Column(String(50), nullable=False)
    zone = Column(String(50), nullable=False)
    capacity = Column(Integer, nullable=False)
    live_occupancy = Column(Integer, default=0, nullable=False)
    is_outdoor = Column(Boolean, default=False, nullable=False)
    is_weatherproof = Column(Boolean, default=True, nullable=False)
    status = Column(String(32), default="open", nullable=False, index=True)
    base_cost = Column(Integer, default=3000, nullable=False)
    facilities_json = Column(Text, default="[]", nullable=False)
    accessibility_features_json = Column(Text, default="[]", nullable=False)
    has_backup_power = Column(Boolean, default=True, nullable=False)
    has_redundant_network = Column(Boolean, default=True, nullable=False)
    blackout_intervals_json = Column(Text, default="[]", nullable=False)
    pos_x = Column(Float, default=0.0, nullable=False)
    pos_y = Column(Float, default=0.0, nullable=False)
    pos_z = Column(Float, default=0.0, nullable=False)
    dim_w = Column(Float, default=14.0, nullable=False)
    dim_h = Column(Float, default=8.0, nullable=False)
    dim_d = Column(Float, default=14.0, nullable=False)
    color_hex = Column(String(16), default="#3b82f6", nullable=False)


class Sponsor(Base):
    __tablename__ = "sponsors"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    tier = Column(String(40), nullable=False)
    contribution_amount = Column(Integer, nullable=False)
    committed_amount = Column(Integer, nullable=False)
    deliverables_json = Column(Text, default="[]", nullable=False)
    restrictions_json = Column(Text, default="[]", nullable=False)
    associated_event_codes_json = Column(Text, default="[]", nullable=False)
    status = Column(String(32), default="active", nullable=False, index=True)
    dependency_risk_level = Column(String(24), default="medium", nullable=False)


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False, index=True)
    priority = Column(Integer, default=3, nullable=False)
    expected_attendees = Column(Integer, nullable=False)
    checked_in_count = Column(Integer, default=0, nullable=False)
    required_venue_capacity = Column(Integer, nullable=False)
    duration_minutes = Column(Integer, default=90, nullable=False)
    setup_minutes = Column(Integer, default=30, nullable=False)
    teardown_minutes = Column(Integer, default=30, nullable=False)
    preferred_start_slot = Column(Integer, nullable=True)
    preferred_venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    required_volunteers = Column(Integer, default=2, nullable=False)
    required_skills_json = Column(Text, default="[]", nullable=False)
    required_equipment_json = Column(Text, default="{}", nullable=False)
    budget_allocation = Column(Integer, default=8000, nullable=False)
    organizer_name = Column(String(120), nullable=False)
    speaker_id = Column(String(40), nullable=True)
    speaker_name = Column(String(120), nullable=True)
    speaker_available = Column(Boolean, default=True, nullable=False)
    speaker_strictly_required = Column(Boolean, default=False, nullable=False)
    sponsor_id = Column(Integer, ForeignKey("sponsors.id"), nullable=True)
    accessibility_requirements_json = Column(Text, default="[]", nullable=False)
    requires_network = Column(Boolean, default=False, nullable=False)
    requires_heavy_power = Column(Boolean, default=False, nullable=False)
    status = Column(String(32), default="Scheduled", nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True, index=True)
    start_slot = Column(Integer, nullable=True, index=True)
    end_slot = Column(Integer, nullable=True)
    occ_start_slot = Column(Integer, nullable=True)
    occ_end_slot = Column(Integer, nullable=True)
    baseline_venue_id = Column(Integer, nullable=True)
    baseline_start_slot = Column(Integer, nullable=True)
    earliest_start_slot = Column(Integer, default=0, nullable=False)


class EventDependency(Base):
    __tablename__ = "event_dependencies"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    prereq_event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    dependent_event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    dependency_type = Column(String(40), default="finish_to_start", nullable=False)
    __table_args__ = (UniqueConstraint("prereq_event_id", "dependent_event_id", name="uq_event_dep"),)


class Volunteer(Base):
    __tablename__ = "volunteers"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    name = Column(String(120), nullable=False)
    department = Column(String(80), nullable=False)
    is_available = Column(Boolean, default=True, nullable=False, index=True)
    max_total_slots = Column(Integer, default=24, nullable=False)
    unavailable_intervals_json = Column(Text, default="[]", nullable=False)
    status = Column(String(32), default="active", nullable=False)


class VolunteerSkill(Base):
    __tablename__ = "volunteer_skills"
    id = Column(Integer, primary_key=True, index=True)
    volunteer_id = Column(Integer, ForeignKey("volunteers.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(64), nullable=False, index=True)
    proficiency_level = Column(Integer, default=3, nullable=False)


class VolunteerShift(Base):
    __tablename__ = "volunteer_shifts"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    volunteer_id = Column(Integer, ForeignKey("volunteers.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    start_slot = Column(Integer, nullable=False)
    end_slot = Column(Integer, nullable=False)
    attendance_status = Column(String(32), default="assigned", nullable=False)


class Resource(Base):
    __tablename__ = "resources"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    category = Column(String(50), nullable=False)
    total_quantity = Column(Integer, nullable=False)
    available_quantity = Column(Integer, nullable=False)
    faulty_quantity = Column(Integer, default=0, nullable=False)
    condition_score = Column(Integer, default=92, nullable=False)
    operating_hours_logged = Column(Integer, default=40, nullable=False)
    inspection_interval_hours = Column(Integer, default=100, nullable=False)
    maintenance_status = Column(String(40), default="healthy", nullable=False)
    unit_replacement_cost = Column(Integer, default=15000, nullable=False)


class ResourceReservation(Base):
    __tablename__ = "resource_reservations"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    resource_id = Column(Integer, ForeignKey("resources.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    start_slot = Column(Integer, nullable=False)
    end_slot = Column(Integer, nullable=False)
    status = Column(String(32), default="reserved", nullable=False)


class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), unique=True, nullable=False)
    initial_base_pool = Column(Integer, default=650000, nullable=False)
    sponsor_contributions = Column(Integer, default=350000, nullable=False)
    sunk_pre_festival_spend = Column(Integer, default=500000, nullable=False)
    contingency_reserve = Column(Integer, default=50000, nullable=False)
    direct_budget_cut = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(50), nullable=False)
    description = Column(String(255), nullable=False)
    amount = Column(Integer, nullable=False)
    expense_status = Column(String(32), default="committed", nullable=False)
    approved_by = Column(String(80), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    incident_type = Column(String(50), nullable=False, index=True)
    severity = Column(String(24), default="high", nullable=False)
    status = Column(String(32), default="resolved", nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    parameters_json = Column(Text, default="{}", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), unique=True, nullable=False)
    name = Column(String(120), default="Master Festival Schedule", nullable=False)
    active_version_number = Column(Integer, default=1, nullable=False)
    status = Column(String(32), default="published", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class ScheduleVersion(Base):
    __tablename__ = "schedule_versions"
    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    label = Column(String(160), nullable=False)
    trigger_source = Column(String(64), nullable=False)
    recovery_plan_id = Column(Integer, nullable=True)
    snapshot_json = Column(Text, nullable=False)
    created_by = Column(String(80), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    __table_args__ = (UniqueConstraint("schedule_id", "version_number", name="uq_sched_ver"),)


class OptimizationRun(Base):
    __tablename__ = "optimization_runs"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    run_code = Column(String(36), unique=True, nullable=False)
    trigger_type = Column(String(50), nullable=False)
    strategy_code = Column(String(40), nullable=False)
    solver_status = Column(String(32), nullable=False)
    is_proven_optimal = Column(Boolean, default=False, nullable=False)
    objective_value = Column(Float, nullable=True)
    runtime_ms = Column(Float, nullable=False)
    scheduled_count = Column(Integer, default=0, nullable=False)
    cancelled_count = Column(Integer, default=0, nullable=False)
    total_spend = Column(Integer, default=0, nullable=False)
    all_constraints_valid = Column(Boolean, default=False, nullable=False)
    infeasibility_reasons_json = Column(Text, default="[]", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class ConstraintResult(Base):
    __tablename__ = "constraint_results"
    id = Column(Integer, primary_key=True, index=True)
    optimization_run_id = Column(Integer, ForeignKey("optimization_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    constraint_code = Column(String(24), nullable=False)
    constraint_name = Column(String(120), nullable=False)
    passed = Column(Boolean, default=True, nullable=False)
    checked_count = Column(Integer, default=0, nullable=False)
    violations_json = Column(Text, default="[]", nullable=False)
