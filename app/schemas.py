from __future__ import annotations

from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    id: str
    name: str
    role: str
    email: str


class ClaimResponse(BaseModel):
    property_id: str
    agent_id: str
    status: str
    claimed_at: str
    can_edit: bool


class FavoriteResponse(BaseModel):
    property_id: str
    user_id: str
    favorited_at: str


class AgentPropertyPatch(BaseModel):
    description: str | None = None
    amenities: list[str] | None = None
    images: list[str] | None = None
    nearby_schools: list[str] | None = Field(default=None, alias="nearbySchools")
    nearby_amenities: list[str] | None = Field(default=None, alias="nearbyAmenities")


class CreatePropertyRequest(BaseModel):
    id: str
    title: str
    owner_id: str = Field(alias="ownerId")
    description: str
    is_approved: bool = Field(default=True, alias="isApproved")


class PropertyResponse(BaseModel):
    id: str
    title: str
    owner_id: str
    is_approved: bool
    description: str
    amenities: list[str]
    images: list[str]
    nearby_schools: list[str]
    nearby_amenities: list[str]
    agent_ids: list[str]


class ListingsResponse(BaseModel):
    items: list[PropertyResponse]
