# Market Bearings API

FastAPI service for the Market Bearings screens. Figures come from fixed SQL templates over the latest Revelio snapshots. Every rates and compare response includes that SQL, the metric definitions, and the snapshot names.

`SNOWFLAKE_MODE=mock` returns the sample figures from the product mockups and still includes the SQL. `SNOWFLAKE_MODE=live` runs the same templates.

```text
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8010
```

OpenAPI: http://127.0.0.1:8010/docs

- `GET /api/v1/health`
- `GET /api/v1/market/roles?q=`
- `GET /api/v1/market/skills?q=`
- `GET /api/v1/market/locations?q=`
- `POST /api/v1/market/roles/match`
- `GET /api/v1/market/board?role_id=&rank=`
- `POST /api/v1/market/rates`
- `POST /api/v1/market/compare`
