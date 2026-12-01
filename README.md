# API Test Suite

[![API tests](https://github.com/dtony26/api-test-suite/actions/workflows/api-tests.yml/badge.svg)](https://github.com/dtony26/api-test-suite/actions/workflows/api-tests.yml)

An automated test suite for the [JSONPlaceholder](https://jsonplaceholder.typicode.com) REST API, written in Python with pytest. It checks status codes, response contracts (JSON Schema), CRUD behaviour, error handling and response times. It runs in GitHub Actions on every push and once a day.

**51 tests: 47 passing, plus 4 known-defect tests that document bugs found in the API.**

## What's tested

| Area | File | Tests | What it checks |
|---|---|---|---|
| Smoke | `test_smoke.py` | 18 | Every resource returns 200 with JSON, has its documented record count, and has unique sequential ids |
| Contract | `test_contract.py` | 7 | Every post, comment, user and todo matches its JSON Schema; no orphaned records (posts without a user, comments without a post) |
| CRUD | `test_crud.py` | 7 | Create, read, replace (PUT), partial update (PATCH), delete, filtering by query string, nested routes |
| Negative | `test_negative.py` | 15 | Missing ids, non-numeric ids, unknown routes, empty filters, and the known defects below |
| Performance | `test_performance.py` | 4 | Responses arrive within a time budget (3 s by default) |

## Defects found

Testing the edge cases turned up four places where the API doesn't behave like a well-designed REST API. Each one has a test marked `xfail(strict=True)`: it is expected to fail today, and if the API is ever fixed the test will pass unexpectedly and fail the build, which signals that this list needs updating.

| ID | Severity | Defect | Expected | Actual |
|---|---|---|---|---|
| DEF-01 | Low | PATCH on a post that doesn't exist reports success | 404 (as PUT does) | 200 |
| DEF-02 | Low | DELETE on a post that doesn't exist reports success | 404 | 200 |
| DEF-03 | Medium | Malformed JSON in a request body causes a server error | 400 Bad Request | 500 |
| DEF-04 | Medium (security) | The 500 error body includes a Node.js stack trace | Generic error message | Internal file paths and call stack |

DEF-04 is the most important one: stack traces in error responses tell an attacker what the server runs on and how it's structured (OWASP: *Improper Error Handling*).

There is also one documented limitation, not a defect: JSONPlaceholder fakes writes, so a created post gets id 101 but is never saved. `test_created_post_is_not_persisted` records this on purpose, so the suite describes what the API actually does instead of assuming.

## Running it locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest
```

Useful options:

```bash
pytest -m smoke                                         # one area only (smoke, contract, crud, negative, performance)
pytest --html=reports/report.html --self-contained-html  # HTML report
RESPONSE_BUDGET_SECONDS=1 pytest -m performance          # tighter time budget
API_BASE_URL=http://localhost:3000 pytest                # point at another copy of the API
```

## How it's built

```
api/client.py        Small API client: base URL, timeouts and HTTP verbs in one place
schemas/*.json       JSON Schemas (draft 2020-12) for posts, comments, users and todos
tests/conftest.py    Shared fixtures: API client, schema loader, test data
tests/test_*.py      Tests, grouped by area and tagged with pytest markers
.github/workflows/   CI: runs on push, pull request and daily; uploads the HTML report
```

Design choices:

- **The tests describe behaviour, not URLs.** HTTP details live in `api/client.py`, so the tests read as "create a post" or "get user 11".
- **Schemas fail with every error at once.** `assert_matches` lists every field that doesn't match, not just the first, so one run shows the whole problem.
- **Defects are tracked as tests.** Known bugs are `xfail(strict=True)`, so they stay visible in every report and can't be silently fixed or forgotten.
- **The daily scheduled run** catches changes in the API itself, not just in this code.

## What I'd add next

- Load testing with Locust to find where response times start to degrade
- Publishing the HTML report to GitHub Pages after each run
- Running the same suite against a local copy of the API (`json-server`) so tests don't depend on a shared public service

---

Built by Tony Doan · [LinkedIn](https://www.linkedin.com/in/tony-doan-b7a527407/)
