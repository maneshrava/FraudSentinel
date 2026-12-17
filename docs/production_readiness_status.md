# Production Readiness and Deployment Gate

**Current status: NOT APPROVED FOR PUBLIC PRODUCTION.**

This document records the actual implementation boundary. The repository now has a production-oriented API container build path and explicit database configuration, but the application must not be exposed as a public fraud-review service until the security and model-governance gates below are complete.

## Implemented in the production-hardening branch

- GitHub Actions workflow for backend tests and frontend lint/build.
- API startup no longer requires the private \`data/creditcard.csv\` file. Dataset-backed demo routes report that the simulator is unavailable when the dataset is not provisioned.
- Production database configuration rejects an implicit SQLite fallback.
- PostgreSQL URLs are normalized to the psycopg 3 driver.
- Production PostgreSQL connections require TLS unless sslmode is explicitly supplied.
- Production startup requires an Alembic version table; it does not silently call SQLAlchemy \`create_all()\`.
- Dockerfile builds a non-root FastAPI image, applies Alembic migrations before starting Uvicorn, and includes a health check.
- Docker build context excludes local data, runtime databases, local environments, notebooks, tests and documentation screenshots.
- Production frontend builds no longer silently fall back to a browser-local API URL when \`VITE_API_BASE_URL\` is missing.

## Hard blockers before public deployment

1. **Baseline authentication and role checks are now implemented on this branch, but are not yet fully security-audited.** Production requires signed bearer tokens, administrator bootstrap, protected data APIs, analyst/admin inference permissions, and administrator-only demo/review actions. Remaining work: rate limiting, token revocation, account lifecycle/audit trails, tenant-level data ownership if multi-tenant use is introduced, and security testing. Frontend route guards alone are not security.
2. **The model threshold is still \`PENDING_VALIDATION\`.** Keep probability/risk outputs clearly separated from decisions. Do not activate automatic fraud labels or claim the model is approved for financial decisions.
3. **PostgreSQL migrations have not yet been validated end-to-end.** Run clean upgrade, existing-database migration, constraint/index checks, and concurrency tests against a real PostgreSQL service before release.
4. **Operational recovery is not proven.** Configure encrypted backups, restore drills, rollback procedures, monitoring, resource limits and incident ownership.
5. **Security verification is incomplete.** Add rate limiting, request/body limits, security headers, production CORS, safe error handling, dependency and license scanning, and tests for cross-user access and abuse.
6. **No cloud deployment has been performed.** Domain, TLS, firewall, provider account, production database and secret values must be configured in the hosting accounts.

## Container build

Build the API image from the repository root:

\`\`\`bash
docker build -t fraudsentinel-api .
\`\`\`

For production, configure \`FRAUD_ENV=production\` and a PostgreSQL \`FRAUD_DATABASE_URL\` in the hosting provider's secret manager. Do not put credentials in the Docker image, repository, frontend variables, or shell history. The container command runs \`alembic upgrade head\` before Uvicorn.

The production database URL should use a managed PostgreSQL service or a properly maintained PostgreSQL instance with TLS, persistent storage, backups and restore procedures. Do not use SQLite on ephemeral container storage.

## Dataset-backed simulator

The original credit-card dataset is intentionally excluded from Git and Docker build context. The API can start without it, but the dataset-backed simulator will be unavailable until the source file is provisioned through a private storage/mount mechanism and its integrity is verified. Never upload the dataset into the public repository or bake it into a public image.

Every simulator-generated record must remain labelled \`DEMO\` / \`SIMULATED TRANSACTION\`. It is not a live bank or payment-network feed.

## Availability target

The selected hosting budget is zero. Free infrastructure does not provide a dependable 24/7 uptime guarantee. The first deployment can target best-effort availability, but the public status page and portfolio claims must not promise always-on service until the selected provider's limits and actual uptime have been measured. A single free VM is also a single point of failure.

## Release checklist

- [ ] Authentication, roles and record ownership are enforced by FastAPI.
- [ ] Anonymous access to all protected endpoints is denied.
- [ ] Cross-user and cross-role authorization tests pass.
- [ ] Production PostgreSQL migrations pass on a clean database and a representative upgrade.
- [ ] Database backup and restore drill passes.
- [ ] Model and policy version governance is implemented; threshold remains pending until approved.
- [ ] Rate limiting, request limits, CORS, security headers and log redaction are tested.
- [ ] CI is green on the exact release commit.
- [ ] Production secrets are configured only in provider secret storage.
- [ ] HTTPS, health/readiness, monitoring and rollback are verified.
- [ ] Public demo controls are restricted and dataset provenance is documented.
- [ ] A prospective evaluation and business review support any future operational decision policy.

Until these gates are checked with evidence, use FraudSentinel as a research/demo application only.
