# Barber Booking Platform

A booking system for barbershops: customers browse shops and services and book appointments; shop owners manage their services, staff and working hours.

FastAPI + PostgreSQL backend with a Flutter mobile client. Built by two developers across four sprints (February–April 2026), working on feature branches with pull requests and an integration test suite per module.

> **Status:** built through sprint 4 (booking). No longer under active development — kept public as a work sample.

## Why it looks like this

The backend is organised **by domain module**, not by technical layer. Each of `users`, `stores`, `services`, `working_hours`, `store_staff` and `bookings` owns the same four pieces, so adding a feature means adding one folder rather than editing six shared ones.

```
Flutter mobile app
        |
        |  HTTP, /api/v1/...
        v
+-----------------------------+
|   FastAPI  (src/main.py)    |
+-----------------------------+
        |
        |  one module per domain:
        |  users, stores, services,
        |  working_hours, store_staff, bookings
        v
   router.py         HTTP only, no business logic
        |
   service.py        business rules, no SQL
        |
   repository.py     all database access
        |
   domain/model.py   SQLAlchemy tables
        |
        v
+-----------------------------+
|       PostgreSQL 15         |
+-----------------------------+
   schema managed by Alembic (12 migrations)

core/   config | database | security | dependencies
        shared by every module
```

The point of the split is that business rules stay testable without a web server and without mocking SQL: a service receives its repository as a dependency, so the tests drive real rules against a real database.

## API

Everything is under `/api/v1`, nested to mirror ownership. Interactive docs at `/docs`.

| Prefix | Module |
|---|---|
| `/api/v1/users` | registration, login, role upgrade |
| `/api/v1/stores` | shops |
| `/api/v1/stores/{store_id}/services` | services offered by a shop |
| `/api/v1/stores/{store_id}/working_hours` | opening hours, per shop or per barber |
| `/api/v1/bookings` | appointments |
| `/health` | liveness check |

## Running it

Requires Docker and Docker Compose. All configuration is inline in `docker-compose.yml`, so no env file is needed to start:

```bash
docker compose up --build
```

That brings up PostgreSQL 15 (with a `pg_isready` healthcheck) and the API on port 8000, which waits for the database to report healthy before starting. Then apply migrations:

```bash
docker compose exec backend alembic upgrade head
```

The compose file carries development credentials only — `barber_user` / `barber_password`, and a `JWT_SECRET` whose value says to change it. It is not deployable as-is.

## Tests

Seven integration suites, one per module, run against a real PostgreSQL database:

```bash
docker compose exec backend pytest
```

```
backend/tests/integration/
  test_auth.py      test_booking.py       test_services.py   test_staff.py
  test_stores.py    test_user_upgrade.py  test_working_hours.py
```

These are integration tests deliberately. The bugs in this domain live in the interaction between a shop's hours, an individual barber's hours and a requested slot — not inside single functions — so a suite built on mocked repositories would have stayed green while the system was wrong. The decision below is the proof.

## Key decisions

### Working hours are enforced by a partial unique index, not a unique constraint

Working hours belong either to a whole shop (`barber_id IS NULL`) or to one barber. The first version put a unique constraint on `(store_id, barber_id, day_of_week)` — which silently does nothing for shop-level rows, because in SQL `NULL` is not equal to `NULL`. PostgreSQL will accept any number of rows with the same store and the same day as long as `barber_id` is null.

The fix is a partial unique index covering exactly the shop-level rows:

```python
op.create_index(
    "unique_store_day", "working_hours", ["store_id", "day_of_week"],
    unique=True, postgresql_where=sa.text("barber_id IS NULL"),
)
```

See `backend/alembic/versions/68fef202350c_add_partial_unique_indexs_to_working_.py`.

### Dependency injection instead of direct imports

Services originally reached for their repositories directly. Once the integration tests existed the coupling became obvious, and services now receive a repository through a FastAPI dependency (`core/dependencies.py`). That change is a single commit: `refactore: implement dependency injection pattern`.

### Argon2 for password hashing

`passlib[argon2]` rather than bcrypt: no 72-byte input truncation, and better resistance to GPU-accelerated cracking.

### Every schema change goes through Alembic

Twelve migrations, including the constraint corrections above, so the schema's history is readable instead of implied.

## Known limitations

Listed because they are real, not because they are planned work:

- `CORSMiddleware` is configured with `allow_origins=["*"]` together with `allow_credentials=True`. Browsers reject that combination outright, and it is wrong for production — it needs an explicit origin list.
- SQLAlchemy is used synchronously (`psycopg2`), so `async` endpoints do not actually yield during database I/O.
- No CI. The suite has to be run by hand.
- No `.env.example`; configuration is discoverable only by reading `docker-compose.yml`.
- Import style is inconsistent (`from .core.config` alongside `from src.bookings.router`).

## Stack

FastAPI 0.109 · SQLAlchemy 2.0 · PostgreSQL 15 · Alembic 1.13 · Pydantic 2 · python-jose (JWT) · passlib/Argon2 · pytest + httpx · Docker Compose · Flutter
