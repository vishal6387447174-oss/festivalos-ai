# FESTIVALOS AI — Relational Database Schema (33 Entities)

Managed via SQLAlchemy 2.x (`backend/models/entities.py`) and Alembic (`backend/alembic/`).

## Entities
1. `roles` — RBAC role definitions (`admin`, `organizer`, `finance`, `volunteer`, `judge`).
2. `permissions` — Atomic permission codes.
3. `role_permissions` — Many-to-many role-permission join table.
4. `users` — Authenticated operators with bcrypt password hashes.
5. `festivals` — Master festival state, operational clock slot, weather, day/night, optimistic `current_schedule_version`.
6. `venues` — 10 campus venues with capacity, status, accessibility JSON, costs, and 3D coordinates/dimensions.
7. `sponsors` — Sponsor tiers, financial contributions, deliverables, restrictions, and active/withdrawn status.
8. `events` — 30+ events with 20+ planning attributes, status, live venue/slot assignments, and baseline locks.
9. `event_dependencies` — Finish-to-start prerequisite edges (`HC-09`).
10. `volunteers` — 50 volunteers with masked public contact, confidential vault PII, availability, and 12h rest limit.
11. `volunteer_skills` — Normalized skill proficiencies per volunteer (`HC-06`).
12. `volunteer_shifts` — Non-overlapping shift allocations (`HC-03`, `HC-05`).
13. `resources` — 9 equipment categories with healthy/faulty counts and predictive maintenance scores.
14. `maintenance_records` — Inspection, fault, preventive service, and repair history.
15. `resource_reservations` — Slot-bounded equipment bookings (`HC-04`).
16. `budgets` — Master institutional pool, sponsor inflows, sunk expenditure, contingency, and cuts.
17. `expenses` — Categorized operational, venue, relocation, and emergency expenses with approval states.
18. `incidents` — Single & simultaneous crisis records across 12 disruption types + EOC checklists.
19. `incident_impacts` — Direct and cascading dependency impact records.
20. `schedules` — Master schedule header per festival.
21. `schedule_versions` — Immutable JSON snapshots (`v1`, `v2`, ...) preserving historical schedule lineage.
22. `optimization_runs` — CP-SAT solver telemetry (`OPTIMAL`, `FEASIBLE`, `INFEASIBLE`, runtime ms, spend).
23. `constraint_results` — Per-run verification status across `HC-01`..`HC-12`.
24. `recovery_plans` — Solver-generated Strategy A / B / C alternatives awaiting human approval.
25. `simulations` — Strictly isolated What-If and Digital Rehearsal records (`is_simulated_only = True`).
26. `approvals` — Human-in-the-loop authorization records with expected schedule version locks.
27. `notifications` — In-App, Email, and SMS dispatches (`held_pending_approval` until commit).
28. `registrations` — Synthetic attendee registrations and unique scannable `qr_token` values.
29. `attendance` — Verified QR gate check-in timestamps.
30. `risks` — Explainable 10-category operational risk register.
31. `transport_routes` — Shuttles, parking lots, and step-free pedestrian spines with 3D waypoints.
32. `accessibility_requirements` — Audited campus ramps, assistive features, and 3D step-free routes.
33. `agent_runs` & `audit_logs` — Complete AI execution trace and immutable operational audit trail.