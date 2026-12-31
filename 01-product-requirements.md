# Product requirements

## 1. Product summary

Build a WhatsApp assistant for small Ghanaian businesses that turns owner-provided messages and voice notes into confirmed sales, expenses, payment records, and customer receipts. The assistant should reduce missed orders and forgotten balances without acting as an unrestricted chatbot.

**Working product name:** ShopLedger WA (placeholder; choose a name after user research).

**Primary user:** Owner/operator of a small retail or service business who manages customers through WhatsApp and currently tracks transactions manually or across chats and notebooks.

**Product promise:** “Send a voice note or message; confirm a clean record and keep your orders, payments, and balances together.”

## 2. Problem and intended outcome

Owners receive orders, payment claims, delivery questions, and bookkeeping details in unstructured chats. Important information is easy to miss, and end-of-day totals take time to assemble.

The first release should make it faster to:

- Record a sale or expense from a short text or voice note.
- Review and correct extracted details before saving.
- Check today's activity and outstanding balances.
- Send a customer a receipt or payment link.
- Answer repetitive product questions from the owner's approved catalogue.

## 3. Goals and non-goals

### Goals

- Make transaction capture usable entirely through WhatsApp for the owner.
- Require owner confirmation before committing AI-extracted transaction details.
- Keep business records separated by tenant/business.
- Provide reliable payment-state updates from provider webhooks.
- Give the owner an understandable daily summary.
- Support human takeover for uncertain customer conversations.

### Non-goals for the MVP

- General-purpose or open-domain AI chat.
- Autonomous price negotiation, discount approval, or refund decisions.
- Automated credit scoring, lending eligibility, or account blocking.
- Full double-entry accounting, tax preparation, or statutory reporting.
- Automatic MoMo recurring billing.
- Multi-country payments, multi-currency accounting, or multiple payment providers at launch.
- Full inventory management, point-of-sale hardware, or staff payroll.
- Customer marketing campaigns. Any later marketing feature needs a separate consent and policy design.

## 4. Users and roles

| Role | Needs | Permissions in MVP |
|---|---|---|
| Owner | Capture transactions, manage catalogue, review balances and summaries | All business settings and records |
| Authorized staff (later phase) | Record sales and payments without accessing sensitive settings | Not included in MVP unless pilot demands it |
| Customer | Ask about catalogue items, receive order details, receipts, and payment links | No access to ledger or other customers' records |
| Support operator | Resolve technical issues and assist with human handoff | Narrow, logged access under a support process |

## 5. MVP user stories

### Transaction capture

- As an owner, I can send a text describing a sale and receive a draft record to confirm.
- As an owner, I can send a voice note and receive the recognized details as a draft.
- As an owner, I can correct quantity, amount, customer, payment status, or item before saving.
- As an owner, I can cancel a draft without it entering the ledger.
- As an owner, I can record an expense using a similar confirmation flow.

### Orders and catalogue replies

- As an owner, I can maintain a small catalogue with item name, price, availability, and optional description.
- As a customer, I can ask about an item and get an answer based only on the owner's current catalogue.
- As an owner, I can approve a drafted reply or take over a conversation.
- As a customer, I can ask to speak to a person and get a clear handoff.

### Payments and receipts

- As an owner, I can request a payment link for an order.
- As an owner, I can see payment status based on a verified payment-provider event.
- As a customer, I can receive an order summary and receipt after the owner confirms the transaction or the provider confirms payment.
- The assistant must not treat an uploaded screenshot or text assertion as proof of payment.

### Ledger and summary

- As an owner, I can ask for today's sales, expenses, and recorded profit estimate.
- As an owner, I can ask who has an outstanding balance and see the amount and due date, if known.
- As an owner, I can request a date-range summary.
- As an owner, I can correct or void a record while preserving an audit trail.

## 6. Functional requirements

### FR-1: Tenant and number onboarding

- A business must be created and associated with a verified WhatsApp business number before handling live traffic.
- Store the business display name, timezone, currency (GHS for pilot), approved business hours, owner phone, and status.
- Validate inbound webhook signatures and map each inbound business number to exactly one tenant.

### FR-2: Message handling

- Handle supported text messages, voice notes, images only where explicitly enabled, and interactive replies supported by the selected WhatsApp integration.
- Deduplicate inbound webhook events using the provider message/event identifier.
- Acknowledge receipt with a short status message when processing takes longer than the immediate response window.
- Never expose one business's records to another business.

### FR-3: Structured transaction extraction

- Extract transaction intent, customer name or identifier, line items, quantities, unit prices, total, payment method, amount paid, balance, transaction date, and confidence/uncertainty markers where available.
- Preserve the original message or audio reference only according to the retention policy.
- Validate arithmetic and required fields in application logic, not only in the language model.
- Present a draft summary and require explicit confirmation before saving.

### FR-4: Order and ledger records

- Store orders, line items, expenses, payments, and adjustments as distinct records.
- Keep a status and audit history for corrections and voids.
- Distinguish user-reported payment from provider-verified payment.
- Calculate summaries from stored records using deterministic code.

### FR-5: Catalogue-based responses

- Generate customer-facing answers only from approved catalogue and business settings.
- If an answer is absent, stale, ambiguous, or asks for negotiation, do not invent an answer. Ask the owner or hand off.
- Allow the owner to pause automation for a conversation.

### FR-6: Payment links

- Create a provider checkout/payment link for a known order amount and currency.
- Store provider reference and link expiry where returned.
- Verify provider webhooks using the provider's documented signature method.
- Make payment-event processing idempotent.
- Do not mark a payment as confirmed based only on a link click or a customer message.

### FR-7: Receipts and reminders

- Send a receipt after the relevant transaction/payment conditions are met.
- Allow the owner to request a draft balance reminder.
- Do not automatically send a reminder until the owner approves it in the MVP.
- Record consent and message purpose before any later marketing feature.

### FR-8: End-of-day digest

- Provide an owner-requested daily digest first; scheduled delivery can be enabled after timezone and WhatsApp messaging policy are verified.
- Include recorded sales, expenses, estimated gross profit, top item if line-item data supports it, unpaid balances, and pending deliveries.
- State that figures reflect entered records and may be incomplete.

### FR-9: Human handoff

- Recognize explicit requests for a person and configured escalation phrases.
- Pause automated replies to the customer thread during handoff until the owner resumes automation.
- Notify the owner with the conversation context needed to respond.
- Record handoff start/end and the user or operator who resumed automation.

## 7. Acceptance criteria for MVP

1. A new inbound event is processed once even if the messaging provider retries it.
2. An owner can create, review, correct, confirm, and cancel a draft sale using text messages.
3. The owner can confirm a voice-note transaction only after seeing its extracted fields in text.
4. No unconfirmed draft appears in sales totals or outstanding balances.
5. Amounts, totals, and balances are stored in integer minor units (pesewas) or an equivalent exact decimal representation; floating-point arithmetic is not used for money.
6. A provider webhook can update a payment exactly once, and an invalid signature is rejected.
7. Customer responses do not invent catalogue prices or availability; missing information triggers a handoff or a clarification question.
8. Tenant-isolation tests demonstrate that a user cannot read or modify another business's records.
9. An owner can retrieve a date-filtered summary whose totals match the underlying confirmed records.
10. A user can request human help, after which automated responses pause for that thread.

## 8. Success measures

Measure pilot behavior before optimizing for scale:

- Activation: share of onboarded shops that record at least one confirmed transaction in the first week.
- Weekly active shops: shops with at least one owner-initiated workflow in a week.
- Capture completion: confirmed records divided by transaction drafts started.
- Correction rate: confirmed drafts with one or more owner corrections.
- Extraction error rate: sampled confirmed records requiring later repair.
- Time saved: owner-reported bookkeeping time before versus during pilot.
- Payment-link completion: paid links divided by links created, reported separately by provider/method.
- Retention: shops still using the product after 4 and 8 weeks.
- Willingness to pay: number of pilot shops that pay the intended price from their own funds.

## 9. Product decisions still open

- Which WhatsApp access route/provider will be used, and who owns the phone number?
- Should customer messages be automated in the first pilot or owner-approved only?
- Which ASR provider and languages meet an agreed accuracy threshold on actual vendor voice notes?
- Which payment provider is selected first?
- What are the exact retention periods for audio, transcripts, messages, and financial records?
- Should the first pilot include scheduled digests or only owner-requested digests?
- What is the refund, correction, and disputed-payment support policy?
