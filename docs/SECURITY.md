# FESTIVALOS AI — Security, RBAC & Transaction Reliability

## Role-Based Access Control (RBAC)
- `admin`: Full operational, financial, system, and volunteer contact access (`view:pii`).
- `organizer`: Event/venue/volunteer/equipment planning, crisis registration, CP-SAT optimization, and human recovery plan approval (`approve:recovery`).
- `finance`: Budget management, sponsor management, and expense approval (`approve:expense`).
- `volunteer`: Operational visibility and QR check-in verification (`write:checkin`).
- `judge`: Strict read-only inspection across dashboards, 3D Digital Twin, analytics, and audit logs (`403 Forbidden` on operational mutations).

## Reliability & Privacy Controls
- **Bcrypt + Signed JWTs**: Environment-configured secrets (`.env.example`); zero committed passwords or API keys.
- **Volunteer PII Redaction**: Personal phone numbers are masked (`+91-XXXXXX-XXXX`) for non-admin roles and scrubbed before AI agent analysis.
- **Optimistic Schedule Locking & Atomic Rollback**: Recovery approvals verify `expected_schedule_version == current_schedule_version`, revalidate all 12 hard constraints, commit atomically inside a single DB transaction, roll back completely on failure, and release external notifications only post-commit.