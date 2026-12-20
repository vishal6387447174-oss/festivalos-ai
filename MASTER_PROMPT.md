# FESTIVALOS AI — ULTIMATE MASTER DEVELOPMENT PROMPT

**Product:** FESTIVALOS AI  
**Category:** AI-Powered Festival Operations, Autonomous Planning, Optimization, Crisis Management & 3D Digital Twin  
**Tagline:** Plan Smarter. Respond Faster. Run Perfect Festivals.

## Core Scale & Scope
- **Attendees:** 5,000
- **Volunteers:** 50
- **Venues:** 10
- **Events:** 30
- **Remaining Budget:** ₹5,00,000

## Mandatory Architecture & Modules
1. **Prompt Registry (`prompt.md`)**: Chronological history of all owner prompts (`P-001`, `P-002`, ...) with rules, statuses, affected modules, and separate implementation progress.
2. **23 Enterprise Pages + Judge Mode + Digital Rehearsal + Offline Resilience**:
   - Executive Dashboard, Live Operations Center, 3D Digital Twin, Festival Planner, Event Management, AI Intelligence Center, Crisis Control Room, What-If Simulation, Budget Intelligence, Volunteer Management, Venue Management, Equipment Management, Crowd Intelligence, Transportation Management, Sponsor Management, Accessibility Management, Registration and Check-in, Emergency Operations Center, Analytics and Reports, Decision History, Audit Trail, Notifications, Settings and Integrations + Advanced Judge Mode (11-step interactive demo).
3. **Google OR-Tools CP-SAT Optimization Engine (`optimization-engine/`)**:
   - Hard constraints: Venue capacity, non-overlapping venue bookings, non-overlapping volunteer shifts, non-overlapping equipment bookings, minimum staffing, required volunteer skills, event duration, setup/teardown buffers, event dependencies, budget limit, accessibility requirements, completed-event immutability.
   - Multi-strategy recovery: Strategy A (Minimum Disruption), Strategy B (Maximum Event Completion), Strategy C (Minimum Additional Cost), with honest solver status reporting (`OPTIMAL`, `FEASIBLE`, `INFEASIBLE`) and independent constraint validation.
4. **13-Agent Multi-Agent AI Ecosystem (`ai-engine/`)**:
   - Central Orchestrator coordinating Chief Operations, Scheduling, Crisis Response, Financial, Volunteer, Venue, Resource, Crowd, Risk, Transportation, Accessibility, Sponsor, and Communication Agents.
   - Configurable LLM provider + deterministic rule-based local execution without API keys. Strict AI safety guardrails (cannot bypass RBAC, hard constraints, or human approval).
5. **Realistic 3D Digital Twin (`digital-twin-3d/` & `frontend/`)**:
   - Three.js / React Three Fiber / Drei procedural PBR campus & GLTF/GLB support, day/night & weather modes, crowd/utilization heatmaps, incident warning markers, accessibility & shuttle routes, camera presets, 2D fallback map, live backend synchronization.
6. **Relational Database, RBAC, Transactional Recovery & Testing (`backend/`, `tests/`, `docs/`, `deployment/`)**:
   - SQLAlchemy + Alembic migrations (PostgreSQL production-ready & SQLite zero-config local runnable out-of-the-box), JWT authentication & RBAC (Admin, Organizer, Finance, Volunteer, Read-only Judge), schedule version locking & transactional rollback, complete audit trail, and comprehensive automated test suite.