# Data model and API contracts

This document proposes logical entities and HTTP contracts. Adapt field types, paths, authentication, and provider-specific details to the implementation you choose. The examples are not provider API documentation.

## 1. Data-model conventions

- Use UUIDs or another non-guessable primary key for internal records.
- Include `tenant_id` on every business-owned record and scope every query by it.
- Store timestamps in UTC; keep the business timezone on the tenant for display and scheduled reports.
- Store money in integer pesewas, with an ISO currency code such as `GHS`.
- Store phone numbers in normalized international format where available.
- Keep provider IDs in dedicated columns with unique constraints where possible.
- Use `created_at`, `updated_at`, and status fields consistently.
- Do not delete financial records silently. Use void/correction records and an audit trail.

## 2. Core entities

| Entity | Purpose | Important fields |
|---|---|---|
| `tenants` | Business account and settings | `id`, `name`, `currency`, `timezone`, `status`, `whatsapp_phone_number_id` |
| `users` | Owner and later staff identities | `id`, `tenant_id`, `phone`, `role`, `status` |
| `conversations` | Customer/owner message thread state | `id`, `tenant_id`, `external_contact_id`, `automation_status`, `handoff_started_at` |
| `messages` | Inbound/outbound message metadata | `id`, `tenant_id`, `conversation_id`, `provider_message_id`, `direction`, `type`, `status`, `received_at` |
| `transaction_drafts` | AI/user-proposed sale or expense pending confirmation | `id`, `tenant_id`, `source_message_id`, `draft_type`, `payload_json`, `status`, `expires_at`, `confirmed_by` |
| `orders` | Confirmed customer sale/order | `id`, `tenant_id`, `conversation_id`, `customer_label`, `currency`, `total_minor`, `paid_minor`, `status`, `confirmed_at` |
| `order_items` | Order line items | `id`, `tenant_id`, `order_id`, `description`, `quantity`, `unit_price_minor`, `line_total_minor` |
| `expenses` | Confirmed business expenses | `id`, `tenant_id`, `description`, `amount_minor`, `currency`, `category`, `occurred_at`, `status` |
| `payments` | Payment attempt/confirmed payment | `id`, `tenant_id`, `order_id`, `provider`, `provider_reference`, `amount_minor`, `currency`, `status`, `verified_at` |
| `catalogue_items` | Approved source for customer-facing answers | `id`, `tenant_id`, `name`, `description`, `price_minor`, `currency`, `availability`, `active` |
| `consents` | Purpose-specific consent records | `id`, `tenant_id`, `subject_ref`, `purpose`, `status`, `source`, `recorded_at`, `withdrawn_at` |
| `audit_events` | Append-only important actions | `id`, `tenant_id`, `actor_type`, `actor_id`, `event_type`, `entity_type`, `entity_id`, `metadata_json`, `created_at` |
| `webhook_events` | Deduplication and processing status | `id`, `provider`, `provider_event_id`, `tenant_id`, `received_at`, `processing_status`, `payload_hash` |

## 3. Constraints and invariants

- Unique: `(provider, provider_event_id)` on `webhook_events`.
- Unique: `(tenant_id, provider_message_id)` on `messages` when provider IDs are available.
- A confirmed order must have a non-negative total and currency.
- `paid_minor` cannot exceed `total_minor` unless explicit overpayment handling exists.
- Sum of order item line totals should equal order total, or any discrepancy must be represented as an explicit discount/adjustment.
- A payment marked `succeeded` must include a verified provider event or verified provider query result.
- A transaction draft must not count in summaries before confirmation.
- Corrections must produce an audit event with actor, time, and reason where practical.
- Every lookup by record ID must include tenant authorization, not just possession of the ID.

## 4. Suggested internal endpoints

### Webhooks

`POST /webhooks/whatsapp`

- Verify provider signature.
- Validate payload shape and phone-number routing.
- Deduplicate and persist/enqueue the event.
- Return quickly after durable receipt.

`POST /webhooks/payments/{provider}`

- Verify provider signature using the provider's official method.
- Deduplicate by provider event ID.
- Persist/enqueue before returning success.
- Do not trust browser redirects as payment confirmation.

### Owner-facing workflow API

These endpoints may be internal service contracts even if the owner interface is WhatsApp only.

`POST /v1/transaction-drafts`

Request:
```json
{
  "source_message_id": "uuid",
  "draft_type": "sale",
  "transcript": "Sold two blue dresses to Ama, she paid 300 MoMo, owes 100",
  "locale": "en-GH"
}
```

Response:
```json
{
  "id": "uuid",
  "status": "awaiting_owner_confirmation",
  "draft": {
    "customer_label": "Ama",
    "currency": "GHS",
    "items": [
      {"description": "blue dress", "quantity": "2", "unit_price_minor": null}
    ],
    "total_minor": null,
    "paid_minor": 30000,
    "balance_minor": 10000,
    "payment_method_reported": "momo",
    "needs_clarification": ["total_or_unit_price"]
  }
}
```

The values above illustrate shape only. The extraction must not fabricate a total or item price if the source does not state it.

`POST /v1/transaction-drafts/{draft_id}/confirm`

Request:
```json
{
  "owner_user_id": "uuid",
  "confirmed_payload": {
    "customer_label": "Ama",
    "currency": "GHS",
    "items": [
      {"description": "blue dress", "quantity": "2", "unit_price_minor": 20000}
    ],
    "total_minor": 40000,
    "paid_minor": 30000
  }
}
```

Response:
```json
{
  "draft_id": "uuid",
  "status": "confirmed",
  "order_id": "uuid",
  "balance_minor": 10000
}
```

`POST /v1/transaction-drafts/{draft_id}/cancel`

`GET /v1/ledger/summary?from=2026-12-01&to=2026-12-31`

Response should include currency and date range with totals derived from confirmed records only.

`GET /v1/orders?status=partially_paid`

`POST /v1/orders/{order_id}/payment-links`

Request:
```json
{
  "provider": "configured-provider",
  "amount_minor": 10000,
  "currency": "GHS",
  "return_url": "https://example.invalid/payment-return"
}
```

Response:
```json
{
  "payment_id": "uuid",
  "provider_reference": "provider-reference",
  "checkout_url": "https://provider.example/checkout/...",
  "expires_at": "2026-12-31T14:00:00Z",
  "status": "pending"
}
```

`POST /v1/conversations/{conversation_id}/handoff`

`POST /v1/conversations/{conversation_id}/resume-automation`

## 5. Event contracts

Normalize provider-specific event shapes into internal events such as:

- `message.received`
- `media.received`
- `transaction.draft.created`
- `transaction.draft.confirmed`
- `transaction.draft.cancelled`
- `order.payment_link.created`
- `payment.succeeded`
- `payment.failed`
- `conversation.handoff.started`
- `conversation.handoff.ended`
- `daily_summary.requested`

Each event should carry `event_id`, `tenant_id`, `occurred_at`, `correlation_id`, and a versioned payload. Avoid placing full message text or unnecessary personal data in general event metadata.

## 6. Payment status model

Suggested normalized states:

```text
created -> pending -> succeeded
                   -> failed
                   -> expired
succeeded -> refunded (only through verified refund process)
```

Keep the provider's raw status in provider-specific metadata only when needed. Use a documented mapping to the normalized state. Verify amount, currency, order reference, and tenant association before changing the order balance.

## 7. API security requirements

- Authenticate owner endpoints and authorize the user's tenant for every read/write.
- Validate webhook signatures before processing.
- Rate-limit owner APIs and webhook error responses.
- Apply request-size and media-size limits.
- Use idempotency keys for actions that could create duplicate payment links or records.
- Return generic errors externally; keep diagnostic detail in redacted internal logs.
- Version schemas and provide explicit migration strategy before changing stored payload shapes.
