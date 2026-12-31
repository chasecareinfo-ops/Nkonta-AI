# Build and test plan

## 1. Delivery approach

Build in small increments. Validate the business workflow with real vendors before adding broad automation. Keep the first pilot small enough for manual review and support. Do not start with every language, every payment provider, or a full dashboard.

## 2. Suggested phases and exit gates

### Phase 0 — Discovery and product decisions

**Work**

- Interview 10–15 vendors and map how they currently record orders, balances, expenses, and delivery details.
- Review real chat examples only with explicit permission and remove identifying data from research notes.
- Measure voice-note frequency, common transaction formats, languages, and ambiguous cases.
- Confirm WhatsApp number ownership, integration route, payment provider, target pricing, and pilot support capacity.
- Agree the exact retention, consent, and human handoff rules.

**Exit gate**

- At least five vendors can walk through the proposed workflow and agree it addresses a recurring problem.
- The MVP scope and unresolved decisions are documented.

### Phase 1 — Core ledger and text-first concierge

**Work**

- Create tenant, owner, catalogue, conversation, draft, order, expense, and audit data models.
- Implement owner authentication and tenant authorization.
- Implement text-to-draft extraction with schema validation.
- Build confirmation, correction, and cancellation states.
- Implement deterministic summaries from confirmed records.
- Test through a controlled internal channel before connecting live customers.

**Exit gate**

- No unconfirmed draft affects ledger totals.
- Tenant-isolation, arithmetic, idempotency, and correction tests pass.

### Phase 2 — WhatsApp integration and human handoff

**Work**

- Configure provider webhook verification and inbound event deduplication.
- Add outbound adapter and concise confirmation messages.
- Add conversation state, owner notification, pause/resume, and human takeover.
- Add rate limits, message logging/redaction, metrics, and operational alerts.

**Exit gate**

- Provider retries do not create duplicate records or duplicate unintended replies.
- Handoff reliably pauses automation and can be resumed by an authorized owner.

### Phase 3 — Voice-note transcription pilot

**Work**

- Add audio validation, private media handling, ASR adapter, and transcript flow.
- Evaluate candidate ASR providers on consented samples from pilot vendors.
- Use short text confirmation to make critical fields visible before saving.
- Track correction and extraction error rates by language and environment.

**Exit gate**

- Pilot users can correct extraction errors without losing the source draft.
- The team has agreed acceptable error thresholds and a text-entry fallback.

### Phase 4 — Payments and receipts

**Work**

- Integrate one payment provider first.
- Create payment links for confirmed orders and outstanding balances.
- Verify signed webhooks and reconcile amount, currency, order, and tenant.
- Implement idempotent payment processing and receipt delivery.
- Document payment mismatch and refund support procedures.

**Exit gate**

- Invalid signatures are rejected; repeated events do not duplicate payment records.
- Payment state changes only from a verified provider event/status.

### Phase 5 — Limited pilot and paid validation

**Work**

- Onboard five pilot shops, with training and an operational fallback.
- Review failed/ambiguous drafts daily during pilot, with access limited to authorized staff.
- Collect usability feedback and track activation, capture completion, corrections, retained use, and time saved.
- Test the intended price with real payment, not only survey intent.

**Exit gate**

- At least five of 10 pilot vendors pay, or the team revises the value proposition/pricing before expanding.
- Security, privacy, backup, support, and current provider-policy launch checks are complete.

## 3. Backlog by epic

| Priority | Epic | Minimum deliverable |
|---|---|---|
| P0 | Tenant setup | Create business and owner; associate verified messaging number; store timezone and currency |
| P0 | Inbound event handling | Verify webhook, deduplicate, queue, and record inbound message metadata |
| P0 | Text transaction capture | Draft extraction, validation, confirmation/correction/cancel flow |
| P0 | Ledger | Confirmed sales/expenses, balances, audit trail, date summaries |
| P0 | Human handoff | Pause/resume automation and notify owner |
| P0 | Security baseline | Authentication, tenant isolation, secrets, redaction, backups |
| P1 | Voice note capture | Audio limits, transcription adapter, text confirmation, fallback |
| P1 | Catalogue answers | Tenant-scoped retrieval, price/availability reply, safe handoff |
| P1 | Payment links | One provider, link creation, signed webhook, reconciliation, receipt |
| P1 | Owner digest | On-demand daily totals and unpaid balance summary |
| P2 | Scheduled digest | Timezone-aware scheduled delivery after policy review |
| P2 | Staff roles | Additional roles and permission levels based on pilot feedback |
| P2 | Additional languages | Add after measured speech quality and user validation |
| P2 | Multiple providers | Add only when provider resilience or customer demand justifies it |

## 4. Test plan

### Unit tests

- Money calculations in pesewas, including partial payments and rounding.
- Order item total, balance, expense, and summary calculations.
- Draft state transitions and expiration.
- Catalogue retrieval filtering by tenant, active status, and currency.
- Provider status normalization.
- Consent checks and marketing suppression behavior.

### Integration tests

- WhatsApp webhook signature validation, retries, duplicates, and malformed input.
- Queue retry and dead-letter behavior.
- ASR adapter timeout, invalid media, unsupported language, and provider error.
- LLM structured output success, malformed output, missing fields, and prompt-injection examples.
- Payment provider link creation, webhook signature, duplicate event, amount mismatch, wrong currency, and unknown order.
- Outbound send failure and retry policy.

### End-to-end tests

1. Owner records a sale by text, corrects one field, confirms, and retrieves the daily summary.
2. Owner sends a voice note, reviews transcript/extraction, corrects a quantity, and confirms.
3. Owner records an expense and verifies it affects the correct report total.
4. Customer asks for a listed item price and gets a catalogue-grounded answer.
5. Customer asks for an unlisted discount and receives a handoff instead of an invented offer.
6. Owner creates a payment link; a verified event updates payment status and triggers the receipt.
7. A screenshot or customer claim does not change verified payment status.
8. Owner requests a human; automated replies pause until resumed.
9. A user from tenant A cannot retrieve a record belonging to tenant B.

### AI evaluation set

Create a versioned set of anonymized or synthetic examples covering:

- English, Pidgin, and Twi where supported.
- Different date, amount, and quantity formats.
- Partial payment and outstanding balance.
- Multiple items in one order.
- Ambiguous or missing totals.
- ASR noise, code-switching, product names, and phone numbers.
- Unclear distinction between sale, expense, and payment claim.
- Prompt injection and requests for private ledger information.

Track field-level exactness for quantities and money, missing-field detection, hallucinated-field rate, and human correction rate. Do not use one overall accuracy score as the sole release criterion.

## 5. Non-functional targets to set before pilot

These are targets for the team to choose, not asserted service guarantees:

- Maximum processing time for text events and voice-note events.
- Availability target and support hours during the pilot.
- Maximum supported audio duration and file size.
- Queue delay threshold that triggers an alert.
- Data recovery point and recovery time targets.
- Monthly spend cap per provider and per tenant.
- Retention periods for media, transcripts, messages, and logs.
- Maximum acceptable field-level error rates for amounts, quantities, and payment status.

## 6. Release checklist

### Product

- [ ] MVP acceptance criteria in the product requirements are met.
- [ ] Owner can correct and cancel drafts.
- [ ] Human handoff and automation pause/resume work.
- [ ] Catalogue-based responses do not invent price or availability.

### Engineering and security

- [ ] Webhook verification, deduplication, and idempotency tested.
- [ ] Tenant-isolation tests pass.
- [ ] Secrets are outside source control and logs are redacted.
- [ ] Backups run and a restore has been tested.
- [ ] Alerts, retry limits, dead-letter review, and rollback steps are documented.

### Payments

- [ ] Provider test transactions and webhook verification pass.
- [ ] Amount, currency, order, and tenant are validated.
- [ ] Customer claims/screenshots cannot confirm payments.
- [ ] Reconciliation and support process are documented.

### Privacy and policy

- [ ] Current WhatsApp policy and message rules reviewed for the exact workflow.
- [ ] Privacy notice, consent flows, retention, deletion, and rights-request process reviewed.
- [ ] Data-protection registration/obligations confirmed with the relevant authority/adviser.
- [ ] Processor terms and data-training settings checked for every AI provider.

### Pilot operations

- [ ] Pilot shops trained and know how to use manual fallback.
- [ ] Support owner and escalation channel assigned.
- [ ] Success metrics and review cadence agreed.
- [ ] Pilot feedback and incidents have a documented capture method.
- [ ] Price is tested with an actual paid plan or prepaid pass.
