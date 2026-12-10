# NEXORA

**Global Digital Products & Services**  
*Your Digital World. One Marketplace.*

NEXORA is a bilingual Arabic/English storefront and commerce backend for digital products, creative services and AI solutions.

## Implemented foundation

- Responsive storefront with language switching, category filters, search and cart.
- Public catalogue API and server-side price calculation.
- Guest order creation with unique references and idempotency protection.
- Multi-currency product catalogue; each order must use one currency.
- Admin-protected product creation, order review, manual payment confirmation, delivery recording and audit log.
- ScarabPay supplier account and catalogue read-only connectivity using server-side Bearer credentials.
- Supplier purchasing is deliberately disabled. ScarabPay is a supplier, not the customer payment gateway.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
uvicorn main:app --reload --env-file .env
```

Open http://127.0.0.1:8000. The admin workspace is at /admin. API documentation: /api/docs.

Set a strong NEXORA_ADMIN_API_KEY before using the /admin workspace or protected API routes. The admin key is entered at connection time and held only in page memory; send it in the X-Admin-Key header. Never commit real credentials or embed them in the storefront.

Run the automated tests with `pip install -e .[dev]` followed by `pytest`.

## Production requirements

The default SQLite database is for local evaluation only. Serverless filesystems are ephemeral; production requires managed persistent PostgreSQL and migrations before accepting real orders. No customer payment gateway is configured. Payment confirmation is currently a manual admin action and must only be used after independently verifying receipt of funds.

ScarabPay currently supports read-only GET /me and GET /products calls based on the supplied Postman collection. The exact create-order payload, callback/signature contract, live account readiness and fulfilment semantics must be verified before enabling supplier purchases. No supplier order is placed automatically.

Before launch: connect persistent PostgreSQL, add authentication and role management, configure a customer payment provider, verify supplier order contracts, implement signed webhook verification, add rate limiting and email notifications, and run deployment/security tests.
