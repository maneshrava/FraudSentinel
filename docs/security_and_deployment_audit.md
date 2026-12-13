# Security and Deployment-Readiness Audit

## Audit scope

This is a read-only security and deployment-readiness review of the implemented local application. It does not claim that the system is production-ready.

## Findings

| Severity | Component | Risk | Evidence | Remediation | Required before deployment |
|---|---|---|---|---|---|
| Critical | Authentication and authorization | Any local-network client can call prediction, history, alert-review and demo-control endpoints | FastAPI routes have no authentication dependencies | Add identity provider/session support and route-level authorization | Yes |
| Critical | Network and HTTPS | Local HTTP credentials or API traffic could be intercepted or manipulated | Uvicorn is run on `127.0.0.1:8000` without HTTPS; no reverse proxy is configured | Restrict network exposure, terminate HTTPS and configure certificates | Yes |
| High | Demo lifecycle | An unauthenticated user can start, pause, resume, stop or reset a simulator | `demo.py` uses lifecycle routes without access control | Restrict demo controls and apply per-user/session limits | Yes |
| High | Rate limiting | Prediction and demo endpoints can create high database or CPU load | No rate-limiter dependency or request-rate middleware exists | Add per-IP/authenticated-user limits and batch quotas | Yes |
| High | Sensitive feature persistence | Full research feature payloads are stored and may be exposed by detail APIs | `Transaction.feature_payload` and prediction detail responses include feature values | Classify data, encrypt at rest, restrict detail endpoints and define retention | Yes |
| High | Production database | SQLite may not provide suitable concurrency, backup or administration | Default database is `runtime-data/fraud.db` | Use managed PostgreSQL or a supported production database | Yes |
| Medium | CORS | A future broad origin configuration could allow unintended browser calls | `_cors_origins()` uses environment-provided origins; defaults are localhost | Maintain explicit allow-list and disable credentials unless required | Yes |
| Medium | API documentation | `/docs` and `/openapi.json` expose endpoint details | Automatic FastAPI documentation is enabled by default | Disable or restrict docs outside local development | Yes |
| Medium | Secrets and environment | `FRAUD_DATABASE_URL` and CORS configuration lack a root local template and secret-management process | No root `.env.example` existed before Phase 22A | Document safe local variables, ignore real `.env` files, use a secret manager | Yes |
| Medium | Simulator reset | Reset can remove only demo-linked records, but reset operations are not authenticated or independently audited | `demo_service.reset()` deletes demo transactions and predictions | Require authorization and add reset audit events | Yes |
| Medium | Migration safety | Migration 0001 was established after `create_all()` and 0002 required baseline stamping on an existing database | Existing database needed `alembic stamp 0001_initial_phase18` before 0002 | Support clean fresh migration and test upgrade/downgrade on temporary databases | Yes for reproducible deployment |
| Low | Logging | Request failures are structured, but operational logging/PII policy is not documented | FastAPI uses structured exceptions and no centralized logging config | Define redaction, retention and alert policy | Before production |
| Low | Demo identification | Synthetic UI records are distinguishable, but database origin fields can be filtered incorrectly or omitted | Demo records use `source="DEMO"` and `demo_session_id` | Add database constraints/default policy and test reset isolation | Before broad demo use |
| Informational | Pydantic validation | Required numeric fields and batch limits are implemented | `TransactionFeatures` uses finite numeric validation and batch length limits | Continue add fuzzing and boundary tests | No |
| Informational | SQL safety | ORM queries use parameter binding | SQLAlchemy `select` and ORM writes are used | Continue avoiding raw SQL | No |
| Informational | Error handling | Tracebacks are not normally returned to clients | API exception handlers use structured HTTP responses | Continue sanitized logging and review unexpected exception catches | No |

## Backend findings

- Batch size is bounded in Pydantic.
- Single and batch inputs reject null/non-finite/non-numeric values.
- Unrecognized fields are rejected.
- Prediction and database transactions use SQLAlchemy sessions and commit/rollback paths.
- Demo execution is bounded and cancellable.
- Demo reset deletes session-linked prediction, alert and transaction records without deleting unrelated records.
- FastAPI has no authentication, authorization or rate limiting.
- CORS defaults are limited to localhost development origins.
- Automatic OpenAPI documentation is enabled and should be restricted in deployment.

## Frontend findings

- No secrets are stored in the Vite source.
- `VITE_API_BASE_URL` is the only frontend environment input.
- The frontend uses text and React components, not `dangerouslySetInnerHTML`.
- Browser session storage is used for the active demo session identifier.
- Browser storage may expose session identifiers and navigation state but no credentials.
- Network and API errors are handled through centralized fetch error handling.
- Dependency and package-lock versions should continue to be reviewed.

## Database findings

- SQLAlchemy relationships use UUID primary keys and restricted deletes for important prediction history.
- SQLite foreign-key enforcement is enabled for the engine.
- Migration 0001 and 0002 exist, but fresh-clone migration and downgrade behavior require independent verification.
- The demo reset does not delete historical non-demo rows.
- Audit logs exist, but authentication identity is not available and reset history should be explicit.

## Deployment readiness conclusion

The repository is suitable for local research and demonstration use only.

It is not deployment-ready until authentication, authorization, HTTPS, rate limiting, production database administration, secrets management, logging/monitoring, backup/recovery, CORS review, deployment configuration and independent security testing are completed.
