# Banking simulator

Register two fictional customers, sign in, deposit, withdraw, transfer and inspect history. Each customer receives one INR account. Amounts are stored as integer paise. Transfers debit and credit in one database transaction. Protected APIs require a bearer token. Logout removes the browser token; it does not revoke it server-side.

This is a learning project, not production banking. Rate limiting, token revocation, migrations, concurrency stress tests, backups and security review remain necessary. No Playwright framework is included; the learner will build it separately.
