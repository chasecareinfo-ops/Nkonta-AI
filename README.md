# Ghana WhatsApp sales and cashbook assistant — development docs

This folder contains planning documents for building a WhatsApp-native assistant that helps small Ghanaian businesses turn voice notes and customer chats into confirmed orders, payment records, receipts, and daily summaries. These are **build specifications and checklists only**; they are not a finished application or source code.

## Recommended reading order

1. [Product requirements](01-product-requirements.md) — users, scope, product behavior, and acceptance criteria.
2. [System architecture](02-system-architecture.md) — components, boundaries, events, and failure behavior.
3. [Data model and API contracts](03-data-model-and-api.md) — proposed PostgreSQL entities and internal endpoint contracts.
4. [Workflows and AI contracts](04-workflows-and-ai-contracts.md) — detailed user journeys, structured extraction, and AI guardrails.
5. [Security, privacy, and launch checklist](05-security-privacy-and-launch.md) — privacy controls, threat checklist, and launch gates.
6. [Build and test plan](06-build-and-test-plan.md) — phased implementation, backlog, testing, and definition of done.

The original strategy and market rationale are in [the structured strategy document](/home/ubuntu/ghana-ai-assistant-structured.md).

## Product decision for the first release

Start with a **single-vendor pilot** and a narrow set of workflows:

- Owner sends a voice note or text describing a sale, expense, or payment.
- Assistant extracts a draft record and asks the owner to confirm or correct it.
- Owner can view a simple ledger and unpaid balances through WhatsApp commands.
- Owner can create a payment link through a configured payment provider.
- Owner receives an end-of-day summary.
- Customer-facing answers use the vendor's approved catalogue and route uncertain cases to a human.

Do not initially attempt to build a general-purpose chatbot, automatically negotiate with customers, make lending decisions, or send marketing messages without recorded consent.

## Assumptions to validate before implementation

These documents make practical starting assumptions, not product commitments:

- The first release serves one business per connected WhatsApp business number. Multi-staff roles can follow after the pilot.
- The business owner is the primary user and confirms every AI-extracted transaction before it is saved.
- The service supports English first. Twi voice input is an opt-in pilot capability whose quality must be measured with real users before expansion to other languages.
- Payment links are generated through a provider integration. Payment status is updated only from verified server-side provider events, not from screenshots or user claims.
- The initial ledger is an operational sales and expense record, not an accounting, tax, inventory valuation, or financial-advice system.
- Pricing, WhatsApp policy, provider fees, data-protection requirements, and language-model terms must be rechecked before launch; the strategy source is dated December 2026.

## How to use these documents

Treat each item labeled **Decision needed** as a question for the product owner. Replace proposed endpoint paths, field names, retention periods, and service-level targets with choices that match your hosting provider and legal review. Keep the MVP small until pilot users confirm that the core workflow saves time and that they will pay for it.
