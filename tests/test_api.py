from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_mock_users_endpoint() -> None:
    response = client.get("/users/mock")
    assert response.status_code == 200
    assert len(response.json()) >= 7


def test_get_me() -> None:
    response = client.get("/users/me", headers={"X-User-Id": "agent-2", "X-Role": "agent"})
    assert response.status_code == 200
    assert response.json()["id"] == "agent-2"


def test_claim_and_edit_and_unclaim_flow() -> None:
    claim = client.post("/properties/prop-1/claim", headers={"X-User-Id": "agent-2", "X-Role": "agent"})
    assert claim.status_code == 200

    listings = client.get("/agents/me/listings", headers={"X-User-Id": "agent-2", "X-Role": "agent"})
    assert listings.status_code == 200
    assert len(listings.json()["items"]) == 1

    patch = client.patch(
        "/properties/prop-1/agent-fields",
        headers={"X-User-Id": "agent-2", "X-Role": "agent"},
        json={"description": "Agent-updated text", "amenities": ["Gym", "Pool", "Spa"]},
    )
    assert patch.status_code == 200
    assert patch.json()["description"] == "Agent-updated text"

    claims = client.get("/properties/prop-1/claims")
    assert claims.status_code == 200
    assert claims.json()[0]["agent_id"] == "agent-2"

    unclaim = client.delete("/properties/prop-1/claim", headers={"X-User-Id": "agent-2", "X-Role": "agent"})
    assert unclaim.status_code == 200


def test_favorite_flow() -> None:
    add = client.post("/properties/prop-2/favorite", headers={"X-User-Id": "buyer-1", "X-Role": "buyer"})
    assert add.status_code == 200

    favs = client.get("/agents/me/favorites", headers={"X-User-Id": "buyer-1", "X-Role": "buyer"})
    assert favs.status_code == 200
    assert len(favs.json()["items"]) == 1


def test_property_creation_as_owner() -> None:
    response = client.post(
        "/properties",
        headers={"X-User-Id": "owner-1", "X-Role": "property_owner"},
        json={
            "id": "prop-3",
            "title": "Lake House",
            "ownerId": "owner-2",
            "description": "Great for vacations",
            "isApproved": True,
        },
    )
    assert response.status_code == 201
    assert response.json()["owner_id"] == "owner-1"
