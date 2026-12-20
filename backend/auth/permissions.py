"""
Role-Based Access Control (RBAC) Matrix for FESTIVALOS AI.
Defines permissions for admin, organizer, finance, volunteer, and read-only judge roles.
"""
from __future__ import annotations

from typing import Dict, Set

ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    "admin": {
        "read:all",
        "write:events",
        "write:venues",
        "write:volunteers",
        "write:resources",
        "write:budget",
        "write:sponsors",
        "write:crisis",
        "run:optimizer",
        "run:simulation",
        "run:ai",
        "approve:recovery",
        "approve:expense",
        "write:checkin",
        "write:eoc",
        "manage:system",
        "view:pii",
    },
    "organizer": {
        "read:all",
        "write:events",
        "write:venues",
        "write:volunteers",
        "write:resources",
        "write:crisis",
        "run:optimizer",
        "run:simulation",
        "run:ai",
        "approve:recovery",
        "write:checkin",
        "write:eoc",
    },
    "finance": {
        "read:all",
        "write:budget",
        "write:sponsors",
        "approve:expense",
        "run:simulation",
        "run:ai",
    },
    "volunteer": {
        "read:all",
        "write:checkin",
    },
    "judge": {
        "read:all",
    },
}


def role_has_permission(role_name: str, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(role_name, set())
    return permission in perms