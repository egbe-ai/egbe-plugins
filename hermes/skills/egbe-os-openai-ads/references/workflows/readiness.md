# Readiness

Read [API operations](../runtime/api-reference.md). This phase is read-only for
the ad account; it may write local readiness evidence.

1. Identify the product, destination, requested operation and spending authority.
   Resolve existing campaign IDs before checking their configuration. If the
   destination's host is not on `egbe.app`, stop here and follow
   [destination choice](#destination-choice): the shared account cannot serve it.
2. Read `/ads/openai/account`. Record currency/timezone and actual access. Key
   configuration is not proof of payment setup, serving approval or conversion
   setup access. Keep unknown capabilities unknown.
3. Check destination availability, language and offer consistency. Check product
   analytics through the [tracking workflow](tracking.md) when preparing a launch.
4. Resolve geographies through `/ads/openai/locations`; preserve returned IDs and
   rationale. Do not substitute country strings for provider IDs or invent access
   to a keyword planner, audience estimate or competitor library.
5. Reconcile any existing campaign before creating new objects. Verify the
   approved daily amount against provider constraints without raising it silently.
   For existing resources, use the [serving diagnostic reads](../runtime/api-reference.md#read-serving-diagnostics)
   on the campaign, intended groups and ads. Record returned blockers and unknown
   diagnostics separately from account authentication and destination availability.

### Minimum daily budget

In the current shared account, a clicks campaign request on 2026-09-09 was rejected
below **$25/day**. Flag a lower requested budget; this is an observed
account/request constraint, not a guaranteed minimum for every account or bid type.
There is currently no minimum-budget discovery endpoint in Egbe OS. The applicable
minimum may only be disclosed by the provider when creating the authorized paused
campaign. Preserve that rejection as evidence, explain the minimum to the founder and
request approval before increasing the budget. Do not create disposable campaigns
to probe it. A changed, newly approved budget is a new journaled request; first
resolve any uncertain outcome of the previous request.

Write `channel-readiness.json`: observations with timestamps and blockers scoped
to build, launch or optional conversions. Lack of conversions need not block a
traffic campaign. Return what can proceed and what requires founder input;
do not create a throwaway campaign just to probe readiness.

## Destination choice

Settle this first: before the readiness steps above, creative assembly or a build,
and whenever OpenAI refuses an ad's destination domain. It changes no provider objects.

Egbe runs one shared OpenAI Ads account for every business. OpenAI requires the
advertiser to match the destination's domain, so this account can advertise only
pages served on `egbe.app` (an app's `<name>.egbe.app` address). Any other host
is refused with `ad_destination_domain_not_approved`, including the founder's
own website and a custom domain attached to an Egbe app. The refusal can come
when the ad is created, updated or activated. Its reason can say that each
business needs its own ad account. Observed 2026-12-15: the founder's own domain
was refused, and a copy of the same page on `<name>.egbe.app` was approved.

Before any other OpenAI work, confirm the page where the founder wants visitors
to land and read the host of that final URL. Ask when it is unclear; the
product's URL in the repository is not necessarily the page they want advertised.
A page on `egbe.app` that redirects, frames or proxies another website counts as
that other website.

- **The host ends in `.egbe.app`:** continue with the requested workflow.
- **Any other host:** create nothing in the shared account with that URL: the
  ads cannot serve. Tell the founder in plain words why, then offer both options
  below with your recommendation. The founder chooses; record the choice and its
  date in `channel-readiness.json` as a destination blocker until it is resolved.

Recommend option B when the founder wants Egbe to run and monitor the campaign,
needs a quick test, or OpenAI Ads Manager is not open to businesses in their
country. Recommend option A when they want ads to lead to their own domain and to
keep the ad account and billing in their business's name.

### Option A: the founder's own OpenAI Ads account

The founder signs up their business at `ads.openai.com` and completes OpenAI's
verification, billing and tax setup themselves. OpenAI accepts business
advertisers only, does not let an agency create an account for a client, and
opens Ads Manager country by country. Check its
[account setup guide](https://help.openai.com/en/articles/20001213-ads-manager-account-setup)
for current eligibility rather than promising access. Never enter the founder's
credentials, identity documents or payment details.

Egbe OS cannot manage this account: `/ads/openai` acts only on Egbe's shared
account, and the spend is charged to the founder's payment method, not the Egbe
wallet. The founder creates the campaign in Ads Manager. Prepare everything they
need to do that and save it as `founder-account-setup.md` in the campaign folder:

- objective and bid strategy, daily budget and geographies;
- ad groups with their context hints;
- chat-card title (3–50 characters), body (1–100 characters) and image for each ad,
  produced with [Chat-card production](../creative/chat-card.md);
- each ad's destination URL with the UTMs from [tracking](tracking.md);
- optional OpenAI Pixel or conversion setup, only if the founder wants it.

Then guide them through Ads Manager step by step and answer their questions.
Measure visits and conversions on their site with the analytics it already has.
OS campaign reads, wallet reservations and the shared-account workflows do not
apply; campaign results come only from what the founder shares from Ads Manager,
recorded as founder-supplied with its date range.

### Option B: a page on egbe.app and Egbe's shared account

Build a campaign page on `<name>.egbe.app` with `egbe-os-campaign-landing-page`.
Base its copy, images, offer and prices on the founder's current page and get
their approval of the content. It must be a real page served from `egbe.app`,
not an automatic redirect, frame or proxy of the founder's site: OpenAI's ad
policy bars deceptive redirects, and its ad crawler must reach the page itself.

- Calls to action lead to the founder's product (sign-up, checkout, booking) and
  carry UTM tags and the `oppref` click identifier, following that skill's
  routing and attribution rules.
- Before registering analytics, read `GET /analytics/<slug>/tracking` for the
  app that serves the page. If its site already counts another host (for example
  the founder's own domain served by the same app), do not register that slug
  for the `egbe.app` host: registration moves the site's domain, and pageviews on
  the original host stop counting. Register a separate site under its own slug
  for the `<name>.egbe.app` host and load the snippet that matches the host
  serving the page. Verify that the page's visits and call-to-action clicks
  arrive and that the original host still counts pageviews.
- Deploy with `min_instances: 1` (see `egbe-os-deploy`) so paid visitors do not
  reach a sleeping app.
- Check the live visitor path with `egbe-os-destination-readiness` and
  [destination requirements](../destination-requirements.md).

Then continue with the readiness steps above, creative assembly, the paused
build and [launch](launch.md) in the shared account; spend goes through the Egbe
wallet. OpenAI may answer 425 while it reviews a new address (about 45 minutes
in the 2026-12-15 test): follow the launch workflow. A click from this page to
the founder's product does not prove sign-up or payment there; use their
product's own data for those outcomes.

### A refusal on an existing campaign

`ad_destination_domain_not_approved` is not an Egbe access problem to report
with `egbe-os-support`, and retrying the same URL or a new Idempotency-Key does
not help. The refused call confirmed no change. Read back the campaign, its ad
groups and ads, including each ad's saved `target_url` and status, and record the
refusal and the refused URL. A refused edit leaves the previously saved creative
in place, and during a partial launch some children may already be active. If
anything is active, tell the founder it can still serve and spend, and leave it
as it is unless they authorize a pause. Activate or launch nothing further.

Then offer the founder the two options above. Point the ads at a new `egbe.app`
page only after that page is live and approved by the founder, as an authorized
edit through [monitoring and changes](monitoring.md).
