# One-time purchase and fulfillment

Use the accepted offer's price, deliverable, access and refund rules. A one-time
purchase is not a subscription with an artificial period. The subscription
scaffold and its lifecycle simulation do not implement this flow.

## Bind the purchase

Follow [product checkout](product-checkout.md) for the shared catalog, protected
server endpoint, durable attempt, validation receipt and provider idempotency.
Use a non-recurring price and `mode: "payment"`.

Bind the attempt to a durable local order and its owner before checkout. Set
`client_reference_id` to a stable server-owned reference that resolves that
binding; persist the returned Checkout Session id. Resolve price, currency,
quantity and any existing provider customer on the server. Browser parameters
or an email address alone cannot establish ownership.

If guest purchase is part of the accepted flow, authorize the order through a
private server-managed session or equivalent unguessable, bounded access
mechanism. Keep the secret out of shared artifacts and URLs used for analytics.
An optional collected email is a contact address, not proof of an existing
account. Later account attachment requires verified ownership; do not merge
orders merely because emails match. For an account purchase, reuse normal Auth.

## Apply payment separately from delivery

Use the integration already selected for the product. For
[status through OS](../security/server-integration.md#checkout-and-status-through-os),
refresh the saved Checkout Session on the server. For signed delivery, follow
[webhook security](../security/webhook-and-entitlements.md) for raw-body
verification and the non-mutating test branch. Correlate each read or event to
its saved account, order and checkout attempt. Verify live payment and the
accepted amount and currency, including any configured discount. Apply the
accepted free-order policy to `no_payment_required`. A completed checkout can
still be unpaid.

Record the confirmed paid order and its entitlement or pending delivery in one
local transaction. If the order itself is the durable right, derive access
from it in the product consumer. Deduplicate by order so retries and concurrent
refreshes or events cannot grant access or deliver twice. Return a retryable
failure if the local commit fails. For external delivery, retry the recorded
pending work with a stable operation ID and record the actual result separately.
Keep provider calls and delivery outside the database transaction.

For signed events, correlate the Checkout Session or PaymentIntent ID to the
saved attempt. Use `checkout.session.completed` to check payment status.
`checkout.session.async_payment_succeeded` can confirm the same order later.
Failure, abandonment or expiry cannot grant it. Persist the event with its
payment transition and associated local effect. Handle different events for one
purchase and late events without regressing confirmed state.

For status-based orders, re-read `GET /payments/app/checkout-sessions/{id}`
by the saved server-side ID on a bounded schedule while a paid order can still
affect delivery, access or refund follow-up. Include orders whose buyers never
return. Back off after transient errors. Use the accepted offer and support
follow-up to decide when to stop. The response can remain `paid` with a refund.
`refund.refunded: true` means fully refunded. A positive `refund.amount_refunded`
with `refund.refunded: false` is a partial refund. Record the current amount
in minor units. A null refund or failed read leaves prior refund facts in place.

Check refund facts before granting or queuing work, including on the first
confirmed payment read. Commit refund facts and permitted access changes
together. For concurrent reads of an order, serialize refreshes or discard a
response if local state advanced while it was in flight, then read again.
Older snapshots cannot undo a confirmed refund or restore access.

Apply the accepted product policy to the remaining rights and delivery work.
Preserve the record of anything already delivered. If the policy calls for
manual handling or leaves the access decision open, keep existing rights and
route the refund for handling. A refund never grants access. The product records
refunds through its integration. See
[Seller of record, payouts and refunds](../../SKILL.md#seller-of-record-payouts-and-refunds)
for who issues them.

The real product consumer authorizes from this durable order/right. Protect
downloads, background jobs and direct API paths as well as the visible page.
The success URL is navigation only; show pending confirmation when necessary.

## Verify without a real charge

Use checkout validate-only for deployed configuration and binding. Prove the
one-time lifecycle through the application's isolated database, actual
refresh or receiver, and product consumer using
[durable verification](../security/durable-verification.md). Exercise unpaid and
delayed payment, duplicate and concurrent attempts, a wrong owner or amount,
rollback, and failed delivery recovery. For status reads, test a full refund on the first
successful read, partial and full refunds after fulfilment, and an older or
unavailable readback after a confirmed refund. Check the actual access policy.
For signed delivery, exercise duplicates across event types and out-of-order
refund events.
Verify that retries of one order reuse its pending attempt, while two orders
for the same buyer and price remain distinct, including across guest-to-account entry.
Test markers must remain non-mutating in production; never strip them to force
a live grant. An isolated signed fixture is not evidence of live payment.

Report configuration, durable integration, deployed access and actual payment
observations separately. A real paid purchase or customer delivery is not
required merely to prove implementation readiness.
