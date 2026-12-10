# NEXORA

**Global Digital Products & Services**

Your Digital World. One Marketplace.

NEXORA is the working project name for a global digital marketplace covering digital products, creative services, and AI solutions.

## Current engineering foundation

This repository was selected as a separate backend starting point for NEXORA. It currently contains a minimal FastAPI/Vercel example; it is **not yet a complete marketplace**.

Development is taking place on `feature/nexora-store-foundation`. The `main` branch has not been changed.

## Planned backend capabilities

- Product catalogue and supplier integration
- Internal order lifecycle and idempotency protection
- Customer payment status tracking; customer payment gateway remains unconfigured
- A server-side ScarabPay supplier adapter
- Order fulfilment, audit logs, and operational error handling

ScarabPay is a supplier integration, not customer payment collection. Live purchases must remain disabled until customer payment is independently confirmed and supplier account readiness is verified.

## Local development

Use the repository's configured Vercel/Python workflow to run the FastAPI application locally.
