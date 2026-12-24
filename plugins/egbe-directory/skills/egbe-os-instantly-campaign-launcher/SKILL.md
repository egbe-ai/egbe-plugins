---
name: egbe-os-instantly-campaign-launcher
description: Prepare, explicitly activate, observe and recover project-owned Instantly email campaigns and reply queues; inspect assigned sender state.
version: 1.3.7
user-invocable: true
metadata:
  egbe-when: "Use for Instantly campaign preparation, activation, replies, observation or recovery."
  egbe-visible: "true"
  egbe-title: "Email outreach"
  egbe-description: "Operate scoped email campaigns, imports, reply queues and factual campaign observations."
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


# Instantly campaign operations

Use the operation the task calls for; preparing a campaign is not authorization
to activate it, add recipients, reply, or install recurring jobs. Existing
research, copy, lists and run state are valid inputs. This capability does not
select a business goal or decide an outcome from reply rate.

Requires Node 24+ (`node:sqlite`), `OS_URL` and `OS_API_KEY`. Use the project
OS connection, not personal provider keys. Missing credentials are a blocker,
not permission to send cold outreach through Mailu or a trust-domain mailbox.

Before importing recipients, read authenticated `GET /outreach/instantly/pricing`
and disclose the submitted-contact count and estimate within the authorized budget.
Default allocation is $47/1000 submitted contacts in accepted imports, including
accepted duplicates/skips, plus 15% Egbe fee ($0.05405/contact). Sending and
replies are included in this allocation. Optional accepted verification attempts
use $47/1500 plus fee (about $0.0360333/attempt). Read
[pricing and recovery](references/instantly-ops.md#price-before-import) for the
configured tariff, free paths and uncertain outcomes. A rate does not authorize spend.

When the founder's limit also covers other paid steps, such as Apollo enrichment, read
those prices too and total every step before the first paid one. Over the limit,
start none, even one that fits: give the total and ask for a smaller scope or a
higher limit. If a price read fails, start no paid step, tell the founder that
nothing ran and what comes next, and do not compare the defaults with the limit or
offer to run on them. See "Work within an authorized amount" in `egbe-os-wallet`.

Read only the reference needed for the operation:

- [Campaign operations](references/instantly-ops.md): preparation/activation,
  sender selection and state, pagination, date-filtered reads, rendering, verification,
  imports and safe cleanup.
- [Reply handling](references/reply-handling.md): queue actions, confirmed
  opt-outs, same-thread sends and uncertain-send recovery.
- [Observation and scheduling](references/observation-and-scheduling.md):
  factual metrics, configured protection, optional jobs and verification.
- [Run state](references/run-state.md): executable configuration, artifacts,
  identity, handoff and replenishment; includes the [spec scaffold](references/run-spec-template.json).

For activation, readiness to continue, or protection recovery, read
[configured protection](references/observation-and-scheduling.md#configured-operational-protection)
to check what the bundled monitor supports and what its state actually proves.

## Through the Egbe connector

Through the connector alone, observe without changing anything: the reads in
[campaign operations](references/instantly-ops.md#paginated-and-date-filtered-reads)
(campaigns, accounts, a campaign's leads and emails) with their cursor rules,
`GET /outreach/instantly/campaigns/{id}`,
`/campaigns/{id}/analytics`, `/campaigns/{id}/sending-status`, and the
assigned-sender and exclusion reads, all below `/outreach/instantly`. Report
them as provider observations at their read time; they are not the run's
`outreach.db` history, so do not compute conclusions that need it. Preparation,
activation, imports, replies, opt-out handling and monitoring run the bundled
Node scripts against the run's files and `outreach.db`, and need a set-up
project workspace: in a persistent project workspace not set up yet, call
`egbe_local_setup`; otherwise tell the founder which step needs it. Do not
reproduce those writes with raw requests.

Keep the owning run under
`egbe-docs/marketing/campaigns/instantly/<run_key>/`. Before continuing, read its
manifest and state files and query the project `outreach.db`, next to the run
directories, only through the read-only `scripts/outreach-report.js`
([usage](references/observation-and-scheduling.md#collect-facts-for-one-run)).
If it reports the database missing, say so; do not search the workspace or open
SQLite with inline code. Bundled scripts treat missing history after sending as a
blocker, not something to recreate. JSON checkpoints and queue
files remain active state, not disposable duplicates. Use only the run's
campaign IDs. Registry/gateway ownership is the tenant authority; local
manifest/tags narrow the run and detect conflicts, but do not grant access.

Commands return observations and operation evidence. Check readbacks and
incomplete actions before reporting success. Preserve contacts/messages/state
in the access-controlled project repository, credentials outside Git, and one
active executor when transferring work. Keep the current plan and decisions in
the existing project context, without a second preflight/log/lessons package.

A confirmed activation, or the first observation of a live campaign, is a
milestone: before writing the reply that reports it, read
**egbe-os-product-routines** → `references/run-preset.md`, "Offer a Business
Loop", and end that reply as it says.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-instantly-campaign-launcher/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-instantly-campaign-launcher/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `scripts/conclude-campaign.js`
- `scripts/install-crons.js`
- `scripts/launch-campaign.js`
- `scripts/lib/campaign-metrics.js`
- `scripts/lib/confirmed-opt-outs.js`
- `scripts/lib/connection-identity.js`
- `scripts/lib/create-once.js`
- `scripts/lib/gtm-identity.js`
- `scripts/lib/helpers.js`
- `scripts/lib/html-body.js`
- `scripts/lib/instantly-client.js`
- `scripts/lib/outreach-db.js`
- `scripts/lib/recipient-exclusion/index.js`
- `scripts/lib/reply-queue.js`
- `scripts/lib/run-config.js`
- `scripts/lib/sender-selection.js`
- `scripts/monitor-campaign.js`
- `scripts/outreach-report.js`
- `scripts/replenish-leads.js`
- `scripts/reply-worker.js`
- `scripts/run-cron-job.js`
- `scripts/send-reply.js`
