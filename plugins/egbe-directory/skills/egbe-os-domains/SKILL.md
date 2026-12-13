---
name: egbe-os-domains
description: Assign/move .egbe.app addresses or arrange admin setup of custom domains.
metadata:
  egbe-when: "Use when a deployed app needs a named address or domain change."
  egbe-category: "Development & hosting"
  egbe-visible: "true"
  egbe-title: "Website addresses & domains"
  egbe-description: "Choose or move your .egbe.app address, or arrange a custom domain with help from the Egbe team."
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


# Your app's public address

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Every app you deploy always has a **canonical host** — `my-app-e64a1fbe2153.n.egbe.app`.
It works, but it carries your instance id, so it reads like plumbing rather than
a product.

A **domain** is a second, prettier address layered on top: `my-app.egbe.app`.
Both point at the same app. The canonical host never stops serving, so attaching
or releasing a domain can't take your app down.

Base URL: `https://egbe.dev`. Authenticate every call with
`Authorization: Bearer $OS_API_KEY`.

## You usually don't have to do anything

Your **first deploy claims a domain for you** from the app's slug: deploy
`my-app` and it comes up on `https://my-app.egbe.app`. The deploy response and
`GET /deploy/<slug>` both carry it:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app" -s
# data: { "host": "my-app-e64a1fbe2153.n.egbe.app",   <- canonical, always serves
#         "domain": "my-app.egbe.app",                <- the alias, null if none
#         "url": "https://my-app.egbe.app" }          <- give THIS to customers
```

Always hand customers `url`. It is the domain when you have one and falls back to
the canonical host when you don't, so it is correct either way.

## Choosing a different name

Use the founder's selected name or recorded naming delegation. Otherwise suggest
available alternatives without claiming availability before verification,
recommend one and wait for a choice or delegation, once or throughout this
business. A taken name is not permission to silently choose another public brand.
Apply the same decision boundary before releasing or redirecting an established
customer-facing address; return unresolved choices to the caller when needed.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/domains" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"slug":"my-app","name":"acme"}'      # -> https://acme.egbe.app
```

**One app holds one name.** If the app already has one (check `GET /domains`), this
request comes back `app_domain_exists`, even when your limit has room. To rename
the app, release the old name with the founder's approval, then claim the new
one. Links to the old name stop working at once, and another business can take it;
the canonical host keeps serving throughout.

`name` is the label only — letters, digits and dashes, no dots. `acme` becomes
`acme.egbe.app`. Names are first-come, first-served across the whole platform: a
name another business already holds comes back as `domain_taken`, and a handful
of platform names (`www`, `mail`, `api`, `admin`, …) are reserved.

### Rejected bodies

`POST /domains` takes `slug` plus exactly one of `name` or `host`. These bodies
come back `422 Invalid request` (egbe-curl exits 22) and are never sent upstream;
the message names the body to send instead:

- **both** `name` and `host` — send one per request. An app can carry a
  `<name>.egbe.app` alias and a bring-your-own host; attach them with two calls.
- **neither** — add `"name": "acme"` for `acme.egbe.app`, or `"host"` for a
  domain you or your client own.
- `name` with **dots** — `"acme.egbe.app"` becomes `"name": "acme"`; a full
  domain such as `try.client.tld` goes in `host` (see below).

## How many domains a business may hold

The limit is `site-gateway:domains`, **1 by default**. The Egbe team can raise it
for a business that needs several addresses, such as one per ad landing. It is an
inventory limit — it never resets; you free a slot by releasing a domain.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/me/limits?resource=site-gateway:domains" -s
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/domains" -s   # what you hold, and where it points
```

Only the first app gets a pretty address automatically. A later app stays on its
canonical host, and the deploy response says so in `warnings`. Read the limit
before deciding what to do:

- **`allowed` is `true`** (a negative `max_allowed` means unlimited) — claim another name for that app with
  `POST /domains`, as in [Choosing a different name](#choosing-a-different-name).
  Your other domains stay where they are.
- **`allowed` is `false`** — keep the canonical host, move a domain, release one,
  or ask the Egbe team to raise the limit through the `support` capability.

## Moving a domain to another app

Pointing a domain you hold at a different app is a move, not a second claim —
it does not need a release first. The receiving app must not have a name of its own:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/domains" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"slug":"my-other-app","name":"acme"}'
```

To give the name up entirely and free its slot (this releases **every** address on
the app; add `?host=acme.egbe.app` to release just one):

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/domains/my-other-app" -s -X DELETE
```

Deleting an app (`DELETE /deploy/<slug>`) releases its domains for you.

## Bring your own domain (client landings, requires Egbe admin setup)

A paid-ads test for a **client** must land on the client's own domain
(`try.client.tld`), not on `*.egbe.app`: Meta verifies the destination domain
in the advertiser's Business Manager, Google rejects landings on an unrelated
domain, and attribution breaks when the funnel continues on the client's site.

This is a separate allowance, `site-gateway:external-domains`, and it is **0 by
default** — an Egbe admin raises it for the one business running the test. Until
then the call below comes back `external_domain_limit_reached`. It does not
touch your `<name>.egbe.app` alias: an app can carry both.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/domains" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"slug":"landing","host":"try.client.tld"}'
# data: { "host": "try.client.tld", "url": "https://try.client.tld", "external": true,
#         "dns": [ { "type":"CNAME", "name":"try.client.tld",
#                    "value":"landing-e64a1fbe2153.n.egbe.app" },
#                  { "type":"CNAME", "name":"_acme-challenge.try.client.tld",
#                    "value":"_acme-challenge.try-client-tld.n.egbe.app" } ],
#         "tls": { "ready": false, "reason": "Pending", ... } }
```

Hand the domain owner **both** `dns` records, exactly as returned. If they use
Cloudflare or a similar proxy, the records must be **DNS only** (grey cloud) —
a proxied record breaks both the certificate and the routing. Use a subdomain;
an apex only works where the provider supports CNAME flattening.

The second record is how ownership is proven: only whoever controls the zone
can point it at us, and the certificate for the host is issued through it. Until
it issues, `tls.ready` is `false`, the host serves nothing and the app keeps
serving on its canonical host and alias. Poll `GET /domains` — once `tls.ready`
is `true`, `url` serves the app over HTTPS. `tls.reason` / `tls.message` say
what it is waiting for (almost always the `_acme-challenge` CNAME).

When an app has both an alias and an external host, `url` is the external host.
Release just the external one and keep the alias with
`DELETE /domains/landing?host=try.client.tld`; deleting the app releases both.

## When something goes wrong

| Response | What it means |
| --- | --- |
| `domain_taken` | Another business holds that name or host. Pick a different one. |
| `app_domain_exists` | This app already has a name. Release it first to rename the app. |
| `domain_limit_reached` | You already use every domain your `site-gateway:domains` limit allows. Move or release one, or ask the Egbe team to raise the limit. |
| `reserved_domain_name` | Platform-reserved label. Pick a different one. |
| `app_not_found` | Deploy the app first — a domain points at a live app. |
| `external_domain_limit_reached` | Bring-your-own domains are not enabled for this business. Contact the Egbe team. |
| `external_host_not_allowed` | `host` was under `egbe.app` / `egbe.dev`. Use `name` for a pretty alias. |
| `invalid_external_host` | Not a valid host name. Pass a full subdomain like `try.client.tld`. |
| deploy `warnings` mention the domain | The app is live on its canonical host; only the alias didn't attach. Nothing is down. |
