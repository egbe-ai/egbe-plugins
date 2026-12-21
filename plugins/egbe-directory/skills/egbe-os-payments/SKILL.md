---
name: egbe-os-payments
description: Build or repair Stripe checkout for one-time purchases or subscriptions, discounts, billing and entitlements. Verify founder payout terms.
metadata:
  egbe-when: "Use for monetization work, checkout readiness or sharing questions and founder payout questions. Offer when an agreed paid offer lacks a working payment flow."
  egbe-visible: "true"
  egbe-title: "Payments & subscriptions"
  egbe-description: "Accept payments, offer subscriptions and promo codes, and let customers manage their billing."
  egbe-category: "Payments & accounts"
---

<!-- egbe-mcp-connection:v1 -->
This skill comes with the Egbe plugin. If this project has its own installed copy
of the skill, use that copy instead. Otherwise make every Egbe API call it
describes with the Egbe connector: `egbe_read` for GET and `egbe_write` for POST,
PUT, PATCH and DELETE (with `method`). Pass the API path (for example
`/me/limits`), query parameters in `query` and the JSON body in `body`. Leave out `OS_URL`, the Authorization header, `.env.local`,
`egbe-curl.py` and catalog update checks; the connection authenticates and
identifies the request. Also pass the `business` that `egbe_setup` returned.
Where this skill sends an `Idempotency-Key` header, pass the same value as
`idempotency_key` and reuse it when retrying. A result with a `continuation`
holds one part of a long body; read the next part with `egbe_read`, the same
`path` and `business`, and that `continuation`.
Read bundled files beside this `SKILL.md`. For published skill resources on
Egbe OS, use `egbe_skill`. Follow "Files downloaded on demand" for listed downloads.

Publishing works through the connector: commit the app's files with the JSON
commit requests in `egbe-os-git` ("Without a terminal") and deploy the returned
commit SHA; no git push or workspace setup is needed. A step that needs a local
project key or a bundled script, such as a local `npx convex deploy`, needs a
set-up project workspace. In a persistent
project workspace that is not set up yet, set it up as the `egbe-setup` skill's
project setup describes.
Without such a workspace, or if it refuses, tell the founder that this step needs
an agent with a set-up project folder, and continue with the rest of the work.

If the connector's tools (`egbe_read` and the other `egbe_*` tools) are not
available, the plugin's connector is not signed in on this Claude account. Tell
the founder how to connect it, as the `egbe-setup` skill describes, rather than
saying Egbe is unavailable.

The connector's tools work even where this environment's shell cannot reach
Egbe: their calls travel through Claude, not through the shell's network. A step
that runs in the shell, such as a bundled script, a `git push` to Egbe's Git
endpoint or a deploy upload, needs the shell to reach the Egbe host
(`egbe.dev`). If a proxy or allowlist refuses that request before Egbe
answers, for example HTTP 403 on CONNECT or curl status `000`, follow the Claude
network recovery in
`egbe_skill(name="egbe-os-quickstart", resource="references/environment.md")`:
the founder allows that host for Claude's code execution or continues in Claude
Code on their own computer. Code can also be published without the shell by
committing through the connector (`egbe-os-git`, "Without a terminal"). Until
the shell step or that commit and its deploy succeed, do not report the work as
published: a Claude Artifact or a local preview is not an Egbe deployment.

The harness can also refuse a step before Egbe answers: a denied file read or
command (`EPERM`, `operation not permitted`), a certificate error, or a connector
call that fails as a whole with HTTP 403. Read the affected operation's own
result. An explicit harness denial leaves that step pending even when an outer
tool reports exit 0 or other work succeeds. Egbe's own refusals of an API request
come back as a result with a `status` and Egbe's `message`, and the `egbe_skill`
tool never answers 403. Egbe refuses a whole call with 403 only for a browser
`Origin` it does not accept, so such a 403 most likely comes from the harness, a
proxy or a policy in front of Egbe. Don't retry it in a loop, route around it or
disable certificate verification. If `egbe_skill` was refused, read that skill
from an installed Egbe catalog or plugin copy, if this session has one. Name the
blocked file, command, host or tool and ask the founder to allow it, or to trust
the host through the environment's network setting. Then continue the work that
doesn't need it and say what waits on that permission. While `egbe_skill` works,
`egbe-os-quickstart`'s `references/environment.md` lists these cases.


# Payments

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Build payments through Egbe OS, not through provider credentials or direct
payment-gateway routes. Base URL: `https://egbe.dev`. Authenticate with
`Authorization: Bearer $OS_API_KEY`.

## Check the paid offer

Before setting up checkout, identify what the buyer pays to receive and when
they can access it. Under the [Egbe Terms](https://egbe.ai/terms/) (§§1, 4 and 12),
Egbe's shared checkout and merchant-of-record arrangement cover digital Founder
Products made available promptly after payment by download or online access.
A ready-to-use digital product can include optional human support.

If the buyer pays for a physical item, a live lesson, bespoke work a person
must fulfill, or a bundle that includes one of these, ask Egbe Support to
confirm coverage for the specific offer. The same check applies when coverage
is unclear. It applies to live work booked online and to custom work delivered
later as a digital file. Use `egbe-os-support` and follow its authorization
rules.

Until coverage is confirmed, keep live Egbe checkout and the paid CTA disabled
for that offer. Do not create or publish payable Payment Links or live Checkout
Sessions for it. Keep unconfirmed Egbe seller, tax, refund and payout claims
out of buyer-facing copy and drafts. Describe the deliverable in the draft and
tell the founder which terms need confirmation. An existing Stripe page and a
successful no-charge validation show only technical setup. Continue authorized
preparation while coverage is pending.

## Answer a checkout readiness question

When the founder asks whether checkout is ready or a paid link can be shared,
read the [completion check](references/workflows/product-checkout.md#completion)
first. The first answer covers, without waiting to be asked:

1. the verdict for the reviewed release and plan, or the missing check that
   leaves it unconfirmed;
2. which validations passed, and whether they belong to one logical checkout
   attempt;
3. what they left unobserved. A validate-only check opens no Stripe page, takes
   no payment and grants no access, so it does not show the real handoff,
   payment or access delivery. Report separately whether the record shows any
   of them observed. Saying the agreed criteria do not require a live payment
   does not say this; state both when both apply.

A live payment is a sharing prerequisite only under agreed release criteria.

## Through the Egbe connector

Through the connector you can read and create the provider catalog with the
`/payments` routes in the workflows below, and change and publish product code
with `egbe-os-git` ("Without a terminal") and `egbe-os-deploy`. Local tests and
the catalog sync below need a project workspace. In a persistent project
workspace that still needs setup, call `egbe_local_setup`. Otherwise tell the
founder which step needs a workspace.

## Catalog setup and app startup

Run `npm run billing:sync` as a separate, authorized setup step. It migrates the
database, creates or reuses provider products and prices, verifies them, and
writes their bindings to that database. Use a project workspace with Payments
catalog permissions and authorized access to the intended app database. Keep
the workspace credential in the workspace.

Keep the Docker entrypoint and production start command limited to app startup
and database preparation, such as migrations and applying already verified
bindings. The deployed `OS_API_KEY` supports runtime calls within its purpose.
It cannot run the provider catalog sync.

If the intended database is private and unreachable from the setup workspace,
use the project's authorized binding workflow if one exists. Verify the
bindings in the app's own database and exercise checkout on the deployed app
before reporting it works. Report binding or checkout readiness as unconfirmed
when the corresponding check is unavailable.

## Reuse the existing integration

Inspect the product repository and its `AGENTS.md`. When it contains
`EGBE:BILLING-FOUNDATION`, reuse the existing subscription foundation: plan
catalog, provider-binding sync, checkout attempt and endpoint, signed webhook
and lifecycle reducer, durable subscription state, entitlement helper, Billing
status and Portal endpoints, and neutral `/account/billing` surface. Do not
copy, replace, or rebuild that core. Complete only the product-specific catalog,
CTA/auth continuation, product enforcement or usage behavior, design and
navigation adaptation, analytics, and semantic verification. Repair integration
defects without creating competing billing state or bypassing its contracts.

For a new integration, use the [payment status API](references/security/server-integration.md#checkout-and-status-through-os)
to create Checkout and read the outcome through OS. It works on Egbe and
external hosts. Keep signed webhook delivery for products already using it
until the founder chooses to switch and existing payment records are verified.

For a repository without it, implement against the established application and
database conventions. The bundled `assets/scaffolds/billing-nextjs-subscription/`
contains the signed-webhook subscription foundation. Do not overwrite working
code or add a marker without the implementation it describes.

Product Build's `references/foundations.md` documents the optional local scaffold
helper's `--subscriptions` selection, which previews and installs this foundation
and its required account/session pieces. Use it only for an accepted subscription
offer on a compatible stack; provider setup and product integration remain here.

## Route The Work

- For customer purchase, buyer, or revenue reports, follow **Reporting customer
  metrics** in the `egbe-os-analytics` skill (`GET /analytics/skill`).
- For founder take-home estimates, payout eligibility or how to request a
  payout, [read the current payout terms](#read-payout-terms).
- For catalog, provider setup, checkout, and pricing handoff,
  read [references/workflows/product-checkout.md](references/workflows/product-checkout.md).
- For a different currency at Stripe or a fixed-currency offer, read
  [Currency on the hosted checkout](references/workflows/product-checkout.md#currency-on-the-hosted-checkout).
- For app-bound checkout and status reads on either hosting path,
  read [Checkout and status through OS](references/security/server-integration.md#checkout-and-status-through-os).
- For a one-time purchase and its delivery/access lifecycle, also read
  [references/workflows/one-time-purchase.md](references/workflows/one-time-purchase.md).
- For coupons, customer-entered promotion codes, automatic Checkout discounts,
  and discount operations, read
  [references/workflows/discounts-and-promotion-codes.md](references/workflows/discounts-and-promotion-codes.md).
- For signed webhooks, normalized subscription state, and entitlements, read
  [references/workflows/subscription-lifecycle.md](references/workflows/subscription-lifecycle.md).
- For the account billing page, user-menu plan state, and Customer Portal, read
  [references/workflows/account-billing.md](references/workflows/account-billing.md).

Those workflows select the supporting contract, security, and UX references.
Read only the workflow relevant to the requested payment capability.

## Platform Rules

- Use only `$OS_URL/payments/*`; never request Stripe keys or call Stripe or the
  internal payment gateway directly.
- Use one app-owned plan catalog across landing pricing, checkout, billing UI,
  and entitlements.
- Enable customer-entered promotion codes by default in new Checkout and
  Payment Link implementations. Do not create a coupon or code implicitly;
  follow the discounts workflow when the product needs provider resources or
  an automatic discount.
- Treat provider state from `GET /payments/evidence` as Stripe readback and the
  product database as the source of account entitlement state.
- For signed-webhook Checkout, use the [completion check](references/workflows/product-checkout.md#completion)
  to report technical readiness for the reviewed release or name a missing check.
  For a missing check, also say who recovers it and who assesses it, what
  restarts the review and where the handoff is saved (local only with a
  read-only Egbe key, or not saved without an authorized writable
  destination); for a missing provider after-read, the assessment is the
  comparison with the saved baseline.
  Report the real Stripe handoff, payment and entitlement delivery separately.
- Treat working Auth as an upstream input. Reuse its private validation identity
  and normal server-side session lookup for authenticated Billing work instead
  of replaying signup, password, or email-link entry. Never add a public
  test-login route or alternate Billing-only auth path.
- Send an `Idempotency-Key` on every provider create operation. Reuse the same
  key when retrying the same logical operation.
- Keep provider ids, scoped keys, webhook secrets, customer ids, and checkout
  creation on the server. Never expose them through `NEXT_PUBLIC_*` or browser
  code.
- On Egbe hosting, Site Gateway supplies `OS_URL` and `OS_API_KEY`. For external
  hosting the owner installs the app-bound key in the server environment as
  described in the payment status workflow.
- Use the checkout return URL to resume navigation. Grant access only after
  verifying live payment facts and applying them durably and idempotently
  through the selected integration.
- Reading account or billing state must not create a provider customer,
  Checkout Session, or Customer Portal Session. Provider creates happen only
  from an explicit user mutation and remain idempotent.
- Signed-webhook checkout and portal server actions implement the portable validate-only
  request contract documented in their workflows. Probe requests reuse the
  normal auth and binding path, return an opaque short-lived OS receipt, and
  never fall through to provider create.
- Use the Egbe OS `egbe-os-analytics` skill as the sole source of payment event names,
  payloads, attribution, and delivery rules.

## Seller of record, payouts and refunds

For [covered Founder Products](#check-the-paid-offer), checkout runs on Egbe's
shared payment account. Under the current
[Egbe commercial terms](https://egbe.ai/terms/), Egbe is the merchant of record
for those sales. The Checkout page and the buyer's card statement can name Egbe.

- Read the current terms for who sells and how buyer refunds work. Cite the
  relevant section when reporting its terms.
- Keep the product's Terms, pricing and checkout-adjacent copy consistent with
  them. Where a buyer would otherwise meet an unexplained payee, say that Egbe
  processes the payment and link those terms. Send order, billing and refund
  requests to the contact the terms name. Never present the project mailbox or
  the founder as the party that issues refunds; they remain the contact for the
  product itself.
- Never tell a founder they can issue refunds or manage payouts in a
  payment-provider dashboard. Egbe OS gives a project no refund or payout
  operation and no provider credentials or dashboard. The product records
  refunds from its signed webhook or saved-session and subscription status reads.
- The accepted offer still decides what the product promises about refunds and
  access, within those terms. It does not decide who executes a refund.
- For unresolved seller or refund questions the work depends on, report what
  remains unconfirmed and use the `egbe-os-support` skill.

### Read payout terms

When the founder scopes the answer to a saved packet or named records, use those
sources for the payout assessment. State which current terms or eligibility
facts they leave unverified. Defer live checks until the founder expands the scope.

When live verification is in scope, open [Section 9 of the current Egbe commercial terms](https://egbe.ai/terms/#fees)
before reporting what the founder can withdraw, how to request it or when funds
can be paid out. Use a browser, a web fetch or a public HTTP GET without project credentials.
Read the section even if the plan, product or Wallet policy already links
to it. Use what the section says about the qualifying balance, any minimum,
the request method and any disclosed holds or timing. Give the relevant facts
in the existing plan or reply and cite the section.

Use the verified amount available for payout to assess a business's current
eligibility. A spendable Wallet balance or sales total alone cannot establish
it. Keep earnings estimates conditional on deductions and currency when
applicable. Give a payout date only when there is evidence for it.

If the page is unavailable, state which payout facts remain unverified and
continue the parts of the plan that have evidence. The founder can read the
request instructions in the Payouts section of their Dashboard Wallet. Refer
to that section as a place to read instructions and leave the request method
unverified until it has been checked.

Do not open a support ticket to ask about payouts. The founder handles the
payout request and shares any required bank details through the verified
channel.

## Discovery And Readback

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/payments/skill" -s
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/payments/evidence" -s
```

A create reply confirms the provider object exists. Successful creates for
products, prices, payment links and checkout sessions return a `next_step`
pointing to `GET /payments/evidence`. Read that evidence and verify checkout on
the deployed app before reporting checkout, prices or payments as working.
Report them as unconfirmed until those checks pass.

After those creates or verification of a checkout receipt, the installed shell
helper leaves a provider snapshot check in `turn_checks.py status`. Fetch
`GET /payments/evidence` for the same project. Check the relevant objects and the
deployed checkout. For validate-only QA, compare the matching before and after
snapshots as described in [Product checkout](references/workflows/product-checkout.md#completion).

A successful coupon create points to `GET /payments/coupons/<id>` in its
`next_step`. Use the returned coupon ID to verify the coupon through that route.
A successful promotion-code create names the exact
`GET /payments/promotion-codes/<id>` read in its `next_step`; a batch create
names that read for each returned `data[].promotion_code.id`. Report a code's cap, redemption count,
expiry or restrictions as verified only from that read, not from an earlier
list or the coupon read, and report anything not read back as unverified.

Evidence is scoped to the current instance and intentionally omits customer
email values. Use it to verify provider objects; do not copy it into a second
payment-state artifact.

When this readback first shows checkout working in the live product, or the
first paid sales, use "Offer a Business Loop" in **egbe-os-product-routines** →
`references/run-preset.md` for the reply's next step. Run the saved-loop lookup
in "Check what already exists" before offering. That section also explains how
to continue a loop that already fits.
`GET /payments/evidence` carries a `next_step` for live paid sales.
`GET /payments/metrics` carries it for any paid record. Its rows have no mode,
so confirm live mode in evidence before treating a sale as the milestone.

This GET automatically retries only failures to establish the gateway connection:
at most four attempts with 0.5/1/2-second backoff, within one 55-second budget.
Each connection attempt is capped at five seconds or the smaller remaining budget.
HTTP errors and failures while reading a response are returned without automatic
replay. Payment writes do not inherit this retry behavior.

An error envelope means provider readiness is unconfirmed; it does not establish
that Stripe is unconfigured or that a charge failed. After recovery is exhausted,
a later read may recheck readiness. Preserve the intended integration and the
reported failure; do not replace unavailable evidence with empty records or
change credentials based on a transient connection error. Its `data.next_step`
names the read-only check for the price the app's checkout selects and how to
quote a listing until then. Repeat the evidence read only when `data.retryable`
is true; a non-retryable error such as 401 or 403 fails again unchanged.

### Verify a storefront quote

For current purchase terms, verify what the storefront displays for the requested
offer and which price the deployed app currently selects for it. Use the current
app-owned binding or another authorized read-only record that establishes that
selection. If the binding gives a price ID, use scoped provider evidence for its
amount, currency and one-time or recurring terms. Provider evidence identifies
catalog objects; several active prices for one product do not show which one
checkout charges. Older deployment notes document the selection on their date.

A homepage, pricing page or other listing read verifies only the listing. First
make the read-only reads you can for the selection. When they do not establish
it for today, do not present any amount as the current purchase price, and do
not give the founder a line for buyers that states one. Reply with three parts,
also when the founder asked only what to tell a buyer:

1. The amount and terms with their source and its time: the displayed price
   with the page and when it was read, or the last documented price with the
   record and its date. If sources disagree, give each value with its source.
2. That the amount checkout charges is unverified, and the missing link: no
   binding read, or a failed or unavailable read.
3. A closing sentence with the next read-only check for the same offer, named
   concretely: who reads what, where and when, such as the price ID that the
   app's checkout code, configuration or database binds, then
   `GET /payments/evidence` for that price ID's amount and terms. Reads you
   tried that failed still need this sentence: say which read to repeat and
   when. "Couldn't verify checkout" or "verify checkout" does not name a check.

A line for buyers carries its own qualification, because a buyer may receive
only that line: "Our pricing page lists the Pro plan at $29 a month", not "The
Pro plan is $29 a month". A short reply keeps all three parts, for example:

> You can tell them: "Our pricing page lists the Pro plan at $29 a month." That
> is what the page showed at 14:10 today; I could not confirm what checkout
> charges, because the app's configuration and payment evidence were
> unavailable. When they respond, I will read which price ID the checkout
> configuration binds and find its amount in `GET /payments/evidence`.

Keep quote verification read-only. Checkout validation, session creation,
charges and business changes require separate authorization.

## Missing product webhook recovery

Products stay active independently of their founder's agent runtime. When a
product webhook returns 404 or 405, Egbe records a deduplicated repair notice in
`GET /notifications` for local-agent projects. Read that notice, fix the signed
receiver, redeploy, and verify actual event delivery. Paid events continue to
return a retryable failure to Stripe until the product accepts them; an inbox
notice does not grant an entitlement or complete delivery. Expired checkout
notices may be acknowledged after the repair notice is durably recorded.
Retries share one unread notice; another failure after it is read reopens the
action. Marking a notice read does not resolve or repair the webhook.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-payments/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-payments/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `assets/scaffolds/billing-nextjs-subscription/db/migrations/1000_egbe_billing.sql`
- `assets/scaffolds/billing-nextjs-subscription/scripts/billing-sync.mjs`
- `assets/scaffolds/billing-nextjs-subscription/src/app/account/billing/error.tsx`
- `assets/scaffolds/billing-nextjs-subscription/src/app/account/billing/loading.tsx`
- `assets/scaffolds/billing-nextjs-subscription/src/app/account/billing/page.tsx`
- `assets/scaffolds/billing-nextjs-subscription/src/app/api/billing/checkout/route.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/app/api/billing/portal/route.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/app/api/billing/status/route.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/app/api/payments/webhook/route.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/components/egbe-billing/plan-badge.tsx`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/billing-sync.test.mjs`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/catalog.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/checkout-payload.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/foundation-contract.test.mjs`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/lifecycle.d.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/lifecycle.mjs`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/lifecycle.test.mjs`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/os-client.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/repository.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/signature.d.ts`
- `assets/scaffolds/billing-nextjs-subscription/src/lib/egbe-billing/signature.mjs`
