---
name: egbe-os-tools
description: Call low-level external-provider tools.
metadata:
  egbe-when: "Use when no higher-level Egbe capability covers the operation."
  egbe-visible: "true"
  egbe-title: "Video & creative research"
  egbe-description: "Generate videos for your marketing and research competitor creatives through the Meta Ad Library."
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


# Tools

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Low-level external capabilities behind one endpoint. Call
`/tools/{provider}/{path}` with `Authorization: Bearer $OS_API_KEY`; we forward
to the right provider. List providers with `GET /tools`, then a provider's
routes with `GET /tools/{provider}`, which calls no provider and costs nothing.
Call only a provider route it lists. A `404` or `405` for a path or method the provider
does not offer names its routes in `data.routes` and what to do in
`data.next_step`: do not try another path.

Prefer higher-level OS capabilities when they exist:

- `/search/skill` for Brave, Perplexity, and Places search
- `/scrape/skill` for Apify scraping
- `/images/skill` for image generation
- `/ads/google/skill`, `/ads/meta/skill`, or `/ads/reddit/skill` for the selected ad channel
- `/outreach/skill` for Apollo lead sourcing and Instantly campaigns

Base URL: `https://egbe.dev`.

## Web & places search → use `/search`

Search has its own capability with one unified result shape. See `GET /search/skill`:
`POST /search/web/brave`, `POST /search/web/perplexity`, `POST /search/places`.

## Generate an image

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/images/generations" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"prompt":"a minimalist logo of a fox","size":"1024x1024"}'
```

## Generate a video

Talking-head and other long-running video generation goes through the low-level
tools endpoint:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/videos/generations" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"prompt":"A founder speaks directly to camera about how the product saved hours each week.","duration_seconds":10,"aspect_ratio":"9:16","generate_audio":true}'
```

Poll status:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/videos/generations/<request_id>?model=fal-ai/kling-video/v2.6/pro/text-to-video" -s
```

Upload a completed generated talking-head video into Meta and get `video_id`:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/videos/generations/<request_id>/meta-upload" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"model":"fal-ai/kling-video/v2.6/pro/text-to-video","filename":"03-talking-head.mp4"}'
```

## Scrape the web (Apify)

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/apify/run-sync" -s -X POST \
  --egbe-approved-usd "<approved ceiling in USD>" \
 -H 'Content-Type: application/json' \
  -d '{"actorId":"apify/web-scraper","input":{"startUrls":[{"url":"https://example.com"}]}}'
```

This passthrough takes the gateway's own field names: `actorId`, and
optionally `timeoutSecs` and `maxTotalChargeUsd`. The run is paid from the
Wallet: the approval ("Agree the collection budget before spending") and run
limits described in `/scrape/skill` apply here too. Through the connector, state
the approved ceiling as `egbe_approved_usd` in `egbe_write`'s `query`.

## Meta Ad Library

Use this for read-only competitor ad research:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/meta-ad-library/search" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"query":"language learning","countries":["ALL"],"activeStatus":"ALL","adType":"ALL","searchType":"KEYWORD_UNORDERED","limit":50,"sortBy":"none"}'
```

Body rules: `countries`, `searchPageIds` (digit-only page IDs),
`publisherPlatforms` and `languages` are lists even for one value; `fields` is
one comma-separated string (`"id,page_name"`), not a list; `limit` is 1–200.

If the upstream Meta app lacks Ad Library permission, treat the research as
blocked rather than fabricating competitor ads.

## Google paid search of a competitor (SpyFu)

Read-only Google Ads intelligence for one domain: estimated monthly budget,
paid clicks and paid keyword count with history, PPC competitors, the
keywords it buys, its ad copy over time, and keywords shared by up to three
domains.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/tools/spyfu/domain-stats" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"domain":"competitor.com","country_code":"US","months":12}'
```

Other operations take the same `domain` and `country_code`:
`ppc-competitors`, `ppc-keywords`, `paid-serps`, `ad-history` (optional
`keyword`, `since`, `until` as `YYYY-MM-DD`), plus `kombat`
(`include_domains`, `exclude_domains`, `intersection`) and `keyword-ads`
(`keyword`). `country_code` is one of 28 markets; `GB` is accepted as `UK`.

SpyFu bills every returned row, so ask for the rows you need (`max_rows`,
default 100, at most 500). Each answer reports `rows_billed` and `cost_usd`.
The per-claw daily `spyfu:rows` limit counts those rows: near the limit a
list answer is cut to the rows left and says `limited_by_quota: true`, and
`domain-stats` answers 429 instead of a shorter history. `has_more` tells
whether another page exists. `found: false` from `domain-stats` means SpyFu
has no data for the domain, not zero spend.

## Keyword, SERP and YouTube data

`POST /tools/dataforseo/<operation>` is billed to the Wallet per call. Set
`location_code` and `language_code` for any market other than the United States
in English: they default to `2840` and `en`, and an unknown field such as
`location_name` is ignored, so the call bills and returns US data.

| Operation | Body, besides `location_code` and `language_code` |
| --- | --- |
| `search-volume` | `keywords` (1-1000) |
| `keywords-for-keywords` | `keywords` (1-20) |
| `keywords-for-site` | `target` (domain or page URL) |
| `ad-traffic` | `keywords` (1-1000), `bid` (whole dollars, 1-500), optional `match` (`exact`, `broad`, `phrase`) |
| `serp` | `keyword` (one string), optional `depth` (1-100) |
| `ranked-keywords` | `target`, optional `limit` (1-1000) and `item_types` |
| `competitors-domain` | `target`, optional `limit` (1-1000) |

`POST /tools/youtube/search` takes `query`, optional `max_results` (1-25),
`order` and `published_after`; `/tools/youtube/videos` takes `video_ids` (1-50
unique IDs); `/tools/youtube/comment-threads` takes one `video_id`, optional
`max_results` (1-100) and `order`.

## Ad creative files

`POST /tools/render/html` takes `html`, `width`, `height` (CSS pixels, up to 4096)
and optional `device_scale` (1-3), and returns a stored PNG's `url`. JavaScript
does not run and only `data:` URIs load, so embed images and fonts.
`POST /tools/ad-assets/upload` takes a multipart `file` or JSON
`{"source_url": "https://..."}`.

## When a call answers 422

A request-validation 422 can include `data.errors` (the `field` and `problem`
for each reported error) and `data.next_step`. A `?name` entry names a query
parameter, and `body` refers to the whole request body. Follow the next step.
For a field-level error, start with the fields it names. A retry can reveal
additional validation errors.

## When a call answers 429

Pause new calls for that provider and handle one call at a time. Read the
refusal. Check `GET /me/limits?resource=<named counter or provider prefix>`
and use the relevant row, including how many units this call needs.

- **Project allowance.** `limit_exceeded:<resource>` means this call exceeds
  the allowance, even if some units remain. `limit_not_configured:<resource>`
  means the resource is unavailable, including when there is no matching row.
  If the allowance is unavailable or insufficient, tell the founder which
  resource blocked the call and when it resets, if the service gives a reset.
  If the provider reports its own quota, stop and report that provider limit.
  A short cooldown cannot resolve either quota.
- **Running jobs.** If the response says the project already has too many
  running jobs, poll the existing job handles at the supplied interval. Start
  the refused work once a job is confirmed finished and the work is still
  authorized. Keep using any handle already returned for this work.
- **Temporary provider throttle.** A positive or missing limit row alone
  cannot explain a 429. If the provider confirms a temporary throttle and
  rejected the call before running it, use the actual `Retry-After` header
  or `data.retry_after` (seconds or HTTP date). Wait the full delay and retry
  the authorized call once, on its own. For a failed async job, inspect
  `result.data.retry_after` and confirm the provider rejected the work before
  starting a fresh job. If it is unclear whether work ran, a delay is missing
  or exceeds the available time, or the retry answers 429, stop new starts
  and tell the founder what was refused and what you could verify.

## Long calls: async mode (DataForSEO, SpyFu)

A DataForSEO live call can take up to two minutes, longer than some clients wait
for one tool call. Through the Egbe connector, add `?async=1` to a
`/tools/dataforseo/...` or `/tools/spyfu/...` call (`egbe_write` or `egbe_read`
with query `{"async": "1"}`; the provider body is unchanged). It answers `202`
with a `job_id` at once. Poll `GET /tools/jobs/<job_id>` (`egbe_read`) about every
10 seconds until `status` is `succeeded` or `failed`; `result` then holds the
call's own response (`code`, `message`, `data`), provider errors included.
If the start returned a job handle, keep it and poll that job. The same
`idempotency_key` on the same request returns the job while Egbe still holds
its record. Results are kept for an hour after the job finishes. On a `404`
from the returned `poll` path, stop polling and tell the founder that the
result is unavailable and the original call may already have billed. Once the
record is gone, even the same key can start and bill another call. Start fresh
only if the founder has authorized another potentially billable run. Other
providers have no async mode and OS forwards the flag to them unchanged.

## More providers

`GET /tools` lists the low-level providers. Do not use `/tools/apollo`,
`/tools/instantly`, or `/tools/*-ads` for normal outreach or ads workflows;
use `/outreach/skill` or the selected channel's `/ads/{source}/skill` instead.
