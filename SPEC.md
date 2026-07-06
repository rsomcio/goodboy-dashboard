# API Service — SPEC.md

Boilerplate architecture spec for FastAPI + PostgreSQL backend services.
Extracted from the Paprr API implementation.
Copy this file into a new project and adjust the domain-specific pieces (models, routes, services) while keeping the structural conventions.

## Stack

- **Framework:** FastAPI, async throughout.
- **Server:** uvicorn.
- **Validation / settings:** Pydantic v2 + pydantic-settings.
- **Database:** PostgreSQL via `asyncpg`, no ORM, raw SQL.
- **Logging:** structlog, JSON-rendered, structured keyword args (never f-strings).
- **Auth:** two independent mechanisms, pick per-endpoint (see Auth section).
- **HTTP client:** httpx (for outbound calls to third-party APIs).
- **Testing:** pytest + pytest-asyncio + FastAPI `TestClient`.
- **Lint/format:** ruff (check + format).
- **Containerization:** Docker, non-root user, multi-stage-friendly Dockerfile.

## Directory structure

```
app/
  main.py              # App factory, lifespan, middleware, router registration, global exception handler
  config.py            # Settings singleton (pydantic-settings), domain constants
  database.py          # Connection pool lifecycle (create/close/get)
  dependencies.py       # FastAPI auth dependencies (Depends-injectable)
  routes/
    __init__.py
    meta.py            # Health check, version endpoint
    <resource>.py       # One router module per resource, thin — HTTP <-> service translation only
  services/
    __init__.py
    <resource>_service.py  # Business logic for a resource
    <supporting>.py      # Pure helper logic (e.g. response cleaning/parsing)
  providers/
    __init__.py
    base.py             # Abstract base class for a swappable external-service integration
    registry.py         # Factory that selects a concrete provider by config/env value
    <name>_provider.py   # One concrete provider implementation per module
  models/
    __init__.py
    requests.py         # Inbound request bodies (Pydantic models)
    <resource>.py        # Response / domain models for a resource
    user.py              # Auth-related request/response models

tests/
  __init__.py
  conftest.py          # Env var stubbing + shared fixtures (client, mock providers, auth headers)
  test_routes.py        # Integration tests via TestClient
  test_<resource>_service.py   # Unit tests for service logic
  test_<supporting>.py         # Unit tests for pure helpers

schema.sql              # Authoritative Postgres schema dump (source of truth for DB structure)
Dockerfile
docker-compose.yml       # Local dev, hot-reload
docker-compose.prod.yml   # Production compose
Makefile                # build/run/test/lint/push targets
pyproject.toml           # Dependencies, ruff config, pytest config
CLAUDE.md / SPEC.md      # Project-specific agent guide / this boilerplate spec
```

**Rule of thumb:** one router module, one service module, one model module per resource. Routes never talk to the database or third-party SDKs directly — always through a service function.

## Layering rules

1. **Routes are thin.** A route handler validates nothing beyond what Pydantic already validated, calls exactly one service function, translates the result/exception into an HTTP response. No SQL, no SDK calls, no business rules in `routes/`.
2. **Services own business logic.** All database queries, third-party API calls, retries, and domain rules live in `services/`. Service functions are plain `async def` functions (or a small set of them per file) — no framework types leak in (no `Request`, no `HTTPException`; raise plain `ValueError`/domain exceptions instead and let the route translate them to HTTP status codes).
3. **Providers abstract swappable external services.** Anything that has multiple possible backends (LLM vendor, payment processor, email/SMS sender, storage backend) gets an abstract base class in `providers/base.py`, one concrete class per backend, and a `registry.py` factory that picks the concrete class from a config value (e.g. `settings.llm_provider`). Import concrete provider modules lazily inside the factory function to avoid loading unused SDKs at startup.
4. **Models are pure data.** Pydantic models only — no methods beyond validators, no business logic.
5. **Config is centralized.** All environment-derived values go through `config.py`'s `Settings` singleton. Never call `os.environ` directly in application code — this keeps tests able to stub every required var in one place (`conftest.py`) and keeps `.env.example` as the single source of truth for what's required.

## Example: adding a new resource

Given a resource called `widgets`:

**`app/models/widget.py`** — response/domain models:
```python
from pydantic import BaseModel

class WidgetResponse(BaseModel):
    id: str
    name: str
    created_at: str
```

**`app/models/requests.py`** — add the inbound body:
```python
class CreateWidgetRequest(BaseModel):
    name: str = Field(..., description="Widget name")
```

**`app/services/widget_service.py`** — business logic, raises plain exceptions:
```python
async def create_widget(name: str) -> dict:
    pool = get_pool()
    row = await pool.fetchrow(
        "INSERT INTO widgets (name) VALUES ($1) RETURNING id, name, created_at",
        name,
    )
    return dict(row)
```

**`app/routes/widgets.py`** — thin translation layer:
```python
router = APIRouter(prefix="/widgets", tags=["widgets"])

@router.post("", response_model=WidgetResponse, status_code=201)
async def create_widget_endpoint(
    body: CreateWidgetRequest,
    _: dict = Depends(require_jwt),
) -> WidgetResponse:
    row = await create_widget(body.name)
    return WidgetResponse(**row)
```

**`app/main.py`** — register the router:
```python
app.include_router(widgets_router)
```

## Config pattern (`config.py`)

- One `Settings(BaseSettings)` class, `model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")`.
- Required fields (no default) = required env vars. pydantic-settings raises on startup if missing — this is the validation layer, don't duplicate it elsewhere.
- Optional fields get sane defaults inline (e.g. `log_level: str = "INFO"`).
- Domain constants that aren't secrets (e.g. a default category list) live in the same file as module-level constants, not in `Settings`.
- Instantiate once as a module-level singleton: `settings = Settings()`. Import `settings` everywhere; never re-instantiate.
- Build-time metadata (git tag, commit) gets baked in via Docker `ARG`/`ENV` and read as regular settings fields with `"dev"` defaults for local/test.

## Database pattern (`database.py`)

- Single global `asyncpg.Pool`, created in FastAPI's `lifespan` context manager on startup, closed on shutdown.
- `get_pool()` is the only way services access the pool. It raises `RuntimeError` if called before `create_pool()` — this makes "forgot to await startup" fail loudly instead of silently.
- No ORM. Raw SQL via `pool.fetchrow()` / `pool.fetch()` / `pool.execute()`. Parameterize everything (`$1`, `$2`, ...) — never string-format SQL.
- `schema.sql` is a `pg_dump` of the live schema and is the source of truth for table structure. Update it whenever the schema changes; don't hand-maintain migration files separately unless the project grows enough to need a migration tool.

## Logging pattern

- `structlog` configured once in `main.py`: JSON renderer, ISO timestamps, level filtering from `settings.log_level`.
- Per-module logger: `logger = structlog.get_logger(__name__)` at the top of every module that logs.
- Always structured keyword args, never f-strings or string concatenation:
  ```python
  logger.info("widget_created", widget_id=widget_id, name=name)
  ```
- Event name is a short `snake_case` string as the first positional arg, describing what happened (`"widget_created"`, `"llm_parse_failed_retrying"`), not a sentence.
- A single `@app.middleware("http")` logs every request (`method`, `path`, `status_code`, `latency_ms`) — don't add ad-hoc per-route request logging on top of this.
- **Never log raw secrets or tokens** — not API keys, not JWTs, not refresh tokens, not password/id_token bodies. Log identifiers instead (`user_id`, token type, expiry) never the token value itself.

## Auth patterns

This boilerplate has two independent, composable auth mechanisms. Pick per-endpoint via `Depends(...)` in `dependencies.py` — don't build a single mega-dependency that tries to do both.

### 1. Static API key

For machine-to-machine / trusted-service endpoints with no per-user concept.

```python
async def require_api_key(
    credentials: HTTPAuthorizationCredentials | None = Security(_bearer),
) -> str:
    if credentials is None or credentials.credentials != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return credentials.credentials
```

Use `Depends(require_api_key)` on routes that don't need to know *which* user is calling, just that the caller is authorized.

### 2. JWT access token + rotating refresh token (per-user sessions)

For endpoints that need to know which user is calling.

- **Access tokens** are short-lived (e.g. 30 min) signed JWTs (`HS256`), carrying `{sub, exp, iat, type: "access"}`. Verified stateless — no DB hit per request.
- **Refresh tokens** are long-lived (e.g. 60 days) opaque random tokens. Only the **SHA-256 hash** is persisted in the `refresh_tokens` table; the raw token is returned to the client once and never stored server-side.
- **Rotation on every refresh:** exchanging a refresh token for a new access token always issues a *new* refresh token and revokes the old one atomically in the same DB transaction. This is what allows reuse detection — if a revoked/old refresh token is presented again, treat it as a compromise signal (see OAuth 2.0 Security BCP / refresh token rotation).
- Auth dependency (`require_jwt`) does exactly one thing: decode + verify the access token, check `type == "access"`, return claims. It must **never** attempt to refresh, mutate, or look anything up in the DB — see Gotchas below for why.
- Token refresh is a **client-driven flow**, not something a request-auth dependency does implicitly:
  1. Client calls a protected endpoint with an expired access token.
  2. Server returns 401 with a distinguishable reason (`"Access token has expired"` vs `"Invalid access token"`).
  3. Client calls `POST /auth/refresh` with its stored refresh token.
  4. Server rotates the refresh token, returns a new access+refresh pair.
  5. Client persists both and retries the original request once.

### Google OAuth as the identity source (optional, swap for your own IdP)

- `require_google_auth` verifies a Google ID token against Google's public keys and returns verified claims — used only for the initial identity-proofing step (register / sign-in / verify), never as ongoing session auth.
- Registration (`create_user`, raises on conflict) and sign-in (`get_existing_user`, strict active-only lookup) are separate service functions and separate routes (`POST /auth/register` returns 409 on conflict; `POST /auth/google` returns 403 if no active account) — don't conflate "create if not exists" into a single endpoint; the client needs to know which flow it's in.

## Provider abstraction pattern (swappable external services)

Use this pattern any time a piece of functionality could plausibly have multiple backend implementations selected by configuration — LLM vendors, payment processors, email/SMS senders, storage backends, etc. `app/providers/` in this codebase implements it for LLM vendors; treat that as one instance of the general pattern.

```
providers/
  base.py       # ABC with one or more @abstractmethod async methods
  registry.py   # get_provider(name: str) -> Provider, lazy-imports concrete modules
  <name>_provider.py   # one concrete implementation per backend
```

- `base.py` defines the contract only — method signatures, docstrings on args/returns, no logic.
- `registry.py`'s factory function is the **only** place that knows about all concrete implementations. It lazily imports each concrete module inside the `if name == "..."` branch so unused SDKs are never imported (faster cold start, fewer required env vars for unused backends).
- The active backend is selected by a single config value (e.g. `settings.llm_provider`), read once at the call site, not scattered through the codebase.
- Concrete provider classes hold their own SDK client instance and translate the SDK's response shape into the base class's return contract — callers never see SDK-specific types.

## Testing pattern

- `tests/conftest.py` sets every required env var with `os.environ.setdefault(...)` **before** importing `app.main` — this is what lets the whole suite run with zero `.env` file and zero real DB/API credentials.
- The DB pool is never initialized in test context (no `create_pool()` call) — any test path that would need a real DB either mocks the service function or mocks `get_pool()`/`pool.fetchrow` directly.
- External API calls (LLM, payment, etc.) are never made live in tests. Either:
  - Patch the service-level function directly (`patch("app.routes.<resource>.<service_fn>", new=AsyncMock(...))`) for route/integration tests, or
  - Inject a mock provider implementing the `Provider` ABC for service-level unit tests.
- Three test tiers, one file pattern each:
  - `test_<resource>_service.py` — unit tests for business logic, service functions called directly.
  - `test_<supporting>.py` — unit tests for pure helper functions.
  - `test_routes.py` — integration tests via FastAPI `TestClient`, exercising real HTTP request/response including auth dependencies.
- Auth fixtures in `conftest.py`: a fixture per auth scheme (e.g. `valid_auth_headers` for API key, a `_make_access_token()` helper + `_jwt_headers()` for JWT) so tests read declaratively.
- `asyncio_mode = "auto"` in `pyproject.toml` — no `@pytest.mark.asyncio` boilerplate needed on every test.

## Tooling

- **ruff**: single tool for both lint and format. `select = ["E", "F", "I", "UP", "B", "SIM"]`, `ignore = ["E501"]` (line length not enforced — rely on formatter), `line-length = 100`, first-party import group is `app`.
- **Makefile** targets: `run` (docker compose up, hot reload), `test` (installs dev deps + pytest), `lint` / `lint-fix`, `run-prod`, `push` (builds + tags + pushes image with git tag/commit baked in as build args), `gen-key` (openssl random key generator for API keys).
- **Dockerfile**: `python:3.12-slim`, non-root `appuser`, dependency install layer cached separately from source copy, git metadata passed via `ARG`/`ENV` at build time (`GIT_TAG`, `GIT_COMMIT`), defaults to `"dev"` for local builds.
- **Versioning**: `GET /version` returns `{"version", "commit"}` sourced from `settings.app_version` / `settings.git_commit`. Cut releases with `git tag vX.Y.Z && make push`.

## Gotchas / anti-patterns to avoid

- **Never put token-refresh logic inside a request-auth dependency.** An auth dependency's only job is to verify the credential it was given and return claims or reject. If it tries to silently mint new tokens, three things break: (1) it has no access to the refresh token in the first place — only the access token is in the `Authorization` header, (2) there's no defined place in the response contract to hand back a rotated token, so clients silently lose it, and (3) it collides with refresh-token rotation's reuse-detection model — concurrent requests can race to rotate the same refresh token and get incorrectly flagged as a replay attack. Token refresh is always a client-initiated, separate call to a dedicated `/auth/refresh` endpoint.
- **Never log the raw value of a credential** — API keys, JWT access/refresh tokens, Google id_tokens, password fields. Log the fact that auth happened and identifiers (user id, token type, expiry), never the secret itself.
- **Don't duplicate env var access.** If you find yourself typing `os.environ.get(...)` anywhere outside `config.py`, stop — add the field to `Settings` instead. This is what keeps `conftest.py`'s env stubbing complete and keeps `.env.example` accurate.
- **Don't let routes grow business logic.** If a route handler has an `if`/`try` doing anything beyond exception-to-HTTP-status translation, that logic belongs in the service layer.
- **Don't conflate "create" and "get-or-create" auth flows into one endpoint.** Separate register/sign-in endpoints with distinct status codes (409 vs 403) give the client an unambiguous signal of which state it's in, versus a single endpoint with implicit upsert behavior that can silently paper over bugs.
- **Don't import third-party SDKs eagerly in a provider registry.** Lazy-import inside the factory branch so an unconfigured/unused backend's SDK (and its required env vars) never has to be present.
