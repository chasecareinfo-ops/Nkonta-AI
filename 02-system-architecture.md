# System architecture

## 1. Architecture goals

The system should process WhatsApp events reliably, keep business data isolated, make AI providers replaceable, and use deterministic application logic for money and payment states. The design below is a proposed starting point, not a requirement to use a particular cloud vendor or framework.

## 2. Proposed component map

```mermaid
flowchart LR
  C[Customer / business owner] --> WA[WhatsApp Business Platform]
  WA --> WH[Webhook ingress]
  WH --> Q[Durable queue]
  Q --> ORCH[Conversation and workflow service]
  ORCH --> DB[(PostgreSQL)]
  ORCH --> ASR[Speech-to-text adapter]
  ORCH --> LLM[LLM extraction / response adapter]
  ORCH --> PAY[Payment provider adapter]
  PAY --> P[Paystack or Hubtel]
  P --> PWH[Payment webhook ingress]
  PWH --> Q
  ORCH --> OUT[WhatsApp outbound adapter]
  OUT --> WA
  ORCH --> OBS[Logs, metrics, tracing]
  WH --> OBS
  PWH --> OBS
```

## 3. Components and responsibilities

### Webhook ingress

- Expose the messaging-provider verification endpoint and inbound event endpoint.
- Validate provider signatures and reject malformed or unauthorized requests.
- Persist or enqueue the raw event safely before returning success.
- Deduplicate events using the provider event/message ID.
- Resolve the business tenant from the receiving phone-number ID; never infer tenant from message text.

### Durable queue and workers

- Decouple webhook receipt from slower transcription, AI inference, and outbound delivery.
- Retry transient failures with bounded exponential backoff and jitter.
- Send permanently failing events to a dead-letter queue for review.
- Enforce idempotency at the database operation layer even if the queue delivers an event more than once.
- Apply per-tenant rate limits and global provider concurrency limits.

### Conversation and workflow service

- Own state transitions for drafts, orders, payments, handoffs, and message threads.
- Call AI only for bounded tasks such as transcription, extraction, classification, and catalogue-grounded draft phrasing.
- Validate all model outputs against schemas and business rules.
- Use deterministic code for arithmetic, access control, status changes, and report totals.

### Provider adapters

Keep external integrations behind interfaces so vendors can be swapped without changing core business logic:

- `MessagingAdapter`: send text, interactive actions, templates where permitted, and media acknowledgements.
- `SpeechAdapter`: transcribe audio and return transcript, language guess, provider metadata, and error status.
- `LanguageModelAdapter`: classify intent, extract a structured draft, and draft a catalogue-grounded response.
- `PaymentAdapter`: create a checkout link, verify provider webhook authenticity, normalize payment events, and query payment status if supported.

### PostgreSQL

- Store tenants, users, conversations, inbound/outbound messages, transaction drafts, orders, line items, expenses, payments, catalogue items, consent records, and audit events.
- Use tenant IDs on all business-owned rows and enforce tenant scoping in application code and, if practical for the selected setup, database row-level security.
- Store money as integer pesewas or exact numeric values with currency. Do not use floating-point values.
- Keep provider payloads only as long as needed for idempotency, support, and audit requirements.

### Object storage

Use private object storage only if audio/image retention is required. Use random object keys, encryption at rest, short-lived signed access, access logging, and lifecycle deletion. Avoid storing media by default when a transcription is sufficient.

### Observability

Capture structured logs, metrics, traces, and alerts. Redact message body, phone numbers, tokens, payment secrets, and audio URLs from normal logs. Include correlation IDs for inbound events, queue jobs, and outbound sends.

## 4. Key event flow: voice-note sale

1. WhatsApp sends an inbound webhook event.
2. Ingress validates it, records its provider event ID, maps the receiving number to a tenant, and queues it.
3. A worker downloads the media through the provider's authorized process and checks type, size, and duration limits.
4. The speech adapter transcribes the audio using the configured provider and language path.
5. The extraction adapter converts the transcript into a structured **draft**, not a committed transaction.
6. Application code checks required fields, currency, line-item arithmetic, and allowed values.
7. The system sends a concise text summary with confirm, correct, and cancel options.
8. On confirmation, a database transaction writes the sale and audit event, then marks the draft confirmed.
9. The system sends the owner a confirmation. Any customer receipt or payment link follows the explicit workflow rules.

## 5. Key event flow: payment update

1. The owner requests a link for a known order.
2. The payment adapter creates a checkout session and stores the provider reference, amount, currency, and status.
3. The customer pays through the provider's checkout flow.
4. The provider calls the payment webhook ingress.
5. Ingress verifies the signature and stores the event ID before acknowledging it.
6. A worker normalizes the event and checks the expected order, amount, and currency.
7. An idempotent database transaction records the payment and updates the order balance/status.
8. The system sends the receipt or payment confirmation according to the configured messaging policy.

A customer message, screenshot, or successful browser redirect is not a trusted payment event.

## 6. Suggested state machines

### Transaction draft

```text
received -> transcribing (voice only) -> extracting -> awaiting_owner_confirmation
awaiting_owner_confirmation -> confirmed
awaiting_owner_confirmation -> corrected -> awaiting_owner_confirmation
awaiting_owner_confirmation -> cancelled
awaiting_owner_confirmation -> expired
```

### Order

```text
draft -> confirmed -> awaiting_payment -> partially_paid -> paid
confirmed -> fulfilled
confirmed -> cancelled
paid -> refunded (only after an explicit supported refund process)
```

### Conversation automation

```text
automation_on -> handoff_requested -> owner_handoff_active -> automation_resumed
```

## 7. Reliability and failure behavior

| Failure | Expected behavior |
|---|---|
| Messaging webhook retry | Deduplicate by provider event ID; do not create duplicate records or send repeated replies |
| ASR timeout/unavailable | Keep draft uncommitted; tell owner transcription failed and offer retry or text entry |
| Low-confidence/ambiguous extraction | Ask a focused clarification; do not guess a total, item, or payment state |
| LLM malformed output | Reject schema; retry once if appropriate, then fall back to clarification or human handoff |
| Payment webhook retry | Deduplicate and apply normalized event idempotently |
| Invalid payment webhook signature | Reject and alert; do not update payment state |
| Outbound message failure | Retry only according to provider response and policy; record status and show operational alert when unresolved |
| Database unavailable | Do not acknowledge durable processing unless event is safely queued; alert operations |
| Provider rate limit | Back off with jitter, respect provider retry instructions, and avoid message storms |

## 8. Security boundaries

- Treat every inbound message, attachment, transcript, model response, and payment-provider field as untrusted input.
- Separate customer-facing conversation context from owner-only ledger context.
- Never include unrelated customer records in model prompts.
- Keep model credentials, provider tokens, webhook secrets, and database credentials in a managed secret store.
- Restrict outbound message functions to the conversation/tenant authorized for the event.
- Ensure model output cannot directly call payment, refund, or database mutation tools.

## 9. Deployment choices to make

- Hosting provider, region, managed PostgreSQL choice, and backup plan.
- Queue and worker technology appropriate to expected volume and team skill.
- Secret manager, key rotation cadence, and access review process.
- Whether application/API and worker deployments share a codebase or are separate services.
- Monitoring, incident alert destination, and on-call ownership.
- Whether a business dashboard is needed in the first release; default recommendation is WhatsApp-first plus a minimal internal support console only if operations requires it.
