# PropertyNext Backend APIs (FastAPI)

Backend implementation for the PropertyNext **Agent Property Claiming Workflow** using **FastAPI** and **Uvicorn**.

> For full API, mock-user credentials, permission matrix, request examples, and troubleshooting, see **`docs/BACKEND_API_COMPLETE_GUIDE.md`**.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open interactive docs:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
