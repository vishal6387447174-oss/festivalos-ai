# FESTIVALOS AI — Automated Testing Guide

## Running the Test Suite
From the project root:
```powershell
.\.venv\Scripts\pytest.exe tests -v
```

## Coverage Matrix (16 Verification Domains)
- `tests/test_prompt_registry.py`: Verifies root `prompt.md` and `MASTER_PROMPT.md` structure, rules, chronological IDs, and zero leaked secrets.
- `tests/test_scheduler_constraints.py`: Verifies OR-Tools CP-SAT scheduling, venue non-overlap, capacity limits, volunteer non-overlap/skills/staffing, equipment non-double-booking, dependencies, accessibility, completed-event immutability, and budget infeasibility diagnostics.
- `tests/test_crisis_recovery_and_transactions.py`: Verifies 7-incident simultaneous multi-crisis recovery, cascading impacts, completed-event immutability via API & solver, pre-approval notification holds, optimistic version conflict (`409`), and mid-transaction failure rollback (`Schedule v1` preserved).
- `tests/test_security_twin_simulation_ai.py`: Verifies RBAC enforcement across all 5 roles, volunteer PII masking, 13-agent structured outputs, prompt-injection shield, What-If Simulation isolation from live schedules, 3D Digital Twin live synchronization, and Offline Resilience safe reconnect sync.
- `tests/test_p002_intelligence_and_judge.py`: Verifies Festival Health Score (8 indicators + weight recalculation), Early Warning System, 7-entity Crisis Impact Graph, Explainable AI Center (7 questions + 8-field specialist recommendations), 8-dimension Hackathon Evaluation Scorecard, complete 13-Step Judge Mode workflow with 3D Digital Twin movement arcs & reset, and `PROMPTS.md` secret hygiene.
