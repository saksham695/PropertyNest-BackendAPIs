from __future__ import annotations

from fastapi import HTTPException

from app.models import Favorite, MockUser, Property, PropertyClaim, UserRole


class InMemoryStore:
    def __init__(self) -> None:
        self.users: dict[str, MockUser] = {
            "buyer-1": MockUser(id="buyer-1", name="Brooke Buyer", role="buyer", email="buyer1@propertynext.dev"),
            "buyer-2": MockUser(id="buyer-2", name="Barry Buyer", role="buyer", email="buyer2@propertynext.dev"),
            "owner-1": MockUser(id="owner-1", name="Olivia Owner", role="property_owner", email="owner1@propertynext.dev"),
            "owner-2": MockUser(id="owner-2", name="Oscar Owner", role="property_owner", email="owner2@propertynext.dev"),
            "agent-1": MockUser(id="agent-1", name="Alex Agent", role="agent", email="agent1@propertynext.dev"),
            "agent-2": MockUser(id="agent-2", name="Avery Agent", role="agent", email="agent2@propertynext.dev"),
            "admin-1": MockUser(id="admin-1", name="Addison Admin", role="admin", email="admin1@propertynext.dev"),
        }

        self.properties: dict[str, Property] = {
            "prop-1": Property(
                id="prop-1",
                title="Modern Downtown Condo",
                owner_id="owner-1",
                is_approved=True,
                description="A bright condo in the city center.",
                amenities=["Gym", "Pool"],
                images=["https://example.com/condo-1.jpg"],
                nearby_schools=["Central High"],
                nearby_amenities=["Metro Station", "Mall"],
            ),
            "prop-2": Property(
                id="prop-2",
                title="Suburban Family Home",
                owner_id="owner-2",
                is_approved=True,
                description="Quiet neighborhood with large backyard.",
                amenities=["Garden", "Garage"],
                images=["https://example.com/home-1.jpg"],
            ),
        }
        self.favorites: list[Favorite] = []

    def get_user(self, user_id: str) -> MockUser:
        user = self.users.get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    def list_users(self, role: UserRole | None = None) -> list[MockUser]:
        users = list(self.users.values())
        if role is None:
            return users
        return [u for u in users if u.role == role]

    def get_property(self, property_id: str) -> Property:
        prop = self.properties.get(property_id)
        if not prop:
            raise HTTPException(status_code=404, detail="Property not found")
        return prop

    def add_property(
        self,
        property_id: str,
        title: str,
        owner_id: str,
        description: str,
        is_approved: bool,
    ) -> Property:
        if property_id in self.properties:
            raise HTTPException(status_code=409, detail="Property id already exists")
        self.get_user(owner_id)
        prop = Property(
            id=property_id,
            title=title,
            owner_id=owner_id,
            is_approved=is_approved,
            description=description,
        )
        self.properties[property_id] = prop
        return prop

    def add_claim(self, property_id: str, agent_id: str) -> PropertyClaim:
        prop = self.get_property(property_id)
        if not prop.is_approved:
            raise HTTPException(status_code=400, detail="Only approved properties can be claimed")
        if agent_id in prop.agent_ids:
            raise HTTPException(status_code=409, detail="Already claimed by this agent")

        claim = PropertyClaim(property_id=property_id, agent_id=agent_id)
        prop.agent_ids.append(agent_id)
        prop.claims.append(claim)
        return claim

    def remove_claim(self, property_id: str, agent_id: str) -> None:
        prop = self.get_property(property_id)
        if agent_id not in prop.agent_ids:
            raise HTTPException(status_code=404, detail="Claim not found for this agent")

        prop.agent_ids = [aid for aid in prop.agent_ids if aid != agent_id]
        for claim in prop.claims:
            if claim.agent_id == agent_id and claim.status == "active":
                claim.status = "revoked"

    def upsert_favorite(self, property_id: str, user_id: str) -> Favorite:
        self.get_property(property_id)
        for fav in self.favorites:
            if fav.property_id == property_id and fav.user_id == user_id:
                return fav

        favorite = Favorite(user_id=user_id, property_id=property_id)
        self.favorites.append(favorite)
        return favorite

    def remove_favorite(self, property_id: str, user_id: str) -> None:
        before = len(self.favorites)
        self.favorites = [f for f in self.favorites if not (f.property_id == property_id and f.user_id == user_id)]
        if len(self.favorites) == before:
            raise HTTPException(status_code=404, detail="Favorite not found")

    def favorites_by_user(self, user_id: str) -> list[Property]:
        ids = [f.property_id for f in self.favorites if f.user_id == user_id]
        return [self.properties[x] for x in ids if x in self.properties]

    def listings_by_agent(self, agent_id: str) -> list[Property]:
        return [p for p in self.properties.values() if agent_id in p.agent_ids]


store = InMemoryStore()
