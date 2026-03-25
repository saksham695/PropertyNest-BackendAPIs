# PropertyNext Backend API — Complete Developer Guide

## 1) What this codebase is about

This project is a **FastAPI backend starter** for the PropertyNext agent claiming workflow. It models a real-estate experience where:

- agents can **claim/unclaim** approved properties,
- agents can edit only selected listing fields after claiming,
- any logged-in role can favorite properties,
- dashboards can fetch agent listings and user favorites,
- mock users make frontend integration and QA easy without a real auth provider.

The app currently uses an **in-memory store** (Python objects) so data resets on restart.

---

## 2) Tech stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Uvicorn
- Pytest + FastAPI TestClient (for local/CI tests)

---

## 3) Project structure

```text
app/
  auth.py      # header-based auth + role checks against mock users
  main.py      # API routes
  models.py    # dataclass domain models (users, claims, properties, favorites)
  schemas.py   # request/response contracts
  store.py     # in-memory repository and business logic
tests/
  test_api.py  # API flow tests
docs/
  BACKEND_API_COMPLETE_GUIDE.md
```

---

## 4) Setup and run

### Option A: pip/venv

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

### Option B: uv

```bash
uv sync
```

### Start the API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Open API docs

- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Run tests

```bash
pytest
```

---

## 5) Mock users (all roles)

Use these with request headers:
- `X-User-Id`
- `X-Role`

| User ID | Name | Role | Email |
|---|---|---|---|
| `buyer-1` | Brooke Buyer | `buyer` | buyer1@propertynext.dev |
| `buyer-2` | Barry Buyer | `buyer` | buyer2@propertynext.dev |
| `owner-1` | Olivia Owner | `property_owner` | owner1@propertynext.dev |
| `owner-2` | Oscar Owner | `property_owner` | owner2@propertynext.dev |
| `agent-1` | Alex Agent | `agent` | agent1@propertynext.dev |
| `agent-2` | Avery Agent | `agent` | agent2@propertynext.dev |
| `admin-1` | Addison Admin | `admin` | admin1@propertynext.dev |

### Important auth behavior

1. The API checks that `X-User-Id` exists in mock users.
2. The API also checks `X-Role` exactly matches that user’s configured role.
3. If mismatch occurs, response is `403`.

---

## 6) Business rules implemented

### Claims

- Only `agent` and `admin` can claim/unclaim.
- Property must be approved.
- Same agent cannot claim same property twice.
- Unclaim sets claim status to `revoked` in claim history.

### Agent edits

After claiming (or if admin), can patch:
- `description`
- `amenities`
- `images`
- `nearbySchools`
- `nearbyAmenities`

### Favorites

- Any authenticated user role can favorite/unfavorite.
- Duplicate favorite returns existing favorite entry (idempotent style behavior).

### Property creation

- Only `property_owner` or `admin` can create.
- Owners can only create with themselves as owner (admin can set ownerId explicitly).

---

## 7) API endpoints

## Core

- `GET /health`
- `GET /properties`
- `GET /properties/{property_id}`
- `POST /properties`

## Claims

- `POST /properties/{property_id}/claim`
- `DELETE /properties/{property_id}/claim`
- `GET /properties/{property_id}/claims`

## Favorites

- `POST /properties/{property_id}/favorite`
- `DELETE /properties/{property_id}/favorite`

## User/agent views

- `GET /users/mock`
- `GET /users/me`
- `GET /agents/me/listings`
- `GET /agents/me/favorites`

---

## 8) Example requests

### Who am I?

```bash
curl -H "X-User-Id: agent-1" -H "X-Role: agent" \
  http://localhost:8000/users/me
```

### Claim a property

```bash
curl -X POST -H "X-User-Id: agent-1" -H "X-Role: agent" \
  http://localhost:8000/properties/prop-1/claim
```

### Edit claimed fields

```bash
curl -X PATCH -H "Content-Type: application/json" \
  -H "X-User-Id: agent-1" -H "X-Role: agent" \
  -d '{"description":"Updated by agent","amenities":["Gym","Pool","Sauna"]}' \
  http://localhost:8000/properties/prop-1/agent-fields
```

### Create property as owner

```bash
curl -X POST -H "Content-Type: application/json" \
  -H "X-User-Id: owner-1" -H "X-Role: property_owner" \
  -d '{"id":"prop-3","title":"Lake House","ownerId":"owner-1","description":"Waterfront home","isApproved":true}' \
  http://localhost:8000/properties
```

---

## 9) Known limitations (current starter)

- No persistent DB yet (state resets on restart).
- No JWT/OAuth authentication (header-based mock only).
- No pagination/filtering/sorting on list endpoints.
- No owner approval workflow for agent edits (auto applied).

---

## 10) Suggested next improvements

1. Replace in-memory store with PostgreSQL + SQLAlchemy.
2. Introduce migration tooling (Alembic).
3. Add JWT auth and RBAC middleware.
4. Add audit events for claim/edit/favorite actions.
5. Add pagination and search filters for `/properties`.
6. Add optimistic locking/versioning for concurrent edits.
