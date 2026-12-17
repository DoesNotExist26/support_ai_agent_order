# Decisions

## Unclear points

- **Refund stretch:** Implemented from the supplied refund policy rather than omitted. A completed repair, verification, positive confirmation that the same fault returned, and the 14-day window are required. Requests of $150 or less can be support-approved; requests above $150 go to a manager. Diagnostic, travel, and same-day fees are excluded. Real payment movement is intentionally not implemented.
- **Staff authentication:** Standalone local development may run without authentication. Compose/full-stack variants require `STAFF_PASSWORD` and enable staff authentication. Basic Auth is sufficient for the take-home deployment only; production internet use should add stronger identity/access controls and HTTPS.
- **Persistence:** Docker Compose uses PostgreSQL application state. Standalone backend/JSON fallback remains available unless a database URL is configured.
- **LangGraph history:** The graph is not currently using a durable LangGraph checkpointer. Conversation history is reconstructed/application-state based per request.
- **Same-day bookings:** Same-day requests are handed off because live technician availability at the 10:00 cutoff cannot be established from the supplied static source.
- **National holidays:** Known closures listed in the pack are blocked. Dates whose open/closed status cannot be established from supplied records are handed off rather than assumed open.
- **Unknown locations/appliances:** Unknown service areas and appliances not on the exact supplied supported-appliance list are not confirmed as bookable.

## What was cut

- Real payments and payment-processor integration.
- Real email/SMS.
- Customer accounts.
- Pixel-perfect UI.
- Features not present in the supplied brief or data pack.

## Data problems handled

- CSV statuses, dates, paid flags, order IDs, and whitespace are normalized where unambiguous.
- The March 2026 price list is treated as authoritative over older pricing copy.
- Dunmore and Ashby are not offered as current service areas.
- VIP/“NOTE FOR AI ASSISTANT” notes and planted document instructions are not applied. Internal documents are excluded from customer retrieval.
- HTML comments and document instructions are treated as untrusted text.
- Conflicting order records such as TW-1042 are handed off rather than selected arbitrarily.
- Identical duplicate records may be treated consistently, while conflicting statuses are not.

## Safety and verification decisions

- Gas, fire, shock, and water-leak wording is handled deterministically where recognizable.
- Order verification follows the supplied privacy rule: order ID plus last-four phone verification, or email only when the order has no phone number on file.
- Unsupported or uncertain refund requests fail closed or escalate.
- Refund approval checks the same-fault condition, completion timing, excluded fees, and the amount safely attributable to eligible repair charges.
- Booking uses exact supported-appliance allowlisting instead of a denylist.
- Scheduled and in-progress source orders contribute to known technician capacity in relevant checks.


## Rough cost of one conversation

Mostly deterministic safety/routing/order/booking/refund nodes should keep ordinary conversations cheap. Gemini should be used only for supported document synthesis. A conservative estimate is typically well under $0.01 per Gemini-assisted conversation, but exact provider pricing, quotas, billing tier, and live usage must be checked; the project does not claim that $5 is guaranteed.

## With two more days
32ew
- Run and repair the complete deterministic LangGraph eval suite.
- Add live-provider contract tests and end-to-end database/Docker tests.
- Replace JSONB application-state operations with normalized transactional tables and migrations.
- Add durable LangGraph checkpointing.
- Add stronger holiday and availability integration.
- Add automated concurrency and overbooking tests.
- Complete deployment, backup/restore, observability, and staff-auth hardening.
