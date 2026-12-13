# NagarMitra prototype
Independent academic demo, not an official BMC service. Synthetic data only.

Run from repository root:
    cd nagarmitra
    pip install -r requirements.txt
    uvicorn app:app --host 127.0.0.1 --port 8000
    pytest -q

Open http://127.0.0.1:8000. API docs at /docs.

Architecture: browser -> same-origin FastAPI -> SQLite. Tracking references are randomly generated; the public tracking API omits descriptions and coordinates. No citizen identity fields are collected. Do not enter real information.

Limitations: no authenticated officers, rate limiting, upload, PostgreSQL, GIS, Gemini, full localization or production security review yet. SQLite on ephemeral free hosting is not durable. Tests supplied but not yet verified. Do not use for actual municipal complaints.
