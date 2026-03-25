from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query

from app.auth import CurrentUser, get_current_user
from app.schemas import (
    AgentPropertyPatch,
    ClaimResponse,
    CreatePropertyRequest,
    FavoriteResponse,
    ListingsResponse,
    PropertyResponse,
    UserResponse,
)
from app.store import store

app = FastAPI(title="PropertyNext Backend APIs", version="0.2.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/users/mock", response_model=list[UserResponse])
def list_mock_users(role: str | None = Query(default=None)) -> list[UserResponse]:
    users = store.list_users(role=role) if role else store.list_users()
    return [UserResponse(**u.__dict__) for u in users]


@app.get("/users/me", response_model=UserResponse)
def get_me(user: CurrentUser = Depends(get_current_user)) -> UserResponse:
    found = store.get_user(user.user_id)
    return UserResponse(**found.__dict__)


@app.get("/properties", response_model=list[PropertyResponse])
def list_properties() -> list[PropertyResponse]:
    return [PropertyResponse(**p.__dict__) for p in store.properties.values()]


@app.get("/properties/{property_id}", response_model=PropertyResponse)
def get_property(property_id: str) -> PropertyResponse:
    prop = store.get_property(property_id)
    return PropertyResponse(**prop.__dict__)


@app.post("/properties", response_model=PropertyResponse, status_code=201)
def create_property(payload: CreatePropertyRequest, user: CurrentUser = Depends(get_current_user)) -> PropertyResponse:
    if user.role not in {"property_owner", "admin"}:
        raise HTTPException(status_code=403, detail="Only property owners/admin can create properties")

    owner_id = payload.owner_id if user.role == "admin" else user.user_id
    prop = store.add_property(
        property_id=payload.id,
        title=payload.title,
        owner_id=owner_id,
        description=payload.description,
        is_approved=payload.is_approved,
    )
    return PropertyResponse(**prop.__dict__)


@app.get("/properties/{property_id}/claims", response_model=list[ClaimResponse])
def get_property_claims(property_id: str) -> list[ClaimResponse]:
    prop = store.get_property(property_id)
    return [
        ClaimResponse(
            property_id=c.property_id,
            agent_id=c.agent_id,
            status=c.status,
            claimed_at=c.claimed_at,
            can_edit=c.can_edit,
        )
        for c in prop.claims
    ]


@app.post("/properties/{property_id}/claim", response_model=ClaimResponse)
def claim_property(property_id: str, user: CurrentUser = Depends(get_current_user)) -> ClaimResponse:
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Only agents/admin can claim")
    claim = store.add_claim(property_id=property_id, agent_id=user.user_id)
    return ClaimResponse(
        property_id=claim.property_id,
        agent_id=claim.agent_id,
        status=claim.status,
        claimed_at=claim.claimed_at,
        can_edit=claim.can_edit,
    )


@app.delete("/properties/{property_id}/claim")
def unclaim_property(property_id: str, user: CurrentUser = Depends(get_current_user)) -> dict[str, str]:
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Only agents/admin can unclaim")
    store.remove_claim(property_id=property_id, agent_id=user.user_id)
    return {"message": "Property unclaimed"}


@app.post("/properties/{property_id}/favorite", response_model=FavoriteResponse)
def favorite_property(property_id: str, user: CurrentUser = Depends(get_current_user)) -> FavoriteResponse:
    favorite = store.upsert_favorite(property_id=property_id, user_id=user.user_id)
    return FavoriteResponse(
        property_id=favorite.property_id,
        user_id=favorite.user_id,
        favorited_at=favorite.favorited_at,
    )


@app.delete("/properties/{property_id}/favorite")
def unfavorite_property(property_id: str, user: CurrentUser = Depends(get_current_user)) -> dict[str, str]:
    store.remove_favorite(property_id=property_id, user_id=user.user_id)
    return {"message": "Property removed from favorites"}


@app.get("/agents/me/listings", response_model=ListingsResponse)
def my_claimed_listings(user: CurrentUser = Depends(get_current_user)) -> ListingsResponse:
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Only agents/admin can view listings")
    items = [PropertyResponse(**p.__dict__) for p in store.listings_by_agent(user.user_id)]
    return ListingsResponse(items=items)


@app.get("/agents/me/favorites", response_model=ListingsResponse)
def my_favorites(user: CurrentUser = Depends(get_current_user)) -> ListingsResponse:
    items = [PropertyResponse(**p.__dict__) for p in store.favorites_by_user(user.user_id)]
    return ListingsResponse(items=items)


@app.patch("/properties/{property_id}/agent-fields", response_model=PropertyResponse)
def update_claimed_property_fields(
    property_id: str,
    payload: AgentPropertyPatch,
    user: CurrentUser = Depends(get_current_user),
) -> PropertyResponse:
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Only agents/admin can edit claimed fields")

    prop = store.get_property(property_id)
    if user.role != "admin" and user.user_id not in prop.agent_ids:
        raise HTTPException(status_code=403, detail="Agent must claim property before editing")

    updates = payload.model_dump(by_alias=False, exclude_none=True)
    for field, value in updates.items():
        setattr(prop, field, value)

    return PropertyResponse(**prop.__dict__)
