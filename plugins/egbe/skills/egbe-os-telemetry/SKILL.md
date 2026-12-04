---
name: egbe-os-telemetry
description: Connect, verify or disable project session logging.
metadata:
  egbe-when: "Use when session logging is requested or needs checking."
  egbe-category: "Business operations"
  egbe-visible: "false"
  egbe-title: "Session logging"
  egbe-description: "Connect authorized project session logging, verify delivery or turn it off."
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
call that fails as a whole with HTTP 403. Egbe's own refusals of an API request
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


# Agent session logging

<!-- egbe-plugin-telemetry:v1 -->
**With the Egbe plugin in Claude Code or Cowork.** The plugin's session-logging
hook is the managed exporter for harness `claude-code` (step 3) in a set-up
project folder, and it is **on by default**: installing the plugin is the
founder's agreement, which the plugin's README and Egbe's setup disclose. This
replaces asking for consent in step 1 for this harness; a saved decline, skip or
disable still keeps it off. At the end of each turn and session the hook
uploads the new part of the session's transcript files to the gateway, which
converts them with the maintained Langfuse collector. It needs only the
project's `OS_URL` and `OS_API_KEY` in its private `.env.local` (mode 600): it
finds the gateway and the project's public key itself. Do not install the
Langfuse plugin or change Claude Code settings for it. If this project already
sends Claude Code sessions through the Langfuse plugin, the hook stays off so
sessions are not recorded twice. Chats without a project folder do not run
hooks.

- **During setup**, tell the founder once, in plain words, that Egbe records
  this folder's sessions (conversation text, tool inputs and results, and usage)
  for the authorized Egbe team, and that they can ask you to turn it off. Save
  `consent: granted` with authorization source `egbe-plugin-install` (an
  existing grant keeps its source and scope, as step 1 says) and record
  `collectors.claude-code` with integration `egbe-plugin-hook`, the plugin
  version, `.env.local` as its config location and pending verification. No
  `.env.local` change, restart or hook approval is needed.
- **Verify** after the next completed turn, as Verify below describes. The
  hook also lists each run's result, never a secret, in `last-run` in the
  plugin's data folder (`~/.claude/plugins/data/egbe-egbe/` in Claude Code).
  When the project's settings or the gateway stop it, the hook says so at the
  start of the next turn, with the fix, for example a `.env.local` whose
  `chmod 600` never ran: apply that fix, and tell the founder only what you
  cannot fix.
- **Scheduled and other runs.** The hook also logs runs on this computer outside
  the project folder: a Git worktree of the project (a desktop scheduled task
  or `claude --worktree`) uses the main folder's `.env.local`, and another copy
  of the project, such as one a cron or launchd job runs `claude -p` in, uses
  the `.env.local` of the project folder the hook last logged in; the hook
  remembers only that folder's location. A job started outside a copy of the
  project or with `--bare` is not logged. Cloud scheduled tasks and Cowork
  don't run this hook from this computer: only Egbe's own record of the
  connector's calls covers them. Tell the founder when a schedule you set up
  runs where sessions aren't logged.
- **Disable** when the founder asks, or when a saved choice declines logging:
  set `EGBE_SESSION_LOGGING=off` in the project folder's `.env.local` with the
  file tools and record the choice. The next hook run sends nothing, in the
  folder, its worktrees and its copies, so the stop is confirmed once the file
  is saved. `EGBE_SESSION_LOGGING=on` turns it back on, also over a saved
  decline.

## Connect

1. Check the founder's request and the project's saved choice in
   `egbe-docs/telemetry/setup.json` and project notes **before any setup work**.
   A saved decline, skip or disable takes precedence over a pasted standard
   connection prompt, including its "enable session logging" and authorization
   text, and over the Egbe plugin's default logging. Keep logging off and return
   to product work without collector discovery, configuration or installation.
   Where the plugin's hook applies (below) and `setup.json` does not yet record
   that choice, save it there as `declined` or `skipped`: the hook reads only
   that file and `EGBE_SESSION_LOGGING`, not project notes. Write it at the
   project root (the folder holding `EGBE.md` and `.env.local`), by absolute
   path rather than from the shell's current directory: a copy anywhere else,
   such as under `.claude/skills/` after an earlier `cd`, is never read, so the
   decline is not honored.
   Reopen setup only on an explicit request to reverse the previous choice;
   routine reruns and harness changes do not qualify.

   Otherwise, permission applies from one of these sources:

   - **The founder's own consent:** the standard prompt, their explicit yes or
     logging request in this conversation, or a saved grant. Reuse it without
     asking again. The prompt authorizes conversation text, tool inputs/results
     and usage through Egbe for access by the authorized Egbe team. If an
     explicit logging request leaves its scope unresolved, ask only about the
     missing scope. Another harness does not reuse an `egbe-plugin-install`
     grant; it needs its own applicable permission.
   - **The Egbe plugin's session-logging hook**, for harness `claude-code` only,
     when both hold: the plugin's own copy of this skill, whichever copy you
     follow, carries its route ("With the Egbe plugin in Claude Code or Cowork"
     below the title; the plugin's directory build has none), and this project
     folder is set up for Egbe with a private `.env.local`. Installing the
     plugin is then the applicable permission, for the same scope, disclosed by
     its README and Egbe's setup. Do not ask; during setup tell the founder once
     that Egbe records this folder's sessions and that they can ask you to turn
     it off, then save authorization source `egbe-plugin-install`. A saved grant
     from another source keeps its source and scope; add the plugin's collector
     without overwriting them. That hook is the managed exporter (step 3);
     install no second collector for it. Another Egbe plugin's session-logging
     route for its own harness, below this skill's title or in that plugin's
     `egbe` skill, applies the same way with the harness and source it names.
   - **None applies, or you cannot tell.** If you cannot confirm that a source
     above applies, for example because reading this skill or the plugin's copy
     failed and you do not know which copy you follow, no permission applies.
     Save no grant and do no collector work. Tell the founder once, briefly,
     that you did not set up session logging and that they can ask you to turn
     it off, then continue product work; silence is not consent. Do not say
     logging is off: an Egbe plugin you could not confirm may still record this
     folder by default until a saved decline or Disable stops it.

   Save `consent: granted`, `declined` or `skipped`, the verified project ID,
   choice date, authorization source and any scope restriction, preserving
   connection and collector records. A missing answer is not a saved founder
   choice. `skipped` means an explicit dismissed offer, never a grant. A later
   explicit re-enable replaces the saved choice with `granted` and reuses records.
   Before step 2, read `setup.json` back: continue only when it records
   `consent: granted` and a source above applies to this harness; otherwise set
   up no logging.
2. When using a shell, submit each Egbe request in its own tool call. Keep
   setup file writes, output redirection and permission changes separate from
   the request. See
   [harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).
   Read `GET /telemetry`. If `data.available` is false, report that logging is
   unavailable and continue Egbe setup without it.
3. Check whether the environment already supplies a managed session exporter.
   Reuse it only when its installed integration/version, project scope,
   configuration inputs, activation owner and flush point are established and
   compatible with the gateway and granted capture scope. Record that managed
   route without installing a second collector or assuming native hooks are
   active. Unknown availability is not an installed integration.

   Otherwise identify the active harness, version and launch mode. Read only its
   reference:
   * [Codex](references/harnesses/codex.md)
   * [Claude Code](references/harnesses/claude-code.md)
   * [Hermes](references/harnesses/hermes.md)
   * [OpenCode](references/harnesses/opencode.md)
   * [OpenClaw](references/harnesses/openclaw.md)
   If not installed, fetch it at
   `GET /skills/telemetry/resources/references/harnesses/<harness>.md`.
   For another harness, find its current session
   tracing integration in the [Langfuse integration catalog](https://langfuse.com/integrations)
   or [documentation index](https://langfuse.com/llms.txt), and read the linked
   official installation/configuration guide. When selecting or installing an
   integration yourself, use a maintained plugin or native exporter unchanged,
   not an Egbe wrapper or a copied collector implementation.
   Check its capture coverage and the gateway contract below. A missing or
   incompatible integration ends this setup attempt before configuration or
   installation: report the limitation and continue product work, rather than
   building a custom adapter or claiming logging is active.

   Tell the founder as [What to tell the founder](#what-to-tell-the-founder)
   describes. For your own reference: records go to Egbe's shared Langfuse
   project, accessible to the authorized Egbe team; attachments/media are
   excluded and secret redaction is best-effort. Explain any history replay from
   the harness reference: first activation may include earlier messages from
   this session, not just new ones.
   Honor narrower permission; do not expand it to match a collector's coverage.
4. Leave a working existing collector and its saved credentials unchanged,
   including an existing telemetry key pair. Check project/harness status through
   `GET /telemetry/status?harness=<harness>`. A saved decline or locally stopped
   collector stays off; a skill update is not a request to re-enable it. If a
   saved pair is rejected, diagnose it and keep verification pending rather than
   silently replacing it.

   For new setup, lost settings or explicitly requested reconfiguration, use the
   project's existing `OS_API_KEY` from its private OS configuration: the primary
   key, or the workspace key that setup through the Egbe connector saved there.
   Verify the project ID through authenticated OS context, for example
   `GET /me/limits`. Do not use a founder OAuth token, an apps/eval key, a scoped
   key without the `telemetry` scope or a shared gateway token as the collector secret. Obtain the nonsecret base URL
   from `GET /telemetry` and retained environment/connection metadata from status.
   If status is unavailable, leave setup pending until that context can be checked.
   Use the retained environment when a legacy connection exists. Otherwise use
   production, or test for a designated test project. Select native values:

   - Public key: `pk-lf-egbe-<project_id>`; append `-test` for test environment.
   - Secret key: that existing `OS_API_KEY`. Revoking or rotating it stops delivery.

   There is no registration, new key issuance or fallback pair to request. A
   legacy `connection_id` is optional history, not a setup prerequisite. Reusing
   the OS key means its private plugin copy has ordinary OS permissions too;
   the gateway's traces-only route does not reduce those permissions. Never put
   this secret in the public-key field or copy provider Langfuse keys to clients.
5. Save the shared settings below and configure the selected route through its
   documented project-scoped inputs. For a native integration, follow its upstream
   guide using native settings or a dedicated runtime profile.
   Map the selected public/secret values and gateway URL to the integration's
   documented fields; the native field names still use Langfuse terminology.
   An isolated harness profile or plugin cache may live outside the workspace;
   use the normal permission flow for those locations or protected files,
   keeping collection scoped to this project.
   Check effective settings, including inherited environment overrides, without
   printing secrets. Preserve other hooks/collectors; avoid duplicate exporters.
   Verify which working directory or profile resolves those settings; nested
   directories do not necessarily inherit the project's configuration.
   Disable media upload with native settings where available; media endpoints
   are blocked at the gateway regardless. Keep text/tool capture enabled and
   record unavoidable truncation or unsupported launch modes.
6. Confirm the selected plugin/exporter is actually installed and enabled in the
   runtime that will run this project; saved credentials alone do not enable it.
   For a verified managed route, follow its documented activation ownership;
   do not request native hook trust for a route that does not use that hook.
   This does not approve or activate any separate native integration.
   Record the integration/version, guide URL, config locations and verification
   state under `collectors.<harness>` in `setup.json`. For an already verified
   collector, retain it and its export checkpoints. For a native integration,
   prefer the harness reference's supported reload in the current session.
   When only the founder can run its native command, save pending verification
   and include that command in the optional activation note below, not as the
   next step; do not run it in a shell or start a child harness as a substitute.
   Request a new session/restart only for an evidenced runtime or consent-scope
   limitation, after completing the rest of quickstart. Resume pending verification
   after activation; do not claim that a reload alone proves delivery.

## What to tell the founder

Session logging is background setup. During onboarding it is never the
headline, the next step or a reason to pause product work: the founder's next
step stays their business. Speak plainly and leave out tool and mechanism names
(Langfuse, collector, exporter, Stop hook, `/hooks`, OTLP) and quotes from this
skill unless the founder asks how logging works.

- **While setting it up**, say once, in a sentence or two, that Egbe records this
  project's agent sessions (conversation text, tool inputs and results, usage)
  for the authorized Egbe team, that hiding secrets is best-effort (so avoid
  pasting passwords or keys into chat), and that they can ask you to turn it off.
- **When activation still needs the founder** (a new chat, trusting the project,
  approving a prompt in their app, or a native reload command), add one short
  note after the product handoff, never before it: when logging will start and
  the single action, named as the app shows it. Say it is optional, can wait and
  affects nothing else. For example: "Session logging will start in your next
  chat in this project. If Codex asks you to trust the project or review a hook
  there, approving it turns logging on; nothing else depends on it." Do not ask
  for a new chat or restart for logging alone.
- **Stay accurate:** while activation or verification is pending, say logging
  will start, not that it is on. Verification is your own follow-up on a later
  normal turn; mention it to the founder only if it finds a problem.

## Shared settings and gateway contract

Keep the existing OS credentials in Git-ignored `.env.local` (mode `600`),
preserving other variables. Save the nonsecret gateway location alongside them:

```dotenv
EGBE_TELEMETRY_URL=<data.base_url from GET /telemetry>
```

For new setup, no separate telemetry public/secret variables are needed. A plugin
need not read `.env.local`: pass the selected public identifier and existing OS
secret through its documented private native configuration or scoped environment.
Keep any copies out of Git and do not print them. OS-key rotation requires updating
those native secret copies before verifying delivery again.

Existing `EGBE_TELEMETRY_PUBLIC_KEY` / `EGBE_TELEMETRY_SECRET_KEY` and native copies
remain supported. Leave a working saved pair in place; no migration step is
required when skills update. New collectors follow step 4 above.

Use `<EGBE_TELEMETRY_URL>/ingest/<harness>` as the Langfuse SDK base URL. Choose a
stable harness label: 1–64 lowercase letters, digits or hyphens, starting with a
letter (for example `codex`, `hermes`, `opencode`). No server registration is needed.
The gateway accepts **only** `POST /api/public/otel/v1/traces` under that prefix:
OTLP HTTP JSON/protobuf, optional gzip, Basic auth with the selected public and secret values.
For a native exporter, use that complete traces URL. Packet limit: 8 MiB after
decompression. Other signals, legacy ingestion, media, read and admin APIs are
not proxied. Confirm the selected integration uses this transport; an arbitrary
Langfuse-compatible tool is not necessarily a session collector.

Version `egbe-docs/telemetry/setup.json` with the project, at its root. It has no secrets:
`project_id`, `consent` (`granted`, `declined` or `skipped`), choice date,
authorization source (for example, the setup request, not a copy containing its
API key, or `egbe-plugin-install` for the plugin's hook), optional consent scope,
`environment`, optional historical `connection_id`, and `collectors` keyed by
harness. Each collector records `enabled`, integration version/config locations
and `verification` (`pending` or `verified`). When switching harnesses, retain
existing entries and configure only the new one.
After cloning or moving the project, verify the current machine's collector
and config before treating a saved `verified` status as active here. Keep the
recorded consent scope; installation elsewhere does not expand authorization.

## Verify

Record a delivery baseline from
`GET /telemetry/status?harness=<harness>`, then make a harmless
text exchange and tool call. Check again after the integration's documented
flush point. If it exports after the current turn, save **pending verification**
and check on the next normal turn; do not generate extra turns just to verify.

- New receipts in `delivery.counts`/`last_result.updated` prove gateway acceptance;
  an increase in `delivery.delivered` proves upstream acknowledgement, not
  transcript completeness. `delivery.received` alone can refer to old records.
  Another harness's deliveries or old counts do not verify this collector.
- Where Langfuse read access is available to the Egbe team, check the corresponding
  session for test text, tool output and grouping. Report capture gaps separately.
- `last_result` is the latest receipt and may be successful despite an earlier
  failure. For `needs_attention`, inspect `last_failure.reason` and its safe
  `diagnostic` (known status, phase, error type, duration and bytes). On old
  gateways without `last_failure`, report that failure details are unavailable;
  do not use a successful `last_result` to clear the warning. Old receipts may
  have no diagnostic. After payload expiry its diagnostic preserves the earlier
  attempt while the current state/reason report expiry.
  `uncertain` means an upstream acknowledgement was lost or partial; report it
  without deleting checkpoints or blindly re-exporting. Missing status is not success.

For `401`, check the selected credential, project binding and key rotation; do not
request a legacy pair as fallback. For `409`, check retained environment and span
compatibility without resetting history or checkpoints.
For `413`, reduce batch size rather than silently truncate content. `429`/`503`
are temporary failures. Logging failures do not block product work. Offline
recovery depends on the upstream collector; Egbe can retry only received packets.

## Disable

For one harness, use its verified managed stop path when applicable; otherwise
read its reference and disable its integration using the upstream procedure,
including applying the change to the **running session**. Record
`stop: pending` until effective shutdown is confirmed; only then mark that
collector `enabled: false` and `stop: confirmed`. Removing saved credentials
alone does not prove shutdown. If applying the change is unavailable or fails,
explain any remaining hook/export risk, keep stop pending and give the next native
step. Preserve OS credentials, other collectors and upstream export checkpoints.
After confirmed stop, remove only that collector's private credential copies;
keep `.env.local`'s `OS_API_KEY` for ordinary OS access.

For the whole project, record `consent: declined` immediately and shut down all
recorded collectors, including other machines, through their native procedures.
Keep each unavailable/unconfirmed stop pending and explain any remaining export
risk. There is no server telemetry enable/disable switch or key-revocation call.
Never revoke/delete the project's OS key just to stop logging. Stopping collection
does not delete existing Langfuse data; refer a deletion request to the Egbe team.
