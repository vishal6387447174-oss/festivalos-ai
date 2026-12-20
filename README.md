# FESTIVALOS AI

**Tagline:** *Plan Smarter. Respond Faster. Run Perfect Festivals.*  
**Category:** AI-Powered Festival Operations, Autonomous Planning, Google OR-Tools CP-SAT Optimization, Multi-Crisis Recovery & 3D Campus Digital Twin

---

## Key Capabilities

1. **Genuine Mathematical Optimization (`optimization-engine/`)**:
   - Powered by **Google OR-Tools CP-SAT**, enforcing all **12 Hard Constraints** (`HC-01`..`HC-12`: venue capacity, venue non-overlap, volunteer non-overlap & 12h rest cap, equipment non-double-booking, minimum staffing, required volunteer skills, event duration, setup/teardown buffers, event dependencies, budget ceiling, accessibility compliance, and **completed-event immutability**).
   - Generates up to **3 solver-verified crisis recovery alternatives**: **Strategy A (Minimum Disruption)**, **Strategy B (Maximum Event Completion)**, and **Strategy C (Minimum Total Cost)** — never faking optimization results and honestly distinguishing `OPTIMAL` vs `FEASIBLE` vs `INFEASIBLE`.
2. **13-Agent Multi-Agent AI Ecosystem (`ai-engine/`)**:
   - Central Orchestrator coordinating Chief Operations, Scheduling, Crisis Response, Financial, Volunteer, Venue, Resource, Crowd, Risk, Transportation, Accessibility, Sponsor, and Communication Agents.
   - Configurable external LLM provider + 100% deterministic local analytical execution without an API key, with PII redaction, prompt-injection blocking, and strict prohibition against autonomous self-approval.
3. **Interactive 3D Campus Digital Twin (`digital-twin-3d/` & `frontend/digital-twin/`)**:
   - Built with **Three.js, React Three Fiber, Drei, and glTF 2.0 `.glb` PBR stage assets** + **2D Interactive Campus Fallback Map**, synchronized live with the relational database (`Schedule v1 -> v2`), day/dusk/night lighting, rain/storm particles, crowd heatmaps, pulsing incident beacons, shuttle loops, and wheelchair-accessible routes.
4. **27 Enterprise Modules + 13-Step Advanced Judge Mode**:
   - Complete synthetic baseline festival **AURA 2027** (**5,000 attendees, 50 volunteers, 10 venues, 30 events, ₹5,00,000 remaining budget**), What-If Simulation Lab, Digital Rehearsal, Offline Resilience safe reconnect sync, QR Gate Check-in, CSV/PDF reports, RBAC across 5 roles, and complete immutable audit trail.

---

## Quick Start (Local Development)

### 1. Backend (FastAPI + OR-Tools CP-SAT + SQLAlchemy)
```powershell
uv venv .venv --python 3.12
uv pip install --python .\.venv\Scripts\python.exe -r backend/requirements.txt
Set-Location backend
..\.venv\Scripts\uvicorn.exe main:app --host 0.0.0.0 --port 8000 --reload
```
- API Health: `http://localhost:8000/api/health`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`

### 2. Frontend (Next.js 14 + Tailwind + R3F 3D Digital Twin)
```powershell
Set-Location frontend
npm install
npm run dev
```
- Open Command Center: `http://localhost:3000`
- Launch **13-Step Judge Mode**: `http://localhost:3000/judge-mode`

*(Or run `.\start-festivalos.ps1` on Windows to launch both servers together, or `docker compose -f deployment/docker-compose.yml up --build` for full PostgreSQL + Redis + Backend + Frontend containers!)*

---

## Running Automated Tests
```powershell
.\.venv\Scripts\pytest.exe tests -v
```

## Documentation
- [`prompt.md`](./prompt.md) — Chronological Owner Prompt Registry
- [`PROMPTS.md`](./PROMPTS.md) — Truthful Hackathon AI Usage Log
- [`MASTER_PROMPT.md`](./MASTER_PROMPT.md) — Master Development Specification
- [`docs/SYSTEM_ARCHITECTURE.md`](./docs/SYSTEM_ARCHITECTURE.md)
- [`docs/DATABASE_SCHEMA.md`](./docs/DATABASE_SCHEMA.md)
- [`docs/API_DOCUMENTATION.md`](./docs/API_DOCUMENTATION.md)
- [`docs/OPTIMIZATION_ENGINE.md`](./docs/OPTIMIZATION_ENGINE.md)
- [`docs/AI_AGENTS.md`](./docs/AI_AGENTS.md)
- [`docs/DIGITAL_TWIN.md`](./docs/DIGITAL_TWIN.md)
- [`docs/SECURITY.md`](./docs/SECURITY.md)
- [`docs/TESTING.md`](./docs/TESTING.md)