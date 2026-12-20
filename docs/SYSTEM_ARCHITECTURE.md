# FESTIVALOS AI — System Architecture

## Overview
FESTIVALOS AI is an integrated operational operating system for autonomous college festival planning, mathematical scheduling optimization, multi-crisis recovery, multi-agent AI analysis, and live 3D Digital Twin visualization.

## Layered Architecture
1. **Frontend Command Center (`frontend/`)**:
   - Next.js 14 App Router, React 18, TypeScript, Tailwind CSS, Recharts, QRCode SVG, and dynamically code-split Three.js / React Three Fiber / Drei (`CampusTwin3D` + `FallbackMap2D`).
   - Serves 23 enterprise operational pages + dedicated 11-step Advanced Judge Mode + Offline Resilience `localStorage` fallback bundle.
2. **Backend Operational Core (`backend/`)**:
   - FastAPI + Pydantic v2 + SQLAlchemy 2.x + Alembic migrations + WebSockets (`/ws/live`).
   - Supports PostgreSQL + Redis in production (`deployment/docker-compose.yml`) and zero-configuration SQLite + in-memory cache adapter locally.
3. **Mathematical Optimization Engine (`optimization-engine/`)**:
   - Genuine **Google OR-Tools CP-SAT** model (`cpsat_scheduler.py`), multi-strategy recovery generator (`recovery_strategies.py`), diagnostic infeasibility explainer (`constraint_builder.py`), and independent deterministic 12-hard-constraint verifier (`schedule_validator.py`).
4. **13-Agent AI Ecosystem (`ai-engine/`)**:
   - Central `MultiAgentOrchestrator` coordinating 12 domain specialist agents + `ChiefOperationsAgent`, `DecisionMemoryEngine`, prompt-injection shield, PII redactor, and configurable LLM provider with 100% deterministic local execution without an API key.
5. **3D Campus Digital Twin Pipeline (`digital-twin-3d/`)**:
   - Binary glTF 2.0 PBR stage rig generator (`festival_stage_rig.glb`), 3D architectural campus coordinates, crowd/utilization heatmaps, shuttle & step-free accessibility polylines, and 2D vector fallback map.