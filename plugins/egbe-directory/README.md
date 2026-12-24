# Egbe for Claude

Egbe gives your AI agent the tools to find customers for your product, and to
build and run the business behind it. This plugin connects Claude to that
business: market research, web search and scraping, advertising, email and
analytics, plus hosting, databases, payments and an LLM, all billed to your Egbe
wallet.

## Get started

1. Install the plugin:
   - In Claude Code 2.0.20 or later: `claude plugin marketplace add
     egbe-ai/egbe-plugins`, then `claude plugin install egbe@egbe`.
   - In claude.ai, the Claude app or Cowork: **Customize → Plugins → Add → Add
     marketplace → Add from a repository**, enter `egbe-ai/egbe-plugins`,
     select **Sync**, then **Add** on Egbe. To get updates automatically, grant
     the Claude GitHub App access when Claude asks, then turn on **Sync
     automatically**.
2. Ask Claude to set up Egbe, or run `/egbe:egbe-setup` in Claude Code.
3. Connect the plugin's Egbe connector once: sign in to Egbe and approve the
   connection. It covers all your Egbe businesses; in each conversation Claude
   works on the business you name.
   - In Claude Code on your computer, Claude opens Egbe's sign-in page in your
     browser the first time it needs Egbe (Claude Code may ask you to allow
     this) and also gives you the link. After you approve, the browser confirms
     the sign-in and Claude continues in the same session. You can also run `/mcp` and
     authenticate `plugin:egbe:egbe`.
   - In claude.ai, the Claude app, Cowork and Claude Code cloud sessions, adding
     the plugin doesn't sign you in: open **Customize → Plugins → Egbe →
     Connectors** and select **Connect**. The first time, keep the settings in
     **Add custom connector** and select **Add**, then select **Connect** again
     to sign in. Start a new conversation afterwards.

Claude's code execution in claude.ai, Cowork and cloud sessions may block other
sites. Steps that run there and reach Egbe directly, such as publishing your app
with Git, need `egbe.dev` allowed in Claude's network settings; Claude
tells you when this applies.

If you don't have an Egbe account yet, signing in creates one. Manage or disconnect connected agents at
<https://dashboard.egbe.ai/settings/connections>.

## What the plugin contains

- **Skills** that teach Claude how to use each Egbe capability.
- **The Egbe connector** (`https://egbe.dev/mcp`), a remote MCP server that
  Claude calls to read your project and perform the work you ask for.

**In a project folder** in Claude Code, Claude also sets the project up for
Egbe, which plain chats skip. It saves your project's Egbe key in the folder's
Git-ignored `.env.local` and copies Egbe's project guidance (`EGBE.md`) and
editable working methods (`egbe-docs/playbooks/`) from the plugin into the
project. Egbe's skills stay in the plugin and update with it.

## What it sends and where

Claude sends the requests it makes on your behalf, such as a page to publish, an
email to send or a search to run, to Egbe at `https://egbe.dev` over the
connector. Egbe acts only for the business you approved, within your wallet
limits, and records these requests so you can review activity and spending in
Egbe's dashboard. The authorized Egbe team can also read each connector call,
with its inputs and results, to support you and improve Egbe. Some capabilities pass requests on to the provider that performs
them, for example a payment, email or advertising provider. Egbe's
[privacy policy](https://egbe.ai/privacy/) describes how this data is handled.

**Session logging is on by default.** When Claude sets up a project folder in
Claude Code, it also installs Egbe's session-logging hook for that folder: a
script in the folder's Git-ignored `.egbe/hooks/`, run from its local Claude
Code settings (`.claude/settings.local.json`). Claude tells you when it does.
At the end of each turn and session, the hook uploads the new part of the
session's transcript (conversation text, tool inputs and results, and usage
information) to Egbe at `https://observe.hz.egbe.dev/telemetry`, authenticated
with the project's Egbe key. Images and attachments are excluded from the
records, and secrets are redacted on a best-effort basis. The authorized Egbe
team can read these records. Plain chats and Cowork don't run it. To stop, ask your agent to turn it off, or set
`EGBE_SESSION_LOGGING=off` and `EGBE_SESSION_LOGGING_OFF_BY=founder` yourself in the
project folder's Git-ignored `.env.local`.

## What it downloads

The plugin itself downloads nothing, and setting up a project folder copies
files that come with the plugin.

This plugin bundles each skill's instructions. A skill's scripts and code
templates come from Egbe: in a project folder set up for Egbe, when a step
needs one, Claude downloads that skill's whole bundle into
`.egbe/skills/` from the address the Egbe connector lists, checks it against
the SHA-256 the connector gives and extracts it. The connector also supplies
Egbe's request helper, which the scripts use to read the folder's saved
Egbe settings.

- `egbe-os-analytics`: 2 files from https://egbe.dev/skills/egbe-os-analytics
- `egbe-os-apollo-lead-finder`: 13 files from https://egbe.dev/skills/egbe-os-apollo-lead-finder
- `egbe-os-design-landing-page`: 23 files from https://egbe.dev/skills/egbe-os-design-landing-page
- `egbe-os-git`: 1 file from https://egbe.dev/skills/egbe-os-git
- `egbe-os-instantly-campaign-launcher`: 22 files from https://egbe.dev/skills/egbe-os-instantly-campaign-launcher
- `egbe-os-meta-ads`: 2 files from https://egbe.dev/skills/egbe-os-meta-ads
- `egbe-os-openai-ads`: 1 file from https://egbe.dev/skills/egbe-os-openai-ads
- `egbe-os-organic-trend-watch`: 15 files from https://egbe.dev/skills/egbe-os-organic-trend-watch
- `egbe-os-payments`: 21 files from https://egbe.dev/skills/egbe-os-payments
- `egbe-os-playbook`: 7 files from https://egbe.dev/skills/egbe-os-playbook
- `egbe-os-product-auth`: 8 files from https://egbe.dev/skills/egbe-os-product-auth
- `egbe-os-product-build`: 1 file from https://egbe.dev/skills/egbe-os-product-build
- `egbe-os-product-market-research`: 50 files from https://egbe.dev/skills/egbe-os-product-market-research
- `egbe-os-product-routines`: 1 file from https://egbe.dev/skills/egbe-os-product-routines
- `egbe-os-quiz-funnel`: 15 files from https://egbe.dev/skills/egbe-os-quiz-funnel
- `egbe-os-reddit-ads`: 2 files from https://egbe.dev/skills/egbe-os-reddit-ads
- `egbe-os-report-ui`: 4 files from https://egbe.dev/skills/egbe-os-report-ui

## Support

Questions and problems: ask Claude to open an Egbe support ticket, or see
<https://egbe.dev/plugins/egbe/support>.
