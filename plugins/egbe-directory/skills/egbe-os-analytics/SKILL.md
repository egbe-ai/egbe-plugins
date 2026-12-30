---
name: egbe-os-analytics
description: Set up tracking and report visits, registrations, purchases, revenue and funnel performance.
metadata:
  egbe-when: "Use for traffic/conversion evidence; offer when tracking gaps prevent measuring progress."
  egbe-visible: "true"
  egbe-title: "Product analytics"
  egbe-description: "Connect web analytics and see how people use your product, where they drop off and which channels bring signups and purchases."
  egbe-category: "Marketing & growth"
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


# Analytics

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Privacy-friendly product analytics through the egbe OS analytics capability.
Authenticate with `Authorization: Bearer $OS_API_KEY`. Base URL:
`https://egbe.dev`.

Call only the routes and methods this skill lists. If Egbe OS answers 404 or
405, do not guess another path or method: use a route the response names, or
report that the operation is not available.

This skill is the source of truth for product analytics event names, attribution,
and validation rules. Product workflows reference this
contract instead of inventing event names, UTM fields, or attribution payloads.

The canonical contract defines valid event semantics and delivery, not the
complete measurement inventory for every product. Derive applicable coverage
additively from the caller-supplied product requirements and real behavior.
Never select one product-type minimum as a substitute for that inventory.

For site registration with an installed catalog, locate the helper before
following [Register a Site and Get Tracking](#register-a-site-and-get-tracking):

```sh
python3 "<installed-quickstart>/scripts/sync-catalog.py" --locate analytics --file scripts/register_site.py
```

For activation or payment tracking, the installed resources are
`references/workflows/activation-tracking.md` and
`references/workflows/payment-lifecycle-tracking.md`.

## Reporting customer metrics

For a paid-channel comparison, fetch a dedicated performance report for every
selected campaign through its advertising skill before presenting spend or
acquisition cost. Campaign lists identify objects and current configuration;
embedded list metrics do not establish the reporting dates or freshness. Read
the channel's reporting workflow for its required period parameters and units,
then match that window to the product/payment outcomes below.
For a since-launch decision, include current-day spend for every channel and
start from its verified launch date. A default recent report can exclude today.
Do not combine its spend/clicks with lifetime signups or payments, or relabel it
as spend "so far" in an action confirmation. State the resolved dates with the
figures; if windows cannot be matched, leave the combined ratio uncomputed.

When reporting registrations, buyers, purchases, or revenue, exclude known
synthetic activity from customer totals. Check the available account/payment
records and product verification history for validation identities, agent or
smoke/E2E runs, and explicit test markers such as `livemode=false` or
`metadata.egbe_test`. A live-mode payment can still be a documented test.

Use evidence tied to the account or transaction, not suspicious email spelling
alone. Separate unresolved records from confirmed tests and qualify totals when
their customer status is uncertain. Apply the same exclusions to related
registration, buyer, purchase, and revenue calculations; count distinct accounts
or buyers separately from payment/event counts. A pending checkout is not a
purchase.

Prefer the product's account records for registrations and confirmed payment
records for purchases. If only aggregate analytics is available and test activity
cannot be isolated, label it as unfiltered events, not verified customer totals.
Do not estimate exclusions from unrelated periods or incomplete samples.

Read confirmed payments through the scoped OS endpoint; direct Stripe access is
not needed:

```http
GET /payments/metrics?from=2026-11-01T00:00:00Z&to=2026-12-01T00:00:00Z&limit=1000
```

Both `from` and `to` are required UTC timestamps, with `to` after `from`. Match
the campaign report's window. `data.payments` contains paid records with
`appSlug`, `checkoutSessionId`, `createdAt`, `paymentStatus`, `amountCents`,
`currency`, `utmSource`, `utmMedium` and `utmCampaign`. Join the actual saved
campaign tags; do not infer campaign ownership from site-wide purchase totals
or a signup-only advertising conversion action. Deduplicate payment rows by
checkout session, distinguish payments from distinct buyers, and preserve rows
without attribution as unassigned. Inspect `data.limitations`: a bounded or
incomplete scan is not proof that no other payments exist. Use
`GET /payments/evidence` when provider objects or test/live metadata are needed;
the Payments skill owns that provider-readback contract.

The metrics read has a 55-second upstream budget. If its 504 message says the
aggregation is too slow, retry with a narrower `from`/`to` window; reducing
`limit` does not shorten the underlying scan. Reconcile the smaller windows
without gaps or duplicate payment rows, and keep any unread window unknown.

`data.payment_summary.byCampaign` provides exact `paymentCount` values by the
returned `appSlug` and UTM tuple, deduplicated by checkout session. Use those
counts instead of counting a long response mentally, and reconcile them with
`payment_summary.paymentCount`. Keep `unattributedPaymentCount` separate; never
credit the entire payment total to one channel. The summary describes returned
paid transactions before customer/test exclusions, not distinct buyers or a
complete historical total. Inspect its `status`, unresolved/conflicting record
counts and inherited limitations; `unavailable` is not a zero.
When paid records are present, `data.next_step` points to Product Routines for
the Business Loop decision after first live sales. Use it to decide the
follow-up after reporting the numbers.

Briefly state the source, reporting period, excluded test counts and evidence,
and any unresolved activity or coverage gaps. Filter the report, not the source
records; use existing data rather than adding instrumentation for this answer.
When the report shows the first signups or sales, a milestone, its next step is
the offer from **egbe-os-product-routines** → `references/run-preset.md`, "Offer
a Business Loop". Run the saved-loop lookup in "Check what already exists"
before offering.

## Canonical Event Contract

Read the machine-readable event config:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/events" -s
```

The same contract ships with this skill as
[`canonical-events.v1.json`](canonical-events.v1.json); if they differ, use the
live response.

Canonical product events:

- `campaign-visit` - system first-touch acquisition event emitted by the shared
  tracking snippet for explicit UTM/click-id campaign attribution. Keep this
  exact name; analytics-gateway campaign reports are built around it.
- `cta_click` - primary conversion-driving CTA click.
- `button_click` - meaningful non-primary button click.
- `activated` - real first-value/core-action completion.
- `signup_started`
- `signup_submitted`
- `signup_completed`
- `email_verified`
- `paywall_view`
- `checkout_started`
- `purchase`
- `subscription_renewed`
- `subscription_canceled`
- `refund`

Use event payload fields for product-specific details. Do not encode page,
product, button, or activation details in the event name. For example, use
`activated` with `activation_type: "audit_generated"` rather than
`activation:audit_generated`.

## Complete Product Funnel

When planning or implementing analytics across a complete Product journey,
read:

```text
references/workflows/product-funnel-tracking.md
```

Use it to account for every caller-required measurement moment, map applicable
pageviews, meaningful interactions, core outcomes, signup, and verification to
the live canonical contract, reuse existing analytics wiring, and select only
the focused workflows the product needs.

## Landing Click Tracking

When instrumenting public landing, pricing, demo, or pre-auth product surfaces,
use this installed skill and read:

```text
references/workflows/landing-click-tracking.md
```

That workflow explains how the canonical click payload fields map to HTML
`data-umami-event-*` attributes and includes complete `cta_click` and
`button_click` examples. It distinguishes ordinary navigation from
JavaScript-handled links: use a button for an in-page action or emit once from
the existing link handler without a declarative trigger. It also owns bounded
verification: inspect declarative attributes, and check JavaScript-owned CTA
behavior with a real click while the tracker is loaded and collection is isolated.

Use `cta_click` for the page's primary conversion or evaluation action. It is
not limited to `/signup`; a product demo, generated sample, waitlist, checkout,
contact-sales, or install action can be a CTA when that is the primary next
step. Use `button_click` for meaningful secondary interactions only.

## Signup Lifecycle Tracking

When instrumenting signup, registration, account creation, or lead-capture
flows, use this installed skill and read:

```text
references/workflows/signup-lifecycle-tracking.md
```

That workflow explains browser `signup_started` / `signup_submitted` delivery,
backend-confirmed `signup_completed`, conditional `email_verified`, first-touch
attribution handoff, the short-lived pending queue pattern for redirecting
signup flows, and how an app declares an account table other than `users` so
Dashboard Analytics can count its registrations.

## Activation Tracking

When instrumenting a product's real first-value moment or core action
completion, use this installed skill and read:

```text
references/workflows/activation-tracking.md
```

That workflow explains when to emit canonical `activated`, how to use
`activation_type`, how to preserve first-touch attribution, and how to deliver a
backend-confirmed activation descriptor from the browser session.

## Payment Lifecycle Tracking

When instrumenting paywalls, checkout, purchases, subscriptions, cancellation,
or refunds, use this installed skill and read:

```text
references/workflows/payment-lifecycle-tracking.md
```

That workflow separates browser-session payment events from signed
out-of-session lifecycle events and defines how checkout attribution reaches
durable payment state. The machine-readable event contract remains authoritative
for required payload fields.

## Attribution

The shared tracking snippet stores first-touch attribution in the browser and
exposes it as:

```js
window.__egbeAttribution.read()
```

The snippet emits `campaign-visit` only when the visitor has explicit campaign
or click-id attribution such as `utm_*`, `gclid`, `fbclid`, `msclkid`, or
`ttclid`. Referrer-only visits do not fire `campaign-visit` by themselves; use
Umami's native referrer fields for organic/referral reporting. When
`campaign-visit` does fire, include `referrer` as an optional payload field if
the browser provides one.

Forward that payload into signup and checkout requests when the product has a
backend flow. Persist the first-touch fields with the durable signup, user, or
payment metadata so later revenue reporting can join back to the original
channel.

Recommended attribution fields:

- `visitor_id`
- `visit_id`
- `first_utm_source`
- `first_utm_medium`
- `first_utm_campaign`
- `first_utm_content`
- `first_utm_term`
- `first_gclid`
- `first_fbclid`
- `first_msclkid`
- `first_ttclid`
- `first_landing_path`
- `first_referrer`
- `first_seen_at`

First-touch fields should remain stable for the visitor. Later touch data may
be stored separately, but channel-level reports use first-touch by default.

## Lifecycle Event Delivery

Separate two responsibilities:

- **confirmation source**: the code that knows the durable lifecycle fact is
  true;
- **Umami delivery**: the code that sends the canonical event to Umami.

For user-session funnel events, the backend may confirm the fact, but the
browser must deliver the Umami event with `window.umami.track(...)`. Direct
backend `/api/send` calls can appear in aggregate charts but may receive a
different Umami `session_id`, so they do not reliably appear in the user's
session timeline.

Use this pattern for browser-session lifecycle events:

1. Browser sends first-touch attribution from `window.__egbeAttribution.read()`
   with the product request.
2. Backend performs the durable state change.
3. Backend returns an analytics descriptor only after success:

```json
{
  "ok": true,
  "analytics": {
    "name": "signup_completed",
    "data": {
      "product_slug": "my-app",
      "path": "/signup",
      "surface": "signup_form",
      "account_id": "123",
      "visitor_id": "...",
      "visit_id": "...",
      "first_utm_source": "meta"
    }
  }
}
```

4. Browser sends the descriptor with the loaded Umami tracker:

```js
if (data.analytics?.name && window.umami?.track) {
  window.umami.track(data.analytics.name, data.analytics.data || {});
}
```

If the success flow redirects immediately, put the descriptor in a short-lived
`sessionStorage` pending queue, navigate, then flush it from the next page with
`window.umami.track(...)`.

Use server-confirmed browser delivery for:

- `activated` when first value is created by an API/server action;
- `signup_completed`;
- `email_verified` when the verification completes in a browser return page;
- `checkout_started` before redirecting to checkout;
- `purchase` when a checkout success page can confirm paid state with the
  backend.

Backend direct delivery is only for webhook, renewal, refund, admin/system, or
other out-of-session events with no browser session to join:

- subscription renewals;
- refunds;
- webhook-only purchases where no success return can emit from the browser;
- admin/system subscription cancellations.

When backend direct delivery is used, persist first-touch attribution with the
account/payment metadata so revenue and retention reporting can still join back
to the acquisition channel. Treat Umami `{"beep":"boop"}` as filtered delivery,
not success, if a backend collector send is used.

Do not use optional `engagement-click`, `engagement-scroll`, or
`engagement-time` telemetry as canonical funnel coverage. Those events are not
aliases for `cta_click`, `button_click`, or lifecycle events.

## Register a Site and Get Tracking

Register with `POST /analytics` (no app in the path; the slug goes in the
body), then read the snippet with `GET /analytics/<app>/tracking`.
`GET /analytics/<app>` only reads a registered site: `POST /analytics/<app>`
answers 405.

Use the `scripts/register_site.py` path returned by the catalog lookup above.
In the example, `<installed-analytics>` is the installed bundle containing that
file. Through a connector without local scripts, use the registration request
described below.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-analytics>/scripts/register_site.py" my-app my-app.egbe.app

OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/tracking" -s
```

`register_site.py <app-slug> <host-of-the-deploy-url>` builds the exact JSON
body (`{"app": ..., "domain": ...}`) and POSTs it through `egbe-curl.py`. It
refuses a missing domain or one with a scheme or path before sending (exit 2).
`egbe-curl.py` refuses any other `POST /analytics`, and any POST below
`/analytics/` other than `/analytics/<app>/replay` and `/analytics/<app>/share`,
before sending (exit 2) and prints this command. The OS answers such a write
with the same registration step. Through an MCP connection
without local scripts, send `POST /analytics` with the JSON body
`{"app": "my-app", "domain": "my-app.egbe.app"}` instead. Read the registration's `code` before fetching
tracking:

- **422** means the site was not registered. Send a JSON object with exactly
  `app` (the app slug) and `domain` (the host your customers open); the `message` names the
  missing or invalid field, or says the body is not valid JSON. Fix the
  app or domain and register again.
- **404 on `/analytics/<app>/tracking`** means no site is registered for that
  slug. Check the slug against [the list of sites](#list-and-inspect-sites). If
  the app is listed under another slug, use that slug. If it is not listed,
  register it with the POST above first; do not retry the tracking read.

**Always pass `domain` = the host your customers open.** Umami only counts pageviews
whose hostname matches the site's registered `domain`; if you omit it the domain
stays null and every event is dropped, so stats read 0 no matter how much real
traffic arrives. Take that host from the deploy's `url` (`GET /deploy/<slug>`): your
`<name>.egbe.app` domain when the app has one (the first deploy claims it) and the
canonical `host` (`<slug>-<public_id>.n.egbe.app`) otherwise. When the app has its
own domain, registering the canonical `host` instead leaves stats at 0 for the
address customers actually visit. Pass a bare host, not the bare slug. You can
re-POST with an updated `domain` any time, for example after a domain is attached.

Embed the returned `trackingSnippet` once in the app shell/layout and complete
the required Session Replay setup below. Prefer the shared snippet over
hand-building a raw Umami `<script>` because it includes first-touch campaign
attribution and `campaign-visit` support.

## Session Replay

Session recording is required when setting up analytics for a new product,
including local-agent work without a preset or scaffold. The standard scaffold
already performs this setup; preserve its tracker, recorder, and configuration.

Sites are provisioned with session replay enabled, but the base `trackingSnippet`
(`script.js`) does **not** load the recorder by itself. Replay stays silently at
zero sessions until you embed a **second** tag.

### Set up recording without a scaffold

1. Register the site with its public hostname as described above.
2. Explicitly enable recording and save the product settings: `sampleRate: 1.0`
   (100% of sessions), `maskLevel: "moderate"`, and `maxDuration: 1800000`
   (30 minutes). Do not rely on the gateway's older sampling/duration defaults.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/replay" -fsS -X POST  \
  -H "Content-Type: application/json" \
  -d '{"enabled":true,"replayConfig":{"sampleRate":1.0,"maskLevel":"moderate","maxDuration":1800000}}'

OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/tracking" -fsS
```

3. Read `data` from the tracking response. It contains a ready-to-paste
   `recorderSnippet` alongside `trackingSnippet`:

```json
{
  "trackingSnippet": "<script defer src=\".../script.js\" data-website-id=...></script>",
  "replayEnabled": true,
  "replayConfig": {"sampleRate": 1, "maskLevel": "moderate", "maxDuration": 1800000},
  "recorderScriptUrl": "https://analytics.hz.egbe.dev/recorder.js",
  "recorderSnippet": "<script defer src=\".../recorder.js\" data-website-id=... data-sample-rate=... data-mask-level=... data-max-duration=...></script>"
}
```

4. Embed **both** tags once in the shared app shell/layout — `trackingSnippet`
   for pageviews and events, `recorderSnippet` for session replay on all pages.
   Keep the recorder's returned `src`, `defer`, `data-website-id`,
   `data-sample-rate="1"`, `data-mask-level="moderate"`, and
   `data-max-duration="1800000"`. In Next.js, use `next/script` with stable IDs
   and `strategy="afterInteractive"` in the root layout, preserving the same
   attributes. Keep the tracker and its attribution script as well.

If replay is disabled or the recorder snippet is missing after setup, resolve
the configuration error before considering analytics setup complete. A site
with only the base tracker does not have session recording.

5. Add a privacy-page disclosure that the product uses masked session recordings
   of page interactions to improve usability, with recording enabled for all
   sessions and capped at 30 minutes. Preserve the scaffold's disclosure when
   using it, and link the page from the product footer. Exclude sensitive displayed
   content using `blockSelector` in `replayConfig` (returned as
   `data-block-selector`); input masking alone does not hide all page text.

Verify the wiring and attributes locally. After publication, confirm the Replays
list in the site's Umami dashboard (or its share link) fills as real sessions
arrive. Do not send synthetic production events for this check.

## Read Stats and Campaigns

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/stats?period=7d" -s

OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/campaigns?period=all" -s
```

`period` is `1h | 24h | 7d | 30d | all` (default `24h` for stats, `all` for
campaigns). For a calendar day or another exact interval, supply both `from`
and `to` as ISO 8601 timestamps with a timezone (`Z` or an explicit UTC offset).
The interval is start-inclusive and end-exclusive: `[from, to)`. These bounds
override `period`; `to` must be later than `from`. Timestamps are normalized to
UTC at millisecond precision; date-only or timezone-less values are rejected.

For example, the full day 20 October 2026 in Europe/Lisbon is:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/stats" -sG  \
  --data-urlencode 'from=2026-10-20T00:00:00+01:00' \
  --data-urlencode 'to=2026-10-21T00:00:00+01:00'
```

Use the same bounds with `/campaigns`. Derive each boundary in the report's
timezone, including its offset at that instant: a calendar day can be 23 or 25
hours across daylight-saving changes. For today so far, use local midnight to
the report cutoff; for the previous complete day, use consecutive local
midnights. A rolling `period=24h` is not either calendar-day window.

All stats fields share the response's window. `pageviews`, `pages[].views`,
`referrers[].views` and `series[].pageviews` count pageviews; `events[].total`
counts custom events. `referrers` lists at most 20 referring domains and leaves
out pageviews without a referrer (direct visits), so its views never add up to
more than `pageviews`. Referrers include the site's own domain (navigation
inside a single-page app) and Egbe or localhost checks; leave those out before
reading the rest as referred pageviews, which are page traffic, not visitors or
visits. For visits from outside, use `include=external` below.

Stats are for reporting and real channel iteration decisions. Do not send
synthetic product events just to make stats pass a readiness check.

Add `include=external` to also get `externalVisitSeries`: per series bucket,
visits that came from outside. The visit's first page was referred by another
site (not this site, Egbe or localhost), or the visit carries a campaign tag or
ad click ID. Visits tagged `utm_source=smoke`, `test`, `qa` or `agent` never
count, so tag your own checks. It leaves out the founder's own direct,
dashboard and agent checks, and also direct visits by real people, so treat it
as a floor on outside interest. Buckets without outside visits are omitted
(read them as 0); `null` means the count could not be read, not zero.

For individual event rows, read `/analytics/<appSlug>/events` and
`/analytics/<appSlug>/event-data` with `startAt` / `endAt` (inclusive UTC Unix
milliseconds), `page` (from 1) and `pageSize` (up to 500). Each envelope's `data`
contains `{data: [...], count, page, pageSize}`. Join event `id` to property
row `eventId`; paginate both through `count` with the same window. For a funnel
analysis, use the [session evidence collector](references/session-funnel.md)
to retain sanitized inputs and reproduce the calculation offline; through the
Egbe connector alone, follow its
[connector recipe](references/session-funnel.md#through-the-egbe-connector).

## Public Dashboard Share Link

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app/share" -s -X POST
```

The response carries `shareUrl`.

## List and Inspect Sites

`GET /analytics` lists the registered sites with their app slugs;
`GET /analytics/<app>` reads one of them. There is no `/analytics/sites` list:
`sites` there is taken as an app slug.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics" -s

OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/analytics/my-app" -s
```

## Validation Policy

Verify instrumentation proportionally. Do not use synthetic product events as
funnel-readiness proof.

- Setup: the analytics site exists and tracking config is available.
- Wiring: the tracking snippet or public analytics env is present in the app
  shell and live app wiring.
- Declarative interaction tracking: inspect the built or rendered clickable
  element and its canonical `data-umami-event-*` attributes. Static attributes
  do not require a browser journey or network interception proof.
- Imperative behavior: when event delivery depends on a runtime branch or an
  authoritative success boundary, drive the smallest relevant flow and
  intercept/mock analytics delivery without writing test events into production
  stats.
- Observation: read real stats from real users for reports and channel-level
  decisions.

Do not fake non-existent lifecycle events. If a product has no signup, payment,
subscription, or refund lifecycle yet, mark that area as not applicable or
pending in product metadata instead of emitting fake events.

## Privacy

Do not put raw emails, secrets, tokens, direct personal identifiers, or payment
details into Umami payloads. Use non-sensitive internal IDs only when needed.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-analytics/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-analytics/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `scripts/register_site.py`
- `scripts/umami_funnel.py`
