from __future__ import annotations

from fastapi import Header, HTTPException

from app.models import UserRole
from app.store import store


class CurrentUser:
    def __init__(self, user_id: str, role: UserRole):
        self.user_id = user_id
        self.role = role


def get_current_user(
    x_user_id: str = Header(default="agent-1"),
    x_role: str = Header(default="agent"),
) -> CurrentUser:
    if x_role not in {"buyer", "property_owner", "agent", "admin"}:
        raise HTTPException(status_code=400, detail="Invalid role header")

    user = store.get_user(x_user_id)
    if user.role != x_role:
        raise HTTPException(status_code=403, detail="Header role does not match user role")

    return CurrentUser(user_id=x_user_id, role=x_role)  # type: ignore[arg-type]
