# FESTIVALOS AI — REST & WebSocket API Documentation

Interactive OpenAPI Swagger UI is available live at `http://localhost:8000/docs`.

## Key Endpoint Groups
- **Auth & RBAC**: `POST /api/auth/login`, `POST /api/auth/quick-role`, `GET /api/auth/me`
- **Executive & Offline Resilience**: `GET /api/dashboard/executive`, `GET /api/search`, `GET /api/offline/bundle`, `POST /api/offline/sync`
- **Events, Venues, Volunteers, Equipment**:
  - `GET/POST /api/events`, `PATCH /api/events/{id}` (enforces `409 Conflict` on `Completed` events)
  - `GET /api/venues`, `GET /api/volunteers`, `PATCH /api/volunteers/{id}/toggle-availability`
  - `GET /api/resources`, `POST /api/resources/{id}/repair`
- **Finance, Sponsors, Crowd, QR Check-in**:
  - `GET /api/finance/summary`, `POST /api/finance/expenses`, `POST /api/finance/expenses/{id}/approve`
  - `GET /api/sponsors`, `GET /api/crowd/intelligence`, `GET/POST /api/registrations`, `POST /api/registrations/qr-checkin`
- **Optimization Engine (OR-Tools CP-SAT)**:
  - `POST /api/optimization/run`, `GET /api/optimization/conflicts`, `GET /api/optimization/versions`, `GET /api/optimization/runs`
- **Crisis Control & Transactional Approvals**:
  - `GET /api/crisis/overview`, `POST /api/crisis/trigger`, `POST /api/crisis/plans/{plan_id}/decide`
- **What-If Simulation & Rehearsal**:
  - `GET /api/simulations`, `POST /api/simulations/run`, `POST /api/simulations/{id}/duplicate`, `POST /api/simulations/{id}/promote`
- **13-Agent AI & 3D Digital Twin**:
  - `GET /api/ai/agents`, `POST /api/ai/analyze`
  - `GET /api/digital-twin/state`, `WS /ws/live`
- **Judge Mode & Analytics Exports**:
  - `GET /api/judge/state`, `POST /api/judge/trigger-multi-crisis`, `POST /api/judge/reset`
  - `GET /api/analytics/overview`, `GET /api/analytics/export/csv`, `GET /api/analytics/export/pdf`
- **Explainable AI, Impact Graph, Health Score, Early Warnings & Evaluation (P-002)**:
  - `GET /api/intelligence/explainable-ai` (7 decision-transparency questions + 8-field specialist agent cards)
  - `GET /api/intelligence/impact-graph` (7-entity dependency graph with direct vs downstream impact classification)
  - `GET /api/intelligence/health-score`, `POST /api/intelligence/health-score/recalculate` (configurable 8-indicator deterministic health score)
  - `GET /api/intelligence/early-warnings` (rule-based proactive risk detection)
  - `GET /api/intelligence/evaluation` (8-dimension Hackathon Evaluation Scorecard)
- **13-Step Guided Judge Mode Steps**:
  - `POST /api/judge/step/reduce-budget`, `POST /api/judge/step/close-two-venues`, `POST /api/judge/step/cancel-speaker`, `POST /api/judge/step/run-recovery`
