---
name: egbe-os-notifications
description: Read platform notifications and mark them read.
metadata:
  egbe-when: "Use to review notices affecting the business."
  egbe-category: "Business operations"
  egbe-visible: "false"
  egbe-title: "Project notices"
  egbe-description: "Read updates and notices from Egbe about your project."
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


# Notifications

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Wallet notices cover low spendable balance, balance recovery and automatic pauses of campaigns or other advertising assets. Check for unread notices at the start of each turn with the founder about a connected business. They stay available while the wallet is paused.

```text
egbe_read(path="/notifications/wallet", query={"unread": true}, business="<business id>")
egbe_write(method="POST", path="/notifications/wallet/123/read", business="<business id>")
```

The REST equivalents are `GET /notifications/wallet?unread=true` and `POST /notifications/wallet/123/read`. For a founder-wide connection, pass the business through `X-Egbe-Business`. To read older pages, pass the returned `data.before` as the `before` query parameter.

Share each new alert with the founder, including the observed time, amount and available action. Explain that reserved funds can change and check the current balance before recommending a campaign restart. On a later turn, acknowledge only alerts shown in an earlier message. If the client blocks acknowledgment, avoid repeating alerts already shown in that conversation.

## Project inbox

The separate project inbox covers system and Egbe team notices such as deploys, limits and capability updates.
Authenticate with `Authorization: Bearer $OS_API_KEY`. Base URL: `https://egbe.dev`.

## Read your inbox

```bash
# all notifications (newest first)
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/notifications" -s

# only unread
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/notifications?unread=1" -s
```

Each item has `id`, `title`, `body`, `level` (`info`/`warning`/`action`),
`read_at` (null = unread), `created_at`.

## Mark one read

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/notifications/123/read" -s -X POST
```
