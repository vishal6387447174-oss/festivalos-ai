# FESTIVALOS AI — Google OR-Tools CP-SAT Optimization Engine

## Mathematical Formulation (`optimization-engine/`)
Time is discretized into 84 half-hour slots (`3 days x 28 slots/day`, `08:00-22:00`).

### 12 Hard Constraints (`HC-01` .. `HC-12`)
- **HC-01 Venue Capacity & Status**: Events can only occupy `open`, weather-safe, utility-compliant venues where `capacity >= max(expected_attendees, required_venue_capacity)`.
- **HC-02 Venue Non-Overlap**: `CpModel.AddNoOverlap` across all optional venue intervals `[start - setup, end + teardown)` plus venue blackout intervals.
- **HC-03 Volunteer Non-Overlap & Rest**: `CpModel.AddNoOverlap` per volunteer across all assigned shifts + cumulative workload cap (`<= 24` slots / 12 hours).
- **HC-04 Equipment Non-Double-Booking**: `CpModel.AddCumulative` across every equipment resource pool's healthy `available_quantity`.
- **HC-05 Minimum Staffing**: `sum(assign_vol[e, w]) == required_volunteers * is_scheduled[e]`.
- **HC-06 Required Skills & Speakers**: Skill set-covering constraint per required skill + speaker availability & non-overlap.
- **HC-07 Event Duration**: Fixed interval length `ceil(duration_minutes / 30)`.
- **HC-08 Setup & Teardown Buffers**: Full buffer window confined within daily operating boundaries.
- **HC-09 Event Dependencies**: `is_scheduled[dep] <= is_scheduled[pre]` and `start[dep] >= end[pre]`.
- **HC-10 Budget Ceiling**: Total upcoming event operational cost + venue cost + relocation/reschedule penalties `<= available_budget`.
- **HC-11 Accessibility Compliance**: Venue `accessibility_features` must be a superset of event `accessibility_requirements`.
- **HC-12 Completed-Event Immutability**: All `Completed` events have `is_scheduled == 1`, `venue_id == baseline_venue_id`, and `start_slot == baseline_start_slot`.

### Multi-Strategy Crisis Recovery
- **Strategy A — Minimum Disruption**: Penalizes venue moves and slot shifts heavily to preserve the published timetable.
- **Strategy B — Maximum Event Completion**: Maximizes priority- and attendance-weighted event completion via agile venue/volunteer reallocation.
- **Strategy C — Minimum Additional Cost**: Minimizes total and incremental rupee expenditure to preserve crisis financial buffer.

### Honest Status Reporting & Independent Validation
- Reports `OPTIMAL` **only** when `cp_model.OPTIMAL` is proven (`is_proven_optimal = True`), and `FEASIBLE` when a valid solution is found before optimality proof completes.
- Every output is independently audited by `optimization-engine/validation/schedule_validator.py`.