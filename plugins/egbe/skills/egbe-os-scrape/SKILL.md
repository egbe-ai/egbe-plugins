---
name: egbe-os-scrape
description: Extract structured data from websites and supported platforms.
metadata:
  egbe-when: "Use when research needs collected web data rather than search results."
  egbe-visible: "true"
  egbe-title: "Web data extraction"
  egbe-description: "Collect structured information from websites for research or data-powered product features."
  egbe-category: "AI & data"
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


# Scrape (Apify)

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Structured web scraping behind one shape. Address everything as
`/scrape/{source}/...` where `source` is `apify` (the only source today; more drop
in later). Authenticate with `Authorization: Bearer $OS_API_KEY`.
Base URL: `https://egbe.dev`.

Use only the `OS_URL` and `OS_API_KEY` supplied to the current workload. Product
server code reads those same names; the Site Gateway injects a separate product
identity automatically. Never mint or deploy an Apify-specific key, and never
introduce `APIFY_API_KEY` or a direct provider token for this OS capability.

The lifecycle is the same regardless of source:
**account → discover an actor → agree scope and budget → run → read the rows.**

## Agree the collection budget before spending

Every `POST /scrape/{source}/run` is paid from the Wallet, plus the usage fee
(`egbe-os-wallet`), within the limits in [Run limits](#run-limits): a charge cap
for pay-per-event actors, only the timeout for compute-billed ones. Account,
actor search and actor schema reads are free; a run is not.

Check existing approvals first. Size the smallest collection that can answer
the question. If not covered, ask once before spending: in plain language,
what you'll compare and how much, **likely total Wallet cost**, **one rounded
ceiling for the whole task** and what you can do without spending. Wait for
approval. Cover necessary follow-ups in that proposal. Round up for normal
price variation, not for speculative extra work.
Respect any lower founder limit. Don't ask again for small price changes or
individual calls within that agreement.

Egbe refuses a paid run, with nothing sent or charged, until the call states
the approved ceiling: `--egbe-approved-usd <ceiling>` for the request helper
(exit 2 without it), or `"egbe_approved_usd": <ceiling>` in the `query` of the
connector's `egbe_write`. Give the ceiling the founder approved for the
task, never your own estimate. It only states that approval: it doesn't cap
the bill and isn't sent on with the run.

Do the math yourself. Keep technical details, policy references and remaining
allowance with the work. End the short proposal with the decision, not an
explanation of the approval process. Include
starts, results, extras, any other paid calls and the `/wallet/policy` usage
fee in both totals. Use current account and actor details. If tier names
differ, use a verified rate or estimate across the published rates for the
same events, budgeting at the high end. Don't guess a tier, ask the founder
to match names, or use paid search to price the work. If costs can't be
bounded, use available material and explain the gap.

For pay-per-event actors, set `max_charge_usd` on each run. Check before
each start that settled costs, outstanding caps, planned caps and other
covered costs plus fees fit the ceiling. The API limits individual runs, not
the batch. Spare budget isn't permission to add work.

For compute billing, give the time limit and explain that it cannot guarantee
a dollar ceiling; don't run against a strict budget you can't enforce.

The Wallet may temporarily reserve more than the expected charge for each
start. Distinguish that hold from actual spend; don't count it a second
time or promise that a small cap guarantees sufficient available funds.

- A small cap, $0.50 included, is still spend and still needs approval.
- A failed, unavailable or 404 research or search call is not approval, and
  neither is a request for research in general. Report the failure. Ask before
  a paid fallback unless that fallback was explicitly covered.
- Stop before an unapproved replacement, broader scope or higher total.
  Ask only for the change. Re-reading an existing dataset isn't a new run.

For example, when `POST /research` failed (illustrative amounts only):

> Deep research is unavailable (404). I can compare ratings and review counts
> for up to 50 local studios on Google Maps. I'd expect about $0.30 including
> fees. May I use up to $0.50 total, or should I stick to our existing notes?

## Account

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/account" -s
```

Returns the provider account (plan, usage, remaining credit) under `data.raw`.

## Discover an actor

An "actor" is a ready-made scraper. Search the store, or skip straight to a known
actor id if you already know one (e.g. `apify/google-search-scraper`,
`compass/crawler-google-places`, `vdrmota/contact-info-scraper`).

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/actors?query=google%20maps%20reviews&limit=5" -s
```

`data.actors` is a compact `[{id, name, title, description}]` list. For actor
details, including available pricing under `data.raw`:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/actors/apify/google-search-scraper" -s
```

## Before either run

Run only within the [agreed budget](#agree-the-collection-budget-before-spending).
Replace the sample amounts and keys. Use the provider cap allocated to
each run, leaving room for fees. Use a distinct `Idempotency-Key` per run
and keep it stable across retries. If the gateway reports
`apify_submission_pending` without a handle, request reconciliation;
don't launch a replacement. A key alone can't guarantee exactly-once
execution if the start response was lost.

## Run — synchronous (default)

The simplest path: `sync` is true by default, so the call blocks and returns the
scraped rows directly. `limit` only bounds the response, not the bill. Set the
actor's own cap field (`maxResults`, `maxPagesPerQuery`, …) inside `input`.
A synchronous run can wait up to about 5 minutes. Through the Egbe MCP
connection, start any run that may take over a minute asynchronously (below),
because the connector's client can stop waiting before a synchronous run returns.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/run" -s -X POST \
  --egbe-approved-usd "<approved ceiling in USD>" \
  -H 'Idempotency-Key: ai-tools-search-v1' \
  -H 'Content-Type: application/json' \
  -d '{"actor":"apify/google-search-scraper","input":{"queries":"best AI tools 2026","maxPagesPerQuery":1,"countryCode":"us"},"limit":20,"max_charge_usd":0.08}'
```

`data` carries `rows` (the scraped records), `count`, and `raw`.

## Run — asynchronous (long jobs)

For long jobs pass `"sync": false`. Save the returned `run_id` and
`dataset_id`. Poll the existing run and read its dataset, including partial
results at a limit, rather than starting another paid run.

```bash
# 1. start
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/run" -s -X POST \
  --egbe-approved-usd "<approved ceiling in USD>" \
  -H 'Idempotency-Key: places-ramen-tokyo-v1' \
  -H 'Content-Type: application/json' \
  -d '{"actor":"compass/crawler-google-places","input":{"searchStringsArray":["ramen Tokyo"],"maxCrawledPlacesPerSearch":50},"sync":false,"timeout_seconds":600,"max_charge_usd":0.40}'
# -> data: {run_id, status, dataset_id, next_step}

# 2. poll
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/runs/<run_id>" -s

# 3. read rows once SUCCEEDED
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/datasets/<dataset_id>?limit=50" -s
```

For the next rows, raise `offset` by `limit` (`?limit=50&offset=50`) until two
pages in a row are empty: empty rows are skipped, so one short or empty page may
not be the last. To keep a wide dataset small, name the row fields you need, one
of them present in every row: `&fields=title,url`.

## Run limits

Every run stops after one hour and carries a $2 charge cap. The provider
enforces the cap for pay-per-event actors. An actor billed for compute, such
as `apify/website-content-crawler`, is bounded by the timeout instead. A run
that reaches a limit ends early (`TIMED-OUT`, `ABORTED`, or `SUCCEEDED` with
fewer rows) and keeps the rows collected so far: poll the run for its
`dataset_id` and read that dataset.

Tighten either limit for one run with `timeout_seconds` and `max_charge_usd`
(at least 0.01), as in the asynchronous example above.

A value above a limit is refused with 400 before anything is spent. Split a
job only if all runs still fit the agreement. Some actors refuse a cap below their own minimum
(for example $0.50) and say so in the error. The one-hour timeout replaces the
actor's own default even when that default is shorter, so pass
`timeout_seconds` for a job that should stop sooner. Still set the actor's own
cap field in `input`: it is what keeps a small job small.

The limits are not part of a run's retry identity: the same `Idempotency-Key`
returns the run already started, with the limits it started with. Changing
limits requires a separate run: resolve the original first and check the
remaining scope and budget before using a new key.

## Passthrough — the native API

Anything the normalized verbs don't cover reaches the provider's own API:

```bash
# GET /scrape/apify/raw/store?search=tiktok  ->  tools-gateway /v1/apify/store?search=tiktok
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/scrape/apify/raw/store?search=tiktok&limit=3" -s
```

Body and query string are forwarded as-is.

## Notes

- Set `$OS_URL` to `https://egbe.dev` (or your local gateway).
- Limit rows on synchronous calls and dataset reads. Bound collection in `input`.
- A non-empty result isn't proof of relevance — check the rows actually match the
  requested place/topic/geography before trusting them.
- Actor ids accept both `user/actor` and `user~actor` forms.

Run limit fields must be numbers, not JSON booleans. Invalid limits return 422 before the gateway is called.
