"""
Strict Pydantic v2 Request Validation Schemas for FESTIVALOS AI API.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=3, max_length=128)


class QuickRoleRequest(BaseModel):
    role_name: str = Field(pattern="^(admin|organizer|finance|volunteer|judge)$")


class FestivalCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=3, max_length=160)
    tagline: str = "AI-Powered Festival Operations"
    expected_attendees: int = Field(default=5000, ge=50, le=200000)
    initial_base_pool: int = Field(default=650000, ge=0, le=50000000)
    contingency_reserve: int = Field(default=50000, ge=0, le=10000000)


class FestivalUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=160)
    tagline: Optional[str] = Field(default=None, max_length=200)
    expected_attendees: Optional[int] = Field(default=None, ge=50, le=200000)
    status: Optional[str] = Field(default=None, pattern="^(planning|live|paused|completed)$")
    initial_base_pool: Optional[int] = Field(default=None, ge=0, le=50000000)
    contingency_reserve: Optional[int] = Field(default=None, ge=0, le=10000000)
    direct_budget_cut: Optional[int] = Field(default=None, ge=0, le=50000000)


class EventCreateRequest(BaseModel):
    code: str = Field(min_length=3, max_length=32)
    name: str = Field(min_length=3, max_length=160)
    description: str = "Festival operational event"
    category: str = "Tech"
    priority: int = Field(default=3, ge=1, le=5)
    expected_attendees: int = Field(default=200, ge=10, le=50000)
    duration_minutes: int = Field(default=90, ge=30, le=480)
    setup_minutes: int = Field(default=30, ge=0, le=180)
    teardown_minutes: int = Field(default=30, ge=0, le=180)
    preferred_start_slot: Optional[int] = Field(default=20, ge=0, le=80)
    preferred_venue_id: Optional[int] = None
    required_volunteers: int = Field(default=2, ge=1, le=30)
    required_skills: List[str] = Field(default_factory=list)
    required_equipment: Dict[str, int] = Field(default_factory=dict)
    budget_allocation: int = Field(default=7500, ge=0, le=5000000)
    organizer_name: str = "Operations Team"
    speaker_name: Optional[str] = None
    speaker_id: Optional[str] = None
    accessibility_requirements: List[str] = Field(default_factory=lambda: ["wheelchair_access"])


class EventUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=160)
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    expected_attendees: Optional[int] = Field(default=None, ge=10, le=50000)
    duration_minutes: Optional[int] = Field(default=None, ge=30, le=480)
    required_volunteers: Optional[int] = Field(default=None, ge=1, le=30)
    required_skills: Optional[List[str]] = None
    accessibility_requirements: Optional[List[str]] = None
    budget_allocation: Optional[int] = Field(default=None, ge=0, le=5000000)
    organizer_name: Optional[str] = None
    speaker_name: Optional[str] = None
    status: Optional[str] = None
    venue_id: Optional[int] = None
    start_slot: Optional[int] = Field(default=None, ge=0, le=83)


class VenueCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=3, max_length=140)
    venue_type: str = "Seminar Hall"
    zone: str = "Academic Block"
    capacity: int = Field(ge=20, le=50000)
    is_outdoor: bool = False
    is_weatherproof: bool = True
    base_cost: int = Field(default=4000, ge=0, le=1000000)
    facilities: List[str] = Field(default_factory=list)
    accessibility_features: List[str] = Field(default_factory=lambda: ["wheelchair_access"])
    has_backup_power: bool = True
    has_redundant_network: bool = True
    pos_x: Optional[float] = None
    pos_z: Optional[float] = None


class VenueUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=140)
    venue_type: Optional[str] = None
    zone: Optional[str] = None
    capacity: Optional[int] = Field(default=None, ge=20, le=50000)
    base_cost: Optional[int] = Field(default=None, ge=0, le=1000000)
    status: Optional[str] = Field(default=None, pattern="^(open|closed|maintenance)$")
    is_outdoor: Optional[bool] = None
    is_weatherproof: Optional[bool] = None
    has_backup_power: Optional[bool] = None
    has_redundant_network: Optional[bool] = None
    accessibility_features: Optional[List[str]] = None
    maintenance_notes: Optional[str] = None


class VolunteerCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=120)
    department: str = "Operations"
    personal_phone: str = "+91-90000-00000"
    skills: List[str] = Field(default_factory=lambda: ["Crowd Control"])
    max_total_slots: int = Field(default=24, ge=4, le=48)


class VolunteerUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    department: Optional[str] = None
    is_available: Optional[bool] = None
    skills: Optional[List[str]] = None
    max_total_slots: Optional[int] = Field(default=None, ge=4, le=48)


class ResourceCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=140)
    category: str = "Audio/AV"
    total_quantity: int = Field(ge=1, le=500)
    unit_replacement_cost: int = Field(default=15000, ge=0, le=5000000)


class ResourceUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=140)
    category: Optional[str] = None
    total_quantity: Optional[int] = Field(default=None, ge=1, le=500)
    faulty_quantity: Optional[int] = Field(default=None, ge=0, le=500)
    condition_score: Optional[int] = Field(default=None, ge=0, le=100)
    unit_replacement_cost: Optional[int] = Field(default=None, ge=0, le=5000000)


class SponsorCreateRequest(BaseModel):
    code: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=140)
    tier: str = "Gold"
    contribution_amount: int = Field(ge=1000, le=50000000)
    deliverables: List[str] = Field(default_factory=list)
    associated_event_codes: List[str] = Field(default_factory=list)


class SponsorUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=140)
    tier: Optional[str] = None
    contribution_amount: Optional[int] = Field(default=None, ge=0, le=50000000)
    status: Optional[str] = Field(default=None, pattern="^(active|withdrawn)$")
    deliverables: Optional[List[str]] = None
    associated_event_codes: Optional[List[str]] = None


class IncidentSpecInput(BaseModel):
    incident_type: str = Field(
        pattern="^(venue_closure|speaker_cancellation|sponsor_withdrawal|volunteer_shortage|equipment_failure|severe_weather|power_outage|internet_outage|event_delay|crowd_congestion|transport_disruption|budget_reduction)$"
    )
    title: Optional[str] = None
    severity: str = Field(default="high", pattern="^(critical|high|medium|low)$")
    location_zone: str = "Central Campus"
    venue_id: Optional[int] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)


class MultiCrisisTriggerRequest(BaseModel):
    incidents: List[IncidentSpecInput] = Field(min_length=1)


class PlanDecisionRequest(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")
    decision_notes: str = ""
    expected_schedule_version: Optional[int] = None


class SimulationRunRequest(BaseModel):
    name: str = Field(min_length=3, max_length=150)
    mode: str = Field(default="what_if", pattern="^(what_if|rehearsal)$")
    parameters: Dict[str, Any] = Field(default_factory=dict)


class AIQueryRequest(BaseModel):
    task_type: str = "operational_query"
    prompt_text: str = Field(default="", max_length=2000)
    selected_agent_ids: Optional[List[str]] = None


class ExpenseCreateRequest(BaseModel):
    category: str = "Emergency"
    description: str = Field(min_length=3, max_length=250)
    amount: int = Field(gt=0, le=5000000)
    event_id: Optional[int] = None
    venue_id: Optional[int] = None


class QRCheckInRequest(BaseModel):
    qr_token: str = Field(min_length=4, max_length=128)


class RegistrationCreateRequest(BaseModel):
    event_id: int
    attendee_name: str = Field(min_length=2, max_length=120)
    college_org: str = "Partner University"
    requires_accessibility: bool = False


class EnvironmentUpdateRequest(BaseModel):
    weather_state: Optional[str] = Field(default=None, pattern="^(clear|rain|severe_storm)$")
    time_of_day: Optional[str] = Field(default=None, pattern="^(day|dusk|night)$")
    current_clock_slot: Optional[int] = Field(default=None, ge=0, le=83)


class OfflineSyncCheckRequest(BaseModel):
    client_schedule_version: int
    client_synced_at: str
    queued_qr_tokens: List[str] = Field(default_factory=list)
