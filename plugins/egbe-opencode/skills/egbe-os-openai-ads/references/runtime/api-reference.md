# OpenAI Ads API reference

Paths in this reference are relative to `$OS_URL/ads/openai` unless shown in full.
This is the API boundary, not the lifecycle checklist. Follow the selected workflow
for artifact updates and completion conditions.

Use `$OS_URL/ads/openai/...` with `Authorization: Bearer $OS_API_KEY`.
Requires the `ads` scope. Management and conversion provider keys stay inside
Egbe infrastructure; never request them for the product or call OpenAI directly.
This workflow works from any product repository, without scaffold or stages.

Read `GET /ads/openai/account` first. Successful authentication does not prove
billing setup, approval to serve, or access to conversion setup. The API returns
account currency/timezone; this version supports USD accounts and daily budgets
only. OpenAPI at `$OS_URL/openapi.json` is the exact request schema.

## Build and manage a campaign

Every mutation requires `Idempotency-Key`. Keep a stable key and the exact body
for each logical operation; reuse both after a timeout. An ambiguous create
returns a recovery error rather than blindly creating another object. Do not
use a new key to bypass it. Save returned IDs in the project's campaign records.

An unfinished mutation can return `openai_ads_operation_superseded` after a newer
command, or `openai_ads_provider_state_changed` after external drift. Do not
revive the old intent; read current state and reconcile with the latest authorized
request. `openai_ads_wallet_reservation_not_live` requires wallet/campaign review
before a newly authorized operation; retries do not renew expired reservations.

1. Resolve the desired geography with `GET /ads/openai/locations?query=...`.
2. `POST /ads/openai/campaigns`:

   ```json
   {"name":"Product launch","product_slug":"your-product","daily_budget_usd":25,
    "bidding_type":"clicks","location_ids":["<id returned by locations>"],"status":"PAUSED"}
   ```

   Select `clicks`, `impressions` or `conversions` before creation. The campaign
   objective and its conversion optimization goal cannot be changed later. Conversion bidding
   additionally requires an owned `conversion_event_setting_id` and provider
   account access; ordinary traffic campaigns do not require tracking setup.
3. `POST /ads/openai/uploads` with `{product_slug,image_url}` for a public image.
   Use the returned `id` as `creative.file_id`. For a local image, first store it
   with `POST /tools/ad-assets/upload` (`content_base64` up to about 512 KiB) or an
   upload session (`POST /uploads`, `/uploads/{upload_id}/parts`,
   `/uploads/{upload_id}/complete`) and use the returned `data.url` as `image_url`.
4. `POST /ads/openai/ad-groups` with `{campaign_id,name,context_hints,bidding_config}`.
   Choose the [bid format](#set-or-update-an-ad-group-bid) that matches the parent
   campaign. Verify the saved bid while the group is paused.
5. `POST /ads/openai/ads` with `{ad_group_id,name,creative}`. The complete creative
   is `{type:"chat_card",title,body,target_url,file_id}`: title 3–50 characters,
   body 1–100 characters. Use a real destination on `egbe.app` with stable campaign
   UTMs; the shared account refuses other hosts
   ([destination choice](../workflows/readiness.md#destination-choice)).
   Read `/analytics/skill` for product attribution conventions. Keep captured
   `oppref` intact; UTMs do not replace the provider click identifier.

Resources are created paused. GET `/campaigns/{id}`, `/ad-groups/{id}` and
`/ads/{id}` for readback, including provider ad review state. List the same
collections with `offset` and `limit`; only owned resources are returned.
Group `campaign_id` and ad `ad_group_id` are filled from the durable Registry
binding if omitted by the provider. `parent_binding_source` is `registry` in that
case, or `provider_verified_against_registry` when provider and Registry agree.
A conflicting parent returns `openai_ads_parent_binding_mismatch`, never a silent
overwrite. These fields are included in create/update readbacks too.

Edit existing resources with POST to their by-ID endpoint. Campaign updates
accept `name`, `daily_budget_usd`, `location_ids`; ad-group updates accept `name`,
`context_hints`, `bidding_config`; ad updates accept `name`, full `creative`.
Do not recreate an ad merely to change its copy.

### Set or update an ad-group bid

| Campaign objective | `billing_event_type` | Bid fields |
| --- | --- | --- |
| `clicks` | `click` | `strategy: "target_cpc"`, `target_micros` |
| `conversions` | `click` | `strategy: "target_cpa"`, `target_micros` |
| `impressions` | `impression` | `max_bid_micros`, optional `strategy: "fixed_bid"` |

Target CPC and Target CPA are average costs per outcome. Individual clicks or
acquisitions can cost more. Get the founder's explicit approval before replacing
an agreed maximum with a target average, including when editing an active group.
Keep the two amount fields separate. Use positive integers in account-currency
micros (2,000,000 micros is $2 in a USD account). Impression bids are per
impression, so a $60 CPM corresponds to 60,000 micros per impression.

When changing a target amount, read the group first and send its current billing
event and `target_strategy` value as `strategy`, with the new `target_micros`.
For a verified fixed bid, send the existing billing event and `max_bid_micros`
for an amount edit. Before January 1, 2027 UTC a legacy fixed request for a new
paused click or conversion group can be saved by OpenAI as a target. From that
date Egbe requires explicit target fields for new click and conversion groups.
Provider availability can restrict a bid even when Egbe accepts its shape.

Check `bidding_config` on the saved group before activation. A target returns
`target_strategy` and `target_micros`. A fixed bid returns `strategy: "fixed_bid"`
and `max_bid_micros`. A `409 openai_ads_bid_readback_mismatch` includes the owned
group ID and the requested and observed bid. Record the ID and read the group
before taking another action. Correct the existing group after the required
approval and keep activation on hold while its bid differs from the approved one.
For `openai_ads_bid_readback_pending`, retry the original request with the same
payload and idempotency key to check the outcome. [OpenAI's bidding guide](https://developers.openai.com/ads/bidding-and-budgets#target-bidding)

### Select campaign measurement goals without changing bidding

For an existing `clicks` or `impressions` campaign, POST `/campaigns/{id}` with:

```json
{"conversion_event_setting_ids":["<owned signup setting>","<owned purchase setting>"]}
```

This replaces the campaign's entire measurement selection; read the current IDs
first and preserve any still wanted. `[]` explicitly clears it; omission leaves
it unchanged. Egbe accepts up to 100 unique IDs (its bounded API limit, not a
claim about provider limits). Every setting and its source must belong to this
product/account, and the setting must be active. No settings are auto-attached.
Send only this field to keep bidding, budget, status and targeting unchanged;
the gateway verifies those invariants and the selected IDs in provider readback.
Use a recorded Idempotency-Key. A provider rejection or readback mismatch is not
successful attachment and does not authorize recreating or launching a campaign.
For `conversions` campaigns, the single optimization goal remains immutable.
See [official campaign update rules](https://developers.openai.com/ads/api-reference/campaigns#update-a-campaign).

When launch is authorized, keep the campaign paused while enabling the intended
children with `POST /ad-groups/{id}/status?status=active` and
`POST /ads/{id}/status?status=active`, then `POST /campaigns/{id}/launch`.
Launch reserves funds through the existing wallet. It does not promise delivery:
children, creative review, account/payment readiness and actual insights matter.
Pause using `/campaigns/{id}/pause`; child status also accepts `paused`.
A refused child activation (HTTP 425, usually unfinished OpenAI review; HTTP 403,
usually missing access on Egbe's shared account) keeps the provider reason in
`data` and adds `data.next_step`, repeated in `message`; follow
[launch](../workflows/launch.md). Any OpenAI Ads call refused with code
`ad_destination_domain_not_approved` gets a `data.next_step` that points to
[destination choice](../workflows/readiness.md#destination-choice) instead.

Daily budget is an **average**, not a hard daily cap: with an unchanged budget,
provider spending can reach 2× per day and 7× over a full seven-day period.
The wallet reservation accounts for the possible daily maximum; it is not a
replacement for provider spend reconciliation or a guarantee of seven-day funds.
Provider market/bid restrictions may exceed the static schema minimum.
See the [minimum-budget note](../workflows/readiness.md#minimum-daily-budget) before
proposing a budget; a provider rejection during creation may reveal the current floor.

## Read serving diagnostics

Add `include_serving_issues=true` to GET `/campaigns/{id}`, `/ad-groups/{id}`
or `/ads/{id}` to request the provider's `serving_issues` alongside the saved
resource. The same optional boolean works on all three collection GETs with
`offset` and `limit`; follow `next_offset` until null when inspecting the full
owned inventory. Omitting it or sending false keeps the usual read behavior.
Egbe translates it to the provider's `include[]=serving_issues`; do not send
raw provider query parameters to OS. These are read-only operations and need no
`Idempotency-Key` or provider credentials.

For a known ad, read its parent group and campaign too, using the returned
owned parent bindings. OS responses have the usual envelope: a single resource
is in `data`; a collection has rows in `data.data` and pagination in
`data.next_offset`. Preserve each resource ID, observed status/review state,
returned issue codes and fetch time. Codes can include `campaign_not_active`,
`ad_group_not_active`, `ad_in_review`, `review_not_approved` or
`landing_page_crawl_issue`, as well as account/payment/budget reasons. Keep
unrecognized codes as evidence rather than dropping them or guessing a remedy.

A returned empty list means no serving issues were reported for that read;
it does not guarantee delivery. An absent field means diagnostics are unknown,
and a failed request remains an error, not an empty list. Saved creative approval
and target URL describe that saved version: after a rejected URL update they do
not establish approval of the proposed destination. Serving diagnostics do not
provide a destination-domain review submission/status endpoint, review ETA or
proof that manual verification is required. Report those gaps explicitly.
See [official serving diagnostics](https://developers.openai.com/ads/troubleshooting#serving-issues).

## Optional conversions

Use only when measurement or conversion optimization is part of the request.
For ordinary campaign creation, do not force this setup.

- `POST /conversion-sources` with `{product_slug,name}` creates a product-owned
  web source. Save its `id` and returned `resource.pixel_id`.
- `POST /conversion-settings` with `{source_id,name,event_type}` creates a goal.
  Supported events: `registration_completed`, `order_created`,
  `subscription_created`, `trial_started`, `lead_created`.
- GET `/conversion-sources` and `/conversion-settings` for owned configuration.
  Provider setup may return 403/404 when not enabled for the account. Report
  that blocker; do not borrow another product's pixel or create new API keys.

For browser tracking, use the returned public Pixel ID and follow the official
[Pixel instructions](https://developers.openai.com/ads/measurement-pixel).
Respect measurement consent; automatic advanced matching must not collect data
before consent. No conversion API credential belongs in the browser.

Server delivery is `POST /conversion-events` with:

```json
{"source_id":"<owned source id>","event_id":"<stable business event id>",
 "event_type":"registration_completed","timestamp_ms":1788951369000,
 "source_url":"https://your-product.example/signup/complete",
 "measurement_consent":true,"oppref":"<captured original value>","validate_only":true}
```

Use the real event time, not the sample. Capture `oppref` when present and the
Pixel's `__obref` cookie as optional `obref`, subject to consent. Omit unavailable
identifiers rather than inventing them. This release doesn't need raw email or
other customer PII. On payment events, optional `amount_minor` + `currency`
represent actual money (e.g. 2500 USD means $25), not micros. `plan_id` is optional
for subscription/trial events. Signup means successful account creation; purchase
means confirmed payment, not a Checkout redirect or trial start. Integrate with
the product's authoritative completion points; no automatic payment-gateway
conversion emission is provided by this release.

Start with `validate_only:true`, then send real events only when appropriate.
Reuse the same `event_id` as the browser Pixel's `event_id` for the same event
and source. API delivery dedupes by product/source/event identity, not just the
request key. GET `/conversion-events/{receipt_id}` reads delivery status.
Retries are caller-driven, bounded to five attempts with receipt backoff; there
is no hidden delivery worker. API acceptance does not prove attribution.

## Reports

GET `/campaigns/{id}/results?date_from=YYYY-MM-DD&date_to=YYYY-MM-DD` (inclusive UTC
days, converted to Unix seconds from date_from 00:00 UTC to the next day after
date_to, capped at now; omit both for the last 30 days) or the native
`?start_time=<unix seconds>&end_time=<unix seconds>`; do not mix the two forms.
The gateway rounds the start down and the end up to full hours in the ad account
timezone, capped at the latest completed hour (never a future boundary).
Do not send future timestamps.
Use the returned `start_time`/`end_time` as the effective reporting period;
the currently incomplete hour is picked up on a later read. A period with no
completed hour returns `503 openai_ads_report_not_available_yet`, not zero.
Follow `next_cursor` as `after` until `has_more` is false before summing pages.
Response includes currency, timezone, period, fetch time and data availability.
`metrics` uses shared names (impressions, clicks, spend_usd, fractional ctr,
cpc_usd, conversions) with `metrics_scope:"page"`. It covers only returned rows:
sum all pages before reporting totals and recompute ratios from totals. Missing
metrics remain null; non-USD money is not relabeled USD. Delivery reports leave
conversions null; use the separate attribution report when needed.
`no_rows`, numeric zero, and request failure are different outcomes. Provider
freshness is unknown unless explicitly reported. General insights are delivery
metrics; never relabel clicks or accepted server events as attributed conversions.

GET `/campaigns/{id}/conversion-results` with the same date_from/date_to or Unix period for attributed
campaign totals. `conversions` means click-through conversions; view-through is
separate and must not be added to it. Account availability can limit this report.
This is a campaign total, not a breakdown by event setting. If signup and purchase
are both selected, do not label the total as signups or purchases or infer unique
customers. The exposed report has no event-setting filter. Use product analytics
for separate funnel counts and distinguish those from OpenAI-attributed totals.

Safe report/account reads retry transient network errors, 429 and 5xx up to
three attempts with bounded backoff. Long `Retry-After` values defer recovery
to a later request; errors are not converted into zero metrics. Writes and
conversion submissions are not automatically replayed by this transport.
Wallet reconciliation retries on its normal schedule and settles only the
unaccounted cumulative spend, including spend missed during a failed read.

This capability has no raw passthrough, lifetime budgets, product feeds or custom
audiences. Provider contracts: [Campaigns](https://developers.openai.com/ads/api-reference/campaigns),
[OpenAPI](https://developers.openai.com/ads/openapi.json),
[Conversions API](https://developers.openai.com/ads/conversions-api).
