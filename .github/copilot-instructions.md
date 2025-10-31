## Quick orientation for AI coding agents

This repository is a small FastAPI service that manages employees. Use these notes to quickly understand architecture, edit points, and developer workflows.

### Big picture
- FastAPI app in `app/main.py` exposes CRUD endpoints under `/employees` and mounts `app/auth.py` for auth.
- Async SQLAlchemy + asyncpg for Postgres in `app/db.py`; `get_session` yields `AsyncSession` for endpoints.
- DB models live in `app/models.py` (single `Employee` model). Pydantic shapes are in `app/schemas.py`.
- Authentication is a simple JWT-based dev flow in `app/auth.py` (token endpoint `/token`, `get_current_user` dependency).
- On startup the app creates tables via `Base.metadata.create_all` in `app/main.py`.

### Important files to read/edit
- `app/main.py` — routes, startup DB table creation, router include for auth.
- `app/auth.py` — dev JWT secrets, token creation/validation, `OAuth2PasswordBearer` config. Override env vars for production: `SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`.
- `app/db.py` — `DATABASE_URL` (env override), `engine`, `AsyncSessionLocal`, `get_session` dependency.
- `app/models.py` — SQLAlchemy model definitions (Postgres UUID column types).
- `app/schemas.py` — request/response Pydantic models; endpoints use `response_model` and `orm_mode`.
- `app/crud.py` — DB access patterns: select/commit/refresh, IntegrityError rollback, return ORM objects.
- `requirements.txt`, `Dockerfile`, `docker-compose.yml` — runtime and local dev commands.

### Project-specific patterns & conventions
- Endpoints accept UUID path params as strings and validate them with `uuid.UUID(...)` inside the route (see `get_employee_endpoint`).
- Endpoints use async `Depends(get_session)` and call async CRUD helpers returning ORM models.
- `crud.create_*` commits and calls `refresh` to return DB fields (e.g., generated UUID, timestamps).
- `auth.py` accepts plaintext `ADMIN_PASSWORD` as a dev default; passlib is used only if the stored password looks like a bcrypt hash (string starts with `$2`).
- No migrations (Alembic) present — table creation is done at startup. Be cautious when changing models in production.

### Developer workflows (concrete commands)
Use docker-compose for local dev (Postgres + app). Example (run from repo root):

```powershell
docker-compose up --build
```

To run just the app locally (no DB container), you can run uvicorn (expects DB reachable via `DATABASE_URL` env):

```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Token flow example (see `app/auth.py`): POST form to `/token` with fields `username` and `password` returns JSON `{ "access_token": "...", "token_type": "bearer" }`. Protected endpoints use `Authorization: Bearer <token>` header.

### Environment variables to know
- `DATABASE_URL` — default points to `postgresql+asyncpg://employee_user:employee_pass@db:5432/employees` (docker-compose sets this).
- `SECRET_KEY` — defaults to `dev-secret-change-me`; replace for any public deployment.
- `ADMIN_USERNAME`, `ADMIN_PASSWORD` — simple dev credentials; in prod, wire to a proper user store.
- `ACCESS_TOKEN_EXPIRE_MINUTES` — token lifetime.

### Typical edit examples (copy/paste locations)
- To add a new field to employees: edit `app/models.py` (Column), update `app/schemas.py` (Pydantic models), and adjust `app/crud.py` if new initialization is needed.
- To change auth behavior: edit `app/auth.py` — token creation (`create_access_token`) and `get_current_user` dependency.
- To change DB connection options: edit `app/db.py` and update `DATABASE_URL` in `docker-compose.yml`.

### Pitfalls / gotchas
- There are no DB migrations — model changes require manual migration strategy.
- Default secrets are insecure (intended for local/dev only). Tests or CI may need env overrides.
- Both `psycopg2-binary` and `asyncpg` are in `requirements.txt`; runtime uses `asyncpg` with SQLAlchemy async dialect.

If anything here is unclear or you want more examples (HTTP samples, test scaffolding, or a minimal migration plan), tell me which area to expand and I'll iterate.
