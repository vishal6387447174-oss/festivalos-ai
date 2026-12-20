"""
Constraint models, input/output dataclasses, time-slot utilities, and
deterministic pre-solve feasibility / infeasibility diagnostics for
FESTIVALOS AI's Google OR-Tools CP-SAT Optimization Engine.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

SLOTS_PER_DAY = 28          # 08:00 to 22:00 in 30-minute increments (14 hours)
FESTIVAL_DAYS = 3           # 3-day college festival
TOTAL_SLOTS = SLOTS_PER_DAY * FESTIVAL_DAYS  # 84 slots: 0..83
SLOT_MINUTES = 30
DAY_START_HOUR = 8


def slot_to_day_time(slot: int) -> Tuple[int, str]:
    """Convert global slot (0..83) -> (day_number 1..3, 'HH:MM')."""
    day_idx = slot // SLOTS_PER_DAY
    in_day = slot % SLOTS_PER_DAY
    total_mins = DAY_START_HOUR * 60 + in_day * SLOT_MINUTES
    hh = total_mins // 60
    mm = total_mins % 60
    return day_idx + 1, f"{hh:02d}:{mm:02d}"


def slot_range_label(start_slot: int, duration_slots: int) -> str:
    day, start_str = slot_to_day_time(start_slot)
    _, end_str = slot_to_day_time(start_slot + duration_slots)
    return f"Day {day} {start_str}-{end_str}"


def minutes_to_slots(minutes: int) -> int:
    if minutes <= 0:
        return 0
    return int(math.ceil(minutes / float(SLOT_MINUTES)))


@dataclass
class VenueSpec:
    id: int
    code: str
    name: str
    capacity: int
    is_outdoor: bool = False
    is_weatherproof: bool = True
    status: str = "open"  # open | closed | maintenance
    base_cost: int = 0    # cost per event allocation in INR
    zone: str = "Central"
    accessibility_features: List[str] = field(default_factory=list)
    has_backup_power: bool = True
    has_redundant_network: bool = True
    blackout_intervals: List[Tuple[int, int]] = field(default_factory=list)  # [(start_slot, end_slot)]


@dataclass
class VolunteerSpec:
    id: int
    code: str
    name: str
    skills: List[str] = field(default_factory=list)
    is_available: bool = True
    max_total_slots: int = 24  # 12 hours max across 3 days to guarantee rest
    unavailable_intervals: List[Tuple[int, int]] = field(default_factory=list)


@dataclass
class EquipmentSpec:
    id: int
    code: str
    name: str
    category: str
    total_quantity: int
    available_quantity: int  # accounts for faults / maintenance


@dataclass
class EventSpec:
    id: int
    code: str
    name: str
    category: str
    priority: int  # 1 (low) .. 5 (flagship critical)
    expected_attendees: int
    required_venue_capacity: int
    duration_minutes: int
    setup_minutes: int = 30
    teardown_minutes: int = 30
    preferred_start_slot: Optional[int] = None
    preferred_venue_id: Optional[int] = None
    required_volunteers: int = 2
    required_skills: List[str] = field(default_factory=list)
    required_equipment: Dict[int, int] = field(default_factory=dict)  # {equipment_id: qty}
    budget_allocation: int = 5000  # variable operational cost in INR
    speaker_id: Optional[str] = None
    speaker_available: bool = True
    speaker_strictly_required: bool = False
    accessibility_requirements: List[str] = field(default_factory=list)
    requires_network: bool = False
    requires_heavy_power: bool = False
    status: str = "Planned"  # Draft | Planned | Scheduled | Active | Delayed | Completed | Cancelled
    # Baseline / previous schedule tracking (for completed immutability & recovery disruption scoring)
    baseline_venue_id: Optional[int] = None
    baseline_start_slot: Optional[int] = None
    locked_volunteer_ids: List[int] = field(default_factory=list)
    earliest_start_slot: int = 0  # used when an event is delayed or after current festival clock
    mandatory: bool = False       # only True if explicitly forced; Completed events are always locked


@dataclass
class OptimizationContext:
    events: List[EventSpec]
    venues: List[VenueSpec]
    volunteers: List[VolunteerSpec]
    equipment: List[EquipmentSpec]
    dependencies: List[Tuple[int, int]]  # [(prereq_event_id, dependent_event_id)]
    available_budget: int                # remaining festival budget ceiling in INR
    severe_weather: bool = False
    power_outage_zones: List[str] = field(default_factory=list)
    internet_outage_zones: List[str] = field(default_factory=list)
    current_clock_slot: int = 0          # events not completed cannot be moved before current_clock_slot
    relocation_cost: int = 0          # INR cost when moving a previously scheduled event to a new venue
    reschedule_cost: int = 0          # INR cost when shifting a previously scheduled event's start time
    allow_cancellations: bool = True     # False for strict feasibility check; True for crisis recovery


@dataclass
class EventAllocationResult:
    event_id: int
    event_code: str
    event_name: str
    scheduled: bool
    status_after: str
    venue_id: Optional[int]
    venue_name: Optional[str]
    start_slot: Optional[int]
    end_slot: Optional[int]
    occ_start_slot: Optional[int]
    occ_end_slot: Optional[int]
    time_label: Optional[str]
    assigned_volunteer_ids: List[int] = field(default_factory=list)
    assigned_equipment: Dict[int, int] = field(default_factory=dict)
    direct_cost: int = 0
    relocation_penalty_cost: int = 0
    moved_venue: bool = False
    moved_time: bool = False
    shift_slots_delta: int = 0
    unscheduled_reason: Optional[str] = None
    was_completed_locked: bool = False
    explanation: str = ""
    original_venue_id: Optional[int] = None
    original_venue_name: Optional[str] = None
    original_start_slot: Optional[int] = None
    original_time_label: Optional[str] = None
    change_type: str = "unchanged"  # unchanged | moved_venue | rescheduled | moved_and_rescheduled | cancelled | locked_completed | newly_scheduled
    requirements_met: bool = False
    rejected_smaller_rooms: List[str] = field(default_factory=list)


@dataclass
class ConstraintCheckItem:
    constraint_code: str
    constraint_name: str
    passed: bool
    checked_count: int
    violations: List[str] = field(default_factory=list)


@dataclass
class OptimizationOutput:
    solver_status: str           # OPTIMAL | FEASIBLE | INFEASIBLE | MODEL_INVALID
    is_proven_optimal: bool
    strategy_code: str
    strategy_name: str
    objective_value: Optional[float]
    runtime_ms: float
    allocations: List[EventAllocationResult]
    total_events: int
    completed_locked_count: int
    scheduled_count: int
    moved_venue_count: int
    moved_time_count: int
    cancelled_count: int
    total_spend: int
    additional_recovery_spend: int
    remaining_budget: int
    venue_utilization_pct: float
    volunteer_reassignments: int
    equipment_changes: int
    unassigned_volunteer_ids: List[int]
    unused_equipment: Dict[int, int]
    constraint_checks: List[ConstraintCheckItem]
    all_constraints_valid: bool
    infeasibility_reasons: List[str] = field(default_factory=list)


def get_compatible_venues(event: EventSpec, ctx: OptimizationContext) -> List[VenueSpec]:
    """Return venues satisfying Hard Constraints #1 (capacity), #11 (accessibility), and crisis states."""
    if event.status == "Completed":
        # Completed events remain strictly on their historical baseline venue
        return [v for v in ctx.venues if v.id == event.baseline_venue_id]

    req_cap = max(event.expected_attendees, event.required_venue_capacity)
    req_acc = set(event.accessibility_requirements)
    compatible: List[VenueSpec] = []

    for v in ctx.venues:
        if v.status != "open":
            continue
        if v.capacity < req_cap:
            continue
        if req_acc and not req_acc.issubset(set(v.accessibility_features)):
            continue
        if ctx.severe_weather and v.is_outdoor and not v.is_weatherproof:
            continue
        if v.zone in ctx.power_outage_zones and event.requires_heavy_power and not v.has_backup_power:
            continue
        if v.zone in ctx.internet_outage_zones and event.requires_network and not v.has_redundant_network:
            continue
        compatible.append(v)
    return compatible


def get_valid_start_slots(event: EventSpec, venue: VenueSpec, ctx: OptimizationContext) -> List[int]:
    """Return start slots where [start - setup, start + duration + teardown) stays inside one day and avoids venue blackouts."""
    setup_s = minutes_to_slots(event.setup_minutes)
    dur_s = minutes_to_slots(event.duration_minutes)
    tear_s = minutes_to_slots(event.teardown_minutes)

    if event.status == "Completed":
        if event.baseline_start_slot is not None:
            return [event.baseline_start_slot]
        return []

    min_slot = max(event.earliest_start_slot, ctx.current_clock_slot)
    valid: List[int] = []
    for day in range(FESTIVAL_DAYS):
        day_base = day * SLOTS_PER_DAY
        day_end = day_base + SLOTS_PER_DAY
        for in_day in range(setup_s, SLOTS_PER_DAY - dur_s - tear_s + 1):
            s = day_base + in_day
            if s < min_slot:
                continue
            occ_start = s - setup_s
            occ_end = s + dur_s + tear_s
            if occ_start < day_base or occ_end > day_end:
                continue
            # Check venue partial blackout intervals
            blocked = False
            for b_start, b_end in venue.blackout_intervals:
                if occ_start < b_end and b_start < occ_end:
                    blocked = True
                    break
            if not blocked:
                valid.append(s)
    return valid


def diagnose_infeasibility(ctx: OptimizationContext) -> List[str]:
    """Explain deterministically why a strict schedule or locked constraint set cannot be satisfied."""
    reasons: List[str] = []
    avail_vols = [w for w in ctx.volunteers if w.is_available]
    equip_map = {r.id: r for r in ctx.equipment}
    venue_map = {v.id: v for v in ctx.venues}

    # 1. Check completed events integrity
    completed_by_venue: Dict[int, List[Tuple[int, int, str]]] = {}
    for e in ctx.events:
        if e.status == "Completed":
            if e.baseline_venue_id is None or e.baseline_start_slot is None:
                reasons.append(f"Completed event {e.code} ({e.name}) is missing baseline venue or start slot.")
            elif e.baseline_venue_id not in venue_map:
                reasons.append(f"Completed event {e.code} references unknown venue ID {e.baseline_venue_id}.")
            else:
                setup_s = minutes_to_slots(e.setup_minutes)
                dur_s = minutes_to_slots(e.duration_minutes)
                tear_s = minutes_to_slots(e.teardown_minutes)
                occ_s = e.baseline_start_slot - setup_s
                occ_e = e.baseline_start_slot + dur_s + tear_s
                for prev_s, prev_e, prev_code in completed_by_venue.get(e.baseline_venue_id, []):
                    if occ_s < prev_e and prev_s < occ_e:
                        reasons.append(
                            f"Completed events {prev_code} and {e.code} overlap at venue ID {e.baseline_venue_id}."
                        )
                completed_by_venue.setdefault(e.baseline_venue_id, []).append((occ_s, occ_e, e.code))

    # 2. If cancellations are disallowed (or event is mandatory), inspect individual event blockers
    must_schedule = [e for e in ctx.events if e.status != "Completed" and (not ctx.allow_cancellations or e.mandatory)]
    min_mandatory_budget = 0
    for e in must_schedule:
        if not e.speaker_available and e.speaker_strictly_required:
            reasons.append(f"Mandatory event {e.code} ({e.name}) requires speaker '{e.speaker_id}' who is unavailable.")
        comp_venues = get_compatible_venues(e, ctx)
        if not comp_venues:
            reasons.append(
                f"Event {e.code} ({e.name}) has no open venue meeting capacity ({max(e.expected_attendees, e.required_venue_capacity)}), "
                f"accessibility ({e.accessibility_requirements}), or weather/utility constraints."
            )
        else:
            any_slot = any(len(get_valid_start_slots(e, v, ctx)) > 0 for v in comp_venues)
            if not any_slot:
                reasons.append(
                    f"Event {e.code} ({e.name}) has no valid time slots remaining after slot {max(e.earliest_start_slot, ctx.current_clock_slot)}."
                )
            min_v_cost = min(v.base_cost for v in comp_venues)
            min_mandatory_budget += e.budget_allocation + min_v_cost

        if len(avail_vols) < e.required_volunteers:
            reasons.append(
                f"Event {e.code} requires {e.required_volunteers} volunteers, but only {len(avail_vols)} are available."
            )
        for sk in e.required_skills:
            if not any(sk in w.skills for w in avail_vols):
                reasons.append(f"Event {e.code} requires skill '{sk}', which no available volunteer possesses.")
        for eq_id, qty in e.required_equipment.items():
            eq = equip_map.get(eq_id)
            if not eq or eq.available_quantity < qty:
                avail_q = eq.available_quantity if eq else 0
                eq_name = eq.name if eq else f"Equipment#{eq_id}"
                reasons.append(f"Event {e.code} requires {qty}x {eq_name}, but only {avail_q} available.")

    if min_mandatory_budget > ctx.available_budget:
        reasons.append(
            f"Minimum required expenditure for mandatory events (INR {min_mandatory_budget:,}) exceeds available budget (INR {ctx.available_budget:,})."
        )

    if not reasons:
        reasons.append(
            "Combined temporal capacity across open venues, non-overlapping volunteer shifts, equipment pools, dependencies, and budget ceiling cannot be simultaneously satisfied."
        )
    return reasons

def evaluate_room_candidates(
    event: EventSpec,
    ctx: OptimizationContext,
    chosen_venue_id: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Deterministically evaluate every room for an event, highlighting capacity rejections (e.g. 120 < 200) and chosen fit (220 >= 200)."""
    req_cap = max(event.expected_attendees, event.required_venue_capacity)
    req_acc = set(event.accessibility_requirements)
    out: List[Dict[str, Any]] = []
    for v in sorted(ctx.venues, key=lambda x: x.capacity):
        total_est_cost = event.budget_allocation + v.base_cost
        if v.id == chosen_venue_id:
            verdict = "SELECTED"
            reason = f"Selected ({v.capacity} seats >= {req_cap} attendees; room cost INR {v.base_cost:,}, total INR {total_est_cost:,})."
        elif v.status != "open":
            verdict = "CLOSED"
            reason = f"Unavailable — room is {v.status}."
        elif v.capacity < req_cap:
            verdict = "REJECTED_CAPACITY"
            reason = f"Rejected — seats {v.capacity} < {req_cap} required attendees (deficit {req_cap - v.capacity} seats)."
        elif req_acc and not req_acc.issubset(set(v.accessibility_features)):
            missing = sorted(req_acc - set(v.accessibility_features))
            verdict = "REJECTED_ACCESSIBILITY"
            reason = f"Rejected — missing accessibility: {', '.join(missing)}."
        elif total_est_cost > ctx.available_budget:
            verdict = "REJECTED_BUDGET"
            reason = f"Rejected — cost INR {total_est_cost:,} exceeds remaining budget INR {ctx.available_budget:,}."
        else:
            verdict = "ELIGIBLE_ALTERNATIVE"
            reason = f"Feasible capacity ({v.capacity} >= {req_cap} seats; room cost INR {v.base_cost:,})."
        out.append({
            "venue_id": v.id,
            "venue_code": v.code,
            "venue_name": v.name,
            "capacity": v.capacity,
            "required_capacity": req_cap,
            "status": v.status,
            "room_cost_inr": v.base_cost,
            "verdict": verdict,
            "reason": reason,
        })
    return out
