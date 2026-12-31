# Security, privacy, and launch readiness

This is an engineering checklist, not legal advice. The attached strategy document describes Ghana's Data Protection Act, 2012 (Act 843), Meta policy, and late-2026 costs. Confirm the current requirements, provider terms, and fees with authoritative sources and qualified advisers before launch.

## 1. Data inventory

Map every field to purpose, storage location, access roles, processors, and deletion schedule before accepting live customer data.

| Data | Example | Proposed purpose | Controls to define |
|---|---|---|---|
| Business contact | Owner name and phone | Account setup and support | Access, correction, retention |
| Customer contact | Phone number, display name | Order identification and replies | Notice, minimization, deletion/retention |
| Message content | Text and voice-note transcript | Execute requested workflow | Retention, processor handling, redaction |
| Audio/image media | Voice note or optional receipt image | Transcription or user-requested extraction | Private storage, short retention, deletion |
| Sales and expenses | Amount, date, item, payment status | Business ledger and summaries | Integrity, audit trail, export, backup |
| Payment metadata | Provider reference, amount, status | Match provider event to order | Signature verification, least privilege |
| Consent | Purpose, status, timestamp, source | Demonstrate user preference/consent | Immutable history, withdrawal processing |
| Diagnostic data | Errors, timings, provider IDs | Reliability and support | Redaction, access logs, short retention |

## 2. Privacy-by-design controls

- Collect only data needed for the selected workflow.
- Give clear, understandable notice about what is processed, why, which providers receive it, and how a person can request help or exercise rights.
- Separate service communications from direct marketing consent. Record purpose, source, time, and withdrawal.
- Do not use customer or business messages to train shared/external models unless the organization has an explicit lawful basis and appropriate terms; default design is no training use.
- Review data-processing terms and subprocessors for WhatsApp, ASR, LLM, hosting, object storage, and payment providers.
- Provide a process for access, correction, deletion, objection, and human review requests as applicable.
- Define retention periods for original audio, transcripts, chat content, ledger records, webhook payloads, and logs. Delete or anonymize data when the period ends, subject to documented legal/accounting needs.
- Use test data or synthetic examples in development. Do not use live customer data in developer laptops or public/free consumer AI tools.
- Keep production and test environments separate.

## 3. Security controls

### Identity and access

- Require strong authentication for owner and administrative interfaces.
- Use role-based access and least privilege for staff and support operators.
- Review access periodically and revoke promptly when staff leave.
- Restrict production database and secret access to named operators with an operational need.

### Secrets and encryption

- Store API keys, webhook secrets, database credentials, and signing keys in a managed secret store.
- Never commit secrets to source control or place them in prompts/logs.
- Encrypt network traffic and stored backups; use private buckets and short-lived signed media URLs.
- Rotate credentials after suspected exposure and document the rotation procedure.

### Webhooks and input validation

- Verify signatures using the official provider method and constant-time comparison where applicable.
- Enforce request size, type, and rate limits.
- Deduplicate provider events and make all financial state changes idempotent.
- Treat message text, transcripts, filenames, image contents, and model output as untrusted.
- Validate currency, amount bounds, order reference, tenant association, and event timestamp before applying payment updates.

### Tenant isolation

- Require tenant scope on every business-owned query.
- Add automated tests for cross-tenant read/write attempts.
- Consider database row-level security where compatible with the chosen connection model.
- Never use a model-generated tenant ID or customer identity as authorization proof.

### AI controls

- Use paid/API plans whose terms meet the product's data requirements.
- Keep prompts narrow and send only the context necessary for the task.
- Validate structured outputs in application code.
- Prevent model output from directly changing records, sending payment requests, or marking funds as received.
- Log model/provider version and schema-validation result without routine logging of full message contents.
- Define confidence/ambiguity thresholds through evaluation data; below threshold, ask a question or hand off.

## 4. Threat checklist

| Threat | Example | Mitigation |
|---|---|---|
| Prompt injection | Customer tells assistant to expose another customer's order | Treat input as data; retrieve tenant-scoped records; do not expose ledger to customer bot |
| Fake payment evidence | Customer sends screenshot claiming payment | Only verified provider events/status can set verified payment state |
| Replay/duplicate event | Provider retries webhook | Unique event IDs and idempotent processing |
| Cross-tenant access | Guessing another order ID | Tenant authorization on every request; isolation tests |
| Malicious media | Oversized or malformed audio/image | Type/size/duration checks, malware scanning where applicable, isolated processing |
| Credential theft | API token appears in log or repository | Secret manager, redaction, access control, rotation |
| Data over-retention | Voice recordings kept indefinitely | Retention schedule and automated deletion jobs |
| Model hallucination | Invented price or delivery policy | Grounded retrieval, deterministic validation, handoff on missing facts |
| Unauthorized marketing | Promotional message without valid permission | Purpose-specific consent checks and suppression workflow |
| Service abuse | Message flood or repeated media processing | Rate limits, quotas, anomaly monitoring, abuse response |

## 5. Incident response basics

Document named owners and contact paths for:

- Suspected personal-data breach or unintended disclosure.
- Exposed API key or webhook secret.
- Payment mismatch or duplicate payment record.
- WhatsApp/provider account restriction.
- Material AI extraction error affecting multiple businesses.

For each incident: contain access or processing, preserve relevant logs, assess affected data and users, notify internal owners, follow applicable notification obligations, remediate the root cause, and record lessons learned. Define the formal process with legal/security advisers before live launch.

## 6. Operational readiness

- Daily database backups; test restoration before launch and at a defined cadence.
- Monitoring for webhook failures, queue delay, ASR/LLM errors, outbound delivery failure, payment reconciliation mismatch, and unexpected cost spikes.
- Alert thresholds and an owner for each alert.
- Retry limits and dead-letter queue review procedure.
- Provider outage and manual bookkeeping fallback instructions for pilot shops.
- Support process for correcting transactions and handling disputes.
- Cost dashboards by tenant/provider and hard limits on media duration, token use, and outbound messages.
- Change log and rollback path for prompts, schemas, model versions, and payment integrations.

## 7. Pre-launch verification

- Confirm current WhatsApp Business Platform policy and pricing for the exact product workflow and country.
- Confirm each AI, speech, hosting, and payment provider's terms, data location, retention, security, and subprocessors.
- Confirm applicable Data Protection Commission registration and obligations for the specific business model.
- Confirm customer messaging windows, template rules, opt-in requirements, and opt-out handling with current provider documentation.
- Confirm payment provider fees, supported MoMo/card flows, webhook signing, refunds, disputes, and settlement timing.
- Confirm local language support and measure recognition quality on consented sample voice notes in real environments.
- Have a qualified adviser review privacy notices, terms, consent wording, and retention policy before public onboarding.
