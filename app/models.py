from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

ClaimStatus = Literal["active", "revoked"]
UserRole = Literal["buyer", "property_owner", "agent", "admin"]


@dataclass(slots=True)
class MockUser:
    id: str
    name: str
    role: UserRole
    email: str


@dataclass(slots=True)
class PropertyClaim:
    property_id: str
    agent_id: str
    claimed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    status: ClaimStatus = "active"
    can_edit: bool = True


@dataclass(slots=True)
class Property:
    id: str
    title: str
    owner_id: str
    is_approved: bool
    description: str
    amenities: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)
    nearby_schools: list[str] = field(default_factory=list)
    nearby_amenities: list[str] = field(default_factory=list)
    agent_ids: list[str] = field(default_factory=list)
    claims: list[PropertyClaim] = field(default_factory=list)


@dataclass(slots=True)
class Favorite:
    user_id: str
    property_id: str
    favorited_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
