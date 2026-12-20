# FESTIVALOS AI — 13-Agent Multi-Agent AI Ecosystem

## Specialist Roster
1. **Chief Operations Agent** — Executive consensus synthesis & recovery recommendation.
2. **Scheduling Agent** — Timeline conflicts, setup/teardown buffers & dependency chains.
3. **Crisis Response Agent** — Multi-incident correlation & cascading disruption triage.
4. **Financial Agent** — Remaining budget ceiling (`HC-10`) & sponsor deficit absorption.
5. **Volunteer Agent** — Skill coverage (`HC-06`), shift non-overlap & 12h fatigue cap.
6. **Venue Agent** — Capacity matching (`HC-01`), closures & weather exposure.
7. **Resource Agent** — Equipment fault isolation & cumulative booking limits (`HC-04`).
8. **Crowd Agent** — QR check-in occupancy & congestion redistribution.
9. **Risk Agent** — Explainable 10-domain risk scoring & mitigation tracking.
10. **Transportation Agent** — EV shuttle loops & parking bay saturation.
11. **Accessibility Agent** — Wheelchair routes, ramps & `HC-11` venue compliance.
12. **Sponsor Agent** — Tier deliverables & withdrawal containment.
13. **Communication Agent** — Approval-gated stakeholder notifications.

## Safety Invariants
- Agents receive PII-sanitized snapshots (`sanitize_operational_context`).
- Prompt-injection & guardrail-bypass attempts are blocked (`inspect_prompt_injection`) and logged to `audit_logs`.
- Every recommendation carries `requires_human_approval = True` and `auto_applied = False`.
- Works 100% locally without an external LLM API key via deterministic quantitative rules, or enhances executive narratives when `LLM_API_KEY` is configured.