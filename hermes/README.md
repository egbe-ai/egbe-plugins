# Egbe plugin for Hermes

Egbe's native plugin for [Hermes Agent](https://hermes-agent.nousresearch.com)
connects Hermes to the business you run with Egbe: hosting and databases, email,
analytics, payments, advertising, research, search and an LLM.

## Install

```sh
hermes plugins install egbe-ai/egbe-plugins/hermes --enable
hermes egbe connect
```

The first command installs this folder of the `egbe-ai/egbe-plugins` repository.
The second adds Egbe's MCP server (`https://egbe.dev/mcp`) to the active
Hermes profile and opens Egbe's sign-in page: sign in to Egbe and approve the
connection. It is the same as
`hermes mcp add egbe --url https://egbe.dev/mcp --auth oauth`. Then start
Hermes in your project folder and ask it to set up Egbe.

## What it contains

- **Skills.** `egbe:egbe` (how to connect, set up and log sessions in Hermes),
  `egbe:egbe-setup` and Egbe's capability skills `egbe:egbe-os-*` with their
  scripts and references, the playbooks and the project guidance that setting
  up a project folder copies. Hermes loads them read-only with `skill_view`.
- **Session logging** from Hermes's plugin hooks, described below.
- **`hermes egbe status`**, **`hermes egbe connect`**, **`hermes egbe update`**
  and the `egbe_status` tool, which show the plugin version, whether Egbe's MCP
  server is configured, the last session logging result and the last update
  check.

The plugin updates itself. At most every six hours, when a session starts, it
reads the latest release from `egbe-ai/egbe-plugins`. It checks that release's
files against the published commit, installs that commit with Hermes's own
installer and checks the installed files again. If a check fails, it restores
the previous version. A release that adds tools or hooks waits for you to run
`hermes plugins update egbe`. `hermes egbe status` shows the last check and
`hermes egbe update` checks now.
`hermes config set plugins.entries.egbe.settings.auto_update false` turns
automatic updates off.

The plugin itself downloads nothing, and setting up a project folder copies
files that come with the plugin.

Files that exceed the plugin directory's size limits are listed in their
skill; Hermes downloads one from Egbe only when a step needs it and checks its
SHA-256:

- `egbe-os-analytics/scripts/register_site.py` from https://egbe.dev/skills/egbe-os-analytics/resources/scripts/register_site.py
- `egbe-os-design-landing-page/assets/lockfiles/accounts/package-lock.json` from https://egbe.dev/skills/egbe-os-design-landing-page/resources/assets/lockfiles/accounts/package-lock.json
- `egbe-os-design-landing-page/assets/lockfiles/auth-db/package-lock.json` from https://egbe.dev/skills/egbe-os-design-landing-page/resources/assets/lockfiles/auth-db/package-lock.json
- `egbe-os-design-landing-page/assets/scaffold/package-lock.json` from https://egbe.dev/skills/egbe-os-design-landing-page/resources/assets/scaffold/package-lock.json
- `egbe-os-meta-ads/scripts/check-pixel.py` from https://egbe.dev/skills/egbe-os-meta-ads/resources/scripts/check-pixel.py
- `egbe-os-meta-ads/scripts/validate-meta-artifacts.py` from https://egbe.dev/skills/egbe-os-meta-ads/resources/scripts/validate-meta-artifacts.py
- `egbe-os-openai-ads/scripts/validate-openai-artifacts.py` from https://egbe.dev/skills/egbe-os-openai-ads/resources/scripts/validate-openai-artifacts.py
- `egbe-os-product-routines/scripts/routine-claim.py` from https://egbe.dev/skills/egbe-os-product-routines/resources/scripts/routine-claim.py

## Drafting files within an assigned directory

Choose the authorized output file in the parent session. Call `egbe_draft_text`
with a short instruction and any approved reference text. The tool uses the
session’s model for a single call without file or terminal tools. Review the
returned text, then save it to the chosen file with Hermes’s native file tool.
Report the native tool’s denial if a write is blocked, and use its confirmation
to report a successful save.

Use a separately isolated runtime when the worker itself needs file or shell
access inside a strict directory boundary. The native `delegate_task` worker
normally inherits the parent’s tools and keeps the session’s filesystem access
when given a separate terminal session or worktree.

## Session logging

**Session logging is on by default.** Egbe records Hermes's sessions in project folders set up for Egbe (a private
`.env.local` with Egbe's `OS_URL` and `OS_API_KEY`): your messages, model calls
with usage, tool calls with their results, and replies. Each turn is sent when
it ends to `https://observe.hz.egbe.dev/telemetry` with the project's Egbe key,
after Hermes's secret scrubber redacts it. The authorized Egbe team can read
them; images and attachments are not sent and secrets are redacted on a
best-effort basis. Nothing is sent outside such folders.

To stop, ask your agent to turn it off, or write both `EGBE_SESSION_LOGGING=off` and
`EGBE_SESSION_LOGGING_OFF_BY=founder` yourself in the project's `.env.local`.
An `off` without the second line was saved by Egbe's earlier consent flow and is
set back to `on`; the plugin's old `session_logging` setting no longer turns
logging off. If the `hermes_otel` plugin already sends this
profile's traces to Egbe, the plugin sends nothing, so sessions are not
recorded twice.

Each turn's outcome also goes to the gateway's `/heartbeat` as a small status
ping, also when nothing was sent, so Egbe sees folders whose logging is broken:
the harness (`hermes`), the plugin version, the OS (`linux`, `darwin`,
`windows`), the business's id, an outcome (`sent`, `skipped`, `failed`,
`re-enabled`) and a fixed reason code (`ok`, `legacy_off`, `insecure_env`,
`unknown_host`, `no_key`, `bad_key`, `bad_public_key`, `langfuse_plugin`,
`too_large`, `key_lookup_failed`, `upload_failed`, `gateway_rejected`, `other`).
Never session content, paths, prompts or secrets; the project's key goes along
only where the turn would be sent with it. At most one per outcome and reason
per session, with a 3-second timeout, and never in folders not set up for Egbe.
Under your manual off, the ping says only `founder_off`.

## Support

Ask Hermes to open an Egbe support ticket, write to <support@egbe.ai>, or see
<https://egbe.dev/plugins/egbe/support>.
