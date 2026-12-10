# NEXORA — Cloudflare D1 port

This branch is the Cloudflare migration workstream. It is intentionally separate from
`main` and from the existing store foundation branch.

## What is prepared

- `cloudflare/migrations/0001_initial.sql` defines the D1 schema matching the current
  NEXORA store tables, including ScarabPay invoice fields and webhook idempotency.
- The migration uses SQLite-compatible SQL and preserves the existing text-based
  decimal representation for prices and totals.
- No credentials, API tokens, account identifiers, or payment secrets are stored here.

## Important: not deployable yet

The current application in `main.py` uses a synchronous DB-API abstraction backed by
`sqlite3` or `psycopg`. Cloudflare D1's Worker binding is asynchronous
(`prepare().bind().first()/all()/run()`). Pointing Wrangler at `main.py`, adding
`workers.asgi.entrypoint(app)`, or creating only a Wrangler config would not migrate
the data layer and would leave the store incorrectly backed by local SQLite.

Do not deploy this branch as a live store until the following work is complete:

1. Add an async D1 repository adapter using the Python Workers D1 binding.
2. Convert database-using FastAPI handlers and startup initialization to async D1 calls.
3. Preserve the local SQLite adapter for ordinary development and the existing test suite.
4. Replace interactive multi-statement transaction assumptions with D1 `batch()` or
   single-statement conditional writes. D1 does not support interactive BEGIN/COMMIT.
5. Add a Cloudflare Worker ASGI entry point and Workers Static Assets routing for
   `public/`, while keeping API routes higher priority than static assets.
6. Add local Worker integration tests for product listing, order creation/idempotency,
   customer tracking, admin fulfilment, ScarabPay checkout and signed webhook handling.
7. Verify the exact Python package set with `pywrangler dev` before any deployment.

## D1 migration

After a D1 database has been created in the user's Cloudflare account and its name is
confirmed, update the Wrangler configuration with the actual database binding and ID.
Do not invent a database ID.

Local migration:

```bash
npx wrangler d1 migrations apply nexora-db --local
```

Remote migration (only after confirming the selected account and database):

```bash
npx wrangler d1 migrations apply nexora-db --remote
```

## Secrets to configure in Cloudflare later

Set these using the Cloudflare dashboard or `wrangler secret put`; never commit values:

- `NEXORA_ADMIN_API_KEY`
- `SCARABPAY_PAYMENT_API_KEY` (Sandbox key first)
- `SCARABPAY_PAYMENT_WEBHOOK_SECRET`
- `SCARABPAY_PAYMENT_RETURN_URL` (only after the deployed hostname is known)
- `SCARABPAY_API_TOKEN` (separate Gift Merchants supplier token, if needed)

Customer payment and Gift Merchants supplier credentials are separate integrations.
Do not reuse one credential for the other.

## Current release status

Database schema groundwork only. No Worker has been deployed, no D1 database has been
created, no payment credentials have been configured, and no live payment flow has
been tested. The existing Render files are retained for historical context but are not
the deployment path for this branch.
