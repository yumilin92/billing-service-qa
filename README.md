# billing-service-qa

[![CI](https://github.com/yumilin92/billing-service-qa/actions/workflows/ci.yml/badge.svg)](https://github.com/yumilin92/billing-service-qa/actions/workflows/ci.yml)

A small B2B deferred-payment (invoice) service with an automated test suite and CI around it. The service is deliberately simple; the project is about how it is tested.

The domain follows a B2B "buy now, pay later" invoice product: a buyer has a credit limit, every new invoice is credit-screened, and an invoice is either paid or goes overdue.

The testing approach and its reasoning are in [docs/QA-STRATEGY.md](docs/QA-STRATEGY.md). [docs/WALKTHROUGH.md](docs/WALKTHROUGH.md) rebuilds the project step by step.

## What is tested

- Business rules are pure functions in `app/domain.py`, separate from the web and database layers, so most of the logic is covered by fast unit tests.
- Unit tests, API tests over HTTP, and two Playwright end-to-end tests form the pyramid.
- Negative and edge cases get as much attention as the happy path: over-limit invoices, exactly-at-limit, invalid input, paying twice, missing records.
- CI runs lint and the full suite with a coverage gate on every push.
- A Locust smoke test checks that the service stays healthy under concurrent load.

## Domain model

| Entity | Fields | Rules |
|---|---|---|
| Buyer | name, `credit_limit` (yen) | |
| Invoice | buyer, `amount` (yen), issue/due dates, status | must pass credit screening on creation; `ISSUED → PAID`; overdue if unpaid past the due date |

Money is always whole yen as `int`, never floating point.

## Structure

```
app/
  domain.py     # business rules (credit, overdue, late fees), no I/O
  models.py     # SQLAlchemy tables and Pydantic request/response schemas
  database.py   # engine and per-request session (overridden in tests)
  main.py       # FastAPI routes
tests/
  unit/         # domain.py
  api/          # endpoints over HTTP
  e2e/          # Playwright, real browser against a running server
  load/         # Locust smoke test
```

Stack: Python, FastAPI, SQLAlchemy 2.0, SQLite, pytest, Playwright, GitHub Actions, Locust.

## How to run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m playwright install chromium     # once, for the E2E tests
uvicorn app.main:app --reload             # http://127.0.0.1:8000/docs
```

The API docs are at `/docs` and a small demo UI is at `/`.

## Tests

```bash
pytest                                   # whole suite
pytest tests/unit                        # domain rules
pytest tests/api                         # HTTP/integration tests
pytest tests/e2e                         # Playwright browser tests
pytest --cov=app --cov-report=term-missing   # with coverage (~96%)
ruff check .                             # lint

# load smoke (server must be running):
locust -f tests/load/locustfile.py --host http://127.0.0.1:8000 --headless -u 20 -r 5 -t 15s
```

## Limitations and next steps

- Tables are created with `create_all` on startup. A real service would use Alembic migrations, with a test that they apply cleanly.
- SQLite only; behaviour under a multi-writer database such as Postgres is not tested.
- Late fees and overdue days exist in `domain.py` and are unit-tested, but no endpoint exposes them yet.
- Next: contract tests for the public API, property-based tests (Hypothesis) for the money math, and mutation testing to measure how strong the tests are.
