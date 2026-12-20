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


class EventCreateRequest(BaseModel):
    code: str = Field(min_length=3, max_length=32)
    name: str = Field(min_length=3, max_length=160)
    description: str = "Festival operational event"
    category: str = "Tech"
    priority: int = Field(default=3, ge=1, le=5)
    expected_attendees: int = Field(default=200, ge=10, le=5000)
    duration_minutes: int = Field(default=90, ge=30, le=360)
    setup_minutes: int = Field(default=30, ge=0, le=120)
    teardown_minutes: int = Field(default=30, ge=0, le=120)
    preferred_start_slot: Optional[int] = Field(default=20, ge=0, le=80)
    preferred_venue_id: Optional[int] = None
    required_volunteers: int = Field(default=2, ge=1, le=12)
    required_skills: List[str] = Field(default_factory=list)
    required_equipment: Dict[str, int] = Field(default_factory=dict)
    budget_allocation: int = Field(default=7500, ge=0, le=200000)
    organizer_name: str = "Operations Team"
    speaker_name: Optional[str] = None
    speaker_id: Optional[str] = None
    accessibility_requirements: List[str] = Field(default_factory=lambda: ["wheelchair_access"])


class EventUpdateRequest(BaseModel):
    name: Optional[str] = None
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    expected_attendees: Optional[int] = Field(default=None, ge=10, le=5000)
    budget_allocation: Optional[int] = Field(default=None, ge=0, le=200000)
    status: Optional[str] = None
    venue_id: Optional[int] = None
    start_slot: Optional[int] = None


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
    amount: int = Field(gt=0, le=500000)
    event_id: Optional[int] = None
    venue_id: Optional[int] = None


class QRCheckInRequest(BaseModel):
    qr_token: str = Field(min_length=4, max_length=128)


class RegistrationCreateRequest(BaseModel):
    event_id: int
    attendee_name: str = Field(min_length=2, max_length=120)
    college_org: str = "AURA Partner University"
    requires_accessibility: bool = False


class EnvironmentUpdateRequest(BaseModel):
    weather_state: Optional[str] = Field(default=None, pattern="^(clear|rain|severe_storm)$")
    time_of_day: Optional[str] = Field(default=None, pattern="^(day|dusk|night)$")
    current_clock_slot: Optional[int] = Field(default=None, ge=0, le=83)


class OfflineSyncCheckRequest(BaseModel):
    client_schedule_version: int
    client_synced_at: str
    queued_qr_tokens: List[str] = Field(default_factory=list)