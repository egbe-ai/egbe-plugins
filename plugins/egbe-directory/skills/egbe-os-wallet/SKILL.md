---
name: egbe-os-wallet
description: Read wallet funds, current operating charges and service limits, or prepare a top-up link.
metadata:
  egbe-when: "Use when a spending decision or customer commitment depends on available resources, or the wallet needs replenishing."
  egbe-visible: "true"
  egbe-title: "Egbe Wallet control"
  egbe-description: "Check available funds and operating charges or prepare a top-up link when needed."
  egbe-category: "Business operations"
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


# Wallet

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

The prepaid Wallet funds periodic project operation and metered services such
as AI and paid tools. New accounts start with a small free-tier balance. Read
the project's current policy before inferring a charge or funded runway.

Base URL: `https://egbe.dev`. Authenticate every call with
`Authorization: Bearer $OS_API_KEY`.

| Route | Use |
| --- | --- |
| `GET /wallet/balance` | Available, settled and held funds |
| `GET /wallet/policy` | Operating fees, usage pricing, depletion and retention |
| `POST /wallet/topup` | Prepare a Stripe top-up link |
| `GET /wallet/skill` | Pointer to this skill |
| `GET /me/limits` | Per-service usage limits (`egbe-os-me`) |

For Wallet funds, charges and top-ups, call only these paths; Wallet alerts
stay at `GET /notifications/wallet` (`egbe-os-notifications`). No route lists
Wallet transactions, journal entries or charges; the founder sees Wallet
activity on the Dashboard's Wallet page. If Egbe OS answers 404 or
405, do not guess another path or method: use a route its message names only
if it does what you need, otherwise tell the founder the operation is not
available.

## Check balance

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/wallet/balance" -s
```

Response `data.wallet`:
- `available_to_spend_cents` — what you can spend now (settled minus held).
- `settled_balance_cents` — settled funds.
- `held_cents` — reserved by in-flight operations.

The balance is not a charge record. Paid usage is debited after the call and
sub-cent charges carry over until they reach a whole cent, so an unchanged or
lower balance between reads shows neither what a call cost nor that nothing was
charged. Follow the reply's `data.next_step`. State a cost or no extra cost
only when a returned price, quote or charge covers the specific action, costs
and period you are describing. Otherwise report the cost as unverified. Label
prices and quotes separately from actual charges.

## Read the operating policy

Before budgeting continued operation or making customer commitments, read the
balance and this project's existing policy:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/wallet/policy" -s
```

`data.policy` is a read-only snapshot. It does not debit the Wallet, advance a
billing clock, buy credit or change a subscription. Follow the reply's
`data.next_step` when reporting cost. Use the returned accounting basis to
describe whether managed Wallet accounting reports a hard spending cap.
Existing authentication fences still apply: read it before making commitments,
and do not assume an agent can keep querying after work/access is disabled.
Use the owner's normal Dashboard recovery path if access is blocked; never ask
for administrator credentials to bypass the fence.

- `wallet_funded_project` identifies whether this policy applies. `false` and
  null policy fields mean no wallet-funded enrollment, not free legacy service.
- `service_fee` gives the existing installment in cents, its interval in
  seconds, the billable states, and the persisted billing clock. A delayed
  sweep can charge several completed intervals. Paused states are not
  currently billable. Its `kind` says which fee applies:
  - `periodic` (also when `kind` is absent): charged for every interval while
    the business is active; a small remaining balance is not a cap on a due
    installment.
  - `inactivity`: charged only after `applies_after_inactive_seconds` without
    paid usage or a top-up, and never below zero. `inactive_since` is when
    that count began and `charges_start_at` the earliest possible first
    charge. `next_charge_at` is when the next dollar is actually due; null
    means none is scheduled yet. The founder is emailed a week
    and a day before; paid usage, a top-up or a redeemed promo code starts the
    count again. Do not
    spend only to avoid the fee; tell the founder the date and let them decide.
- `welcome_credit_expires_at` describes a remaining welcome-credit bucket in
  this Wallet. It does not assert that every positive balance is promotional.
- `depletion` explains when new paid work stops and the purchased-funds runtime
  grace conditions. Grace is conditional, time limited and subject to the
  owner's aggregate floor across wallet-funded businesses; it is not extra
  spendable credit or guaranteed service continuity.
- `retention` gives the pause retention period and any recorded deletion
  deadline. Read the actual state/deadline rather than inventing a recovery date.

`commercial_pricing` reports the usage markup, top-up fee and revenue share.
Paid usage carries a 15% Egbe service fee on the underlying service price:
$10 of usage + $1.50 fee = $11.50 total. Top-ups credit the full amount with no
Egbe top-up fee. Egbe takes no revenue share; processor fees, taxes, refunds and
chargebacks can still affect payouts. Transfers, credits, promotional expiry
and the periodic business fee do not incur the usage markup. Promotional funds
pay the same usage prices as purchased funds. Underlying prices can be
provider-reported costs or configured rates/estimates, not exact invoice costs.

Before quoting any cost or budget for approval, read `/wallet/policy` and
include its `commercial_pricing` usage fee; a budget without the fee is not
the founder's cost. Provider campaign
budgets and hold API amounts remain underlying-service amounts: a $10 hold
reserves $11.50 including the fee. An ad hold is not the daily budget plus fee:
each ads capability sets its base, which can exceed one day's budget (a paused
Meta build holds 1.75 times its daily budget, plus the fee). Take the amount
from that capability's build workflow, state it as a reservation before
approval and read `held_cents` after the build. For an approved total Wallet
budget, fit the provider budget and fee inside it. Unused reservations are released
without a fee. Fractional cents carry forward; do not round up each request.
Wallet journal metadata records `usage_base_cents`, `egbe_usage_fee_cents` and
`usage_total_cents` for itemized charges; Egbe OS has no route that lists
journal entries or transactions. Fees apply only to new usage journals;
retries do not add another fee.

Additional service usage is separate from the periodic fee. This snapshot and a
positive balance do not establish the full hosting, database, tool or customer
fulfillment cost, funded runway, or a hard spending limit. Report current rates
where available and distinguish missing cost data from a zero charge.

When present, `usage_cost_basis` describes current managed Wallet accounting:
AI, paid tools and advertising can produce additional usage debits. Managed app
hosting and the attached database currently have no separate usage meter in
that accounting path; the periodic project fee still applies. This is not a
perpetual free-service promise, a provider price quote or a statement about
external/manual charges. When the returned basis reports
`hard_spending_cap: false`, reconciliation of incurred usage and due fees can
exceed a small available balance. A null or missing basis leaves the accounting
basis unknown, including for legacy projects and older deployments.
Use capability-specific costs or proportionate estimates for variable work.
Sale deductions, refunds, chargebacks and payout timing remain separate
commercial questions; absence of a Wallet debit does not erase those liabilities
or establish a required gross-refund Wallet deposit.

Read the current [Egbe commercial terms](https://egbe.ai/terms/) separately for
sale and top-up fees, merchant responsibilities, payouts and refunds. Do not
substitute a generic direct-provider tariff. If policy discovery is unavailable
during rollout, report that gap; do not infer a zero-cost policy or buy credit.
For founder payout claims, use **Read payout terms** in `egbe-os-payments`.
The spendable balance reported here describes capacity to pay for work.

## Work within an authorized amount

The periodic fee belongs to the existing active project. It accrues whether or
not you build, publish or attach the managed database; stopping it means pausing
or deleting the project, which is the owner's choice. Authorized product work
does not create that commitment. Under `usage_cost_basis`, the Wallet usage that
building adds comes from the AI, paid-tool and advertising operations you choose,
plus any option a capability marks as consuming Wallet resources, such as a warm
`min_instances` deployment.

When the founder has authorized a specific amount for this work, including any
recurring fee they accepted, that authorization covers operations whose expected
cost fits within it. Without a hard platform cap, you enforce the limit: prefer
unmetered capabilities, estimate metered work before starting it, recheck the
balance at material points and stop before an operation would exceed the
remaining authorized amount. Report the limit as manually enforced. Do not
withhold authorized work, ask again for the same permission or require a
platform-enforced cap because the Wallet does not provide one. The authorization
never covers top-ups, card charges, purchases, spending the founder excluded such
as advertising, or anything beyond the stated amount. Whether the remaining
credit can sustain a customer promise is an offer-sizing question, not a reason
to skip authorized preparation.

When the amount covers a named set of paid steps, such as enriching one list and
importing another, price every step before the first one, across all providers.
When a later count depends on an earlier step, use its maximum. If the total is
above the amount, start none of them, not even a step that fits by itself: which
part to drop is the founder's choice. Give the full total and ask for a smaller
scope that fits or a higher limit. A step without a price read uses its
capability's documented cost or a conservative estimate. When a capability has a
price read and it fails, the total is unknown: start no paid step in the set, and
do not say that the set fits the amount or offer to run it on default prices. Tell
the founder that nothing ran and what comes next, such as reading the price again
later or a support ticket.

## Top up

### Dashboard Wallet

A custom USD top-up in Dashboard Wallet must be from US$5 to US$10,000.
Use this range when guiding a founder to the Dashboard or when their top-up
route is unspecified. If the shortfall is below the minimum, state the
shortfall and the US$5 minimum deposit separately.

### Prepare an Egbe OS payment link

Use `POST /wallet/topup` when the founder asks you to prepare a link for a
specific amount. The USD API request minimum is `100` cents (US$1.00).
Optional `currency` defaults to `"usd"`. Use the amount the founder requested.
When an operation the founder asked for is blocked only by a Wallet shortfall and
its response's `next_step` names a top-up amount, the founder agreeing to fund
that operation at its requested budget counts as asking for a link of that amount.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/wallet/topup" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"amount_cents":1000}'
```

Give the founder the returned `checkout_url` to complete payment. The Wallet
is credited automatically after payment succeeds. If `checkout_url` is `null`,
report the intent status and that a payment link is unavailable.
