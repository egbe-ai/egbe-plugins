---
name: egbe-os-product-auth
description: Build or repair accounts, sessions, protected routes and navigation, preserving existing work across account entry.
metadata:
  egbe-when: "Use when features need accounts; offer when authentication gaps interrupt the customer journey."
  egbe-visible: "true"
  egbe-title: "Customer accounts"
  egbe-description: "Add signup, login, secure sessions and protected pages, while keeping a customer's progress through sign-in."
  egbe-category: "Payments & accounts"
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


# Product Auth

Build authentication as part of the existing product experience, not as an
isolated pair of forms.

Before planning changes, inspect the repository `AGENTS.md`. When it contains
`EGBE:PRODUCT-FOUNDATION`, the canonical Postgres pool, migrations, durable
users/sessions storage, server-only session primitives, protected-route helper,
and private validation-session helper are scaffold-owned and already present.
Reuse them. Build only the selected account-entry integrations, account UX,
navigation, continuation, and concrete product bindings;
do not copy, replace, or create a parallel DB/session core.

For a new custom Node/Postgres integration,
[Product Build's foundations](../egbe-os-product-build/references/foundations.md)
describe the optional `--auth-db` installer for the
same shipped schema, migrations and private validation-session helper without
Next.js modules. Its `EGBE:AUTH-DATABASE` marker identifies only those database
assets; the application still owns its request-time session and account-entry
implementation. Preserve a working library's own schema/migration system.

## Through the Egbe connector

Through the connector you can change and publish the app with `egbe-os-git`
("Without a terminal") and `egbe-os-deploy`. Rendered-page and interactive
checks need a browser: use this environment's own browser tools, or a set-up
project workspace. In a persistent project workspace not set up yet, call
`egbe_local_setup`. Without either, read pages with `egbe-os-scrape` and HTTP
responses, report signup, login and logout as unverified, and tell the founder
which check remains.

## Core Workflow

For every egbe-os-product-auth implementation, read all of these references before changing code:

1. [references/workflows/build-auth.md](references/workflows/build-auth.md)
2. [references/contracts/live-auth-interface.md](references/contracts/live-auth-interface.md)
3. [references/security/session-and-credentials.md](references/security/session-and-credentials.md)
4. [references/ux/auth-experience.md](references/ux/auth-experience.md)

For a Next.js product, also read
[references/frameworks/nextjs.md](references/frameworks/nextjs.md). For another
stack, apply the same live and security contracts using its established server
and routing patterns.

Implement the methods selected in the existing requirements or task. Preserve a
suitable working method; a bounded repair does not add providers or redesign
account entry. If a material access decision is missing, explain the gap and
propose a suitable option with its reason before dependent implementation. This
technical workflow does not require a new plan or a playbook review.

- When Google is selected, follow
  [references/workflows/google.md](references/workflows/google.md).
- When email sign-in links are selected, follow
  [references/workflows/passwordless-email.md](references/workflows/passwordless-email.md).
- For email/password, use the shared credential and session contract below.

Read [references/workflows/account-recovery.md](references/workflows/account-recovery.md)
only when password recovery or separate email verification is required.

## Sources Of Truth

- Use the Egbe OS `egbe-os-deploy` skill for attached Postgres and deployment.
  To test migrations, follow its “Product schema contract”; do not install
  PostgreSQL or other system packages.
- Use the live Egbe OS `auth` capability skill for Google identity. Products
  keep no Google client secret and browser code never receives `OS_API_KEY`.
- Use the Egbe OS `egbe-os-mail` skill for email delivery when the selected auth flow
  actually requires email.
- Use the Egbe OS `egbe-os-analytics` skill for canonical event names and delivery.
  Do not define or emit signup event catalogs in this skill.
- Reuse a maintained auth library already present when it supports the local
  account/session contract. Never replace an explicitly selected or suitable
  working method merely because another is easier to implement or verify.

## Completion

For a full implementation, verify every selected method on the live product:
fresh account entry, repeat login to the same local account, applicable identity
linking, authenticated continuation, refresh, signed-in navigation, logout and
protected-route denial. A bounded repair verifies the affected method and shared
dependencies it can change; it does not expand the account-entry set. Email-link
proof requires receipt and use of the actual live message. One working method
does not complete a full implementation with another agreed method still broken;
do not silently remove that method from scope. Source inspection, provider
acceptance and redirect-only forms are not account-entry proof.

Before ending a turn, account for every check that ran: fix and re-run each one
still failing, or report it to the founder as open with its redacted command and
exit status or error. Never call Auth done, working or verified while a check
still fails. See Product Build's
[failing-check rule](../egbe-os-product-build/references/execution.md#before-ending-a-turn).

If a required identity, consent or live check needs the founder, keep Auth
incomplete and use EGBE's “Resume unfinished work” guidance. Record the exact
pending check and how
to resume in existing working notes; give the founder the safe product location
and one clear next action. A deferral does not complete the pending proof, and a
later "done" still requires live verification.

After that real account-entry proof, prepare the workflow's private reusable
validation identity when dependent Product or Billing work needs it, through the
product's authoritative server-side session mechanism. This is authenticated
setup, not proof of Auth behavior and never a public test-login path.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-product-auth/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-product-auth/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `assets/db/create-validation-session.mjs`
- `assets/db/migrate.mjs`
- `assets/db/migrations/0001_auth.sql`
- `assets/db/migrations/0002_auth_identities.sql`
- `assets/scaffolds/product-nextjs-postgres/src/lib/egbe-product/db.ts`
- `assets/scaffolds/product-nextjs-postgres/src/lib/egbe-product/identity.ts`
- `assets/scaffolds/product-nextjs-postgres/src/lib/egbe-product/index.ts`
- `assets/scaffolds/product-nextjs-postgres/src/lib/egbe-product/session.ts`
