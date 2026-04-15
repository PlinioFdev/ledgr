# LEDGR — Autonomous Financial Reconciliation

> Month-end close in minutes, not days.

---

## Screenshots

### Login
![Login](docs/screenshots/login.png)

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Session Detail
![Session Detail](docs/screenshots/session-detail.png)

### Match Review — Explain Mode
![Match Review](docs/screenshots/match-review.png)

---

![CI](https://img.shields.io/badge/tests-30%20passing-4caf7d?style=flat-square)
![Python](https://img.shields.io/badge/python-3.12-blue?style=flat-square)
![Django](https://img.shields.io/badge/django-4.2-green?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-yellow?style=flat-square)

LEDGR is a multi-tenant financial reconciliation platform that automates the matching of bank transactions against accounting entries. Built with Django, Celery, PostgreSQL and real-time WebSocket support — featuring a configurable matching pipeline, fuzzy matching, and immutable audit trails.

---

## The Problem

Every finance team closes the month the same way: export the bank statement, export the accounting ledger, open Excel, and spend days matching lines. When a transaction description says "Pgto Forn Silva" on one side and "Pagamento Fornecedor Silva" on the other, no spreadsheet formula catches that.

LEDGR does.

---

## What LEDGR does

- **Autonomous matching** — multi-layer pipeline (exact value, date proximity, fuzzy description) scores every pair and auto-approves high-confidence matches
- **Explain Mode** — every suggested match shows its score breakdown: why LEDGR matched these two transactions
- **Immutable audit trail** — every action is recorded in a hash-chained log enforced by a PostgreSQL trigger. No record can be altered or deleted, ever.
- **CSV ingestion** — upload bank statements and accounting exports, configure column mapping, let the async pipeline do the rest
- **Multi-tenant** — complete data isolation per organization

---

## Live Demo

> Coming soon — deploy in progress

---

## Architecture
```
┌─────────────────────────────────────────┐
│           React + Vite Frontend          │
│   Login · Dashboard · Review · Explain   │
└──────────────────┬──────────────────────┘
                   │ HTTP / WebSocket
┌──────────────────▼──────────────────────┐
│          Django 4.2 + DRF API            │
│  JWT Auth · Tenant Middleware · Perms    │
└────┬──────────────┬──────────────────────┘
     │              │
┌────▼────┐  ┌──────▼──────┐  ┌──────────────────┐
│PostgreSQL│  │    Redis     │  │  Celery Workers   │
│          │  │              │  │  Matching pipeline│
│Audit log │  │Job state     │  │  CSV processing  │
│Hash chain│  │WS channels   │  │  Anomaly detect  │
└──────────┘  └─────────────┘  └──────────────────┘
```

## Technical Highlights

### Matching Pipeline
The engine is not a function with if-else logic. It's a configurable pipeline of matchers, each implementing `BaseMatcher.score(bank_tx, book_tx) -> MatchScore`. Matchers run in sequence, scores accumulate, and the pipeline returns the best candidate above a minimum threshold.

```python
pipeline = MatchingPipeline(matchers=[
    ExactMatcher(date_tolerance_days=3, amount_tolerance=Decimal("0.05")),
    FuzzyMatcher(min_similarity=60.0),
])
```

### Hash-Chained Audit Trail
Every `AuditEvent` contains the SHA-256 hash of the previous event, forming a verifiable chain. A PostgreSQL trigger blocks `UPDATE` and `DELETE` at the database level — not just at the application level.

```sql
CREATE TRIGGER audit_event_immutable
BEFORE UPDATE OR DELETE ON audit_event
FOR EACH ROW EXECUTE FUNCTION prevent_audit_modification();
```

### Multi-Tenant Architecture
Each organization is fully isolated. The `TenantMiddleware` injects the org into every request context. No cross-tenant data leakage is possible via accidental queries.

---

## Getting Started

```bash
git clone https://github.com/PlinioFDev/ledgr.git
cd ledgr
cp .env.example .env
docker compose up -d
docker compose run --rm backend python manage.py migrate
docker compose run --rm backend python manage.py createsuperuser
```

API available at `http://localhost:8002/api/v1/`

Frontend available at `http://localhost:5173`

---

## Running Tests

```bash
docker compose run --rm backend pytest tests/unit/ -v
```

30 unit tests · matching engine · CSV parser · audit hash chain

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Backend | Django 4.2 + DRF | Mature ORM, admin, ecosystem |
| Async | Celery + Redis | Non-blocking file processing and matching |
| Database | PostgreSQL 15 | JSONB, triggers, full-text search |
| Real-time | Django Channels | WebSocket progress without polling |
| Frontend | React + Vite + Tailwind | Fast, modern, component-driven |
| Auth | JWT + SimpleJWT | Stateless, standard, refresh rotation |

---

## Project Structure
```
ledgr/
├── backend/
│   ├── apps/
│   │   ├── authentication/   # Custom User model, JWT
│   │   ├── tenants/          # Organization, Membership
│   │   ├── transactions/     # Canonical transaction model
│   │   ├── reconciliation/   # Session, MatchResult
│   │   ├── matching/         # Pipeline, matchers, Celery tasks
│   │   ├── audit/            # Hash-chained immutable log
│   │   └── ingestion/        # CSV upload, parser, async processing
│   ├── core/                 # Middleware, permissions, crypto
│   └── tests/                # 30 unit tests
├── frontend/
│   └── src/
│       ├── pages/            # Login, Dashboard, SessionDetail, MatchReview
│       ├── context/          # AuthContext
│       └── lib/              # API client
└── infrastructure/
    ├── docker/               # Dockerfiles
    └── postgres/             # Immutability trigger
```

---

## Author

**Plinio** — Full Stack Developer (Python / Django / React)

[GitHub](https://github.com/PlinioFDev) · [LinkedIn](#) · [Upwork](#)

---

## License

MIT
