# FESTIVALOS AI — AI Usage, Human Contributions & Complete Development Prompt Registry

**Project:** FESTIVALOS AI — Dynamic College Festival Planner & Sequential Disruption Engine  
**Live Deployment:** https://festivalos-ai.vercel.app  
**Repository:** https://github.com/vishal6387447174-oss/festivalos-ai  
**Primary AI Development Assistant:** ChatGPT (OpenAI)

This document serves as the authoritative, hackathon-ready AI usage and development transparency record for **FESTIVALOS AI**. It preserves the complete, chronological, verbatim history of all project-owner prompts (`P-001` through `P-017`) while transparently distinguishing ChatGPT's assistance, human developer responsibilities, actual implemented features, superseded explorations, and verified test results.

---

## Table of Contents

1. [AI Tools Used in Development](#ai-tools-used-in-development)
2. [Human Contributions and Developer Responsibilities](#human-contributions-and-developer-responsibilities)
3. [ChatGPT Contributions to FESTIVALOS AI](#chatgpt-contributions-to-festivalos-ai)
4. [Standard Format for Future Prompt Entries](#standard-format-for-future-prompt-entries)
5. [Rules](#rules)
6. [PROMPT HISTORY](#prompt-history)
7. [IMPLEMENTATION PROGRESS LOG](#implementation-progress-log)
8. [IMPLEMENTATION STATUS SUMMARY](#implementation-status-summary)
9. [AI Usage Transparency Declaration](#ai-usage-transparency-declaration)

---

# AI Tools Used in Development

| AI Tool | Organization | Role |
|---|---|---|
| ChatGPT | OpenAI | Primary AI development assistant |

### ChatGPT Usage Areas

Based on available repository history, specification artifacts, and prompt records, ChatGPT assisted across the following development activities:

- **Project ideation and problem identification**: Exploring the college festival operations domain (5,000 attendees, 50 volunteers, 10 venues, 30 events, ₹5,00,000 remaining budget) and framing sequential disruption recovery (`P-001`, `P-002`, `P-004`, `P-009`).
- **Project planning and feature selection**: Structuring multi-stage product specifications, prioritizing deterministic optimization and the 100-point hackathon evaluation rubric, and later pruning non-core modules to match exact case requirements (`P-001`, `P-009`, `P-011`, `P-013`).
- **Technical architecture and system design**: Designing the modular Next.js 14 frontend, FastAPI backend, SQLAlchemy relational persistence layer, Google OR-Tools CP-SAT engine, and unified Vercel Services deployment (`P-001`, `P-004`, `P-007`, `P-009`).
- **Frontend architecture and UI/UX design**: Designing the 4 focused views (`/`, `/timetable`, `/campus-3d`, `/scorecard`), high-contrast Daylight Sky-Pearl (`#E9EEF8`) visual hierarchy, Royal Indigo jewel hero banners, interactive room-decision spotlight, and modal workflows (`P-009`, `P-010`, `P-013`, `P-015`).
- **Backend development and API design**: Structuring REST endpoints (`/api/planner/*`, `/api/digital-twin/state`, `/api/health`), custom JSON dataset import/export, serverless multi-instance replay continuity, and immutable completed-event enforcement (`P-001`, `P-008`, `P-009`, `P-013`, `P-015`).
- **AI agent architecture**: Exploring a 13-agent multi-agent orchestration concept in early iterations (`P-001`, `P-004`, `P-006`), which was subsequently superseded and pruned in `P-009` so that deterministic Google OR-Tools CP-SAT remains the sole authoritative planner.
- **3D Digital Twin development**: Designing the Three.js / React Three Fiber / Drei 10-venue campus visualization with closed-venue beacons, parabolic event relocation arcs, and a synchronized 2D SVG fallback (`P-003`, `P-005`, `P-006`, `P-009`).
- **Optimization engine and OR-Tools integration**: Formulating CP-SAT hard constraints (venue capacity, non-overlapping room/volunteer/equipment schedules, setup/teardown buffers, dependencies, budget ceilings, and completed-event immutability) and honest solver status reporting (`P-001`, `P-002`, `P-009`, `P-013`).
- **Crisis management and recovery workflows**: Modeling ordered disruptions (`Speaker Cancels → Two Venues Close → Sponsor Withdraws`), the exact Demo Case (`-30%` budget to ₹3.5L + 200-seat workshop `120` vs `220` seat replacements across all 3 decision branches), and structured change logs (`P-002`, `P-009`, `P-013`).
- **Debugging and troubleshooting**: Diagnosing JWT session expiration (`P-004.4`), Windows command-line/encoding edge cases, unused database/package bloat (`P-011`), and 2-vCPU Vercel serverless CP-SAT convergence tuning (`P-013`).
- **Testing strategies**: Designing automated Pytest suites covering hard-constraint violations, 0-credit infeasible assignment penalties, all 3 Demo Case branches, custom JSON import/export, serverless replay continuity, and prompt-registry secret scanning (`P-001`, `P-009`, `P-013`).
- **Code optimization and performance improvements**: Removing 27 unrequested pages, 16 unused tables, and 9 unused dependencies (`P-011`), dynamically lazy-loading Recharts to reduce `/scorecard` First Load JS from `196 kB` to `97.1 kB`, and tuning CP-SAT worker count for serverless execution (`P-013`).
- **Technical documentation**: Structuring `README.md` and upgrading `PROMPTS.md` for judge transparency (`P-012`, `P-016`, `P-017`).

### Individual Prompt Attribution

- **Attributed to ChatGPT (Primary Project AI Assistant)**: Architectural specifications, prompt-refinement workflows, and technical documentation prompts are associated with ChatGPT where supported by project context.
- **Historical Entries Without Independent ChatGPT Log Verification (`P-001` through `P-016`)**: Because the repository stores verbatim owner prompts and git commits rather than external ChatGPT session transcripts, individual historical entries `P-001` through `P-016` are transparently marked under the following attribution notice:
  > `AI Tool: ChatGPT (Primary project AI assistant; historical attribution not independently verified)`

---

# Human Contributions and Developer Responsibilities

While ChatGPT served as the primary AI development assistant, the human developer directed the project, controlled scope, reviewed outputs, tested live deployments, and governed all final technical decisions.

### A. Project Ownership
- Defined the original FESTIVALOS AI concept and pivoted the scope in `P-009` to align strictly with the 100-point college festival planner problem statement (5,000 attendees, 50 volunteers, 10 venues, 30 events, ₹5,00,000 remaining budget, ordered updates, and the 120-vs-220 seat Demo Case).
- Directed critical product-quality turns: removing decorative/demo scaffolding (`P-008`), pruning all unused modules/files/dependencies (`P-011`), demanding a high-contrast visual redesign after inspecting live screenshots (`P-010`), adding prominent event-creation controls (`P-015`), and standardizing `PROMPTS.md` (`P-012`, `P-014`, `P-016`, `P-017`).
- *Requires developer confirmation*: Exact offline ideation notes, team role splits, or external hackathon pitch-deck authoring outside this repository.

### B. Technical Decision-Making
- Reviewed AI-generated architecture proposals and chose to enforce **Google OR-Tools CP-SAT** as the authoritative deterministic optimizer rather than allowing LLM-generated schedules (`P-002`, `P-009`).
- Approved the phased refactoring plan (`P-009.2`) that removed 27 extra pages and the `ai-engine/` folder in favor of 4 focused, high-reliability operational views (`/`, `/timetable`, `/campus-3d`, `/scorecard`).
- Selected Vercel Services (Next.js + FastAPI unified deployment) and GitHub (`vishal6387447174-oss/festivalos-ai`) as the production hosting and version-control workflow (`P-007`, `P-007.2`).
- Approved all 5 hackathon-readiness enhancements (`P-012.1`, `P-013`), including custom JSON import/export, 3-branch Demo Case testing, serverless replay continuity, and Recharts bundle splitting.

### C. Implementation and Integration
- Managed the local Windows workspace, Python virtual environment, GitHub repository authorization, and Vercel account/project linking (`P-007`, `P-007.1`, `P-007.2`).
- Directed end-to-end integration between frontend Next.js views, FastAPI planner endpoints, SQLAlchemy models, and the OR-Tools CP-SAT solver (`P-004.1`, `P-009`, `P-013`, `P-015`).
- *Requires developer confirmation*: Any manual line-by-line code edits made directly in the local IDE outside recorded prompt-driven commits.

### D. Testing and Validation
- Ran and visually inspected the live deployed application (`https://festivalos-ai.vercel.app`), capturing browser screenshots to identify visual contrast issues (`P-010`) and runtime session expiration issues (`P-004.4`).
- Directed autonomous end-to-end testing, browser verification, and gap audits against the 100-point scoring rubric (`P-003.1`, `P-004.1`, `P-004.3`, `P-012.1`).
- *Requires developer confirmation*: Manual exploratory QA sessions performed locally or on mobile devices not logged in git history.

### E. Final Responsibility
ChatGPT served strictly as an AI development assistant. The human developer retains full responsibility for project direction, architectural and scope decisions, code and output review, system integration, repository governance, production deployment, and final validation of all claims and results.

---

# ChatGPT Contributions to FESTIVALOS AI

The table and phase summaries below map ChatGPT's assistance across all 10 development phases against actual repository state, explicitly distinguishing **Implemented & Verified**, **Superseded / Pruned**, and **Proposed** items.

### 1. Project Ideation and Planning
- **Objective**: Define a real-world college festival operations problem and align the product roadmap with measurable 100-point hackathon evaluation criteria.
- **ChatGPT's Contribution**: Assisted in structuring the initial comprehensive platform specification, identifying core differentiators (real CP-SAT optimization, 3D visual twin, sequential crisis recovery), and later distilling the scope to the exact 100-point problem statement.
- **Relevant Original Prompt IDs**: `P-001`, `P-002`, `P-004`, `P-009`, `P-009.1`, `P-009.2`, `P-012.1`.
- **Resulting Technical Recommendation / Solution**: A focused 5,000-attendee / 50-volunteer / 10-venue / 30-event / ₹5,00,000 planner centered on ordered updates, 120-vs-220-seat room evaluation, and a deterministic `30+20+20+20+10 = 100` rubric.
- **Actual Implementation Status**: **Implemented & Active** (extra non-core enterprise modules from `P-001`/`P-004` were intentionally **Superseded & Pruned** in `P-009`/`P-011`).
- **Verification Status**: **Verified** — Rubric breakdown and baseline scale validated in `tests/test_festival_planner_case.py` (`12/12` Pytest suites passing).

### 2. System Architecture
- **Objective**: Design a clean, modular full-stack architecture separating optimization, API persistence, and interactive visualization, deployable under a single production URL.
- **ChatGPT's Contribution**: Assisted in designing the 3-tier layout (`optimization-engine/`, `backend/`, `frontend/`), SQLAlchemy relational schema, and unified Vercel Services (`vercel.json` + `vercel_app.py`) routing.
- **Relevant Original Prompt IDs**: `P-001`, `P-004`, `P-007`, `P-009`, `P-011`, `P-013`.
- **Resulting Technical Recommendation / Solution**: Next.js 14 frontend + FastAPI backend + Google OR-Tools CP-SAT + SQLAlchemy (PostgreSQL-compatible with `/tmp/festivalos.db` serverless fallback and `prior_updates` replay continuity).
- **Actual Implementation Status**: **Implemented & Active** (`16` unused tables and `6` unused Python packages pruned in `P-011`).
- **Verification Status**: **Verified** — Live production deployment `https://festivalos-ai.vercel.app` returns `HTTP 200` on `/`, `/scorecard`, `/api/health`, and `/api/planner/*`.

### 3. Frontend and UI/UX
- **Objective**: Deliver an enterprise-grade, readable, high-contrast interface with clear visual hierarchy and zero visual clutter.
- **ChatGPT's Contribution**: Assisted in designing the 4-view application shell (`Pipeline Studio`, `Timetable & Staffing`, `3D Campus Graphic`, `100-Pt Case Score`), the Daylight Sky-Pearl (`#E9EEF8`) redesign with selectable background tones, Royal Indigo hero banners, `AddEventModal`, and `DatasetImportModal`.
- **Relevant Original Prompt IDs**: `P-004`, `P-009`, `P-010`, `P-013`, `P-015`.
- **Resulting Technical Recommendation / Solution**: High-contrast layered surfaces (`.hero-jewel`, `.surface-panel`, `.surface-card`, `.surface-well`), color-striped KPI cards, `Changed (N)` schedule filter, and prominent `+ Add Event` / `Import JSON` workflows.
- **Actual Implementation Status**: **Implemented & Active** (27 extraneous sidebar pages from `P-001`/`P-004` were **Superseded & Pruned** in `P-009`).
- **Verification Status**: **Verified** — `next build` compiles cleanly with 0 TypeScript/lint errors across all 4 routes; visual hierarchy verified via headless browser screenshots (`view1`–`view4`).

### 4. Backend Development
- **Objective**: Provide validated, transactional REST endpoints backed by a relational database with immutable completed-event protection.
- **ChatGPT's Contribution**: Assisted in structuring `backend/api/planner_routes.py`, `backend/services/pipeline_service.py`, `backend/services/evaluation_service.py`, `backend/services/import_service.py`, and `backend/database/seed.py`.
- **Relevant Original Prompt IDs**: `P-001`, `P-004`, `P-008`, `P-009`, `P-013`, `P-015`.
- **Resulting Technical Recommendation / Solution**: Versioned schedule snapshots (`v1 → vN`), `HTTP 409` rejection on mutating/deleting `Completed` events, custom JSON dataset importer/exporter, and multi-update bundle export (`GET /api/planner/export-all-updates`).
- **Actual Implementation Status**: **Implemented & Active** (legacy JWT auth/RBAC middleware from `P-001`/`P-004` was **Superseded & Pruned** in `P-009`/`P-011` per scope simplification).
- **Verification Status**: **Verified** — All API endpoints verified via `FastAPI TestClient` (`12/12` Pytest tests) and live Vercel production requests.

### 5. AI Agent Development
- **Objective**: Explore multi-agent operational analysis and natural-language copilot workflows while preserving hard-constraint safety.
- **ChatGPT's Contribution**: Assisted in designing an early 13-agent orchestrator (`ai-engine/`) with deterministic rule-based fallbacks and safety guardrails prohibiting agents from bypassing CP-SAT.
- **Relevant Original Prompt IDs**: `P-001`, `P-002`, `P-004`, `P-006`, `P-009`.
- **Resulting Technical Recommendation / Solution**: Early prototype implemented in `P-001`–`P-006`; subsequently evaluated against the exact 100-point case rubric in `P-009` and replaced by deterministic CP-SAT explanations and structured change logs to avoid non-deterministic LLM overhead.
- **Actual Implementation Status**: **Superseded / Pruned (`P-009`)** — `ai-engine/` was intentionally removed per `P-009` ("jitna diya hai utna hi add kro and jitna bhi extra is project mein hai sab hta do"). Deterministic CP-SAT explanations remain **Implemented & Active**.
- **Verification Status**: **Verified (Current Scope)** — Deterministic change-log reasons and `10/10` consistency invariants pass automated tests.

### 6. 3D Digital Twin
- **Objective**: Provide a realistic, backend-synchronized 3D spatial visualization of the 10-venue festival campus with crisis highlights and event relocation graphics.
- **ChatGPT's Contribution**: Assisted in building `CampusTwin3D.tsx` and `FallbackMap2D.tsx` using Three.js, React Three Fiber, and Drei, plus architectural campus structures, closed-venue beacons, and 3D parabolic relocation arcs.
- **Relevant Original Prompt IDs**: `P-003`, `P-005`, `P-006`, `P-009`, `P-010`, `P-011`.
- **Resulting Technical Recommendation / Solution**: Interactive `/campus-3d` view backed directly by `/api/digital-twin/state` (never inventing independent 3D relocations), with automatic 2D SVG fallback and day/night lighting.
- **Actual Implementation Status**: **Implemented & Active** (heavy standalone `digital-twin-3d/` Blender/GLB staging scripts were **Superseded & Pruned** in `P-011` to keep the deployment lean).
- **Verification Status**: **Verified** — `/api/digital-twin/state` returns all 10 synced venues; `/campus-3d` compiles cleanly (`97 kB` First Load JS) and renders in browser verification.

### 7. Optimization Engine
- **Objective**: Use genuine constraint programming (Google OR-Tools CP-SAT) as the authoritative scheduling and resource-allocation core.
- **ChatGPT's Contribution**: Assisted in formulating `optimization-engine/constraints/constraint_builder.py`, `optimization-engine/scheduler/cpsat_scheduler.py`, and `optimization-engine/validation/schedule_validator.py`.
- **Relevant Original Prompt IDs**: `P-001`, `P-002`, `P-004`, `P-009`, `P-013`.
- **Resulting Technical Recommendation / Solution**: Enforces all hard constraints (venue capacity, non-overlapping room/volunteer/equipment intervals, setup/teardown buffers, event dependencies, budget ceiling, accessibility/workshop-bench requirements, and `Completed` event lock `HC-12`), honestly reporting `OPTIMAL`, `FEASIBLE`, or `INFEASIBLE` and awarding `0` credit to infeasible assignments.
- **Actual Implementation Status**: **Implemented & Active**.
- **Verification Status**: **Verified** — `tests/test_scheduler_constraints.py` and `tests/test_festival_planner_case.py` confirm constraint enforcement, 0-credit penalty on forced illegal room assignment, and serverless convergence.

### 8. Crisis Management and Recovery
- **Objective**: Process ordered real-world disruptions (`Speaker Cancels → Two Venues Close → Sponsor Withdraws`) and prove all 3 decision branches of the 200-person workshop Demo Case (`120` vs `220` seat replacements under ₹3.5L budget).
- **ChatGPT's Contribution**: Assisted in building sequential update pipelines, staffing reassignment diff tracking (`from_staffing → to_staffing`), and the 3-branch Demo Case (`room_220`, `shift_slot`, `cancel`).
- **Relevant Original Prompt IDs**: `P-002`, `P-004`, `P-009`, `P-013`.
- **Resulting Technical Recommendation / Solution**: Every update returns a revised schedule, `total_spend`, `remaining_funds`, `unassigned_volunteers`, update impact summary, and structured `change_log` with reasons.
- **Actual Implementation Status**: **Implemented & Active**.
- **Verification Status**: **Verified** — Live Vercel production verification confirmed `Branch room_220` (`VEN-09`, `94.8/100`), `Branch shift_slot` (`VEN-09` shifted slot, `94.6/100`), and `Branch cancel` (`Cancelled`, 120-seat `VEN-10` rejected, `92.0/100`).

### 9. Debugging and Troubleshooting
- **Objective**: Resolve runtime bugs, deployment issues, and edge cases without weakening core constraints.
- **ChatGPT's Contribution**: Assisted in diagnosing JWT token expiration (`P-004.4`), Windows 32KB shell limits and raw-string escapes, `EphemeralCacheAdapter` dead Redis reference (`P-011`), Python local variable `os` shadowing in `cpsat_scheduler.py`, and 2-vCPU Vercel serverless CP-SAT timeout tuning (`P-013`).
- **Relevant Original Prompt IDs**: `P-004.1`, `P-004.4`, `P-007`, `P-011`, `P-013`.
- **Resulting Technical Recommendation / Solution**: Adaptive worker count (`max(2, min(4, cpu_count))`), `5.0s` CP-SAT ceiling (exiting early on `OPTIMAL`), and `ensure_replay_continuity` for stateless serverless containers.
- **Actual Implementation Status**: **Implemented & Active**.
- **Verification Status**: **Verified** — All regressions covered by automated Pytest suites and live Vercel smoke tests.

### 10. Testing and Optimization
- **Objective**: Maintain 100% passing automated tests, lean dependencies, and fast frontend load performance (Core Web Vitals).
- **ChatGPT's Contribution**: Assisted in expanding automated test suites (`tests/test_festival_planner_case.py`, `tests/test_scheduler_constraints.py`, `tests/test_prompt_registry.py`), pruning unused dependencies (`P-011`), and dynamically lazy-loading Recharts (`RubricBarChart.tsx`) via `next/dynamic(..., { ssr: false })`.
- **Relevant Original Prompt IDs**: `P-003.1`, `P-011`, `P-012.1`, `P-013`.
- **Resulting Technical Recommendation / Solution**: `12` end-to-end/unit Pytest cases and `-50.5%` First Load JS reduction on `/scorecard` (`196 kB → 97.1 kB`).
- **Actual Implementation Status**: **Implemented & Active**.
- **Verification Status**: **Verified** — `12/12` Pytest suites pass (`100%`) and `next build` succeeds cleanly across all 4 production routes.

---

# Standard Format for Future Prompt Entries

Use the following standardized template for all future prompt entries recorded in this repository:

```markdown
### Prompt ID: [Prompt Identifier]

**AI Tool:** ChatGPT (OpenAI)

**Development Phase:** [Development Phase]

**Objective:**  
[Purpose of the interaction.]

**Original User Prompt:**  
[Actual prompt, preserved without modification.]

**ChatGPT Contribution:**  
[Summary of the AI assistance.]

**Human Contribution:**  
[Actual developer decisions, modifications, implementation, and review.]

**Implementation Status:**  
[Proposed / In Progress / Implemented / Tested / Verified]

**Verification Evidence:**  
[Actual testing results, repository references, or relevant evidence.]
```

> **Historical Attribution Notice**: For historical entries `P-001` through `P-016` preserved verbatim below, individual session transcripts are not stored in the repository; therefore, each historical entry carries the notice: `AI Tool: ChatGPT (Primary project AI assistant; historical attribution not independently verified)`.

---

## Rules

1. Every new owner prompt must be recorded.
2. Assign sequential IDs: `P-001`, `P-002`, `P-003`, etc. (with `.1`, `.2` sub-IDs for intermediate operational/follow-up prompts so historical milestone IDs are never renumbered).
3. Preserve original wording verbatim for every prompt.
4. Never delete previous prompts.
5. Never silently modify historical entries.
6. Record date/timestamp, category, affected modules, and status (`Pending`, `In Progress`, `Implemented`, `Tested`, or `Superseded`).
7. Record implementation progress separately.
8. Mark outdated instructions as `Superseded` instead of deleting them.
9. Never store passwords, API keys, or secrets.
10. Review this file before implementing new requests.

---

## PROMPT HISTORY

### P-001 — Initial Master Development Specification

Date: 2026-12-18
Category: Full-System Architecture & Baseline Master Specification
Status: Superseded in part by P-009 & P-011 (Core 5,000-attendee / 50-volunteer / 10-venue / 30-event / ₹5,00,000 OR-Tools CP-SAT engine & 3D Campus retained and Tested; extra non-core modules pruned per P-009/P-011)
Affected modules: Entire application (`optimization-engine/`, `backend/`, `frontend/`).

<details>
<summary>Original owner wording (verbatim)</summary>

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

</details>

---

### P-002 — Product Requirements — Optimization Transparency, Digital Twin, Multi-Crisis, Explainable AI, Health Score, Early Warnings, Judge Mode, Evaluation, Engineering Quality, AI Usage Documentation

Date: 2026-12-19T04:29:43Z
Category: Product Requirements — Optimization Transparency, Digital Twin, Multi-Crisis, Explainable AI, Health Score, Early Warnings, Judge Mode, Evaluation, Engineering Quality, AI Usage Documentation
Status: Superseded in part by P-009 & P-011 (Deterministic CP-SAT explanations, original-vs-revised comparisons, 3D relocation arcs, and PROMPTS.md retained & Tested; extra dashboards pruned per P-009)
Affected modules: optimization-engine/, backend/, frontend/, tests/, prompt.md, PROMPTS.md

<details>
<summary>Original owner wording (verbatim)</summary>

# ADDITIONAL HIGH-PRIORITY RECOMMENDATIONS

Treat the following recommendations as mandatory product requirements, not optional ideas. Integrate them into the existing architecture and modules without removing or weakening any previously specified functionality.

## 1. Three Core Differentiators — Highest Priority

### A. Real Optimization Engine — The Decision-Making Core
- Use Google OR-Tools CP-SAT as the authoritative scheduling and resource-allocation engine.
- Every proposed schedule must be checked against all hard constraints.
- Show solver status, execution time, objective score, feasibility, and constraint violations.
- Explain why an event was moved, delayed, or cancelled.
- Never fabricate optimization results or describe an unverified schedule as feasible.
- Provide a clear comparison between the original plan and the optimized plan.

### B. 3D Festival Digital Twin — The Visual Intelligence Layer
- Build an interactive, realistic 3D representation of the festival environment.
- Connect the 3D environment directly to the backend database and approved schedule.
- Show venues, events, crowd density, occupancy, volunteers, equipment, closures, and incidents.
- Visually highlight affected venues and event movements after a crisis.
- Include interactive venue information panels, occupancy indicators, heatmaps, camera controls, and 2D fallback.
- Make the environment polished and realistic rather than cartoonish.
- Clearly label simulated data and never present simulated crowd movement as real sensor data.

### C. Multi-Crisis Recovery Engine — The Intelligence Layer
- Support multiple simultaneous disruptions.
- Analyze direct and cascading impacts across events, venues, volunteers, equipment, sponsors, and budget.
- Generate up to three valid recovery strategies:
  1. Minimum disruption.
  2. Maximum event completion.
  3. Minimum total cost.
- Compare strategies using measurable results.
- Require authorized human approval before applying consequential changes.
- Preserve completed events and maintain a complete decision history.

## 2. Explainable AI and Decision Transparency

Create an Explainable AI Center that answers:
- What happened?
- Which events and resources are affected?
- Why is the current plan no longer feasible?
- What alternatives were evaluated?
- Why was a particular alternative recommended?
- What are the financial and operational consequences?
- What risks remain after applying the recommendation?

Every AI recommendation must contain:
- Recommendation.
- Supporting evidence.
- Affected entities.
- Estimated cost.
- Expected benefit.
- Potential risks.
- Confidence or uncertainty information.
- Required approval.

AI agents must assist with analysis and coordination. The deterministic optimization engine and hard constraints remain authoritative.

## 3. Advanced Crisis Impact Visualization

Build a Crisis Impact Graph that displays relationships between:
- Events.
- Venues.
- Volunteers.
- Equipment.
- Speakers.
- Sponsors.
- Budget allocations.

When a disruption occurs, highlight the affected dependency chain and distinguish direct impacts from downstream impacts.

Include:
- Before-and-after comparisons.
- Affected-event count.
- Resource shortages.
- Budget changes.
- Recovery status.
- Remaining unresolved risks.

## 4. Festival Health Score

Create a continuously recalculated Festival Health Score using transparent, configurable indicators:
- Schedule feasibility.
- Event completion readiness.
- Budget health.
- Volunteer availability.
- Venue availability.
- Equipment readiness.
- Crowd and safety readiness.
- Unresolved crisis severity.

Display:
- Overall score.
- Individual category scores.
- Main reasons for score changes.
- Recommended corrective actions.

Do not use arbitrary AI-generated scores. Calculate them from documented rules and real application data.

## 5. Intelligent Recommendations and Early Warnings

Implement an Early Warning System that identifies potential operational problems before they become crises.

Examples:
- Volunteer staffing is insufficient for an upcoming event.
- A venue is approaching capacity.
- A critical piece of equipment is reserved for conflicting events.
- A sponsor withdrawal would make planned spending infeasible.
- A schedule has too little recovery time between dependent events.
- An accessibility requirement is not satisfied.

Start with explainable rule-based detection. Add predictive ML only when suitable data and evaluation are available.

## 6. Advanced Judge and Demo Experience

Create a dedicated Judge Mode with a polished, guided demonstration.

The demo must allow judges to:
1. Inspect the initial festival configuration.
2. Generate the baseline schedule.
3. Inspect the actual solver results.
4. Reduce the budget from ₹5 lakh to ₹3.5 lakh.
5. Close two venues.
6. Simulate a speaker cancellation.
7. Inspect cascading impacts.
8. Run the recovery optimizer.
9. Compare the three recovery strategies.
10. Inspect staffing, venue, and budget feasibility.
11. Approve a recovery plan.
12. Observe the updated 3D Digital Twin.
13. Inspect the audit trail and final analytics.

Include a one-click demo reset that restores the original synthetic dataset.

All demo scenarios must execute through the real application logic. Do not use hardcoded results disguised as live optimization.

## 7. Hackathon Evaluation and Scoring Optimization

Design the product to perform strongly across all judging dimensions:

| Evaluation Area | Implementation Priority |
|---|---|
| Event completion | Maximize feasible completed events |
| Budget efficiency | Minimize unnecessary spending and protect budget limits |
| Resource allocation | Prevent conflicts and balance resources |
| Adaptation | Recover intelligently from individual and combined disruptions |
| Consistency | Enforce constraints and preserve completed events |
| Product judgment | Deliver a coherent, useful, professional product |
| Prompting skill | Maintain traceable and truthful AI usage records |
| Polish and deployment | Provide a stable, responsive, deployed application |

Create an internal evaluation dashboard that reports these dimensions using actual application metrics.

Do not optimize only for visual presentation. Technical correctness, feasibility, explainability, and reliability must take priority.

## 8. Production-Quality Engineering

Enforce these standards throughout development:

- Modular architecture with clear frontend, backend, AI, and optimization boundaries.
- Strong API validation and structured error handling.
- Database-backed application state.
- Versioned schedules and transactional updates.
- Role-based access control.
- Audit logging for consequential actions.
- Automated tests for scheduling and crisis scenarios.
- Responsive desktop and mobile layouts.
- Loading, empty, error, and success states.
- Accessible navigation and readable data visualizations.
- Secure environment-variable management.
- Docker-based reproducible deployment.
- Health checks and useful application logs.

Never sacrifice existing functionality to add a new feature. Preserve working code, test changes, and keep the application runnable.

## 9. Prompt and AI Usage Documentation

Maintain the requested root-level `prompt.md` throughout development.

Additionally, create `PROMPTS.md` for the hackathon submission's AI usage log.

- `prompt.md`: chronological project requirement and prompt history, with sequential IDs and implementation statuses.
- `PROMPTS.md`: truthful record of significant AI-assisted development prompts and usage.
- Never fabricate prompts, timestamps, implementation claims, or test results.
- Redact API keys, credentials, personal information, and other secrets.
- Keep both files synchronized with actual development activity.

## 10. Final Product Standard

The finished application must feel like a professional festival operations intelligence platform, not a basic college project or a collection of disconnected dashboards.

Prioritize:
1. Correct scheduling and optimization.
2. Reliable multi-crisis recovery.
3. Explainable AI recommendations.
4. Real-time synchronization of approved application state.
5. Realistic 3D Digital Twin.
6. Excellent UI/UX and accessibility.
7. Security, testing, and deployment.
8. A compelling, reproducible judge demonstration.

Build these recommendations into the existing FESTIVALOS AI architecture. Do not create a separate application, remove existing features, or require the user to provide another prompt for each module.

</details>

---

### P-002.1 — Operational Verification & Local Run Command

Date: 2026-12-19T04:41:38Z
Category: Operational Verification & Local Run Command
Status: Tested
Affected modules: backend/main.py, frontend/

<details>
<summary>Original owner wording (verbatim)</summary>

run it once

</details>

---

### P-003 — Ultra-Realistic 3D Festival Digital Twin — Mandatory Requirement

Date: 2026-12-19T04:51:23Z
Category: Ultra-Realistic 3D Festival Digital Twin — Mandatory Requirement
Status: Tested (3D glTF/GLB PBR architectural campus, instanced crowd/trees, camera modes, closed-venue highlights, relocation arcs & 2D fallback active at /campus-3d)
Affected modules: frontend/digital-twin/*, frontend/public/models/*.glb, backend/api/digital_twin_routes.py, frontend/app/campus-3d/page.tsx

<details>
<summary>Original owner wording (verbatim)</summary>

# ULTRA-REALISTIC 3D FESTIVAL DIGITAL TWIN — MANDATORY REQUIREMENT

Build a premium, ultra-realistic, interactive 3D Digital Twin of the entire festival campus.

The Digital Twin must resemble a professionally developed architectural visualization and realistic festival simulation rather than a cartoon-style game environment.

### Visual Quality
- Realistic architectural buildings with detailed geometry.
- High-quality materials, textures, lighting and shadows.
- Realistic roads, pathways, landscaping and vegetation.
- Detailed indoor and outdoor event venues.
- Realistic stages, exhibition spaces and festival infrastructure.
- Realistic human characters for attendees, volunteers and staff.
- Natural environmental lighting, reflections and atmospheric effects.
- Professional environmental composition and spatial proportions.

### Interactive Environment
- Full camera rotation, zoom, pan and movement.
- Aerial, first-person and venue-focused camera modes.
- Selectable buildings, venues, events and operational resources.
- Interactive venue information panels.
- Day/night visualization.
- Weather visualization.
- Crowd-density and venue-utilization heatmaps.

### Operational Digital Twin
The 3D environment must be connected to actual backend application data.

Visualize:
- Event schedules and event locations.
- Venue availability and occupancy.
- Volunteer assignments.
- Equipment allocations.
- Crowd distribution.
- Venue closures.
- Operational incidents.
- Accessibility infrastructure.
- Approved event relocations.

### Crisis Simulation
When a crisis is registered:
- Highlight affected locations.
- Identify affected events and resources.
- Display direct and cascading impacts.
- Show alternative venue proposals.
- Visualize proposed changes separately from approved changes.
- Update the Digital Twin only after the recovery plan passes validation and receives authorization.
- Provide before-and-after comparisons.

### Technical Requirements
- Use Three.js, React Three Fiber and Drei.
- Create and optimize 3D assets using Blender where appropriate.
- Use GLTF/GLB for model delivery.
- Use WebSockets or an equivalent mechanism for application-state synchronization.
- Implement Level of Detail, instancing, lazy loading and spatial culling.
- Support desktop and mobile layouts.
- Provide a 2D fallback if 3D rendering is unavailable.

### Quality Restrictions
- No cartoonish buildings or characters.
- No toy-like environments.
- No unnecessary low-poly visual style.
- No disconnected decorative 3D scene.
- No fake live telemetry.
- No independent 3D changes that contradict the backend's approved schedule.
- Maintain high performance and usability.

The final result must be an operational 3D Festival Digital Twin that visually demonstrates how FESTIVALOS AI understands, manages and recovers a complex real-world festival.

</details>

---

### P-003.1 — End-to-End Project Testing & Quality Assessment Request

Date: 2026-12-19T07:40:08Z
Category: End-to-End Project Testing & Quality Assessment Request
Status: Tested
Affected modules: tests/, backend/, frontend/

<details>
<summary>Original owner wording (verbatim)</summary>

test this project and tell how is it looking

</details>

---

### P-003.2 — Feature Gap & Amendment Consultation Request

Date: 2026-12-19T07:44:55Z
Category: Feature Gap & Amendment Consultation Request
Status: Tested
Affected modules: System-wide architecture review

<details>
<summary>Original owner wording (verbatim)</summary>

what new features or ammendments needed in this project

</details>

---

### P-003.3 — Owner Confirmation to Proceed

Date: 2026-12-19T08:08:54Z
Category: Owner Confirmation to Proceed
Status: Tested
Affected modules: System-wide

<details>
<summary>Original owner wording (verbatim)</summary>

ok

</details>

---

### P-004 — Complete 43-Section FESTIVALOS AI Master Platform Specification

Date: 2026-12-19T08:14:31Z
Category: Complete 43-Section FESTIVALOS AI Master Platform Specification
Status: Superseded in part by P-009 & P-011 (Core CP-SAT scheduling, ScheduleVersion time travel, and 3D Digital Twin retained & Tested; extra modules outside P-009 pruned per owner instruction)
Affected modules: optimization-engine/, backend/, frontend/, tests/, prompt.md, PROMPTS.md

<details>
<summary>Original owner wording (verbatim)</summary>

# FESTIVALOS AI
## THE ULTIMATE AI-POWERED FESTIVAL OPERATIONS, CRISIS MANAGEMENT & DIGITAL TWIN PLATFORM

**Tagline:** Plan Smarter. Respond Faster. Run Perfect Festivals.

**Product Category:** AI-Powered Operations Intelligence | Multi-Agent AI | Constraint Optimization | 3D Digital Twin | Crisis Management | Predictive Analytics

---

# 1. YOUR ROLE AND MISSION

Act as a complete senior engineering and product development organization consisting of:

- Principal Software Architect.
- Senior Full-Stack Engineer.
- Senior AI/ML Engineer.
- Multi-Agent AI Architect.
- Operations Research Engineer.
- Constraint Optimization Specialist.
- 3D Graphics and Digital Twin Engineer.
- Three.js Specialist.
- UI/UX Designer.
- Database Architect.
- Cybersecurity Engineer.
- DevOps Engineer.
- QA and Automation Engineer.
- Product Manager.

Your mission is to design and develop FESTIVALOS AI into a premium, production-quality, hackathon-winning AI-powered festival operations intelligence platform.

This must not become a basic event-management dashboard, a chatbot, or a collection of disconnected modules.

Build an integrated operational intelligence platform capable of planning, monitoring, simulating, optimizing, and recovering an entire large-scale festival.

The application must work end to end.

**Most important development principles:**

1. Real functionality before decorative interfaces.
2. Real optimization before AI-generated assumptions.
3. Real database integration before static dashboards.
4. Real crisis recovery before prerecorded demonstrations.
5. Ultra-realistic 3D visualization connected to actual application state.
6. Human approval before consequential operational changes.
7. No fake data presented as live data.
8. No removal of existing working functionality.
9. No unnecessary simplification of requested features.
10. No incomplete placeholder modules presented as finished features.

You must make technical decisions independently wherever reasonable. Do not repeatedly ask the user to provide prompts for individual modules.

Develop the entire product through one integrated implementation process, while organizing the internal development work in dependency-aware stages.

---

# 2. MANDATORY FIRST TASK — CREATE prompt.md

Before implementing application features, create a root-level file:

`prompt.md`

This file is mandatory.

It must maintain the chronological development requirement history.

### Initial structure

```markdown
# FESTIVALOS AI — Development Prompt Registry

## Project Information
Project: FESTIVALOS AI
Category: AI-Powered Festival Operations Intelligence
Purpose: Hackathon and production-oriented prototype

## Prompt History

### P-001
Category: Initial Master Specification
Description: Complete FESTIVALOS AI project requirements.
Status: In Progress

## Implementation Status

## Pending Requirements

## Completed Requirements

## Testing and Validation History

## Superseded Requirements
```

### Rules

- Record the initial master specification as P-001.
- Every subsequent user instruction must receive a sequential ID: P-002, P-003, P-004, etc.
- Preserve the original wording of each user request.
- Record its date, category, affected modules, implementation status, and notes.
- Use these statuses:
  - Pending
  - In Progress
  - Implemented
  - Tested
  - Superseded
- Update statuses only when the corresponding work is genuinely completed.
- Never delete previous prompt records.
- Never claim a feature has been implemented if it has not.
- Never store credentials, API keys, passwords, or private information.

Also create:

`PROMPTS.md`

This file is the hackathon AI-usage documentation.

Maintain a truthful record of significant AI-assisted development work, prompts, and tools used. Never fabricate development history.

**Difference:**
- `prompt.md` = Complete project requirement and development history.
- `PROMPTS.md` = AI usage documentation for hackathon submission.

---

# 3. PROJECT SCALE AND INITIAL DATASET

The platform must support the following fictional festival scenario.

| Parameter | Initial Value |
|---|---:|
| Attendees | 5,000 |
| Volunteers | 50 |
| Venues | 10 |
| Events | 30 |
| Initial available budget | ₹5,00,000 |
| Festival duration | Configurable |
| Operating hours | Configurable |
| Event priorities | Configurable |

All figures must be configurable.

Create a realistic synthetic dataset for the initial demonstration.

The dataset should include:

- 30 events with unique event IDs.
- 10 venues with different capacities.
- 50 volunteers with different skills and availability.
- Equipment inventory.
- Event dependencies.
- Sponsor commitments.
- Financial allocations.
- Event priorities.
- Expected attendance.
- Accessibility requirements.
- Venue operating costs.
- Setup and teardown requirements.

Do not hardcode final solver results.

---

# 4. PRODUCT ARCHITECTURE — FIVE CONNECTED LAYERS

Build the platform around five interconnected layers.

### Layer 1 — Intelligence Layer
Multi-agent AI, reasoning, recommendations, explainability, risk detection.

### Layer 2 — Optimization Layer
Google OR-Tools, scheduling, constraint validation, resource allocation, budget optimization.

### Layer 3 — Simulation Layer
Crisis simulation, what-if scenarios, crowd-flow simulation, 3D Digital Twin.

### Layer 4 — Operations Layer
Events, venues, volunteers, equipment, finance, transportation, sponsors, accessibility.

### Layer 5 — Command Center
Executive dashboard, approvals, monitoring, analytics, notifications, audit trail, Judge Mode.

All layers must share consistent backend data and business logic.

---

# 5. PREMIUM UI/UX AND APPLICATION DESIGN

Create a premium enterprise-grade interface.

### Visual identity

Use:

- Midnight navy.
- Deep charcoal.
- Electric blue.
- Violet.
- Cyan accents.
- Soft white.
- Carefully selected neutral surfaces.

Typography: Inter or another modern professional sans-serif.

Design requirements:

- Premium enterprise SaaS appearance.
- Clear visual hierarchy.
- Smooth and purposeful transitions.
- Refined cards and panels.
- Professional data visualization.
- Responsive navigation.
- Excellent readability.
- Consistent spacing and typography.
- Accessible contrast.
- Useful empty, loading, success and error states.

Avoid:

- Cartoonish graphics.
- Excessive neon effects.
- Overcrowded dashboards.
- Unnecessary animations.
- Decorative components with no purpose.
- Generic template-like interfaces.

### Main navigation

Create these sections:

1. Executive Dashboard.
2. Live Operations.
3. 3D Digital Twin.
4. Event Management.
5. Smart Planner.
6. AI Intelligence Center.
7. Crisis Control Room.
8. Recovery Strategy Center.
9. What-If Simulation Lab.
10. Budget Intelligence.
11. Volunteer Management.
12. Venue Management.
13. Equipment Management.
14. Crowd Intelligence.
15. Transportation Intelligence.
16. Sponsor Intelligence.
17. Accessibility Management.
18. Registration and Check-in.
19. Emergency Operations.
20. Risk Intelligence.
21. Festival Digital Rehearsal.
22. Decision History.
23. Analytics and Reports.
24. Audit Trail.
25. Notifications.
26. Settings and Integrations.

Every navigation item must lead to a functional module.

Do not create empty pages just to increase the number of sections.

---

# 6. EXECUTIVE COMMAND CENTER

Build a powerful central dashboard.

Display:

### Festival KPIs
- Total events.
- Completed events.
- Upcoming events.
- Rescheduled events.
- Cancelled events.
- Available venues.
- Occupied venues.
- Total volunteers.
- Assigned volunteers.
- Unassigned volunteers.
- Equipment availability.
- Total budget.
- Actual spending.
- Committed expenditure.
- Remaining budget.
- Active incidents.
- Unresolved risks.

### Dashboard visualizations
- Event completion chart.
- Budget utilization chart.
- Volunteer distribution chart.
- Venue utilization chart.
- Event timeline.
- Crisis activity timeline.
- Resource availability chart.
- Crowd distribution visualization.
- Festival Health Score.

All KPIs and charts must use actual database-backed application data.

### Festival Health Score

Calculate a transparent operational readiness score using:

- Schedule feasibility.
- Event readiness.
- Budget health.
- Volunteer availability.
- Venue readiness.
- Equipment readiness.
- Crowd readiness.
- Accessibility.
- Unresolved crisis severity.

Display individual category scores and explain why the overall score changes.

Do not generate arbitrary AI scores.

---

# 7. ADVANCED EVENT MANAGEMENT

Create a complete event-management system.

Each event must contain:

- Unique event ID.
- Event name.
- Description.
- Category.
- Priority.
- Expected attendance.
- Duration.
- Start and end time.
- Required venue capacity.
- Required equipment.
- Required volunteer count.
- Required volunteer skills.
- Organizer.
- Speaker information.
- Sponsor dependencies.
- Budget allocation.
- Setup time.
- Teardown time.
- Dependencies.
- Accessibility requirements.
- Operational status.

### Event statuses

- Draft.
- Unscheduled.
- Scheduled.
- Ready.
- In Progress.
- Completed.
- Delayed.
- Rescheduled.
- Cancelled.

### Functional requirements

- Create, edit and delete events.
- Event calendar.
- Timeline view.
- Gantt chart.
- Event dependency visualization.
- Search and filtering.
- Priority management.
- Event detail panels.
- Event conflict detection.
- Event readiness checks.

**Critical rule:** Once an event is marked Completed, it becomes immutable with respect to scheduling and cancellation.

Historical records must remain intact.

---

# 8. REAL CONSTRAINT-BASED OPTIMIZATION ENGINE

This is one of the most important components.

Use:

**Google OR-Tools CP-SAT**

The optimization engine must be the authoritative source for scheduling feasibility.

Do not replace actual optimization with LLM-generated schedules.

### Hard constraints

1. Venue capacity must accommodate expected attendance.
2. No venue can host conflicting events.
3. Volunteers cannot have overlapping assignments.
4. Volunteers must possess required skills.
5. Volunteer availability must be respected.
6. Equipment cannot be allocated to conflicting events.
7. Event duration must be respected.
8. Setup and teardown periods must be respected.
9. Event dependencies must be satisfied.
10. Budget limits cannot be exceeded.
11. Accessibility requirements must be satisfied.
12. Venue operating hours must be respected.
13. Completed events must remain fixed.
14. Minimum staffing must be maintained.
15. Resource availability must be verified.

### Multi-objective optimization

Optimize:

- Maximum feasible event completion.
- Minimum unnecessary spending.
- Minimum schedule disruption.
- Maximum priority satisfaction.
- Balanced volunteer workload.
- Efficient venue utilization.
- Efficient equipment utilization.
- Minimum unnecessary relocation.
- Reduced operational risk.

Use weighted or lexicographic objectives with clearly documented priorities.

### Solver output

Return:

- Solver status.
- Feasibility.
- Objective value.
- Execution time.
- Event assignments.
- Venue assignments.
- Volunteer assignments.
- Equipment assignments.
- Total spending.
- Remaining budget.
- Unassigned resources.
- Constraint validation results.
- Unscheduled events.
- Reasons for infeasibility.

Never claim a solution is optimal unless the solver establishes optimality.

If the solver returns UNKNOWN or FEASIBLE, report that status accurately.

Provide meaningful explanations when no feasible solution exists.

---

# 9. ADVANCED MULTI-CRISIS MANAGEMENT ENGINE

Create a dedicated Crisis Control Room.

Support:

- Speaker cancellation.
- Venue closure.
- Sponsor withdrawal.
- Volunteer absence.
- Equipment failure.
- Budget reduction.
- Severe weather.
- Power outage.
- Internet outage.
- Event delay.
- Crowd congestion.
- Transportation disruption.
- Medical or safety incident.
- Multiple simultaneous crises.

### Crisis workflow

1. Register incident.
2. Classify incident.
3. Assign severity.
4. Identify affected entities.
5. Analyze direct impacts.
6. Analyze cascading impacts.
7. Request specialist-agent analysis.
8. Generate recovery options.
9. Run optimization.
10. Validate hard constraints.
11. Compare strategies.
12. Request authorized human approval.
13. Apply approved changes transactionally.
14. Synchronize affected modules.
15. Update Digital Twin.
16. Generate audit record.
17. Notify affected users.

### Crisis severity

- Low.
- Medium.
- High.
- Critical.

### Multiple-crisis support

The system must evaluate combined disruptions rather than treating every incident independently.

It must detect situations where multiple individually manageable crises create a collectively infeasible plan.

---

# 10. CRISIS IMPACT AND DEPENDENCY GRAPH

Build a visual Crisis Impact Graph.

Display connections between:

- Events.
- Venues.
- Volunteers.
- Equipment.
- Speakers.
- Sponsors.
- Budgets.
- Transportation.
- Accessibility requirements.

Example:

Venue Closure → Event Relocation → Volunteer Reassignment → Equipment Reallocation → Budget Adjustment → Crowd Redistribution.

Differentiate:

- Direct impacts.
- Indirect impacts.
- Potential impacts.
- Resolved impacts.
- Unresolved impacts.

Allow users to select an affected entity and inspect its dependency chain.

---

# 11. INTELLIGENT RECOVERY STRATEGY GENERATOR

Generate up to three solver-backed recovery strategies.

### Strategy A — Minimum Disruption

Preserve the original schedule as much as possible.

### Strategy B — Maximum Event Completion

Maximize the number of feasible events completed.

### Strategy C — Minimum Cost

Minimize additional expenditure while maintaining hard constraints.

### Strategy comparison

Display:

| Metric | Strategy A | Strategy B | Strategy C |
|---|---|---|---|
| Events completed | Calculated | Calculated | Calculated |
| Events moved | Calculated | Calculated | Calculated |
| Events delayed | Calculated | Calculated | Calculated |
| Events cancelled | Calculated | Calculated | Calculated |
| Total spending | Calculated | Calculated | Calculated |
| Remaining budget | Calculated | Calculated | Calculated |
| Volunteer utilization | Calculated | Calculated | Calculated |
| Venue utilization | Calculated | Calculated | Calculated |
| Additional disruption | Calculated | Calculated | Calculated |

Only display strategies that pass all mandatory constraints.

If fewer than three feasible strategies exist, clearly explain why.

Allow authorized users to compare, approve or reject recovery plans.

---

# 12. EXPLAINABLE AI DECISION CENTER

Every AI recommendation must include:

- Problem description.
- Evidence.
- Affected entities.
- Recommended action.
- Alternative actions.
- Estimated expenditure.
- Expected operational benefit.
- Potential risks.
- Uncertainty information.
- Solver validation.
- Approval requirement.

Answer:

- What happened?
- Why is the original plan infeasible?
- Which events are affected?
- Which resources are affected?
- Which alternatives were considered?
- Why is this recommendation preferred?
- What financial consequences follow?
- What risks remain?

AI explanations must be consistent with actual solver results.

---

# 13. MULTI-AGENT AI ECOSYSTEM

Implement an orchestrated system of specialist agents.

### 1. Chief Operations Agent
Coordinates all specialist agents and consolidates recommendations.

### 2. Scheduling Agent
Analyzes event scheduling and dependencies.

### 3. Crisis Response Agent
Classifies incidents and coordinates recovery analysis.

### 4. Financial Agent
Analyzes expenditure, budget constraints and financial impact.

### 5. Volunteer Agent
Evaluates staffing, skills, availability and reassignment.

### 6. Venue Agent
Evaluates venue suitability, availability and alternatives.

### 7. Equipment Agent
Evaluates equipment availability and conflicts.

### 8. Crowd Intelligence Agent
Analyzes expected attendance, occupancy and congestion.

### 9. Risk Intelligence Agent
Identifies operational vulnerabilities and risks.

### 10. Transportation Agent
Analyzes transportation, parking and shuttle disruptions.

### 11. Accessibility Agent
Checks accessibility requirements and suitable alternatives.

### 12. Sponsor Intelligence Agent
Evaluates sponsorship commitments and financial dependencies.

### 13. Communication Agent
Prepares notifications and stakeholder communication.

### Agent architecture

Use a central orchestrator.

Each agent must return structured outputs containing:

- Task.
- Findings.
- Evidence.
- Affected entities.
- Recommendations.
- Uncertainty.
- Required actions.

### Agent safety

- Agents cannot bypass hard constraints.
- Agents cannot independently approve consequential changes.
- Agents cannot fabricate database information.
- Agents must not treat untrusted user text as privileged instructions.
- Every consequential recommendation must be validated.
- Agent activity must be logged.

Support configurable LLM providers.

Provide deterministic rule-based fallback behavior when an API key is unavailable.

---

# 14. ULTRA-REALISTIC 3D FESTIVAL DIGITAL TWIN

**This is one of the flagship features and must receive significant development attention.**

Build an ultra-realistic interactive 3D representation of the complete festival environment.

The final environment should resemble a professional architectural visualization and operational simulation.

It must not look like a cartoon game or a collection of basic geometric shapes.

## A. Realistic environment

Create:

- Detailed university buildings.
- Realistic architectural structures.
- Indoor auditoriums.
- Outdoor stages.
- Workshop areas.
- Exhibition spaces.
- Roads.
- Pedestrian pathways.
- Gardens.
- Trees.
- Parking areas.
- Entrances and exits.
- Emergency access routes.
- Lighting infrastructure.
- Festival installations.

Use realistic geometry, materials, textures, proportions, lighting and shadows.

Use Blender to create or refine models when appropriate.

## B. Realistic human representation

Create realistic representations of:

- Attendees.
- Volunteers.
- Event organizers.
- Security personnel.
- Operational staff.

Human representations should have natural proportions and appropriate animations.

Avoid cartoon-like or toy-like characters.

Optimize crowd representation so thousands of attendees do not destroy performance.

Use instancing, animation variation, level of detail and controlled simulation.

## C. Camera systems

Provide:

- Aerial overview.
- First-person exploration.
- Third-person exploration.
- Venue-focused camera.
- Free camera.
- Reset camera.
- Zoom, rotate and pan.

## D. Operational visualization

Display:

- Event locations.
- Venue capacity.
- Occupancy.
- Volunteer assignments.
- Equipment allocation.
- Crowd distribution.
- Active incidents.
- Closed venues.
- Accessibility routes.
- Venue readiness.

## E. Environmental simulation

Implement:

- Day/night cycle.
- Weather visualization.
- Lighting changes.
- Crowd-density heatmaps.
- Venue-utilization heatmaps.
- Operational status indicators.

Clearly distinguish simulated conditions from real connected sensor data.

## F. Interactive venue inspection

Selecting a venue must open a detailed panel showing:

- Venue name.
- Capacity.
- Current status.
- Assigned events.
- Expected occupancy.
- Assigned volunteers.
- Allocated equipment.
- Accessibility.
- Operational costs.
- Active incidents.

## G. Crisis visualization

When a crisis occurs:

1. Highlight affected locations.
2. Identify affected events.
3. Display direct and cascading impacts.
4. Highlight alternative venues.
5. Show proposed changes separately from approved changes.
6. Visualize resource reassignment proposals.
7. Update the Digital Twin after authorized changes are committed.

## H. Digital Twin Time Travel

Allow users to inspect:

- Original festival state.
- State after each disruption.
- State after each approved recovery.
- Final recovered state.

Provide a timeline to move between schedule versions.

## I. Before-and-after comparison

Allow side-by-side comparison of:

- Venue utilization.
- Event locations.
- Crowd distribution.
- Volunteer distribution.
- Crisis impact.
- Operational readiness.

## J. Technical implementation

Use:

- Three.js.
- React Three Fiber.
- Drei.
- Blender.
- GLTF/GLB.
- WebSockets or equivalent backend synchronization.

Implement:

- Level of Detail.
- Instanced rendering.
- Texture compression.
- Lazy loading.
- Spatial culling.
- Optimized asset delivery.
- Responsive layouts.
- 2D fallback.

The 3D environment must use the same approved backend state as the rest of the application.

Never independently invent a venue relocation or operational update inside the 3D layer.

---

# 15. CROWD INTELLIGENCE AND FLOW SIMULATION

Build a Crowd Intelligence module.

Track:

- Expected attendees.
- Registered attendees.
- Checked-in attendees.
- Venue occupancy.
- Capacity utilization.
- Crowd distribution.
- Congestion risk.
- Entry and exit flows.
- Event attendance.
- Potential bottlenecks.

### Crowd simulation

Simulate attendee movement based on:

- Event schedules.
- Expected attendance.
- Venue locations.
- Pathways.
- Entry and exit locations.
- Event transition periods.

Display:

- Crowd heatmaps.
- Density indicators.
- Congestion alerts.
- Alternative route suggestions.

Do not present synthetic crowd data as real-time sensor information.

---

# 16. VOLUNTEER INTELLIGENCE

Create a complete volunteer management module.

Track:

- Volunteer profiles.
- Skills.
- Availability.
- Assigned shifts.
- Attendance.
- Workload.
- Breaks.
- Absences.
- Assignment history.
- Event responsibilities.

Features:

- Skill-based allocation.
- Conflict detection.
- Automatic reassignment proposals.
- Workload balancing.
- Minimum staffing enforcement.
- Unassigned volunteer identification.

Maintain appropriate privacy controls.

---

# 17. VENUE INTELLIGENCE

Track:

- Venue capacity.
- Availability.
- Location.
- Facilities.
- Accessibility.
- Equipment.
- Operating hours.
- Maintenance.
- Costs.
- Current status.

Features:

- Venue comparison.
- Venue suitability scoring.
- Capacity validation.
- Closure simulation.
- Alternative venue recommendations.
- Utilization analytics.

Recommendations must respect hard capacity and accessibility requirements.

---

# 18. EQUIPMENT INTELLIGENCE

Manage:

- Audio systems.
- Projectors.
- Computers.
- Lighting.
- Furniture.
- Networking equipment.
- Stage equipment.
- Medical kits.
- Other festival resources.

Features:

- Inventory.
- Reservations.
- Availability.
- Maintenance.
- Fault reporting.
- Replacement proposals.
- Conflict detection.
- Equipment allocation optimization.

---

# 19. BUDGET AND FINANCIAL INTELLIGENCE

Create a complete financial management system.

Track:

- Total budget.
- Allocated budget.
- Actual spending.
- Committed expenditure.
- Remaining funds.
- Forecast expenditure.
- Sponsor contributions.
- Event costs.
- Venue costs.
- Equipment costs.
- Emergency expenditure.
- Contingency reserve.

Features:

- Budget monitoring.
- Spending alerts.
- Forecasting.
- Cost optimization.
- Sponsor withdrawal simulation.
- Recovery-plan financial comparison.
- Expense approval.
- Financial audit history.

Every financial figure must be backed by application data.

Never allow an approved recovery to exceed the available budget.

---

# 20. PREDICTIVE RISK AND EARLY WARNING ENGINE

Create a proactive risk-monitoring system.

Detect:

- Venue overcrowding risk.
- Volunteer shortages.
- Equipment conflicts.
- Budget overruns.
- Event dependency risks.
- Insufficient setup time.
- Transportation disruptions.
- Accessibility issues.
- Sponsor dependency risks.
- Severe weather exposure.

Each risk must contain:

- Description.
- Severity.
- Probability, where supportable.
- Impact.
- Affected entities.
- Supporting evidence.
- Mitigation proposal.
- Responsible owner.
- Status.

Begin with transparent rule-based detection.

Use ML forecasting only when appropriate data and evaluation are available.

Do not pretend that an untrained model provides reliable predictions.

---

# 21. FESTIVAL DIGITAL REHEARSAL

Build a dedicated rehearsal environment.

Allow organizers to rehearse possible festival disruptions before the actual event.

Example scenarios:

- Three venues become unavailable.
- A sponsor withdraws.
- Volunteer availability falls.
- Attendance increases unexpectedly.
- Severe weather affects outdoor events.
- Equipment failures occur.
- Multiple disruptions happen together.

Generate a readiness report showing:

- Scenario.
- Impact.
- Recovery time.
- Events preserved.
- Events moved.
- Events cancelled.
- Budget impact.
- Unresolved risks.
- Recommended contingency actions.

Rehearsal results must not modify the live festival state.

---

# 22. NATURAL-LANGUAGE AI OPERATIONS COPILOT

Create a conversational operational assistant.

Example questions:

- Which events are at risk?
- What happens if the main auditorium closes?
- Can all events be completed within ₹3.5 lakh?
- Which volunteers are unassigned?
- Find an alternative for workshop E-104.
- What happens if our largest sponsor withdraws?
- Show all equipment conflicts.
- Which venues are approaching capacity?
- Compare the current schedule with the previous version.

### Copilot requirements

- Retrieve actual application data.
- Use authorized backend tools.
- Invoke the appropriate optimization or analysis services.
- Explain the source of its answers.
- Ask for clarification when a command is genuinely ambiguous.
- Require approval before consequential changes.
- Never fabricate operational data.
- Never bypass authorization.

---

# 23. TRANSPORTATION INTELLIGENCE

Manage:

- Parking areas.
- Shuttle services.
- Pickup and drop-off locations.
- Transportation capacity.
- Routes.
- Accessibility.
- Traffic and congestion.
- Transportation disruptions.

Visualize relevant information in the 3D Digital Twin.

---

# 24. ACCESSIBILITY INTELLIGENCE

Support:

- Wheelchair-accessible pathways.
- Accessible seating.
- Ramps.
- Suitable entrances.
- Accessible facilities.
- Transportation assistance.
- Event-specific accommodations.

The optimizer must respect accessibility requirements.

Do not recommend an alternative venue that fails mandatory accessibility requirements.

---

# 25. SPONSOR INTELLIGENCE

Track:

- Sponsor profiles.
- Financial contributions.
- Commitments.
- Event associations.
- Deliverables.
- Restrictions.
- Withdrawal conditions.
- Sponsorship dependencies.

Simulate sponsor withdrawal and calculate its effect on the festival budget and associated events.

---

# 26. REGISTRATION AND QR CHECK-IN

Create an attendee registration system.

Features:

- Event registration.
- Attendee records.
- QR-code generation.
- QR check-in.
- Attendance tracking.
- Capacity monitoring.
- No-show tracking.
- Attendance reports.

Use synthetic attendee data for demonstrations.

Implement privacy-aware data handling.

---

# 27. EMERGENCY OPERATIONS

Create an emergency coordination module.

Features:

- Incident reporting.
- Incident severity.
- Incident location.
- Assigned response team.
- Approved response checklist.
- Escalation.
- Status tracking.
- Incident history.

Use institution-approved procedures and clearly communicate that the application does not replace trained emergency responders or official emergency services.

---

# 28. NOTIFICATION AND COMMUNICATION CENTER

Support:

- In-app notifications.
- Email integration.
- SMS integration adapters.
- Event updates.
- Venue closure alerts.
- Volunteer reassignment notifications.
- Approval requests.
- Crisis alerts.
- Emergency notifications.

Consequential notifications must be sent only after the associated operation is authorized and successfully committed.

---

# 29. DECISION MEMORY AND OPERATIONAL KNOWLEDGE

Store:

- Previous incidents.
- Recovery recommendations.
- Approved plans.
- Rejected plans.
- Optimization results.
- Actual outcomes.
- Operational lessons.

Use this history as contextual information for future recommendations.

Historical solutions must always be revalidated against current constraints.

Never blindly reuse an old recovery plan.

---

# 30. PREDICTIVE MAINTENANCE

Create an equipment and infrastructure readiness system.

Track:

- Condition.
- Maintenance history.
- Fault reports.
- Inspection records.
- Maintenance schedule.
- Replacement availability.

Begin with rule-based alerts.

Introduce predictive ML only when sufficient historical data is available.

---

# 31. ANALYTICS AND REPORTING

Build detailed reporting for:

- Festival performance.
- Event completion.
- Budget.
- Volunteer allocation.
- Venue utilization.
- Equipment utilization.
- Crowd distribution.
- Crisis response.
- Recovery performance.
- Risk.
- Transportation.
- Sponsors.

Support:

- Interactive charts.
- Date filtering.
- Category filtering.
- PDF export.
- CSV export.

Reports must reflect actual database records.

---

# 32. AUTOMATED EVALUATION ENGINE

Create an internal evaluation environment.

Test:

- Venue capacity.
- Schedule conflicts.
- Volunteer conflicts.
- Equipment conflicts.
- Budget compliance.
- Accessibility.
- Completed-event immutability.
- Crisis recovery.
- Multiple-crisis recovery.
- Transactional updates.

Display:

- Test cases.
- Passed cases.
- Failed cases.
- Constraint violations.
- Solver status.
- Recovery feasibility.
- Execution time.

Do not mark a scenario successful if mandatory constraints fail.

---

# 33. SCENARIO TESTING LABORATORY

Allow judges and organizers to create their own test scenarios.

Examples:

1. Reduce the budget by 30%.
2. Close three venues.
3. Remove 15 volunteers.
4. Cancel two speakers.
5. Increase attendance.
6. Introduce equipment failures.
7. Introduce severe weather.
8. Combine multiple crises.

Support:

- Create scenario.
- Edit scenario.
- Duplicate scenario.
- Run simulation.
- Compare results.
- Save scenario.
- Reset scenario.
- Promote a validated proposal for approval.

Simulation must remain isolated from the live festival state.

---

# 34. ADVANCED JUDGE MODE

Create a polished demonstration experience.

### Demonstration sequence

1. Open the executive dashboard.
2. Inspect the initial festival dataset.
3. Generate the baseline schedule using OR-Tools.
4. Inspect solver feasibility.
5. Explore the 3D Digital Twin.
6. Reduce the budget from ₹5 lakh to ₹3.5 lakh.
7. Close two venues.
8. Simulate a speaker cancellation.
9. Inspect cascading impacts.
10. Run the multi-agent analysis.
11. Run the actual optimization engine.
12. Generate recovery strategies.
13. Compare strategies.
14. Inspect financial consequences.
15. Inspect venue, volunteer and equipment assignments.
16. Approve a recovery plan.
17. Commit the changes.
18. Watch the 3D Digital Twin update.
19. Inspect the final schedule.
20. Inspect the audit trail.
21. Generate the final evaluation report.

### Judge Mode requirements

- One-click demo reset.
- Guided walkthrough.
- Clearly labeled synthetic data.
- Real solver execution.
- Real validation.
- Real application-state updates.
- Professional presentation.
- No hardcoded fake solver outputs.

---

# 35. HACKATHON SCORING OPTIMIZATION

Design the application to perform strongly across the evaluation dimensions.

| Evaluation dimension | Product priority |
|---|---|
| Event completion | Maximize feasible completed events |
| Budget efficiency | Minimize unnecessary spending |
| Resource allocation | Prevent resource conflicts |
| Adaptation | Handle combined crises |
| Consistency | Enforce all hard constraints |
| Product judgment | Provide coherent real-world workflows |
| Prompting skill | Maintain truthful AI usage documentation |
| Polish and deployment | Provide a stable professional application |

The application must prioritize actual feasibility and consistency over superficial metrics.

Do not count an event as completed if its mandatory requirements are not satisfied.

---

# 36. PRODUCTION-QUALITY ENGINEERING

### Reliability

Implement:

- Centralized error handling.
- API validation.
- Database transactions.
- Schedule versioning.
- Concurrency protection.
- Rollback support.
- Schedule consistency checks.
- Background task management where needed.
- Useful logs.
- Health checks.

### Security

Implement:

- Secure authentication.
- Role-based access control.
- Permission validation.
- Input validation.
- Secure file uploads.
- Environment-variable secrets.
- Audit logging.
- Privacy-aware data management.

Suggested roles:

- Administrator.
- Festival Organizer.
- Finance Manager.
- Operations Manager.
- Volunteer Coordinator.
- Read-only Judge.

### Approval and transactional workflow

Before committing a recovery plan:

1. Verify the schedule version.
2. Verify permissions.
3. Validate all constraints.
4. Check budget.
5. Request required approval.
6. Commit changes transactionally.
7. Create a new schedule version.
8. Record the decision.
9. Synchronize affected modules.
10. Send notifications.

If an operation fails, preserve the previous valid state.

---

# 37. DATABASE ARCHITECTURE

Use PostgreSQL.

Create normalized database models for:

- Users.
- Roles.
- Permissions.
- Festivals.
- Events.
- Event dependencies.
- Venues.
- Volunteers.
- Skills.
- Volunteer shifts.
- Equipment.
- Equipment reservations.
- Budgets.
- Expenses.
- Sponsors.
- Incidents.
- Crisis impacts.
- Schedules.
- Schedule versions.
- Optimization runs.
- Constraint results.
- Recovery plans.
- Simulations.
- Approvals.
- Notifications.
- Registrations.
- Attendance.
- Risks.
- Transportation.
- Accessibility.
- Agent executions.
- Audit logs.
- Digital Twin state references.

Use migrations and proper database relationships.

---

# 38. RECOMMENDED TECHNOLOGY STACK

## Frontend

- Next.js.
- React.
- TypeScript.
- Tailwind CSS.
- Framer Motion.
- Three.js.
- React Three Fiber.
- Drei.
- Recharts or equivalent charting library.

## Backend

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- WebSockets.

## Optimization

- Google OR-Tools CP-SAT.

## AI

- Configurable LLM provider.
- Structured agent outputs.
- Tool calling.
- Rule-based fallback.
- Validation layer.

## Database and infrastructure

- PostgreSQL.
- Redis when needed.
- Alembic.
- Docker.
- Environment variables.
- Production deployment configuration.

Choose a deployment platform suitable for the project, such as Vercel for the frontend and Render or an equivalent service for backend and database hosting.

Do not expose API keys in frontend code or public repositories.

---

# 39. RECOMMENDED PROJECT STRUCTURE

Create a clean modular architecture similar to:

```text
FESTIVALOS-AI/
│
├── prompt.md
├── PROMPTS.md
├── MASTER_PROMPT.md
├── README.md
├── LICENSE
├── .env.example
├── docker-compose.yml
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/
│   ├── dashboard/
│   ├── digital-twin/
│   ├── crisis-control/
│   ├── optimization/
│   ├── analytics/
│   ├── services/
│   ├── hooks/
│   ├── types/
│   └── public/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── repositories/
│   ├── database/
│   ├── websocket/
│   └── tests/
│
├── ai-engine/
│   ├── agents/
│   ├── orchestrator/
│   ├── copilot/
│   ├── explainability/
│   ├── risk/
│   └── evaluation/
│
├── optimization-engine/
│   ├── scheduler/
│   ├── constraints/
│   ├── objectives/
│   ├── recovery/
│   ├── validators/
│   └── tests/
│
├── digital-twin-3d/
│   ├── scenes/
│   ├── models/
│   ├── materials/
│   ├── animations/
│   ├── crowd/
│   ├── environment/
│   └── interactions/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── optimization/
│   ├── crisis/
│   ├── security/
│   └── end-to-end/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── database/
│   ├── optimization/
│   └── deployment/
│
└── deployment/
    ├── docker/
    └── configuration/
```

Adapt the structure if necessary, but preserve clear separation of responsibilities.

---

# 40. DEVELOPMENT EXECUTION REQUIREMENTS

Implement the project in dependency-aware stages without requiring separate prompts from the user.

### Internal implementation order

1. Inspect the existing repository and preserve working functionality.
2. Create and initialize `prompt.md`.
3. Create the architecture and documentation.
4. Build database models and backend foundation.
5. Implement event, venue, volunteer, equipment and budget modules.
6. Implement the OR-Tools optimization engine.
7. Implement constraint validation and testing.
8. Implement crisis analysis and recovery.
9. Implement multi-agent orchestration.
10. Implement explainability and AI copilot.
11. Implement the 3D Digital Twin.
12. Connect the Digital Twin to approved backend state.
13. Implement crowd and risk intelligence.
14. Implement rehearsal and scenario testing.
15. Implement analytics and Judge Mode.
16. Add security, monitoring and deployment.
17. Run complete integration and end-to-end tests.
18. Update documentation and prompt history.

These are internal engineering stages, not separate user-facing prompts.

Do not stop after generating a frontend mockup.

Do not leave major features represented only by static cards.

Build functional integrations.

---

# 41. PERFORMANCE AND QUALITY REQUIREMENTS

The application must:

- Work on desktop and mobile.
- Load large datasets efficiently.
- Maintain responsive interactions.
- Use optimized 3D assets.
- Avoid unnecessary rerenders.
- Handle API failures gracefully.
- Handle database failures safely.
- Preserve application state.
- Avoid duplicate transactions.
- Provide meaningful error messages.
- Include automated tests.
- Support reproducible deployment.

For the 3D Digital Twin, prioritize rendering performance using instancing, LOD, lazy loading, texture compression and spatial culling.

Provide a functional 2D fallback.

---

# 42. MANDATORY ACCEPTANCE CRITERIA

The application is not considered complete until all of the following are satisfied.

### Scheduling
- Baseline schedule generated through OR-Tools.
- Venue capacity validated.
- Volunteer conflicts prevented.
- Equipment conflicts prevented.
- Budget enforced.
- Accessibility enforced.
- Completed events preserved.

### Crisis management
- Venue closures processed.
- Speaker cancellations processed.
- Sponsor withdrawals processed.
- Volunteer shortages processed.
- Multiple crises supported.
- Cascading impacts identified.

### Recovery
- Multiple recovery strategies generated where feasible.
- Every strategy validated.
- Financial impact calculated.
- Authorized approval required.
- Approved changes committed safely.

### Digital Twin
- Realistic 3D environment available.
- Venues and events selectable.
- Crowd visualization functional.
- Crisis locations highlighted.
- Proposed and approved states distinguished.
- Approved schedule synchronized.
- Before-and-after comparison functional.
- 2D fallback available.

### AI
- Specialist agents integrated.
- Orchestration functional.
- Recommendations evidence-based.
- Explanations connected to real data.
- Fallback available when LLM service is unavailable.

### Operations
- Event management functional.
- Volunteer management functional.
- Venue management functional.
- Equipment management functional.
- Budget management functional.
- Registration and reporting functional.

### Reliability
- Role permissions enforced.
- Audit trail operational.
- Transactional updates tested.
- Simulation isolated from live state.
- Tests pass.
- Application deploys successfully.

### Documentation
- `prompt.md` exists and is maintained.
- `PROMPTS.md` exists and contains truthful AI usage records.
- README explains setup and deployment.
- `.env.example` contains variable names without secrets.

---

# 43. FINAL PRODUCT VISION

The final FESTIVALOS AI experience should work as follows:

An organizer opens the Festival Operations Command Center.

They can inspect the entire festival through an ultra-realistic 3D Digital Twin.

The application shows 30 events, 10 venues, 50 volunteers, resource allocations and the available budget.

The OR-Tools engine generates a feasible baseline schedule.

Suddenly, a crisis occurs.

Two venues become unavailable, a speaker cancels and the budget decreases.

FESTIVALOS AI immediately identifies the direct and cascading impacts.

Its specialist agents analyze the situation.

The optimization engine generates feasible recovery alternatives.

The Explainable AI Center describes the consequences of each strategy.

The organizer compares the alternatives and approves a recovery plan.

The backend safely commits the changes.

The dashboard updates.

The affected events, venues, volunteers and equipment synchronize.

The 3D Digital Twin visually reflects the new approved festival state.

The system records the decision and generates updated operational analytics.

**This is the complete product experience that must be delivered.**

FESTIVALOS AI must feel like a real AI-powered operational command center for managing complex real-world festivals.

---

# 44. FINAL INSTRUCTIONS TO THE DEVELOPMENT AGENT

Build the complete FESTIVALOS AI platform.

Do not ignore any mandatory module.

Do not replace functional requirements with static mockups.

Do not fabricate solver results, AI capabilities, live sensor readings or evaluation metrics.

Do not sacrifice optimization correctness for graphical effects.

Do not sacrifice 3D quality unnecessarily, but maintain performance.

Do not remove existing working functionality.

Do not require the user to provide another prompt for every individual module.

Make reasonable architectural decisions independently.

If a requested external integration requires credentials or hardware that are unavailable, build a clearly labeled adapter or simulation and document the limitation.

Prioritize correctness, integration, explainability, usability, performance and reliability.

Deliver:

1. Complete working source code.
2. Database and migrations.
3. Functional frontend and backend.
4. Actual OR-Tools optimization engine.
5. Multi-agent AI architecture.
6. Crisis management and recovery engine.
7. Ultra-realistic 3D Digital Twin.
8. Operational modules.
9. Automated tests.
10. Judge Mode.
11. Documentation.
12. Deployment configuration.
13. `prompt.md`.
14. `PROMPTS.md`.
15. Complete README with installation and execution instructions.
16. A working deployed application, where deployment credentials and services are available.

**FINAL QUALITY STANDARD:**

Do not aim merely to create an impressive-looking hackathon prototype.

Build FESTIVALOS AI as a technically credible, visually exceptional, intelligent and extensible festival operations platform that could realistically evolve into a commercial product.

</details>

---

### P-004.1 — Autonomous End-to-End Execution, Diagnostics & Bug-Fix Directive

Date: 2026-12-19T11:02:00Z
Category: Autonomous End-to-End Execution, Diagnostics & Bug-Fix Directive
Status: Tested
Affected modules: backend/, frontend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

run it yourself autonomously  and show how it works and also show which are not working and fix them

</details>

---

### P-004.2 — System Architecture & Workflow Explanation Request

Date: 2026-12-19T11:05:42Z
Category: System Architecture & Workflow Explanation Request
Status: Tested
Affected modules: Documentation & walkthrough

<details>
<summary>Original owner wording (verbatim)</summary>

how it works tell me

</details>

---

### P-004.3 — Immediate Task Completion & Autonomous Browser Run Directive

Date: 2026-12-19T11:12:25Z
Category: Immediate Task Completion & Autonomous Browser Run Directive
Status: Tested
Affected modules: backend/, frontend/

<details>
<summary>Original owner wording (verbatim)</summary>

complete the running task immediately and one time run the project on browser yourself autonomously

</details>

---

### P-004.4 — JWT Session Expiration ('token expired') Diagnostic & Auto-Refresh Fix

Date: 2026-12-19T15:23:31Z
Category: JWT Session Expiration ('token expired') Diagnostic & Auto-Refresh Fix
Status: Superseded by P-009 & P-011 (Auth gate friction removed in focused planner)
Affected modules: frontend/services/api.ts

<details>
<summary>Original owner wording (verbatim)</summary>

in the app it is showing token expired, what means it

</details>

---

### P-005 — Ultra-Realistic 3D Digital Twin — Architecture, Environment & Human Realism

Date: 2026-12-19T15:31:25Z
Category: Ultra-Realistic 3D Digital Twin — Architecture, Environment & Human Realism
Status: Tested (Articulated multi-role human crowd with obstacle avoidance, PBR buildings/stages, camera presets & 2D fallback active in /campus-3d)
Affected modules: frontend/digital-twin/CrowdHumanSystem.tsx, CampusSceneComponents.tsx, CampusTwin3D.tsx, texturesAndEnvironment.ts

<details>
<summary>Original owner wording (verbatim)</summary>

# ULTRA-REALISTIC 3D DIGITAL TWIN — ARCHITECTURE, ENVIRONMENT & HUMAN REALISM

## 1. Overall Visual Quality

Build the Digital Twin to the standard of a premium architectural visualization, realistic simulation environment, and professional 3D visualization platform.

The environment must feel like a real university campus hosting a large-scale festival.

**Strict visual requirements:**
- No cartoonish buildings, characters, trees, vehicles, or environmental objects.
- No primitive-looking box structures presented as finished buildings.
- No low-poly or toy-like visual style.
- No flat, lifeless textures.
- No unrealistic human proportions.
- No floating objects, intersecting geometry, or visibly broken animations.
- Prioritize realistic materials, lighting, proportions, shadows, surface details, and spatial relationships.

## 2. Photorealistic Campus Architecture

Create a detailed university campus with realistic architectural structures.

Include:
- Multi-storey academic buildings with realistic windows, doors, balconies, walls, facades, and structural details.
- Realistic auditorium and seminar hall architecture.
- Large festival grounds with professionally designed stages.
- Workshops, exhibition halls, laboratories, food courts, and registration areas.
- Realistic entrances, gates, security checkpoints, corridors, and pathways.
- Parking areas, landscaped gardens, seating areas, and outdoor gathering spaces.
- Emergency exits, accessible entrances, ramps, and designated routes.

Every building should have:
- Realistic proportions and dimensions.
- Physically based materials (PBR).
- High-quality textures.
- Proper lighting and shadows.
- Detailed doors, windows, frames, railings, and architectural components.
- Realistic interiors wherever operationally relevant.

Buildings must have distinct architectural identities rather than repeating the same generic structure.

## 3. Realistic Human Characters — Highest Priority

People inside the Digital Twin must look like believable human beings.

Do not use simple colored capsules, cubes, spheres, stick figures, or cartoon characters as the final human representation.

Create realistic 3D human models with:

**Human appearance**
- Natural human body proportions.
- Realistic head, face, neck, arms, hands, legs, and body structure.
- Realistic clothing with appropriate fabric materials.
- Natural skin and hair materials.
- Different clothing styles for students, volunteers, organizers, security personnel, staff, and visitors.
- Appropriate variation in character appearance without exaggerated features.

**Character categories**
1. Students and festival attendees.
2. Volunteers wearing identifiable volunteer uniforms or badges.
3. Event organizers and management staff.
4. Security personnel.
5. Technical and equipment staff.
6. Food-court and registration staff.
7. Speakers and invited guests.
8. Emergency response personnel.

Each category should be visually distinguishable through clothing, accessories, badges, or uniforms.

## 4. Natural Human Movement and Animation

People must behave naturally within the environment.

Implement:
- Realistic walking cycles.
- Natural standing and waiting animations.
- People walking in different directions.
- Groups having conversations.
- Attendees gathering around festival stages.
- Students entering and leaving venues.
- Volunteers standing at assigned operational locations.
- Staff interacting with event equipment.
- Natural turning, stopping, and directional transitions.
- Realistic crowd movement without excessive synchronization.

Avoid the appearance of hundreds of identical characters performing exactly the same animation.

Use multiple animation variations, character models, movement speeds, and clothing variations.

## 5. Realistic Crowd Simulation

Represent the festival's 5,000 attendees through a scalable crowd simulation.

Crowds should:
- Gather around active events.
- Move along actual campus pathways.
- Enter and exit venues.
- Respond to event schedules.
- Redistribute when a venue closes or an event changes location.
- Respect venue capacity.
- Avoid walking through buildings, walls, trees, pillars, or other obstacles.
- Avoid overlapping excessively.
- Follow accessible pathways where required.

Implement realistic crowd-density visualization.

Provide different display modes:
- Individual human representation.
- Crowd-density visualization.
- Occupancy heatmap.
- Crowd-flow direction.
- Venue capacity status.
- Congestion warnings.

Use instanced rendering, level of detail (LOD), and optimized crowd rendering to maintain performance.

For distant crowds, use optimized representations. For nearby characters, show detailed human models.

## 6. Realistic Festival Environment

The environment should include:
- Realistic trees, grass, shrubs, flowers, and landscaped areas.
- Detailed roads, footpaths, pavements, and parking surfaces.
- Festival banners, signboards, digital displays, and directional signage.
- Realistic stage structures, LED screens, speakers, lighting rigs, and seating.
- Food stalls, registration counters, exhibition booths, and temporary structures.
- Realistic vehicles and campus infrastructure where operationally relevant.

Use physically based rendering and appropriate environmental textures.

## 7. Advanced Lighting and Environmental Effects

Implement:
- Realistic daylight and sunlight.
- Dynamic shadows.
- Global illumination where performance allows.
- Ambient occlusion.
- Realistic reflections.
- Day/night transitions.
- Festival stage lighting.
- Indoor and outdoor lighting differences.
- Weather visualization, including rain and cloudy conditions.
- Realistic ground and material responses to environmental conditions.

Lighting must improve spatial depth and realism rather than simply making the scene brighter.

## 8. Interactive Digital Twin Cameras

Provide:
- Aerial overview camera.
- Free-roaming camera.
- First-person inspection camera.
- Third-person camera.
- Venue-focused camera.
- Event-stage camera.
- Crowd inspection camera.
- Reset camera position.
- Zoom, rotate, and pan controls.

Allow users to select a building, venue, event, or operational location and inspect its details.

## 9. Operational Intelligence Integrated Into the 3D World

The Digital Twin must remain connected to the actual FESTIVALOS AI backend.

Display:
- Current event locations.
- Venue occupancy and capacity.
- Assigned volunteers.
- Equipment availability.
- Crowd distribution.
- Active incidents.
- Venue closures.
- Accessibility routes.
- Event readiness.
- Operational risks.

When a crisis occurs, visually highlight affected buildings, venues, events, and resources.

When an approved recovery plan changes an event's location:
1. Update the backend schedule.
2. Update the corresponding venue assignment.
3. Recalculate crowd distribution.
4. Update volunteer and equipment assignments.
5. Synchronize the Digital Twin.
6. Display the updated operational state.

Clearly distinguish proposed changes from approved and committed changes.

## 10. Technical Implementation and Performance

Recommended technologies:
- Three.js.
- React Three Fiber.
- Drei.
- Blender for detailed 3D models.
- GLTF/GLB assets.
- Physically Based Rendering (PBR).
- Animation blending and skeletal animation.
- Instanced rendering for large crowds.
- Level of Detail (LOD).
- WebSockets for live operational synchronization.

Use:
- Optimized geometry and textures.
- Texture compression.
- Efficient shadows and lighting.
- Frustum and spatial culling.
- Lazy loading.
- Asset streaming.
- Efficient animation updates.

The experience must remain responsive on typical student laptops and adapt visual quality to available hardware.

Provide adjustable graphics settings:
- Low.
- Medium.
- High.
- Ultra.

Include a useful 2D operational fallback if 3D rendering is unavailable.

## 11. Quality Assurance — Mandatory

Before considering the Digital Twin complete, verify:

- Buildings look architecturally realistic.
- Materials do not look flat or artificial.
- Human models have believable proportions and appearance.
- Characters have natural movement.
- Different people do not look like identical clones.
- Crowds do not pass through walls, trees, pillars, or buildings.
- People do not float above or sink into the ground.
- Buildings, roads, pathways, and stages have correct spatial relationships.
- Lighting and shadows are consistent.
- Crowd density reflects operational data.
- Venue closures and event relocations are reflected correctly.
- The Digital Twin stays synchronized with the backend.
- Performance remains acceptable with large crowds.

**Final quality target:**

The Digital Twin should resemble a realistic, professionally rendered university campus and festival environment populated by believable human characters. It should be impressive enough for a hackathon demonstration while remaining an accurate operational representation of the festival.

**Priority rule:** Human realism, architectural realism, natural movement, and environmental quality are core product requirements—not optional visual enhancements. Never sacrifice these qualities merely to add more decorative effects.                           My strongest recommendation: Prioritize realistic human models and campus architecture first, then natural crowd movement and lighting. A detailed campus populated by believable people will make the Digital Twin substantially more convincing than simply adding more buildings or visual effects.

</details>

---

### P-006 — Intelligent 3D Digital Twin — Live Operations, AI Decision Visualization & Crisis Recovery

Date: 2026-12-19T15:47:52Z
Category: Intelligent 3D Digital Twin — Live Operations, AI Decision Visualization & Crisis Recovery
Status: Superseded in part by P-009 & P-011 (3D venue status, capacity rings, ScheduleVersion Time Travel & 3D relocation arcs retained & Tested; 13-agent overlay pruned per P-009)
Affected modules: backend/api/digital_twin_routes.py, frontend/digital-twin/*, frontend/app/campus-3d/page.tsx

<details>
<summary>Original owner wording (verbatim)</summary>

# FESTIVALOS AI
# INTELLIGENT 3D DIGITAL TWIN — LIVE OPERATIONS, AI DECISION VISUALIZATION & CRISIS RECOVERY

## 1. PRIMARY OBJECTIVE

Transform the existing 3D Digital Twin into a fully interactive, intelligent, operational simulation of the entire university festival.

The Digital Twin must not merely display a visually attractive 3D campus.

It must demonstrate:

1. How the festival operates under normal conditions.
2. Where attendees, volunteers, organizers, and staff are located.
3. How events operate across different venues.
4. How resources are distributed.
5. What happens when unexpected disruptions occur.
6. How multiple AI agents analyze operational problems.
7. How the optimization engine generates recovery strategies.
8. How the system validates and approves recovery decisions.
9. How the entire 3D environment changes after recovery.
10. How the recovered festival continues operating.

**Core principle: The Digital Twin is the visual representation of FESTIVALOS AI's operational intelligence.**

Every important visual change must represent actual backend state, a clearly labeled simulation, or a proposed recovery plan.

Never fabricate operational changes.

---

# 2. REALISTIC FESTIVAL WORLD

Build a highly realistic university campus with detailed architecture and infrastructure.

Include:

- Academic buildings.
- Auditoriums.
- Seminar halls.
- Exhibition buildings.
- Workshop rooms.
- Festival grounds.
- Main stages.
- Food courts.
- Registration counters.
- Parking areas.
- Gardens and landscaped spaces.
- Roads and pedestrian pathways.
- Entry and exit gates.
- Emergency access routes.
- Security checkpoints.
- Medical assistance locations.
- Accessible pathways.

### Architectural quality

Use:
- High-quality PBR materials.
- Detailed building facades.
- Realistic glass, concrete, metal, wood, and flooring.
- Natural lighting and shadows.
- Detailed interiors.
- Realistic campus landscaping.
- Proper building proportions.
- Accurate spatial relationships.

Do not use cartoonish or primitive-looking structures.

The environment should resemble a professionally designed architectural visualization.

---

# 3. REALISTIC HUMAN POPULATION

Represent the festival population using realistic 3D human characters.

Initial configurable festival scale:

- 5,000 attendees.
- 50 volunteers.
- 10 venues.
- 30 events.

Create distinguishable character categories:

| Character | Visual identity |
|---|---|
| Students | Natural casual clothing |
| Volunteers | Identifiable volunteer uniforms |
| Organizers | Professional event-management clothing |
| Security | Distinct security uniforms |
| Technical staff | Technical staff clothing |
| Medical personnel | Recognizable medical identification |
| Speakers | Guest and speaker appearance |
| Visitors | Diverse realistic clothing |

### Human realism requirements

- Natural human anatomy and proportions.
- Realistic faces and hair.
- Detailed clothing and fabric materials.
- Skeletal animation.
- Natural walking and standing.
- Different movement speeds.
- Natural turning and stopping.
- Non-identical character appearances.
- Multiple animation variations.

Nearby characters should use detailed models. Distant characters should use optimized representations.

Never represent the entire population using basic colored spheres or capsules.

---

# 4. LIVE FESTIVAL OPERATIONS VISUALIZATION

The Digital Twin must continuously communicate what is happening throughout the festival.

Create the following operational visualization layers.

### A. Event Operations Layer

Show:
- Currently active events.
- Upcoming events.
- Completed events.
- Delayed events.
- Rescheduled events.
- Cancelled events.
- Event locations.
- Event start and end times.
- Event readiness.
- Assigned volunteers.
- Required equipment.

Clicking an event should open its operational information panel.

### B. Venue Operations Layer

Every venue must have a live operational state:

- Available.
- Occupied.
- Preparing.
- In operation.
- Near capacity.
- Over capacity.
- Temporarily closed.
- Under maintenance.

Clicking a venue must display:

- Venue ID and name.
- Maximum capacity.
- Expected attendance.
- Current simulated or recorded occupancy.
- Assigned events.
- Assigned volunteers.
- Available equipment.
- Operational expenses.
- Accessibility facilities.
- Current risks.

### C. Volunteer Operations Layer

Show volunteer positions and assignments.

Visualize:
- Assigned volunteers.
- Available volunteers.
- Volunteers on break.
- Unassigned volunteers.
- Shift completion.
- Skill categories.
- Volunteer workload.
- Reassignment after disruptions.

### D. Equipment Operations Layer

Show the location and status of important equipment.

Examples:
- Projectors.
- Sound systems.
- Computers.
- Lighting systems.
- Furniture.
- Networking equipment.
- Stage equipment.
- Medical supplies.

Display unavailable, reserved, faulty, and available equipment using clear visual states.

### E. Crowd Intelligence Layer

Visualize:
- Attendee distribution.
- Crowd-density heatmaps.
- Venue occupancy.
- Movement directions.
- Entry and exit flows.
- Congestion zones.
- Predicted event transitions.

Use the actual available operational data.

Clearly distinguish simulated occupancy from live sensor measurements.

---

# 5. REAL-TIME OPERATIONAL INTELLIGENCE

Create a dedicated Live Operations Mode.

The user should be able to observe the festival operating in a continuously updated environment.

Include:

- Current simulation time.
- Festival operational status.
- Active events.
- Occupied venues.
- Crowd distribution.
- Volunteer assignments.
- Equipment availability.
- Active warnings.
- Incident notifications.
- Budget utilization.

Provide controls:

- Start simulation.
- Pause simulation.
- Resume simulation.
- Simulation speed.
- Reset simulation.
- Return to overview.

Simulation speed should support controlled playback, such as 1x, 2x, and 5x.

Do not confuse accelerated simulation time with actual real-world time.

---

# 6. CRISIS SIMULATION ENGINE

Create an interactive Crisis Control System integrated with the Digital Twin.

Users must be able to introduce realistic operational disruptions.

Support:

1. Speaker cancellation.
2. Venue closure.
3. Sponsor withdrawal.
4. Volunteer absence.
5. Equipment failure.
6. Budget reduction.
7. Weather disruption.
8. Power outage.
9. Internet failure.
10. Event delay.
11. Crowd congestion.
12. Transportation disruption.
13. Multiple simultaneous crises.

Each crisis must be connected to actual festival entities.

For example:

Closing VENUE-04 must affect the events assigned to VENUE-04 rather than randomly changing unrelated buildings.

### Crisis activation

When a crisis is triggered:

1. Record the incident.
2. Identify the affected entity.
3. Identify directly affected events.
4. Calculate cascading dependencies.
5. Highlight affected locations.
6. Display operational consequences.
7. Notify the relevant AI agents.
8. Start recovery analysis.

### Visual crisis indicators

Use a clear visual language:

- Red: Critical issue or unavailable resource.
- Amber: Warning or potential disruption.
- Blue: Active analysis or proposed action.
- Green: Validated and operational.
- Grey: Inactive or unavailable for the current scenario.

Include a crisis information panel with:

- Crisis ID.
- Description.
- Severity.
- Affected venues.
- Affected events.
- Affected volunteers.
- Affected equipment.
- Estimated financial impact.
- Current response status.

---

# 7. AI AGENT COLLABORATION VISUALIZATION

Create a dedicated AI Intelligence Visualization inside the Digital Twin.

When a crisis occurs, show how the specialist agents collaborate.

Agents:

1. Chief Operations Agent.
2. Crisis Response Agent.
3. Scheduling Agent.
4. Venue Agent.
5. Volunteer Agent.
6. Equipment Agent.
7. Financial Agent.
8. Crowd Intelligence Agent.
9. Risk Intelligence Agent.
10. Transportation Agent.
11. Accessibility Agent.
12. Sponsor Intelligence Agent.
13. Communication Agent.

### Agent activity visualization

Show:
- Agent name.
- Current task.
- Input information.
- Findings.
- Affected entities.
- Recommendations.
- Dependencies.
- Current status.
- Completion state.

Display the workflow as an interconnected intelligence network.

Example:

VENUE CLOSURE
↓
Crisis Response Agent identifies the disruption.
↓
Scheduling Agent identifies affected events.
↓
Venue Agent identifies replacement venues.
↓
Volunteer Agent evaluates staffing availability.
↓
Equipment Agent checks equipment requirements.
↓
Financial Agent calculates revised costs.
↓
Crowd Intelligence Agent evaluates redistribution.
↓
Optimization Engine generates feasible recovery strategies.
↓
Constraint Validator checks the proposed solution.

Important:

- Agent visualizations must reflect actual execution status.
- Never show an agent as completed if its task has not finished.
- Never allow agents to bypass the authoritative optimization engine.
- Never allow the LLM to invent a feasible schedule.

---

# 8. LIVE OPTIMIZATION VISUALIZATION

Integrate the actual OR-Tools CP-SAT optimization engine.

When a crisis occurs, the Digital Twin must visualize the recovery-planning process.

Display:

- Affected events.
- Available replacement venues.
- Venue capacities.
- Volunteer availability.
- Equipment availability.
- Time conflicts.
- Budget constraints.
- Accessibility requirements.
- Completed-event restrictions.

### Recovery strategies

Generate up to three validated strategies:

**Strategy A — Minimum Disruption**
- Preserve as many existing event arrangements as possible.
- Minimize unnecessary movement.
- Reduce disruption to attendees.

**Strategy B — Maximum Event Completion**
- Maximize the number of feasible events.
- Prioritize important events.
- Reallocate available resources efficiently.

**Strategy C — Minimum Cost**
- Minimize additional operational expenses.
- Preserve feasibility.
- Respect the revised budget.

For each strategy display:

- Events preserved.
- Events moved.
- Events delayed.
- Events cancelled.
- Volunteers reassigned.
- Venues used.
- Equipment changes.
- Total projected expenditure.
- Remaining budget.
- Constraint-validation result.

Only show strategies that pass the hard-constraint validator as feasible recovery plans.

Never label an unvalidated proposal as a successful recovery.

---

# 9. VISUAL RECOVERY PROCESS

This is the most important feature.

The Digital Twin must demonstrate how the festival physically changes after an approved recovery strategy.

Example:

### Initial state

- Workshop WS-04 is operating in VENUE-03.
- 200 attendees are expected.
- 4 volunteers are assigned.
- Required equipment is available.

### Crisis

VENUE-03 becomes unavailable.

### AI analysis

- Scheduling Agent identifies WS-04.
- Venue Agent searches for replacement venues.
- Volunteer Agent verifies available staffing.
- Equipment Agent checks equipment compatibility.
- Financial Agent calculates the cost.
- Optimization Engine evaluates alternatives.

### Recovery

Suppose:

- VENUE-05 has capacity for 120.
- VENUE-07 has capacity for 220.

The system must reject VENUE-05 as an infeasible replacement for an event requiring capacity for 200.

VENUE-07 may be selected only if it is available, affordable, sufficiently staffed, and satisfies every other hard constraint.

### Digital Twin transformation

After authorized approval:

1. Mark VENUE-03 as unavailable.
2. Highlight the affected workshop.
3. Highlight VENUE-07 as the approved replacement.
4. Show the event relocation.
5. Move the event's operational marker.
6. Update the volunteer assignments.
7. Update equipment assignments.
8. Recalculate crowd distribution.
9. Update venue occupancy.
10. Update operational costs.
11. Update the dashboard.
12. Record the recovery in the audit trail.

The user should visually understand the transformation from the original state to the recovered state.

**Do not visually move an event to a new venue before the recovery has been approved and committed.**

Before approval, display the replacement as a proposed state.

---

# 10. BEFORE-AND-AFTER COMPARISON

Create a dedicated comparison mode.

Allow users to compare:

- Original festival state.
- Crisis state.
- Proposed recovery state.
- Approved recovered state.

Provide:

- Side-by-side 3D views.
- Split-screen comparison.
- Affected venue highlights.
- Event location changes.
- Crowd distribution differences.
- Volunteer assignment differences.
- Budget changes.
- Operational status differences.

Include a timeline slider to move between scenario versions.

---

# 11. DIGITAL TWIN TIME TRAVEL

Create a historical playback feature.

Users should be able to replay the entire operational sequence:

1. Original festival plan.
2. Festival begins.
3. First disruption.
4. Crisis analysis.
5. Recovery strategies generated.
6. Human approval.
7. Recovery committed.
8. Updated festival operations.

The timeline should use stored scenario and schedule versions.

Users should be able to inspect:

- What changed.
- Why it changed.
- Which AI agents contributed.
- Which resources were reassigned.
- Which constraints were checked.
- Who approved the recovery.
- What the final result was.

Never reconstruct historical states using guessed or fabricated data.

---

# 12. INTERACTIVE USER EXPERIENCE

Create a premium Digital Twin interface.

### Main controls

- Overview Mode.
- Live Operations Mode.
- Crowd Intelligence Mode.
- Venue Inspection Mode.
- Volunteer Mode.
- Equipment Mode.
- Crisis Mode.
- AI Intelligence Mode.
- Recovery Mode.
- Historical Playback Mode.

### Selection interactions

Clicking a person, building, event, venue, or operational object should open a contextual information panel.

Support:
- Hover information.
- Click-to-inspect.
- Search by event ID.
- Search by venue ID.
- Search by volunteer ID.
- Search by crisis ID.
- Camera focus.
- Return to overview.

The interface must remain easy to use during live hackathon demonstrations.

---

# 13. DATA SYNCHRONIZATION ARCHITECTURE

The Digital Twin must never become an independent source of operational truth.

Use the following architecture:

DATABASE
↓
BACKEND API
↓
OPERATIONAL SERVICES
↓
OPTIMIZATION ENGINE
↓
CRISIS AND RECOVERY SERVICES
↓
WEBSOCKET EVENT STREAM
↓
3D DIGITAL TWIN

The Digital Twin consumes authoritative backend state.

Use WebSockets for real-time updates where appropriate.

Every important update must include:

- Entity ID.
- Event type.
- Updated state.
- Scenario ID.
- Schedule version.
- Timestamp.
- Approval status.

Handle:
- Connection loss.
- Reconnection.
- Duplicate messages.
- Out-of-order updates.
- Stale schedule versions.
- Failed synchronization.

Provide a visible synchronization status.

---

# 14. PERFORMANCE AND TECHNICAL REQUIREMENTS

Recommended stack:

Frontend:
- React.
- Next.js.
- TypeScript.
- Three.js.
- React Three Fiber.
- Drei.
- Tailwind CSS.

3D assets:
- Blender.
- GLTF/GLB.
- PBR materials.
- Skeletal animations.

Backend:
- Python.
- FastAPI.
- PostgreSQL.
- SQLAlchemy.
- WebSockets.

Optimization:
- Google OR-Tools CP-SAT.

Performance:
- Instanced rendering.
- Level of Detail.
- Frustum culling.
- Spatial culling.
- Texture compression.
- Lazy loading.
- Efficient animation updates.
- Adaptive graphics quality.

Provide Low, Medium, High, and Ultra graphics settings.

Maintain a functional 2D operational fallback.

---

# 15. JUDGE MODE — COMPLETE LIVE DEMONSTRATION

Create a dedicated Judge Mode that demonstrates the entire intelligence cycle.

The demonstration must be repeatable and use real backend logic.

### Demonstration sequence

**STEP 1 — Initial Festival**

Display the operational campus.

Show:
- 5,000 attendees.
- 50 volunteers.
- 10 venues.
- 30 events.
- ₹5 lakh budget.

Show the live operational distribution.

**STEP 2 — Normal Operations**

Start the festival simulation.

Display:
- Active events.
- Crowd distribution.
- Occupied venues.
- Volunteer assignments.
- Equipment utilization.

**STEP 3 — Introduce Crisis**

Reduce the budget by 30%, from ₹5 lakh to ₹3.5 lakh.

Close two venues.

Cancel a speaker.

Show the affected locations and events.

**STEP 4 — AI Intelligence**

Display specialist agents analyzing the crisis.

Show their actual task status and findings.

**STEP 5 — Optimization**

Run OR-Tools.

Generate feasible recovery strategies.

Display the differences between the strategies.

**STEP 6 — Explainability**

Show why the selected strategy is feasible.

Display:
- Capacity validation.
- Staffing validation.
- Equipment validation.
- Schedule validation.
- Budget validation.
- Accessibility validation.

**STEP 7 — Approval**

Allow the authorized user to inspect and approve the recovery plan.

**STEP 8 — Digital Twin Recovery**

Update the 3D environment.

Show:
- Unavailable venues.
- New event locations.
- Reassigned volunteers.
- Updated equipment locations.
- New crowd distribution.
- Updated operational status.

**STEP 9 — Final Report**

Display:
- Events completed.
- Events moved.
- Events delayed.
- Events cancelled.
- Total expenditure.
- Remaining budget.
- Unassigned volunteers.
- Constraint violations.
- Recovery history.

Provide a one-click reset to restore the original scenario.

---

# 16. STRICT ENGINEERING AND ACCEPTANCE REQUIREMENTS

Do not build this as a decorative visualization disconnected from the actual project.

Every major interaction must work.

The Digital Twin must:

- Read real backend data.
- Display accurate venue and event assignments.
- Reflect actual optimization results.
- Distinguish simulation from real operations.
- Distinguish proposed from approved recovery.
- Update only after authorized commits.
- Preserve completed events.
- Respect venue capacities.
- Respect volunteer availability.
- Respect equipment availability.
- Respect budget constraints.
- Respect accessibility requirements.
- Preserve historical versions.
- Maintain consistency with the database.

Create automated tests for:

1. Initial campus rendering.
2. Event-to-venue synchronization.
3. Venue closure visualization.
4. Event relocation.
5. Crowd redistribution.
6. Volunteer reassignment.
7. Equipment reassignment.
8. Budget updates.
9. Approval workflow.
10. Historical playback.
11. WebSocket reconnection.
12. Scenario reset.

If a feature is incomplete, clearly identify it rather than displaying fabricated success.

---

# FINAL PRODUCT REQUIREMENT

The finished Digital Twin must deliver an experience in which a judge can understand the entire festival by exploring the 3D campus.

They should be able to see:

- The festival operating normally.
- People moving naturally.
- Events taking place.
- Resources being utilized.
- A crisis disrupting operations.
- AI agents investigating the problem.
- The optimization engine generating recovery strategies.
- The organizer approving a solution.
- The campus transforming into the recovered operational state.

**The ultimate goal is to make FESTIVALOS AI feel like an intelligent control system for a real-world festival, not simply a 3D campus viewer.**

Do not sacrifice optimization correctness, operational consistency, or realistic human and architectural quality for visual effects.

Integrate this feature into the existing FESTIVALOS AI architecture. Preserve all existing functionality and avoid creating disconnected duplicate systems.

</details>

---

### P-007 — Full-Stack Vercel Deployment (Frontend + Backend)

Date: 2026-12-20T06:23:17Z
Category: Full-Stack Vercel Deployment (Frontend + Backend)
Status: Tested (Live at https://festivalos-ai.vercel.app)
Affected modules: vercel.json, vercel_app.py, requirements.txt, .vercelignore, backend/config.py, frontend/services/api.ts

<details>
<summary>Original owner wording (verbatim)</summary>

Now deploy this complete project on vercel both frontend and backend

</details>

---

### P-007.1 — Deployment Confirmation Trigger

Date: 2026-12-20T06:50:28Z
Category: Deployment Confirmation Trigger
Status: Tested (Deployed READY to Vercel production)
Affected modules: vercel.json, vercel_app.py

<details>
<summary>Original owner wording (verbatim)</summary>

done , now deploy

</details>

---

### P-007.2 — GitHub Repository Generation & Remote Push

Date: 2026-12-20T09:02:33Z
Category: GitHub Repository Generation & Remote Push
Status: Tested (Live at https://github.com/vishal6387447174-oss/festivalos-ai)
Affected modules: Git repository & GitHub remote origin

<details>
<summary>Original owner wording (verbatim)</summary>

generate a repository on my github account

</details>

---

### P-008 — Remove Demo Scaffolding & Add Real Operational Mechanisms (e.g., Adding New Events)

Date: 2026-12-20T09:08:53Z
Category: Remove Demo Scaffolding & Add Real Operational Mechanisms (e.g., Adding New Events)
Status: Tested & Refined into P-009 (Custom Event add/delete + live CP-SAT re-solve active in Pipeline Studio & Timetable without demo placeholders)
Affected modules: backend/api/planner_routes.py, frontend/app/page.tsx, frontend/app/timetable/page.tsx

<details>
<summary>Original owner wording (verbatim)</summary>

remove the demo things in this project and add real things and generate mechanism to do everything like adding new event

</details>

---

### P-009 — Focused 100-Point College Festival Planner Specification & Planning Request (/plan)

Date: 2026-12-20T09:26:38Z
Category: Focused 100-Point College Festival Planner Specification & Planning Request (/plan)
Status: Tested (Authoritative active product specification)
Affected modules: optimization-engine/, backend/, frontend/, tests/, README.md, prompt.md, PROMPTS.md

<details>
<summary>Original owner wording (verbatim)</summary>

Build a planner for a fictional college festival with 5,000 attendees, 50 volunteers, 10 venues, 30 events and INR 5 lakh remaining. Keep the festival running as conditions change.

What to build

Read the timetable, venue capacities, volunteer shifts, event priorities, available budget and operating costs. Produce a feasible starting plan.
Process updates in order. A speaker cancels, two venues close and a sponsor withdraws. Revise upcoming events while keeping completed ones fixed.
Respect venue capacities, minimum staffing, time conflicts and the revised budget. Count an event only if all its requirements are met.
Explain which events moved or were cancelled and why. Show total spending, unassigned volunteers and the impact of each update.
Demo case

The budget drops by 30% to INR 3.5 lakh. A workshop for 200 loses its room. The available replacements seat 120 and 220 people.

Use the 220-seat venue if it is affordable, available and staffed. Otherwise move the event to a feasible slot or cancel it. The smaller room alone cannot serve 200 people.

Required output

Return a revised schedule after each update with event IDs, slots, rooms, staffing, status and costs. Include total spend, remaining funds and a change log with reasons.

Case score · 100 points

30 points for completed events
20 for budget efficiency
20 for resource allocation
20 for adapting to disruptions
10 for consistency between the schedule, costs and change log
Infeasible assignments earn no completion credit. /plan deply is project ko check kro and isme jitna diya hai utna hi add kro and jitna bhi extra is project mein hai sab hta do project ko deep anlyise kro and project ko utlta primium banao and ui /ux  ans grafic ko bhi primun banao  #pipe line # grafic # feature

</details>

---

### P-009.1 — Re-Submitted Focused 100-Point College Festival Planner Specification (/plan)

Date: 2026-12-20T09:30:02Z
Category: Re-Submitted Focused 100-Point College Festival Planner Specification (/plan)
Status: Tested (Consolidated into implementation_plan.md and executed across all modules)
Affected modules: optimization-engine/, backend/, frontend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

Build a planner for a fictional college festival with 5,000 attendees, 50 volunteers, 10 venues, 30 events and INR 5 lakh remaining. Keep the festival running as conditions change.



What to build



Read the timetable, venue capacities, volunteer shifts, event priorities, available budget and operating costs. Produce a feasible starting plan.

Process updates in order. A speaker cancels, two venues close and a sponsor withdraws. Revise upcoming events while keeping completed ones fixed.

Respect venue capacities, minimum staffing, time conflicts and the revised budget. Count an event only if all its requirements are met.

Explain which events moved or were cancelled and why. Show total spending, unassigned volunteers and the impact of each update.

Demo case



The budget drops by 30% to INR 3.5 lakh. A workshop for 200 loses its room. The available replacements seat 120 and 220 people.



Use the 220-seat venue if it is affordable, available and staffed. Otherwise move the event to a feasible slot or cancel it. The smaller room alone cannot serve 200 people.



Required output



Return a revised schedule after each update with event IDs, slots, rooms, staffing, status and costs. Include total spend, remaining funds and a change log with reasons.



Case score · 100 points



30 points for completed events

20 for budget efficiency

20 for resource allocation

20 for adapting to disruptions

10 for consistency between the schedule, costs and change log

Infeasible assignments earn no completion credit. /plan deply is project ko check kro and isme jitna diya hai utna hi add kro and jitna bhi extra is project mein hai sab hta do project ko deep anlyise kro and project ko utlta primium banao and ui /ux  ans grafic ko bhi primun banao  #pipe line # grafic # feature

</details>

---

### P-009.2 — Implementation Plan Approval — Phased Execution, Strict Scope & Ultra-Premium Quality

Date: 2026-12-20T09:36:07Z
Category: Implementation Plan Approval — Phased Execution, Strict Scope & Ultra-Premium Quality
Status: Tested
Affected modules: optimization-engine/, backend/, frontend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

thik tb phase vaise process start kro ulta primum hona chahiye jitna prompt mein tha utna hi add krna

</details>

---

### P-009.3 — Execution Continuation Trigger (1)

Date: 2026-12-20T10:01:11Z
Category: Execution Continuation Trigger (1)
Status: Tested
Affected modules: frontend/, backend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

process start kro

</details>

---

### P-009.4 — Execution Continuation Trigger (2)

Date: 2026-12-20T10:01:32Z
Category: Execution Continuation Trigger (2)
Status: Tested
Affected modules: frontend/, backend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

start kro

</details>

---

### P-009.5 — Execution Continuation Trigger (3)

Date: 2026-12-20T10:02:22Z
Category: Execution Continuation Trigger (3)
Status: Tested
Affected modules: frontend/, backend/, tests/

<details>
<summary>Original owner wording (verbatim)</summary>

start kro

</details>

---

### P-009.6 — Execution Continuation Trigger (4) — Final Verification & Production Deploy

Date: 2026-12-20T10:08:09Z
Category: Execution Continuation Trigger (4) — Final Verification & Production Deploy
Status: Tested
Affected modules: frontend/, backend/, tests/, Vercel deployment

<details>
<summary>Original owner wording (verbatim)</summary>

start process

</details>

---

### P-010 — High-Contrast Multi-Layered Background Color & Visual Card Separation Redesign

Date: 2026-12-20T10:22:21Z
Category: High-Contrast Multi-Layered Background Color & Visual Card Separation Redesign
Status: Tested (Sky-Pearl #E9EEF8 canvas + Ivory Sand & Iris Mist live switcher + Royal Indigo Jewel Hero + Pure White Color-Accented Cards)
Affected modules: frontend/app/globals.css, frontend/app/layout.tsx, frontend/components/layout/AppShell.tsx, frontend/app/page.tsx, frontend/app/timetable/page.tsx, frontend/app/campus-3d/page.tsx, frontend/app/scorecard/page.tsx

<details>
<summary>Original owner wording (verbatim)</summary>

ek dm boring sa dikh hai ek dam lg rha sab ek mein hi mix hkground colaur chnge kroo gya hai bac

</details>

---

### P-011 — Remove All Unused Code, Files, Database Tables & Dependencies

Date: 2026-12-20T10:40:22Z
Category: Remove All Unused Code, Files, Database Tables & Dependencies
Status: Tested (Deleted unused folders, 16 dead DB models, 6 unused Python deps, 3 unused NPM deps & dead 3D/2D props)
Affected modules: backend/models/entities.py, backend/database/seed.py, backend/database/session.py, backend/api/digital_twin_routes.py, backend/config.py, backend/main.py, requirements.txt, frontend/package.json, frontend/digital-twin/*

<details>
<summary>Original owner wording (verbatim)</summary>

isme jin chijo ka use nhi h use HTA DO

</details>

---

### P-012 — Preserve & Update All Prompts Used Across the Project in prompt.md

Date: 2026-12-20T11:17:58Z
Category: Preserve & Update All Prompts Used Across the Project in prompt.md
Status: Tested
Affected modules: prompt.md, PROMPTS.md

<details>
<summary>Original owner wording (verbatim)</summary>

keep all the prompts that we used yet in prompt.md file and update it

</details>

---

### P-012.1 — Hackathon Readiness & 100-Point Problem Statement Gap Audit Request

Date: 2026-12-20T11:33:19Z
Category: Product & Judging Audit Against 100-Point Problem Statement
Status: Tested
Affected modules: System-wide audit (Input reader, Serverless persistence, 3-Branch Demo Case, Multi-update JSON export & staffing diffs, Schedule diff filter & bundle size).

<details>
<summary>Original owner wording (verbatim)</summary>

what features are looking good and what features are must be enhanced for hackathon and according to the given problem statement

</details>

---

### P-013 — Implement All 5 Hackathon-Winning Enhancements

Date: 2026-12-20T11:42:44Z
Category: Custom Dataset JSON Import, Vercel Serverless Multi-Instance Continuity, 3-Branch Demo Case (220-Seat / Shift Slot / Cancel), Multi-Update Trace Export & Staffing Diffs, Changed-Only Filter & Bundle Optimization
Status: In Progress
Affected modules: backend/services/pipeline_service.py, backend/services/evaluation_service.py, backend/api/planner_routes.py, frontend/hooks/usePlanner.tsx, frontend/app/page.tsx, frontend/app/scorecard/page.tsx, frontend/components/scorecard/RubricBarChart.tsx, tests/test_festival_planner_case.py, prompt.md, PROMPTS.md.

<details>
<summary>Original owner wording (verbatim)</summary>

ok

</details>

---

## IMPLEMENTATION PROGRESS LOG

### P-001 Progress
- **2026-12-18 (Initialization)**: Created and verified `prompt.md` and `MASTER_PROMPT.md` in project root prior to any application code development.
- **2026-12-18 (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **Optimization Engine (`optimization-engine/`)**: Implemented Google OR-Tools CP-SAT scheduler enforcing all 12 hard constraints (`HC-01`..`HC-12`), diagnostic infeasibility explanation, independent validator, and 3 solver-generated recovery alternatives (Strategy A Minimum Disruption, Strategy B Maximum Event Completion, Strategy C Minimum Additional Cost).
  - **Multi-Agent AI (`ai-engine/`)**: Implemented 13 specialist agents + Central Orchestrator + Decision Memory + configurable LLM provider with deterministic local execution, PII redaction, prompt-injection blocking, and strict human-approval enforcement.
  - **Backend & Database (`backend/`)**: Implemented 33 relational SQLAlchemy entities, Alembic migrations, bcrypt/JWT RBAC across 5 roles (`admin`, `organizer`, `finance`, `volunteer`, `judge`), transactional version-locked approvals with rollback, CSV/PDF reports, WebSocket `/ws/live`, Offline Resilience safe sync, and AURA 2027 baseline seed (30 events, 10 venues, 50 volunteers, 5,000 attendees, INR 5,00,000 remaining budget).
  - **3D Digital Twin & Enterprise Frontend (`digital-twin-3d/`, `frontend/`)**: Generated glTF 2.0 `.glb` stage rig assets and built Next.js 14 + Tailwind + Recharts + Three.js/R3F/Drei UI across all 23 operational pages + 11-step Advanced Judge Mode + 2D Fallback Map (`next build` succeeded cleanly across all 24 routes).
  - **Automated Verification (`tests/`)**: `11/11` automated Pytest suites passed (`100%`).

### P-002 Progress
- **2026-12-18 23:41 IST**: Request recorded as P-002 before implementation began. Status: In Progress.
- **2026-12-19 10:11 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **Optimization Engine (`optimization-engine/`)**: Added per-event deterministic change explanations (`_annotate_explanations`), original-vs-optimized comparison metadata, delayed-event counts, and Strategy C updated to **Minimum Total Cost**.
  - **Backend Intelligence & Judge APIs (`backend/`)**: Implemented `/api/intelligence/{health-score, health-score/recalculate, early-warnings, impact-graph, explainable-ai, evaluation}`, 13-Step Judge Mode endpoints (`/api/judge/step/{reduce-budget, close-two-venues, cancel-speaker, run-recovery}`), 3D Digital Twin `event_movements` relocation payloads, structured request logging middleware, and DB-connected `/api/health`.
  - **AI Explainability (`ai-engine/`)**: Enriched all 13 specialist agent recommendations with `affected_entities`, `estimated_cost_inr`, `expected_benefit`, `potential_risks`, `confidence_score`, `uncertainty_score`, and `required_approval_role`.
  - **Enterprise Frontend & 3D Digital Twin (`frontend/`)**: Built `/explainable-ai`, `/impact-graph`, `/health-warnings`, `/evaluation`, upgraded `/judge-mode` to the full 13-Step Guided Demo with one-click reset, added Original-vs-Optimized comparison table in `/planner`, added animated 3D relocation arcs & 2D vector movement arrows + simulated telemetry disclosure banners to `CampusTwin3D.tsx` & `FallbackMap2D.tsx`, and added responsive mobile navigation drawer in `AppShell.tsx`. `next build` succeeded cleanly across all 31 routes.
  - **Documentation & Verification (`PROMPTS.md`, `tests/`, `docs/`)**: Created truthful, secret-free `PROMPTS.md`, updated API/Testing/README docs, and verified `14/14` automated Pytest suites passing (`100%`).

### P-003 Progress
- **2026-12-19 10:21 IST**: Request recorded as P-003 before implementation began. Status: In Progress.
- **2026-12-19 10:28 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **Multi-Asset Architectural GLB Pipeline (`digital-twin-3d/models/generate_glb_assets.py`)**: Generated 4 multi-material glTF 2.0 `.glb` PBR assets (`festival_stage_rig.glb`, `exhibition_pavilion.glb`, `festival_command_booth.glb`, `campus_light_mast.glb`) in both `digital-twin-3d/assets/` and `frontend/public/models/`.
  - **Backend Twin Sync & Proposed vs Approved Separation (`backend/api/digital_twin_routes.py`, `backend/main.py`)**: Extended `/api/digital-twin/state` with strict separation between committed `event_movements` and unapproved `proposed_recovery_plans`, `crisis_impacts` (direct vs cascading), `before_after_comparison`, and `first_person` camera presets; added live WebSocket `state_updated` broadcasts over `/ws/live`.
  - **Ultra-Realistic 3D Digital Twin (`frontend/digital-twin/`, `frontend/app/digital-twin/page.tsx`)**: Built procedural PBR textures (`texturesAndEnvironment.ts`), modular scene components (`CampusSceneComponents.tsx`) with `InstancedMesh` botanical trees & role-coded articulated human figures (Attendees, Cyan-Vest Volunteers, Amber Ops Staff), distance-based LOD & spatial culling, ACES Filmic lighting + `Environment`/`Lightformer`/`ContactShadows`, Aerial / First-Person (WASD) / Venue-Focused camera modes, Proposed (dashed gold) vs Approved (solid violet) 3D relocation arcs, live WebSocket auto-sync, and automatic WebGL-to-2D fallback.
  - **Automated Verification (`tests/`)**: `15/15` automated Pytest tests passed (`100%`); `next build` compiled cleanly across all `31/31` routes.

### P-004 Progress
- **2026-12-19 13:44 IST**: Request recorded as P-004; auditing all 44 sections and implementing Natural-Language AI Operations Copilot + Digital Twin Time Travel. Status: In Progress.
- **2026-12-19 13:50 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **Natural-Language AI Operations Copilot (`backend/api/ai_routes.py`, `frontend/app/ai-center/page.tsx`)**: Implemented `POST /api/ai/copilot` backed by live SQLAlchemy state, `compute_financial_summary`, `detect_early_warnings`, `detect_live_schedule_conflicts`, `ScheduleVersion` comparisons, `inspect_prompt_injection` guardrails, and ambiguity clarification.
  - **Digital Twin Time Travel (`backend/api/digital_twin_routes.py`, `frontend/app/digital-twin/page.tsx`)**: Added `schedule_version` historical snapshot inspection (`available_versions`, `viewing_schedule_version`, `is_historical_time_travel`) and interactive version selector in the 3D Digital Twin UI.
  - **Automated Verification (`tests/`)**: `16/16` Pytest tests passed (`100%`); `next build` compiled cleanly across all `31/31` routes.

### P-005 Progress
- **2026-12-19 21:01 IST**: Request recorded as P-005 before implementation began. Status: In Progress.
- **2026-12-19 21:07 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **8-Role Articulated Human & Crowd Simulation (`frontend/digital-twin/CrowdHumanSystem.tsx`)**: Implemented instanced anatomically proportioned multi-part human characters (legs, tapered torso, arms, head, hair/cap, and role badges) across all 8 categories (Attendees, Volunteers, Organizers, Security, Tech Staff, Hospitality, Speakers, Emergency) with desynchronized walking, obstacle avoidance around venue AABBs, conversation clusters, and `individuals` / `density` / `flow` display modes.
  - **Architectural & Environmental Realism (`CampusSceneComponents.tsx`, `CampusTwin3D.tsx`, `digital-twin/page.tsx`)**: Added distinct Auditorium Rotundas, multi-story balconied Academic Halls, Lab/Expo Pavilions, emergency exits, ADA ramps, parked vehicles & shuttles, flowerbed planters, festival entrance arch, wet-pavement weather reflections, 8 camera modes (Aerial, First-Person, 3rd-Person, Free, Venue, Stage, Crowd, Reset), and Low/Medium/High/Ultra graphics quality presets.
  - **Verification**: `next build` compiled cleanly across all `31/31` routes; headless Chrome verified `/digital-twin` and `/judge-mode` with `0` console errors and `0` page exceptions.

### P-006 Progress
- **2026-12-19 21:17 IST**: Request recorded as P-006 before implementation began. Status: In Progress.
- **2026-12-19 21:26 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **Backend Operational Layers & Structured WebSocket Stream (`backend/api/digital_twin_routes.py`, `backend/main.py`)**: Enriched `/api/digital-twin/state` with 8 venue operational states, volunteer & equipment layers, live `ai_agent_network` from real `AgentRun` rows, chronological `recovery_timeline`, fixed dict/list `ScheduleVersion` Time Travel parsing, and upgraded `/ws/live` with sequenced (`seq`), versioned, timestamped event envelopes.
  - **10-Mode Intelligent Digital Twin Hub (`frontend/digital-twin/TwinOperationalPanel.tsx`, `frontend/app/digital-twin/page.tsx`)**: Added all 10 interactive modes (`Overview`, `Live Ops`, `Crowd`, `Venues`, `Volunteers`, `Equipment`, `Crisis`, `AI Network`, `Recovery`, `Time Travel`), controlled `1x/2x/5x` simulated playback clock, in-twin entity search & camera focus, split-screen baseline comparison, in-twin crisis/recovery/approval actions, and resilient WebSocket auto-reconnect with `seq` deduplication.
  - **Automated Verification (`tests/test_p006_intelligent_digital_twin.py`)**: All 12 P-006 Digital Twin acceptance scenarios passed (`17/17` total Pytest suites); `next build` succeeded cleanly across all `31/31` routes.

### P-007 Progress
- **2026-12-20 11:53 IST**: Request recorded as P-007 before Vercel deployment configuration. Status: In Progress.
- **2026-12-20 12:11 IST (Deployed & Verified Live on Vercel)**:
  - **Current Tracking Status**: `Tested`
  - **Unified Vercel Services Architecture (`vercel.json`, `vercel_app.py`, `requirements.txt`, `.vercelignore`)**: Configured Vercel Services (Beta) deploying both `frontend [Next.js]` and `backend [FastAPI + Google OR-Tools CP-SAT]` under a single unified production URL (`https://festivalos-ai.vercel.app`).
  - **Serverless & Same-Origin Readiness (`backend/config.py`, `backend/database/session.py`, `frontend/services/api.ts`, `useAuth.tsx`, `digital-twin/page.tsx`)**: Added `POSTGRES_URL` / `DATABASE_URL` + writable `/tmp/festivalos.db` cold-start auto-seeding fallback on Vercel, and relative same-origin API/WebSocket URL resolution in production.
  - **Live Production Verification**: Verified `HTTP 200` on `/`, `/judge-mode`, `/digital-twin`, `/api/health` (`database_connected: true`, `solver: "Google OR-Tools CP-SAT"`), and `/api/auth/quick-role` (signed JWT + seeded AURA 2027 dataset).


### P-008 Progress
- **2026-12-20 14:35 IST**: Implemented full CRUD endpoints & UI without hardcoded demo defaults (`18/18` Pytest tests & `next build` passed); subsequently streamlined in `P-009` into the focused custom event & disruption pipeline (`POST/PATCH/DELETE /api/planner/events`).

### P-009 Progress
- **2026-12-20 15:06 IST**: Plan approved; executing phased refactor (Optimization Engine -> Sequential Pipeline & 100-Pt Scorer -> Ultra-Premium 4-View Frontend & Graphics -> Automated Verification).
- **2026-12-20 15:29 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - Pruned 27 unrequested frontend pages and unused backend modules (`ai-engine/`, extra routers/services).
  - Calibrated `seed.py` (`VEN-08` 250 seats hosting 200-person workshop `EVT-016`, `VEN-09` 220 seats, `VEN-10` 120 seats, `SPN-01` ₹1,50,000 -> ₹3,50,000 on withdrawal).
  - Built `pipeline_service.py`, `evaluation_service.py` (exact `30+20+20+20+10=100` rubric with 0 credit for infeasible assignments), `planner_routes.py`, and the 4-view ultra-premium frontend (`/`, `/timetable`, `/campus-3d`, `/scorecard`).
  - Verified `9/9` Pytest suites passing (`100%`) and Next.js production build passing.

### P-010 Progress
- **2026-12-20 15:52 IST**: Recorded P-010. Redesigning background color and surface hierarchy from monochrome dark-navy into a high-contrast architectural Daylight Pearl-Slate canvas (`#EEF2FA`) with pure white elevated cards, jewel-toned royal-indigo/violet hero banner, distinct color-tinted functional cards, and a live theme palette switcher.
- **2026-12-20 15:59 IST (Implemented & Tested)**: Replaced monochrome dark-navy canvas with a high-contrast Sky-Pearl architectural background (`#E9EEF8`) + selectable background tones (`Sky Pearl`, `Ivory Sand`, `Iris Mist`), pure white elevated cards (`#FFFFFF`), recessed `#F4F7FC` inner wells, jewel-toned Royal Indigo/Violet hero command banners, and distinct color-coded functional accents across all 4 views.

### P-011 Progress
- **2026-12-20 16:10 IST**: Recorded P-011 before pruning all unused files, dead database tables, unused API routes/payloads, and unused Python/NPM dependencies.
- **2026-12-20 16:16 IST (Implemented & Tested)**: Deleted all remaining unused directories (`backend/auth`, `backend/schemas`, `backend/alembic`, `digital-twin-3d`, `deployment`, `docs`), unused files (`MASTER_PROMPT.md`, `start-festivalos.ps1`, `backend/requirements.txt`, `optimization_routes.py`, `audit_service.py`), 16 unused SQLAlchemy tables in `entities.py`, 6 unused Python dependencies (`alembic`, `redis`, `PyJWT`, `bcrypt`, `python-multipart`, `fpdf2`), 3 unused NPM packages (`qrcode.react`, `clsx`, `tailwind-merge`), and dead props in `CampusTwin3D` / `FallbackMap2D`.

### P-012 Progress
- **2026-12-20 16:48 IST (Implemented & Tested)**: Recovered the full verbatim `P-001` baseline specification from git history (`d7005f1`) and extracted all 27 chronological owner prompts verbatim (`P-002` through `P-012`, including every intermediate operational, deployment, UI/UX, and pruning instruction) into `prompt.md`, verified zero secrets/credentials, and synchronized `PROMPTS.md`.


### P-014
- **Date**: 2026-12-20 17:36 IST
- **Category**: Repository Cleanup
- **Affected Modules**: `PROMPTS.md`, `prompt.md`, `tests/test_prompt_registry.py`
- **Status**: Tested
- **Original User Request**:
  > I need only prompt.md file remove PROMPTS.md file
- **Implementation Notes**: Removed `PROMPTS.md`, retained `prompt.md` as the sole chronological prompt registry, and updated `tests/test_prompt_registry.py` accordingly.


### P-015
- **Date**: 2026-12-20 17:44 IST
- **Category**: Feature Enhancement (Event Creation & Live CP-SAT Scheduling)
- **Affected Modules**: `frontend/components/pipeline/AddEventModal.tsx`, `frontend/app/page.tsx`, `frontend/app/timetable/page.tsx`, `frontend/hooks/usePlanner.tsx`, `backend/api/planner_routes.py`
- **Status**: Tested
- **Original User Request**:
  > also add the event add option in this project
- **Implementation Notes**: Built a dedicated full-featured `AddEventModal` (Event ID auto-suggestion, Title, Category, Priority, Attendees, Duration, Event Cost, Min Volunteers, multi-select Required Skills, Preferred Open Venue, Preferred Time Slot, optional Speaker, and live Remaining Funds headroom indicator) wired to prominent `+ Add Event` buttons in the Pipeline Studio Hero, Revised Schedule header, and Timetable & Staffing page, with serverless `prior_updates` continuity.


### P-016
- **Date**: 2026-12-20 17:54 IST
- **Category**: Repository Naming Update
- **Affected Modules**: `PROMPTS.md`, `tests/test_prompt_registry.py`
- **Status**: Tested
- **Original User Request**:
  > keep the name of prompt.md file into PROMPTS.md and update it to github
- **Implementation Notes**: Renamed `prompt.md` to `PROMPTS.md`, updated `tests/test_prompt_registry.py` to validate `PROMPTS.md`, verified tests pass, and pushed to GitHub `main`.

### P-013 Progress
- **2026-12-20 17:27 IST (Implemented & Tested)**:
  - **Current Tracking Status**: `Tested`
  - **1. Custom Dataset JSON Reader & Importer (`backend/services/import_service.py`, `DatasetImportModal.tsx`, `GET /api/planner/input-dataset`, `POST /api/planner/import`)**: Judges can inspect/download the 30-event/10-room/50-volunteer template JSON or upload/paste any custom dataset + ordered updates to solve live via OR-Tools CP-SAT.
  - **2. Vercel Serverless Multi-Instance Continuity (`pipeline_service.py::ensure_replay_continuity`, `usePlanner.tsx`)**: Client passes `prior_updates` (`applied_update_specs`) on every sequential update so cold Vercel containers deterministically replay prior steps (`v1 → v2 → v3 → v4`) without losing state.
  - **3. All 3 Branches of the Exact Demo Case (`POST /api/planner/demo-case?branch=room_220|shift_slot|cancel`, `page.tsx`, `seed.py`)**: Added `"workshop_benches"` facility modeling on `EVT-016` and workshop rooms `VEN-08 (250)`, `VEN-09 (220)`, `VEN-10 (120)` plus interactive 3-branch switcher (`Branch A: Use 220-Seat Room`, `Branch B: 220-Seat Busy → Shift Slot`, `Branch C: 220-Seat Closed → Cancel`).
  - **4. Volunteer Shift-Swap Diffs & Multi-Update Bundle Export (`pipeline_service.py`, `evaluation_service.py`, `GET /api/planner/export-all-updates`, `scorecard/page.tsx`)**: Added `from_staffing` → `to_staffing` & `"STAFFING_REASSIGNED"` tracking in change logs + 10-pt consistency verification, plus one-click **"Export All Steps (`v1→vN`)"** JSON download.
  - **5. Judge UX Speed & Core Web Vitals (`page.tsx`, `RubricBarChart.tsx`, `scorecard/page.tsx`)**: Added **"Changed (N)"** filter pill and highlighted changed rows in Revised Schedule, and dynamically lazy-loaded Recharts via `next/dynamic(..., { ssr: false })`, cutting `/scorecard` First Load JS from `196 kB` down to `97.1 kB` (`-50.5%`).
  - **Automated Verification**: `12/12` Pytest suites passed (`100%`) and `next build` succeeded cleanly across all 4 routes with `0` TypeScript/lint errors.



### Prompt ID: P-017

**AI Tool:** ChatGPT (OpenAI)

**Development Phase:** Technical Documentation & AI Usage Audit

**Objective:**  
Upgrade `PROMPTS.md` into comprehensive, hackathon-ready AI usage and development transparency documentation while preserving 100% of historical prompts (`P-001`–`P-016`) verbatim.

**Original User Prompt:**  
> MASTER TASK: Upgrade PROMPTS.md — AI Usage, Human Contributions & Development Transparency (identify ChatGPT as primary AI development assistant, preserve all existing historical prompts verbatim, document human developer responsibilities, add 10-phase ChatGPT contribution summaries, introduce standardized future prompt entry format, and append the AI Usage Transparency Declaration).

**ChatGPT Contribution:**  
Structured the Table of Contents, AI Tools Used in Development table, 5-part Human Contributions breakdown, 10-phase ChatGPT Contribution Summaries mapped to actual prompt IDs and verification evidence, standardized future prompt template, and AI Usage Transparency Declaration without altering any historical prompt entry.

**Human Contribution:**  
Initiated the documentation transparency upgrade, confirmed ChatGPT (OpenAI) as the primary AI development assistant, and retains final review responsibility for all unverified historical developer activities marked for confirmation.

**Implementation Status:**  
Verified

**Verification Evidence:**  
Automated diff check confirmed all 31 historical prompt IDs (`P-001`–`P-016`) preserved verbatim; `pytest tests/test_prompt_registry.py -v` passed (`2/2`) with zero leaked secrets.

---

## IMPLEMENTATION STATUS SUMMARY

### Completed & Active Requirements (`Tested`)
- **Baseline Scale & Starting Plan (`P-009`)**: 5,000 attendees, 50 volunteers, 10 venues, 30 events (5 completed fixed + 25 upcoming), and ₹5,00,000 remaining budget solved via Google OR-Tools CP-SAT (`v1`).
- **Ordered Sequential Updates (`P-009`)**: Processes `1. Speaker Cancels` -> `2. Two Venues Close` -> `3. Sponsor Withdraws (-30% to ₹3,50,000)` in order while keeping all completed events immutable, returning revised schedules, total spend, remaining funds, unassigned volunteers, and change logs with reasons after each update.
- **Exact Demo Case (`P-009`)**: Budget drops 30% to ₹3,50,000 and 200-attendee workshop (`EVT-016`) loses `VEN-08` (250 seats); deterministically rejects `VEN-10` (120 seats) and selects `VEN-09` (220 seats) when affordable, open, and staffed.
- **Authoritative 100-Point Case Score (`P-009`)**: 30 pts Completed Events (0 credit for infeasible assignments) + 20 pts Budget Efficiency + 20 pts Resource Allocation + 20 pts Adapting to Disruptions + 10 pts Schedule/Cost/Change-Log Consistency.
- **High-Contrast Ultra-Premium 4-View UI & 3D Graphics (`P-003`, `P-005`, `P-009`, `P-010`)**: Sky-Pearl Daylight canvas (`#E9EEF8`) + selectable background palettes (`Sky Pearl`, `Ivory Sand`, `Iris Mist`), Royal Indigo jewel hero banners, pure white color-accented cards, Spatial Gantt Timetable, 3D Campus Relocation Graphic, and 100-Point Scorecard.
- **Zero-Bloat Production Deployment (`P-007`, `P-011`)**: Live full-stack Next.js + FastAPI OR-Tools deployment on Vercel (`https://festivalos-ai.vercel.app`) synced with GitHub (`https://github.com/vishal6387447174-oss/festivalos-ai`).

### Pending Requirements
- None (`0` pending items).

### Superseded Requirements
- Extra modules outside the 100-point college festival planner scope from `P-001`..`P-008` (27 extra sidebar pages including shuttle transport, QR check-in scanner, EOC checklists, equipment repair logs, 13-agent LLM chat, RBAC login/role switcher, offline cache banners, and 16 unused DB tables) were explicitly superseded and removed per owner instructions in `P-009` and `P-011`.

### Testing and Validation History
- **2026-12-18 (`P-001`)**: `11/11` Pytest suites passed; `next build` passed.
- **2026-12-19 (`P-002`..`P-006`)**: `17/17` Pytest suites passed; `next build` passed across 31 routes.
- **2026-12-20 (`P-007`..`P-008`)**: `18/18` Pytest suites passed; deployed live on Vercel.
- **2026-12-20 (`P-009`..`P-012`)**: `9/9` focused 100-point Pytest suites passed (`100%`), `next build` passed across all 4 focused views (`/`, `/timetable`, `/campus-3d`, `/scorecard`), and live Vercel endpoints verified (`HTTP 200`).
- **2026-12-20 (`P-013`)**: `12/12` Pytest suites passed (`100%`, covering all 3 Demo Case branches, custom JSON dataset import/export, serverless `prior_updates` replay continuity, and staffing reassignment change-log consistency); `next build` passed with `/scorecard` First Load JS reduced from `196 kB` to `97.1 kB`.


---

## AI Usage Transparency Declaration

FESTIVALOS AI was developed with assistance from ChatGPT (OpenAI), which served as an AI development assistant throughout the project.

ChatGPT assisted with various development activities, including project planning, architectural exploration, technical problem-solving, coding assistance, debugging, optimization, and documentation.

AI-generated suggestions and outputs were reviewed and evaluated during development. The human developer remained responsible for project direction, technical decisions, reviewing and adapting AI-assisted outputs, system integration, and final implementation validation.

The use of AI assistance does not imply that every suggested feature or generated solution was implemented. Implementation and testing claims are based on the actual project state and available verification evidence.

This document maintains a record of significant AI-assisted development interactions and distinguishes AI contributions from human development responsibilities.
