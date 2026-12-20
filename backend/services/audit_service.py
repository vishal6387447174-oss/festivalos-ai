"""
Immutable Operational Audit Logging Service for FESTIVALOS AI.
Records every consequential request, approval, rejection, rollback, and system action.
"""
from __future__ import annotations

import json
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from models.entities import AuditLog


def record_audit_log(
    db: Session,
    actor_username: str,
    actor_role: str,
    action: str,
    module: str,
    target_type: str,
    target_id: str,
    summary: str,
    festival_id: Optional[int] = 1,
    before_state: Optional[Dict[str, Any]] = None,
    after_state: Optional[Dict[str, Any]] = None,
    status: str = "committed",
    auto_commit: bool = False,
) -> AuditLog:
    entry = AuditLog(
        festival_id=festival_id,
        actor_username=actor_username,
        actor_role=actor_role,
        action=action,
        module=module,
        target_type=target_type,
        target_id=str(target_id),
        summary=summary,
        before_state_json=json.dumps(before_state or {}, default=str),
        after_state_json=json.dumps(after_state or {}, default=str),
        status=status,
    )
    db.add(entry)
    if auto_commit:
        db.commit()
        db.refresh(entry)
    return entry