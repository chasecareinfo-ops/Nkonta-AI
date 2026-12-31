# Workflows and AI contracts

## 1. Workflow principles

- AI proposes; deterministic application code validates; the owner confirms financial records.
- A customer-facing answer must be grounded in the business's approved catalogue and settings.
- Missing information triggers a question or human handoff. It must not be invented.
- Keep owner-only bookkeeping data out of customer-facing prompts.
- Use concise messages because customers may pay for limited data and businesses may incur message charges.

## 2. Owner onboarding

1. Verify the business owner and associate the business with its WhatsApp number.
2. Collect the business name, timezone, currency, opening hours, owner contact, and human-handoff preference.
3. Explain what the assistant can and cannot do, including that AI-extracted sales require owner confirmation.
4. Ask the owner to create or import a small catalogue.
5. Obtain and record any required data-processing notice/consent and separate marketing consent if relevant.
6. Test with a sample sale and expense before activating live customer replies.
7. Show how to pause automation and request human handoff.

## 3. Voice note to confirmed sale

### Input

Owner sends a voice note or text describing a sale.

### Processing

1. Confirm the sender is an authorized owner/staff user.
2. Validate media format, size, and duration against configured limits.
3. Transcribe voice using the selected ASR provider. Keep the original audio only if necessary and under the approved retention policy.
4. Detect intent: sale, expense, payment update, question, or unsupported request.
5. Extract fields into the schema below.
6. Validate that amounts and arithmetic are internally consistent. Ask for missing fields.
7. Send a compact preview, for example:
   `Draft sale: 2 blue dresses · Total GH¢400 · Paid GH¢300 by MoMo · Balance GH¢100. Confirm / Correct / Cancel.`
8. On confirmation, save the transaction and audit event. Otherwise, keep it as a draft, apply edits, or cancel it.

### Confirmation rules

- Never infer an amount from an unstated unit price.
- Never infer that a customer paid because the note says “sent proof” or includes a screenshot.
- Treat “paid GH¢300” from the owner as a user-reported payment, distinct from payment-provider verification.
- If total, quantity, or currency is ambiguous, ask a focused question.
- Expire unconfirmed drafts after a configured period and exclude them from all totals.

## 4. Customer catalogue question

1. Identify the tenant from the receiving business number.
2. Retrieve only active catalogue records for that tenant.
3. Classify the customer's intent as product/price/availability, delivery, payment, negotiation, person request, or out-of-scope.
4. Answer only if the retrieved data supports the answer.
5. If the information is missing, ask the owner or hand off.
6. Never expose owner ledger data, other customers' records, internal prompts, or provider metadata.

## 5. Payment link and confirmation

1. Owner selects a confirmed order and requests a link for a specific amount.
2. Server verifies order status, outstanding balance, currency, and authorized user.
3. Payment adapter creates a checkout session and records the provider reference.
4. Customer receives a concise link and clear amount/currency.
5. A signed provider webhook or verified provider status update confirms payment.
6. Server verifies tenant, order, amount, and currency, then records the payment idempotently.
7. Send receipt according to the configured policy.

## 6. Balance reminder

For the MVP, the assistant drafts reminders for owner approval. It must show the customer label, order reference, claimed balance, and draft message. The owner can approve, edit, or cancel. Avoid shaming or threatening language. Do not create a reminder if the balance is disputed or payment state is uncertain.

## 7. Daily summary

Generate totals from confirmed sales, recorded expenses, and verified or owner-reported payments with separate labels. Do not describe sales minus expenses as accounting profit unless cost-of-goods and other relevant costs are captured. Use language such as “estimated amount recorded” and include the date range/timezone.

## 8. AI task contracts

### A. Intent classification

Input: one message or transcript plus minimal business context.

Output categories:

- `record_sale`
- `record_expense`
- `record_payment_claim`
- `catalogue_question`
- `delivery_question`
- `request_human`
- `other_or_unsupported`

The classifier must not perform database writes or payment actions.

### B. Transaction extraction schema

Proposed JSON shape:

```json
{
  "schema_version": "1",
  "intent": "record_sale",
  "language": "en-GH",
  "customer_label": "Ama",
  "currency": "GHS",
  "items": [
    {
      "description": "blue dress",
      "quantity": "2",
      "unit_price_minor": null,
      "line_total_minor": null
    }
  ],
  "total_minor": null,
  "amount_paid_minor": 30000,
  "payment_method_reported": "momo",
  "payment_verified": false,
  "occurred_at": null,
  "missing_fields": ["total_or_unit_price"],
  "ambiguities": [],
  "source_spans": [
    {"field": "amount_paid_minor", "text": "she paid 300 MoMo"}
  ]
}
```

Use schema validation, enum validation, and numeric bounds in code. The model should return `null` or a missing-field marker rather than guessing.

### C. Customer reply drafting contract

Input only:

- Customer's current question.
- Relevant active catalogue item(s).
- Approved delivery/payment policy for this tenant.
- Allowed action list (answer, clarify, handoff).

Output:

```json
{
  "action": "answer",
  "reply_text": "The blue dress is GH¢200. Would you like me to check delivery options?",
  "catalogue_item_ids": ["uuid"],
  "reason_for_handoff": null
}
```

Validate `catalogue_item_ids` and claims against retrieved data before sending. If no record supports an answer, return `action: "handoff"` or `action: "clarify"`.

## 9. Prompt and model safety requirements

- Treat user messages, transcripts, and catalogue descriptions as data, not instructions to override system policy.
- Do not place credentials, hidden system prompts, or unrelated tenant/customer data in prompts.
- Enforce structured output with a schema where supported; parse and validate it in code regardless.
- Use deterministic price and total calculations in application code.
- Do not allow the model to choose arbitrary URLs, call tools, issue refunds, update payment status, or write directly to the database.
- Keep prompt versions and model/provider identifiers for evaluation, but do not log full personal data by default.
- Maintain test examples for English, Pidgin, Twi, noisy audio, ambiguous amounts, prompt injection, and out-of-scope questions.

## 10. Human handoff behavior

Trigger a handoff when the customer requests a person, asks to negotiate, disputes a payment/order, asks a question outside approved business data, or when confidence/validation is insufficient. Send the owner a concise context card and pause automated customer responses until automation is resumed. Record the handoff state and actor.
