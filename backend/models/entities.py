"""
Complete Relational Database Schema (33 Entities) for FESTIVALOS AI.
Implements Section 32 of MASTER_PROMPT.md with foreign keys, indexes, and optimistic versioning.
"""
from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint,
)
from database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=False)


class Permission(Base):
    __tablename__ = "permissions"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(80), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=False)


class RolePermission(Base):
    __tablename__ = "role_permissions"
    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False, index=True)
    permission_id = Column(Integer, ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False, index=True)
    __table_args__ = (UniqueConstraint("role_id", "permission_id", name="uq_role_perm"),)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role_name = Column(String(50), ForeignKey("roles.name"), nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Festival(Base):
    __tablename__ = "festivals"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False, index=True)
    name = Column(String(150), nullable=False)
    tagline = Column(String(255), default="Plan Smarter. Respond Faster. Run Perfect Festivals.")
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
    maintenance_notes = Column(String(255), default="Operational", nullable=False)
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
    masked_contact = Column(String(64), default="+91-XXXXXX-4821", nullable=False)
    personal_phone = Column(String(64), default="CONFIDENTIAL-VAULT", nullable=False)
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


class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("resources.id", ondelete="CASCADE"), nullable=False, index=True)
    record_type = Column(String(40), nullable=False)
    severity = Column(String(24), default="low", nullable=False)
    units_affected = Column(Integer, default=0, nullable=False)
    description = Column(Text, nullable=False)
    reported_by = Column(String(80), default="system", nullable=False)
    status = Column(String(32), default="open", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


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
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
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
    status = Column(String(32), default="open", nullable=False, index=True)
    location_zone = Column(String(64), default="Central Campus", nullable=False)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    parameters_json = Column(Text, default="{}", nullable=False)
    response_team = Column(String(120), default="Campus Operations & Safety Desk", nullable=False)
    action_checklist_json = Column(Text, default="[]", nullable=False)
    escalation_level = Column(Integer, default=1, nullable=False)
    reported_by = Column(String(80), default="organizer", nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class IncidentImpact(Base):
    __tablename__ = "incident_impacts"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    impact_type = Column(String(40), nullable=False)
    entity_type = Column(String(40), nullable=False)
    entity_id = Column(Integer, nullable=True)
    entity_label = Column(String(160), nullable=False)
    financial_delta = Column(Integer, default=0, nullable=False)
    description = Column(Text, nullable=False)


class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), unique=True, nullable=False)
    name = Column(String(120), default="Master Festival Operational Schedule", nullable=False)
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
    run_code = Column(String(40), unique=True, nullable=False, index=True)
    trigger_type = Column(String(40), nullable=False)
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
    passed = Column(Boolean, nullable=False)
    checked_count = Column(Integer, default=0, nullable=False)
    violations_json = Column(Text, default="[]", nullable=False)


class RecoveryPlan(Base):
    __tablename__ = "recovery_plans"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    optimization_run_id = Column(Integer, ForeignKey("optimization_runs.id"), nullable=True)
    plan_code = Column(String(40), unique=True, nullable=False, index=True)
    batch_code = Column(String(40), nullable=False, index=True)
    incident_ids_json = Column(Text, default="[]", nullable=False)
    strategy_code = Column(String(32), nullable=False)
    strategy_name = Column(String(120), nullable=False)
    solver_status = Column(String(32), nullable=False)
    is_proven_optimal = Column(Boolean, default=False, nullable=False)
    base_schedule_version = Column(Integer, nullable=False)
    events_preserved = Column(Integer, nullable=False)
    completed_locked = Column(Integer, nullable=False)
    events_moved_venue = Column(Integer, nullable=False)
    events_delayed = Column(Integer, nullable=False)
    events_rescheduled_time = Column(Integer, nullable=False)
    events_cancelled = Column(Integer, nullable=False)
    total_spend = Column(Integer, nullable=False)
    additional_spend = Column(Integer, nullable=False)
    remaining_budget = Column(Integer, nullable=False)
    venue_utilization_pct = Column(Float, nullable=False)
    volunteer_reassignments = Column(Integer, nullable=False)
    equipment_changes = Column(Integer, nullable=False)
    disruption_score = Column(Integer, nullable=False)
    all_constraints_valid = Column(Boolean, nullable=False)
    allocations_json = Column(Text, nullable=False)
    constraint_checks_json = Column(Text, nullable=False)
    status = Column(String(32), default="proposed", nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Simulation(Base):
    __tablename__ = "simulations"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    sim_code = Column(String(40), unique=True, nullable=False, index=True)
    name = Column(String(160), nullable=False)
    mode = Column(String(32), default="what_if", nullable=False)
    scenario_params_json = Column(Text, nullable=False)
    comparison_json = Column(Text, default="[]", nullable=False)
    sample_allocations_json = Column(Text, default="[]", nullable=False)
    contingency_readiness_score = Column(Integer, default=85, nullable=False)
    is_simulated_only = Column(Boolean, default=True, nullable=False)
    promoted_plan_id = Column(Integer, nullable=True)
    created_by = Column(String(80), default="organizer", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Approval(Base):
    __tablename__ = "approvals"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    approval_code = Column(String(40), unique=True, nullable=False, index=True)
    entity_type = Column(String(40), nullable=False)
    entity_id = Column(Integer, nullable=False)
    title = Column(String(180), nullable=False)
    summary = Column(Text, nullable=False)
    requested_by = Column(String(80), nullable=False)
    required_role = Column(String(40), default="organizer", nullable=False)
    schedule_version_expected = Column(Integer, nullable=False)
    status = Column(String(32), default="pending", nullable=False, index=True)
    decided_by = Column(String(80), nullable=True)
    decided_role = Column(String(40), nullable=True)
    decision_notes = Column(Text, nullable=True)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    channel = Column(String(24), default="in_app", nullable=False)
    category = Column(String(40), nullable=False)
    severity = Column(String(20), default="info", nullable=False)
    recipient_group = Column(String(64), default="all_organizers", nullable=False)
    title = Column(String(180), nullable=False)
    message = Column(Text, nullable=False)
    delivery_status = Column(String(32), default="delivered", nullable=False)
    linked_approval_id = Column(Integer, nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Registration(Base):
    __tablename__ = "registrations"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    attendee_code = Column(String(40), nullable=False, index=True)
    attendee_name = Column(String(120), nullable=False)
    college_org = Column(String(120), default="National Institute of Technology Campus", nullable=False)
    qr_token = Column(String(96), unique=True, nullable=False, index=True)
    requires_accessibility = Column(Boolean, default=False, nullable=False)
    is_synthetic_demo = Column(Boolean, default=True, nullable=False)
    status = Column(String(24), default="registered", nullable=False)
    registered_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    registration_id = Column(Integer, ForeignKey("registrations.id", ondelete="CASCADE"), unique=True, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    check_in_method = Column(String(32), default="qr_scan", nullable=False)
    verified_by = Column(String(80), default="gate_scanner", nullable=False)
    checked_in_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class Risk(Base):
    __tablename__ = "risks"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    risk_code = Column(String(40), nullable=False, index=True)
    category = Column(String(50), nullable=False)
    severity = Column(String(24), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    description = Column(Text, nullable=False)
    affected_entities_json = Column(Text, default="[]", nullable=False)
    supporting_evidence_json = Column(Text, default="[]", nullable=False)
    mitigation_recommendation = Column(Text, nullable=False)
    responsible_person = Column(String(100), default="Chief Operations Lead", nullable=False)
    detection_method = Column(String(40), default="explainable_rule", nullable=False)
    status = Column(String(32), default="open", nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class TransportRoute(Base):
    __tablename__ = "transport_routes"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    route_code = Column(String(32), nullable=False, index=True)
    name = Column(String(140), nullable=False)
    route_type = Column(String(40), nullable=False)
    capacity = Column(Integer, nullable=False)
    current_load = Column(Integer, default=0, nullable=False)
    pickup_points_json = Column(Text, default="[]", nullable=False)
    dropoff_points_json = Column(Text, default="[]", nullable=False)
    waypoints_3d_json = Column(Text, default="[]", nullable=False)
    wheelchair_accessible = Column(Boolean, default=True, nullable=False)
    congestion_level = Column(String(24), default="low", nullable=False)
    status = Column(String(32), default="active", nullable=False)


class AccessibilityRequirement(Base):
    __tablename__ = "accessibility_requirements"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(32), nullable=False, index=True)
    scope_type = Column(String(32), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=True)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=True)
    title = Column(String(160), nullable=False)
    features_json = Column(Text, default="[]", nullable=False)
    route_waypoints_3d_json = Column(Text, default="[]", nullable=False)
    assistance_volunteers_required = Column(Integer, default=1, nullable=False)
    compliance_status = Column(String(32), default="verified", nullable=False)
    notes = Column(String(255), default="", nullable=False)


class AgentRun(Base):
    __tablename__ = "agent_runs"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    orchestrator_run_code = Column(String(40), nullable=False, index=True)
    task_type = Column(String(40), nullable=False)
    agent_id = Column(String(50), nullable=False, index=True)
    agent_name = Column(String(100), nullable=False)
    priority_level = Column(String(24), nullable=False)
    recommendation = Column(Text, nullable=False)
    proposed_actions_json = Column(Text, default="[]", nullable=False)
    evidence_json = Column(Text, default="[]", nullable=False)
    uncertainty_score = Column(Float, default=0.15, nullable=False)
    inference_source = Column(String(64), default="deterministic_rules_engine", nullable=False)
    blocked_by_safety = Column(Boolean, default=False, nullable=False)
    requires_human_approval = Column(Boolean, default=True, nullable=False)
    explainability_json = Column(Text, default="{}", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, nullable=True, index=True)
    actor_username = Column(String(80), nullable=False, index=True)
    actor_role = Column(String(40), nullable=False)
    action = Column(String(80), nullable=False, index=True)
    module = Column(String(64), nullable=False, index=True)
    target_type = Column(String(64), nullable=False)
    target_id = Column(String(64), nullable=False)
    summary = Column(Text, nullable=False)
    before_state_json = Column(Text, default="{}", nullable=False)
    after_state_json = Column(Text, default="{}", nullable=False)
    status = Column(String(24), default="committed", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


Index("ix_events_fest_status", Event.festival_id, Event.status)
Index("ix_incidents_fest_status", Incident.festival_id, Incident.status)
Index("ix_approvals_fest_status", Approval.festival_id, Approval.status)

class HealthSnapshot(Base):
    """Persisted Festival Health Score history (P-002 Section 4) used to explain score changes."""
    __tablename__ = "health_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    festival_id = Column(Integer, ForeignKey("festivals.id", ondelete="CASCADE"), nullable=False, index=True)
    overall_score = Column(Integer, nullable=False)
    categories_json = Column(Text, nullable=False)
    schedule_version = Column(Integer, nullable=False)
    trigger = Column(String(80), default="recalculation", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
