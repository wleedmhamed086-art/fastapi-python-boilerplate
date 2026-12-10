# NEXORA deployment (free preview)

This repository includes a Render Blueprint for a **test/preview deployment**. It does not buy a domain or create a hosting account. Render assigns an `onrender.com` subdomain after the owner creates the service.

## Before creating the service

1. Confirm that the GitHub repository is connected to your Render account.
2. Create a PostgreSQL project on Neon (Free plan) and copy its pooled or direct connection string. Keep the connection string private.
3. In Render, create a new Blueprint instance from this repository and select the `feature/nexora-store-foundation` branch.
4. Set the environment variables listed below in the Render service dashboard. Do not commit credentials.

## Required environment variables

- `DATABASE_URL`: Neon PostgreSQL connection string. This is required for persistent test data. Do not use the default SQLite database on Render Free; its filesystem is ephemeral.
- `NEXORA_ADMIN_API_KEY`: a long, unique administrator secret.
- `SCARABPAY_PAYMENT_API_KEY`: leave empty until a ScarabPay Sandbox project has been created; then use its test key.
- `SCARABPAY_PAYMENT_WEBHOOK_SECRET`: Sandbox webhook signing secret. Keep it separate from all API keys.
- `SCARABPAY_PAYMENT_API_BASE_URL`: `https://scarabpay.com/pay/api/v1`.
- `SCARABPAY_PAYMENT_RETURN_URL`: set only after the deployed public URL and a return page have been confirmed.
- `SCARABPAY_API_TOKEN`: optional separate Gift Merchants supplier token. Never reuse the customer-payment API key.
- `SCARABPAY_API_BASE_URL`: `https://api.scarabpay.com/api/gift-merchants/v1`.

The Blueprint deliberately does not contain any credentials. Add secrets through the Render dashboard.

## Deploy and verify

- Build command: `pip install -e .`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check: `/api/health`
- After deployment, open `https://YOUR-SERVICE.onrender.com/api/health` and confirm that it returns `{"ok": true, ...}`.
- Then test the storefront at `/` and the admin page at `/admin`.

## Important free-tier limitations

Render Free web services sleep after 15 minutes without traffic and may take about a minute to wake. Their local filesystem is ephemeral, so SQLite data and uploaded local files are not durable. Render Free Postgres expires after 30 days; use an external persistent database such as Neon for this preview. Neon Free has usage quotas and scales its compute to zero while idle. Review current provider limits before relying on it.

This setup is for preview and Sandbox integration only. Do not accept live customer payments or treat the preview as production-ready. Before launch, complete payment Sandbox tests, configure a verified ScarabPay website project, harden admin authentication, backups, migrations, rate limiting, monitoring, and delivery operations.

## ScarabPay domain verification

ScarabPay's Website Payments documentation describes domain ownership verification using DNS, a file, or a meta tag. Render provides a public `onrender.com` subdomain, but ScarabPay must accept and approve that exact hostname for the Website Payments project. Do not assume approval. First deploy the preview, then enter the assigned hostname in ScarabPay and follow the verification method shown in your account. Do not enable live payments until ScarabPay marks the project as verified/live.
