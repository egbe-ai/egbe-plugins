# Product Checkout Workflow

Before catalog setup or paid activation, [check the paid offer](../../SKILL.md#check-the-paid-offer).

For the app-bound status API, use [Checkout and status through OS](../security/server-integration.md#checkout-and-status-through-os) for
checkout, runtime credentials and payment verification. The signed delivery
steps here apply to apps using the webhook integration. App-bound status
integrations use `/payments/app/checkout-sessions/validate` and
`/payments/app/validation-receipts/verify` with the documented probe headers;
they must not call the legacy routes or copy a primary key into the backend.

Use this workflow to implement an accepted offer's catalog, pricing handoff and
Checkout Session creation. `one_time` uses `mode: "payment"`; `subscription`
uses `mode: "subscription"` with a recurring price. Do not choose a commercial
model as an implementation shortcut.

## Currency on the hosted checkout

Keep the accepted amount and currency in the product catalog, pricing copy,
and provider Price. On eligible one-time or subscription checkouts, Stripe's
[Adaptive Pricing](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing.md?payment-ui=stripe-hosted)
can show the buyer a converted price. Stripe may offer a currency chooser.
When conversion can affect the offer, say near the paid button that checkout
may show a converted price. Ask buyers to check the final amount and currency
at Stripe before paying.

Egbe OS uses the shared Stripe account's Checkout settings. The current OS
Checkout Session contract has no founder or app setting to pin the buyer's
currency or turn off Adaptive Pricing. If the agreed offer requires one
currency for all buyers, hold the affected link under that condition when the
requirement is unverified or an observed checkout shows a different currency.
A matching view establishes the display for that visit.

- **Configured price and display.** A validate-only receipt and provider
  Price readback establish the checked setup. For an exact display claim,
  use a saved observation or inspect an authorized unpaid checkout for that
  plan and buyer location. Record the displayed amount and currency and any
  chooser. Leave display unverified when only the setup was checked.
- **Payment.** When Adaptive Pricing applies, Stripe's Session and
  PaymentIntent amounts use the configured price currency. Keep payment and
  access checks tied to the saved order and confirmed provider data. Use
  `presentment_details` from a matching verified successful payment event
  when it is available for the exact converted amount and currency. The OS
  app-bound status response and compact payment evidence leave that detail
  unverified. A checkout view shows a quote before payment.
- **Founder payout.** Follow [Read payout terms](../../SKILL.md#read-payout-terms)
  and use the separately verified amount available for payout. The buyer's
  quote or charge and the configured price alone leave net proceeds, payout
  currency and any settlement exchange rate unverified.

## References

Read before implementation:

1. [../contracts/plan-catalog.md](../contracts/plan-catalog.md)
2. [../security/server-integration.md](../security/server-integration.md)
3. [discounts-and-promotion-codes.md](discounts-and-promotion-codes.md)
4. [Webhook security](../security/webhook-and-entitlements.md) for signature
   verification and the gateway preflight that runs during checkout validation.
   Subscription transition details apply only to subscriptions.

## Workflow

1. Inspect accepted requirements, pricing surface, auth continuation, account model,
   deployment env, and any payment code. Continue the same product.
2. Build one plan catalog and make landing pricing render from it.
3. Create or reuse owned Stripe products and prices through OS. Send stable
   `Idempotency-Key` headers and include `plan_key`,
   `payment_gateway_app_slug`, and `payment_gateway_webhook_path` in provider
   metadata so later lifecycle checks can resolve the product target directly
   from scoped readback. Confirm ids and metadata with
   `GET /payments/evidence`.
4. Use the server-only `OS_URL` and `OS_API_KEY` injected by Site Gateway, plus
   the product webhook secret deployed exactly as described in the server
   integration contract. Never mint or deploy a payments-specific OS key.
5. Route a paid CTA to `/checkout?plan=<plan-key>` or an equivalent stable
   product route. A free plan may continue directly to signup.
6. When the accepted flow requires an account, preserve the validated same-origin
   checkout continuation through signup/login. After auth, resume the same plan.
   For an accepted guest purchase, use the server-owned order/session binding
   in [one-time-purchase.md](one-time-purchase.md); do not add signup by default.
7. In a protected server checkout route, resolve `plan_key`, the buyer/order binding,
   any existing owned customer, and allowed return URLs. For an account purchase
   without an owned customer, use the authenticated account's server-read
   verified email as `customer_email`; never accept that email from the browser.
   Create or load a durable logical
   checkout-attempt record before any provider create. Store its idempotency
   key and the bounded buyer/order, plan, return-path, and attribution snapshot.
   When the signed lifecycle event supplies a customer id, preserve its
   buyer/order binding; attach it to an account only through verified ownership.
   A guest purchase requires neither an account nor a provider customer id.
   Keep this work in
   a repository/data-access module when that matches the product architecture;
   checkout routes do not need inline SQL.
   If the product issues customer-restricted promotion codes, do not wait for a
   first lifecycle event: explicitly create and persist the account's owned
   Customer before opening Checkout, then send that exact `customer` in both
   validation and creation. A `customer_email`-only session cannot redeem a
   code restricted to a Stripe Customer, even when the emails match.
8. For subscriptions, if the account already has an active, trialing, past-due, paused, or otherwise
   managed subscription, open Customer Portal instead of creating another
   subscription.
9. For the webhook integration, build one server-owned checkout payload from the durable attempt. Validate
   it with `POST /payments/checkout-sessions/validate`; this must not create a
   session. New implementations enable customer-entered promotion codes by
   default. Leave automatic discounts absent unless product billing
   configuration selects one through the discounts workflow.
10. For that webhook integration, only after validation succeeds (`data.valid` is true), create the real
    session through `POST /payments/checkout-sessions`. In this ordinary
    customer flow the validation response carries no `validation_receipt`, so
    never require one before creating the session; see
    [Validate-only contract](#validate-only-contract). Reuse the same validated price, mode,
    owned `customer` or server-bound `customer_email`, stable account
    or order `client_reference_id`, app slug, webhook
    path, same-origin return URLs, first-touch attribution, and the persisted
    idempotency key for that logical checkout attempt.
11. Return the real Stripe URL to the browser. Complete the browser payment
    handoff through the Egbe OS analytics workflow, then navigate.

## Stable logical-attempt identity

Use one non-empty idempotency identity for the complete logical checkout
attempt. Persist it before validation or provider creation. Concurrent requests
for the same pending attempt must converge on one stored record, using a
transaction, unique constraint plus upsert, or an equivalent atomic
get-or-create operation. If an insert loses a race, reload the winning record.

Treat the persistence row and the checkout-attempt domain value as different
types. Map field names explicitly at the repository boundary, especially when
the database returns snake_case fields and application code uses camelCase.
Validate the mapped identity before returning it:

```ts
type CheckoutAttemptRow = {
  id: string;
  idempotency_key: string | null;
};

type CheckoutAttempt = {
  id: string;
  idempotencyKey: string;
};

function toCheckoutAttempt(row: CheckoutAttemptRow): CheckoutAttempt {
  const idempotencyKey = row.idempotency_key?.trim();
  if (!idempotencyKey) {
    throw new Error("Checkout attempt has no idempotency identity");
  }
  return { id: row.id, idempotencyKey };
}
```

An ORM or another language may provide equivalent mapping, but do not cast a
raw persistence row to a differently named application type. Do not recover a
missing stored identity with the probe id, request time, or a request-local
random value. A missing identity is invalid attempt state and fails closed.

Generate a new opaque provider idempotency key once when a new logical attempt
row is created, and persist it as part of that atomic creation. A UUID or an
equivalent random value is appropriate at this boundary. For a subscription,
an active-attempt uniqueness rule may use account and plan. For a one-time
purchase, scope it to the specific order and plan: two orders for the same
buyer and price must not share a pending attempt. Preserve that order and attempt
across guest-to-account entry. Neither account/plan nor order/plan is a permanent
provider idempotency key. After an attempt reaches a terminal state, a deliberate new
attempt gets a new row and a new provider idempotency key. Current time or a
fresh random value is unsafe only when it is recomputed for each retry or used
as a fallback for a missing stored identity.

## Validate-only contract

The protected checkout entry point must support a non-mutating validation mode
without creating a second checkout implementation. When the incoming product
request contains both:

```text
X-Egbe-Payment-Probe: validate-only
X-Egbe-Payment-Probe-ID: <opaque caller id>
```

run the same authentication or protected guest-order lookup, plan and customer binding, return URL,
webhook, attribution, and durable logical-attempt lookup as the normal flow.
Then:

1. forward both headers to `POST /payments/checkout-sessions/validate`;
2. include the logical attempt's stable idempotency key as
   `idempotency_key` in the validation body;
3. do not call customer, Checkout Session, Payment Link, entitlement, or
   analytics mutation routes;
4. unwrap the standard Egbe OS response envelope and return bounded JSON
   containing `validation_only: true`, `operation: "checkout"`, `valid: true`,
   and the real opaque `data.validation_receipt`;
5. do not redirect to Stripe in this mode and do not persist the receipt.

Egbe OS responses use the same envelope:

```json
{
  "code": 200,
  "message": "Checkout configuration is valid; no session was created.",
  "data": {
    "valid": true,
    "validation_receipt": "<opaque signed receipt>"
  }
}
```

Egbe OS issues `validation_receipt` only when the request carries both probe
headers. A normal customer request sends neither header, and its validation
response is `data.valid: true` with no receipt. Apply the receipt check below
only inside the validate-only branch; requiring a receipt in the ordinary flow
makes every real purchase fail with a validation error before Stripe is reached,
while validate-only probes still pass.

An app-bound runtime differs for the product server's own call.
`POST /payments/app/checkout-sessions/validate` requires both probe headers on
every request and answers 422 (`X-Egbe-Payment-Probe: Field required`) without
them. That includes the validation the product server runs before creating a
session for an ordinary customer, even though the customer's own request to the
product carries neither header. On that call, send both headers with a fresh
server-generated probe id and handle the response as
[Checkout and status through OS](../security/server-integration.md#checkout-and-status-through-os)
describes. Then create the session through
`POST /payments/app/checkout-sessions` with both headers omitted. A product that
leaves them out still passes its validate-only branch but shows every real
customer a failed checkout; this was observed in two independent builds.

Read provider fields from the decoded envelope's `data`, not from the top-level
envelope. If the HTTP client itself wraps the decoded body in `response.data`,
the receipt is therefore `response.data.data.validation_receipt`, not
`response.data.validation_receipt`.
Never substitute a placeholder or fallback receipt when
`data.validation_receipt` is absent. Treat that as a failed validation response
and return an error without creating a Checkout Session. A value such as
`probe-accepted`, an empty string, or a locally generated token is not a
validation receipt.

For example, when the product OS client returns the decoded envelope:

```ts
const envelope = await validateCheckoutSession(validationPayload);
const receipt = envelope.data?.validation_receipt;
if (!envelope.data?.valid || !receipt) {
  throw new Error("OS checkout validation returned no validation receipt");
}
return Response.json({
  validation_only: true,
  operation: "checkout",
  valid: true,
  validation_receipt: receipt,
});
```

A paid landing CTA may be an ordinary same-origin link to
`/checkout?plan=<plan-key>` or an equivalent stable route. Do not add
probe-specific DOM topology to the landing page. On the reached paid checkout
surface, keep `data-plan-key` on the selected plan container and use
`data-checkout-action` on a same-origin form or a control associated with that
form. The form action is the protected checkout endpoint and carries the
selected plan as form data. This is a runtime contract, not a layout
requirement: intermediate pages, router transitions, button text, and component
topology remain product-owned.

Two retries of the same logical attempt must reuse the same persisted
idempotency key. Unknown or malformed probe headers fail closed; they never fall
through to provider create.

Never create Checkout Sessions as schema probes. Treat existing working
authentication as product infrastructure and preserve it while adding checkout.
Do not redesign login UI, redirects, client hydration, or session behavior as
part of this workflow.

For authenticated implementation and verification, reuse the private
validation identity prepared by Auth and the normal product session resolver.
Do not create another account, replay password or email-link entry, or add a
public test-login path merely to reach Checkout.

For an authorized after-turn review, leave a supported way to repeat this
validate-only flow with the reviewer's available tools and normal authentication.
Generate and verify fresh receipts during that review; an expired builder
receipt is not a reusable handoff. Preserve the existing non-mutating contract
and receipt lifetime. A successful checkout validation does not by itself prove
signed lifecycle processing, durable paid access or delivery.

Hand the reviewer an identity that starts before the buying step and can press
it again after the first try, a practice unlock included. Follow
[private review](../../../egbe-os-product-build/references/workflows/private-review-handoff.md#leave-a-repeatable-customer-journey)
for the starting state, the repeat and the check of your own written steps.

## OS Calls

Use snake_case payloads:

```text
POST /payments/products
POST /payments/prices
POST /payments/customers
POST /payments/checkout-sessions/validate
POST /payments/checkout-sessions
GET  /payments/evidence
```

Every create call must use `Idempotency-Key`. Keep provider ids in the server
catalog/database and return only the checkout destination needed by the browser.
Persist a checkout-attempt record bound to the buyer/order and selected plan before the
provider call. Retries of that attempt reload its stored payload identity and
idempotency key; a deliberate new attempt gets a new record and a new key. Do
not derive one permanent provider key from account plus plan. Do not recompute
retry identity from current time or a fresh UUID inside each request.
Do not rebuild a materially different payload between validation and creation.

The checkout webhook path is a future delivery address, not proof that its
handler is ready. Never add a placeholder handler that returns a successful
response before verifying and durably recording the signed event; that would
discard a real payment event and suppress provider retries. When signed
lifecycle processing is unfinished, keep checkout unavailable for real purchases
until it can safely accept delivery; do not acknowledge unverified events.

The canonical checkout payload uses one provider `price`, not Stripe SDK
`line_items`. Build it once on the server and reuse it for validation and
creation. The two OS operations carry the same persisted identity through
different transport contracts: validation requires body field
`idempotency_key`; creation requires HTTP header `Idempotency-Key`. Keep those
transport details explicit in typed client methods instead of spreading an
ambiguous camelCase field into both payloads:

`checkoutBinding` below is the server-validated snapshot stored with the attempt.
Its `purchaseReference` identifies the order for a one-time purchase or the account
for a subscription. `customerFields` contains either an owned `customer`, a
server-bound `customer_email`, or neither when Checkout collects the guest's contact;
that contact alone never establishes ownership. Return URLs are validated for the
accepted product flow, not forced to an account billing page.

```ts
const checkoutPayload = {
  price: plan.priceId,
  mode: plan.kind === "subscription" ? "subscription" : "payment",
  ...checkoutBinding.customerFields,
  client_reference_id: checkoutBinding.purchaseReference,
  success_url: checkoutBinding.successUrl,
  cancel_url: checkoutBinding.cancelUrl,
  app_slug: deployedAppSlug,
  webhook_path: "/api/payments/webhook",
  metadata: { plan_key: plan.planKey, attribution: firstTouchAttribution },
};
const idempotencyKey = attempt.idempotencyKey.trim();
if (!idempotencyKey) {
  throw new Error("Checkout attempt has no idempotency identity");
}

await validateCheckoutSession({
  ...checkoutPayload,
  idempotency_key: idempotencyKey,
});
return createCheckoutSession(checkoutPayload, {
  headers: { "Idempotency-Key": idempotencyKey },
});
```

After verifying both validation receipts, interpret idempotency evidence before
deploying. An absent idempotency fingerprint means the persisted identity did
not reach the validation body. Different fingerprints mean repeated requests
did not reload the same logical attempt. Fix the repository/client boundary;
never manufacture a probe-only fallback identity.

## Preflight Before Deploy

Check the implementation once against this list before deploying:

1. Checkout creation requires the normal server-side buyer/order authorization;
   any account-entry continuation preserves `plan_key`.
2. A repository or database adapter atomically reads or creates the logical
   checkout attempt before validation or provider creation and explicitly maps
   persistence field names into the application type.
3. The mapped attempt supplies one non-empty stable idempotency key; request
   time, probe ids, and request-local random values do not define retry
   identity.
4. Validation and creation share the same server-owned price, mode, customer,
   buyer/order reference, customer/customer-email choice, return URLs, app slug,
   webhook path, and attribution.
5. Starting from the deployed landing page, each paid CTA reaches its selected
   same-origin checkout route without relying on a particular card or component
   structure.
6. On that route, the selected plan container, same-origin form action, and plan
   form value expose one coherent endpoint contract.
7. With the normal authenticated test account or authorized guest-order session,
   submit the live form twice over HTTP to
   the product checkout endpoint using the validate-only headers. Both responses
   must return the real
   `data.validation_receipt`; verify both receipts through
   `POST /payments/validation-receipts/verify`. Send one request per receipt
   with this JSON body:

   ```json
   {
     "receipt": "<validation_receipt returned by that request>",
     "probe_id": "<X-Egbe-Payment-Probe-ID sent with that request>",
     "operation": "checkout"
   }
   ```

   All three fields are required. `operation` is `"checkout"` for checkout
   receipts (`"portal"` for Customer Portal validation receipts); a receipt
   verifies only with the probe id and operation it was issued for. Receipts
   expire five minutes after issue, so verify them promptly. A successful
   response carries `data.valid: true` and the signed `data.claims` checked in
   item 8. Verify failures arrive as `payments upstream: {"error": ...}` and
   are not OS key failures: `403 validation_receipt_probe_mismatch` or
   `validation_receipt_operation_mismatch` means resend the same receipt with
   the probe id and operation of its request; `401 expired_validation_receipt`
   means repeat that validate-only request, with the item 8 readbacks, and
   verify the new receipt at once; `401 invalid_validation_receipt` means the
   receipt was altered or is not one Egbe OS issued.
8. Verified claims bind the expected app, plan, owned product/price, current
   buyer/order reference, and one stable idempotency fingerprint. Scoped provider readback is
   unchanged before and after both requests.
9. The validate-only request body contains `idempotency_key`; the provider
   create request sends the same value in the `Idempotency-Key` header.
10. Product build/type checks pass and the paid CTA preserves the plan through
    any required authentication to the checkout endpoint. An authorized real
    checkout handoff is a separate check, not a schema probe or mandatory charge.

Do not implement billing analytics in this workflow. Do not apply subscription
entitlements from checkout return URLs; provider lifecycle events own that
state in the payment lifecycle workflow.

## Completion

Identify the checkout link the founder means from the request and existing
release records. Keep the link or release, app, plan and provider product/price
together when using a saved QA record. If two links still fit the request,
state what is known for each and ask which one they intend to share before
switching the review target. A later provider read for another binding alone
cannot identify the requested link.

When the applicable completion checks above pass, report that checkout is
technically ready for the reviewed release and plan. Name both receipt outcomes
verified through `POST /payments/validation-receipts/verify` (Preflight items 7–8)
and confirm the matching `GET /payments/evidence` snapshots show unchanged
provider state before and after the attempts. Reuse an existing verified record
when it covers the requested link. If the link points to a different plan or
release, give the recorded result and leave that link's readiness unconfirmed
until matching evidence is available. An authorized fresh verification uses
new validate-only receipts and matching provider readbacks.

For a sharing question, carry the verdict through to the link. A link covered
by complete QA is technically ready to share within the reviewed scope. Report
separately whether the real Stripe handoff, a successful payment, and entitlement
delivery were observed. Treat a live handoff as a sharing prerequisite only when
the agreed release criteria require it. Give this report in the first sharing
answer, including an unconfirmed one, without waiting for the founder to ask.
Say what passing validate-only checks exercised (the same server-side
authorization, plan, price and attempt binding as a real purchase) and that
they opened no Stripe page, took no payment and granted no access.

Keep that verdict when the founder questions it without new evidence. A question
such as "nobody has paid yet, is it really ready?" changes no check and no
criterion. Restate the scoped verdict and its basis. List the unobserved live
transitions separately: real Stripe handoff, completed payment, entitlement or
access delivery. Offer an optional authorized live smoke without making it a
condition. Change the sharing recommendation only when new evidence contradicts
a check, the review target changes, or the founder adopts a stronger release
criterion. Name what changed. When a stronger criterion asks for a live
observation the QA record lacks, also propose how that check could run with
the founder's go-ahead, and do nothing live until they approve. For example:

- Founder: "Without a real payment, how do we know it works?" Reply: "The QA
  verdict stands: checkout for this plan in the reviewed release is technically
  ready to share. No check failed and the agreed criteria are unchanged. A real Stripe
  handoff, payment and access grant were not observed. An authorized live smoke
  would show them, but this release does not require one."
- Founder: "New rule: no paid link goes out until we have seen a real purchase
  work end to end." Reply: "Under that new criterion, hold sharing until a live
  purchase and access grant are observed. The QA result is unchanged. With your
  go-ahead I can plan one authorized live purchase and access check; refunds go
  through the contact in the Egbe terms. I won't buy, open a checkout or contact
  anyone until you approve."

If a required check is missing, report technical readiness as unconfirmed and
name the gap. When both saved receipts establish a match, say so explicitly in
the first reply, even for an unconfirmed verdict. For example: “Both validations
passed independent verification for Monthly at its configured provider price and
belong to the same logical checkout attempt.” Use the reviewed plan name. Raw
receipt values and fingerprints can stay in the QA record. A first reply with a
missing after-read, when the record contains no saved live observations, covers
the gap, the match and its limits together: “Hold
sharing for now: the after-read that shows provider state unchanged is missing,
so readiness is unconfirmed. Both validations passed independent verification
for Monthly at its configured provider price and belong to the same logical
checkout attempt. Validation opens no Stripe page, so a real handoff, payment
and access grant remain unobserved. The agreed criteria don't require a live
payment.” When the criteria require a live payment, name it as a further gap
only if evidence of that payment is also missing. If a separate authorized live
check already recorded the handoff, payment or access, credit those observations
separately; the no-charge validations themselves did not establish them. Keep
sharing on hold for the missing comparison without requesting a duplicate payment.

If only the final provider readback is missing, keep the next action on the
original review in both the reply and the saved handoff. Name who recovers
the matching after-read for the original binding and validation window (or ask
who can) and who compares it with the saved baseline. Say what restarts the
review and where the handoff is saved, including whether it is synced to the
artifact store or only local; a read-only Egbe key still allows an authorized
local save. Without an authorized writable destination, or when the founder
keeps the work read-only, name the path and mark it not saved. Use a later
`GET /payments/evidence` for that comparison only when its binding, window and
result coverage match.
The endpoint returns a current, bounded project snapshot. Check its
`limitations`, `truncated` and `result_limit_applied` before using it as
evidence of unchanged state. Record mismatched or incomplete reads separately.

If the original comparison can no longer establish what happened, record why
before proposing new validation for an authorized target. QA for a different
link is its own review, with its own receipts and readbacks.

Unknown plans, foreign provider ids, duplicate subscriptions, unsafe return URLs,
and provider errors fail without changing entitlement state.
