# FESTIVALOS — Dynamic College Festival Planner & Sequential Disruption Engine

**Live Production URL:** https://festivalos-ai.vercel.app

A high-craft, Google OR-Tools CP-SAT constraint-programming planner built for a college festival with **5,000 attendees, 50 volunteers, 10 venues, 30 events, and ₹5,00,000 remaining budget** — keeping the festival running feasibly as real-world disruptions occur in order.

---

## Core Capabilities

1. **Feasible Starting Plan (`v1`)**
   - Reads the 30-event timetable, 10 room capacities & operating costs, 50 volunteer shift skills, event priorities (`P1–P5`), and `₹5,00,000` remaining budget.
   - Solves and verifies a conflict-free `30/30` starting schedule (`5` completed morning events fixed + `25` upcoming events).

2. **Ordered Sequential Disruption Pipeline (`v1 → v2 → v3 → v4`)**
   - Processes updates **strictly in order** via Google OR-Tools CP-SAT while keeping **all completed events permanently fixed**:
     1. **A Speaker Cancels (`EVT-014`)**
     2. **Two Venues Close (`VEN-04` Theater & `VEN-08` Workshop Hall)**
     3. **A Sponsor Withdraws (`SPN-01`, `-30%` budget drop to `₹3,50,000`)**
   - Returns after **every update**: revised schedule (`event_id`, `slot`, `room`, `staffing`, `status`, `costs`), `total_spend`, `remaining_funds`, `unassigned_volunteers`, update impact, and a structured `change_log` with deterministic reasons.

3. **Exact Demo Case (`₹3.5 Lakh` + `200-Person Workshop`: `120` vs `220` Seat Replacements)**
   - Budget drops by **30% (`₹5,00,000 → ₹3,50,000`)** and the **200-attendee workshop (`EVT-016`)** loses its room (`VEN-08`, 250 seats).
   - Evaluates available replacement rooms seating **120 (`VEN-10`)** and **220 (`VEN-09`)** across **all 3 interactive decision branches**:
     - **Branch A (`room_220`)**: 220-seat `VEN-09` free at original slot → relocates room (`Moved`).
     - **Branch B (`shift_slot`)**: 220-seat `VEN-09` busy at original slot → shifts to a feasible conflict-free slot in `VEN-09`.
     - **Branch C (`cancel`)**: 220-seat `VEN-09` unavailable (only 120-seat `VEN-10` open) → cleanly cancels (`Cancelled`; 120-seat room is never used).

4. **Authoritative 100-Point Case Score (`30 · 20 · 20 · 20 · 10`)**
   - **30 pts** — Completed & feasible scheduled events (*infeasible assignments earn 0 completion credit*)
   - **20 pts** — Budget efficiency
   - **20 pts** — Resource allocation (room capacity fit, zero overlaps, minimum staffing)
   - **20 pts** — Adapting to disruptions (completed events fixed, displaced events recovered)
   - **10 pts** — Mathematical consistency (`∑Schedule Costs == Total Spend`, `Budget − Spend == Remaining Funds`, `Schedule Diffs == Change Log`)

5. **4 Focused Ultra-Premium Views & Interactive Graphics**
   - `/` — **Pipeline Studio** (Ordered updates, 3-Branch Demo Case 120-vs-220 capacity proof graphic, Custom JSON Dataset Importer, `Changed` schedule filter, unassigned volunteers & staffing-aware change log)
   - `/timetable` — **Timetable & Staffing Matrix** (10-Room × 84-Slot visual Gantt grid + 50-volunteer shift load & unassigned filter)
   - `/campus-3d` — **3D & 2D Campus Relocation Graphic** (Three.js / React Three Fiber 10-venue spatial twin with closed-room beacons & 3D parabolic relocation arcs)
   - `/scorecard` — **100-Point Case Score & Export** (Radial SVG score gauge, lazy-loaded 5-criterion rubric chart, consistency triangle & single-step / full `v1→vN` JSON + CSV export)

---

## Local Setup & Verification

### Backend (FastAPI + Google OR-Tools CP-SAT)
```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\uvicorn vercel_app:app --port 8000
```

### Frontend (Next.js 14 + Tailwind + Framer Motion + Three.js + Recharts)
```powershell
cd frontend
npm install
npm run dev
```

### Automated Tests
```powershell
.\.venv\Scripts\pytest.exe tests -v
```
