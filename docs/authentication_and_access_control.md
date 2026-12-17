# Authentication and access control

Authentication is automatically required when FRAUD_ENV=production. In local development it is disabled unless FRAUD_AUTH_REQUIRED=true.

## Production configuration

Configure the following values in the hosting provider secret manager. Never commit actual values:

- FRAUD_ENV=production
- FRAUD_AUTH_REQUIRED=true
- FRAUD_AUTH_SECRET: random secret with at least 32 characters
- FRAUD_BOOTSTRAP_ADMIN_EMAIL: initial administrator email
- FRAUD_BOOTSTRAP_ADMIN_PASSWORD: unique password with at least 12 characters
- FRAUD_DATABASE_URL: managed PostgreSQL URL
- FRAUD_API_CORS_ORIGINS: exact HTTPS frontend origin(s), comma separated

On first startup, the API creates the initial ADMIN account only when the users table is empty. The bootstrap password is hashed with scrypt before storage. Remove FRAUD_BOOTSTRAP_ADMIN_PASSWORD from the deployment environment after the first successful bootstrap. Existing accounts are not overwritten on later restarts.

## Roles

- ADMIN: manage user accounts, operate dataset-backed demo sessions, and review alerts.
- ANALYST: access protected transaction and prediction data.
- VIEWER: read protected data only.

All protected routes are checked by the API. Frontend route guards are usability controls, not the security boundary.

## Tokens

Login uses POST /api/v1/auth/login and returns a signed HS256 bearer token with a one-hour lifetime. The frontend stores it in sessionStorage and attaches it to protected API requests. Signing uses the standard-library HMAC implementation and a secret configured outside source control.

## Important limitations before public exposure

- Add login rate limiting and brute-force monitoring.
- Add refresh/revocation strategy and session invalidation for compromised accounts.
- Add account creation, role changes and deactivation audit events.
- Add cross-user data ownership once data becomes tenant-specific. Current records are shared workspace records for this single-tenant portfolio application.
- Review CSP and XSS defenses; browser storage is accessible to scripts running on the origin.
- Run security tests against a production-like PostgreSQL deployment before exposing the service.
