---
name: egbe-os-deploy
description: Publish, update and diagnose apps on Egbe hosting, the default for connected businesses.
metadata:
  egbe-when: "Use for website/app previews, publication, updates or deployment diagnosis."
  egbe-visible: "true"
  egbe-title: "Hosting & databases"
  egbe-description: "Publish your application, attach a database and manage updates through Egbe hosting."
  egbe-category: "Development & hosting"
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


# Deploy a web app

Egbe hosting is the default destination for authorized publishing in a connected
Egbe business. Another available tool, including ChatGPT Sites, is not a reason
to switch hosts. Follow an explicit founder choice of another host and preserve
an existing product's destination unless migration is authorized. Diagnose Egbe
failures and report concrete blockers rather than silently publishing elsewhere.

Before a first public release, ensure its product name and public identity were
selected by the founder or under explicit delegation. The first deploy also
claims a public alias from the slug. For unresolved personal choices or
hard-to-reverse changes such as replacing an established public identity or
destroying saved customer work, present options and a recommendation and wait for
selection or delegation. Return the decision to the caller if needed. Offer
delegation once or throughout this business, and reuse it without asking again;
routine authorized updates under existing decisions need no new checkpoint.

Give us a git repo; we build the `Dockerfile` and host it live. The live URL is
returned by `GET /deploy/<slug>` once the build finishes.

**Read `url`, not `host`.** Every response carries both: `host` is the canonical
`<slug>-<publicId>.n.egbe.app` address, and `url` is what you give a customer — your
`<name>.egbe.app` domain when you have one (your first deploy claims it for you) and the
canonical host otherwise. See the `domains` capability (`GET /domains/skill`) to choose
a name, move a domain to another app or check how many you may hold.

Use the project's configured `OS_URL` and authenticate every call with
`Authorization: Bearer $OS_API_KEY`.

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

## App requirements
- **Listen on `0.0.0.0`**. The gateway uses the first port advertised by the
  final image, or 8080 if the image exposes none. When using `EXPOSE`, advertise
  only the TCP port your app uses. Adding `EXPOSE` leaves inherited ports in the
  image. If the base image advertises a different port, use a final base with no
  exposed ports or with only the intended port exposed.
- **Package dependencies for separate startup scripts.** A standalone or bundled
  server can omit libraries used only by a script the container runs separately,
  such as a database migration. Include that script's production dependencies and
  their transitive dependencies in the final image. Load them in a harmless check
  from the script's directory using its module format and runtime user. With the
  connector, add the check as a `RUN` step after the final-stage copies and verify
  it through the deploy ticket. For an ES module in `db/` that imports `pg`, use
  `RUN cd db && node --input-type=module -e 'await import("pg")'` in the app's
  working directory. This check needs no database connection or credentials.
- **Need a database? Pass `"db": true`** (see below) — do NOT try to reach an
  external Postgres host. Your app runs on an isolated network and can only
  reach a database provisioned for it on this platform.
- **Public product app? Use the `analytics` capability** to create/fetch the
  analytics site and inject `GET /analytics/<slug>/tracking` config into the app
  shell. The deploy skill does not define product event names; read
  `GET /analytics/events` for the canonical funnel contract.
- **Ship a site icon.** Hosting serves no default `/favicon.ico`; without an icon
  link, browsers request it and log a 404 on every page. An app from the
  `egbe-os-design-landing-page` scaffold already sets a placeholder in
  `metadata.icons` (`src/app/layout.tsx`): keep it or replace it with the
  product's icon. Other Next.js apps set `metadata.icons` or add `app/icon.*`;
  other apps add a `<link rel="icon">` to the head or serve `/favicon.ico`.

## Saved customer work

For an app that promises to save customer work, a healthy deployment is not
proof of recovery. Before declaring that saved-work journey complete, exercise
its actual save and recovery path on the serving revision. Stateless landing
pages and read-only sites have no save requirement; do not invent one. Create meaningful work, change each important editable part (including
checkboxes, status, selections and quantities), save through the customer UI,
then reload and leave/return to the page. Compare the original values and
checked/unchecked state; recovering only the inputs is insufficient when the
saved result contains further customer edits.

Use storage appropriate to the promised lifetime. Explain browser-only saving
plainly; do not claim account or cross-device recovery from local browser data.
If the customer saves a file, verify its contents and reopen/import it through
the supported product journey instead. An exported checklist must reflect the
customer's actual choices. Do not claim a download works from its click alone.

Before updating an existing app, keep an original saved customer record or file
and verify it still recovers after the update. Preserve existing storage keys,
identities and values, or ship a migration. Cover any confirmed loss with a
regression test and recheck the actual customer UI. Report failures and observer
limits honestly; mocked integrations and HTTP 200 cannot establish recovery.

## Need a database

Pass `"db": true` to the deploy call. We provision a Postgres co-located with
your app and inject its connection string as `DATABASE_URL` into the app's
environment — your code just reads `process.env.DATABASE_URL`. No host, user, or
password to manage.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"slug":"my-app","repo":"my-app","db":true}'
```

Need the connection string yourself (e.g. to run migrations)? Provision/fetch it
directly:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app/db" -s -X POST  # provision -> {databaseUrl,...}
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app/db" -s      # fetch existing
```

To inspect persisted data, export query results, or update/delete a record,
read `GET /db/skill`. It uses the same attached PostgreSQL database and your
existing `OS_API_KEY`; no app admin route or redeploy is required.
The database schema is shared by your account's apps.

### Product schema contract

Provisioning a database only creates the database and role; it does not create app tables.
Every DB-backed route must ship an idempotent schema initializer or migration with the product code.

- Run the schema initializer before the first query in production, either during
  startup or on the first request behind a concurrency-safe guard.
- Before publishing a new or changed migration, run the product's actual schema
  setup against disposable PostgreSQL with synthetic data. Connect as a test
  role with the app role's permissions and `search_path`. For managed PostgreSQL,
  that path points to the project schema. Check that table references and catalog
  lookups target the intended schema. Start with an empty project schema for a
  first deploy or the schema and migration state you are upgrading from.
  Verify the expected schema changes and that rerunning preserves the test rows.
  Do not install PostgreSQL or another system package (`apt-get`, `brew`,
  `sudo`) for this check, and never test against the attached database: your
  account's apps share it. Without a test server already available, use PGlite
  (Postgres inside Node): add dev dependencies `@electric-sql/pglite` and
  `@electric-sql/pglite-socket`, then run
  `node_modules/.bin/pglite-server --port=<free port> --max-connections=10 --include-database-url --exit-after-run --run "<setup> && <migrate> && <migrate>"`.
  The commands share one empty in-memory database through `DATABASE_URL`.
  PGlite ignores the login user and stays superuser, so `<setup>` must create
  the role and schema, then run `SET ROLE` and `SET search_path`; both carry
  over to later connections. Confirm them with
  `select current_user, current_schema()`.
  If you still lack a representative test database (for example, the npm
  install is refused too), tell the founder once what is missing, record this
  check as unverified, continue, and use the
  [deploy ticket](#check-status-list-logs) to follow any authorized deployment.
- Keep schema setup in the deployable product repo, not only in local notes or
  one-off terminal history.
- Let routes degrade gracefully when optional demo, activation, onboarding, or
  dashboard data is absent.
- Verify every DB-backed route listed in a product manifest `test_paths` or `activation_paths` after deploy.
- A deployed route that produces any unhandled server/runtime error is not
  complete. Examples include `relation "<table>" does not exist`, database
  query failures, and ORM or framework runtime errors.

## Filesystem constraints (read this — it is the #1 cause of containers that won't start)

Your container runs with a **read-only root filesystem** and as a **non-root
user** for security. The only writable locations are these in-memory `tmpfs`
mounts (everything written there is lost on restart):

| Path         | Size  | Use for                                  |
|--------------|-------|------------------------------------------|
| `/tmp`       | 64 MB | scratch files                            |
| `/var/tmp`   | 64 MB | scratch files                            |
| `/var/cache` | 128 MB| caches (nginx, build tools)              |
| `/run`       | 16 MB | pid/socket files                         |

Anything that tries to write **anywhere else** (e.g. SQLite in the app dir, a
framework writing `.next`/`.cache` at runtime, log files next to the binary)
will fail to start. Fixes:
- Point your app's cache/temp/log dirs at `/tmp` or `/var/cache` (env var or
  config).
- Pre-build everything at image-build time so nothing is written at runtime.
- Store real data in attached PostgreSQL, never on the container disk.

## Before declaring deployment blocked

A missing remote, a local `master` branch or absent Vercel/Netlify configuration
is normal setup. Read `/git/skill`, create/reuse the account's Forgejo repo and
push with native Git through `/git/http/<repo>.git` using the git skill's
`--egbe-git` helper command, which sends the OS key and this agent's identity.
Preserve current history and branch names. Prepare a root Dockerfile if missing
and deploy the full pushed SHA. Without a terminal, Git or shell access to Egbe,
follow "Publish without a terminal" below instead. Respect the founder's existing
authorization and budget; report only an observed redacted
auth/provisioning/network/build error. Verify status, deployed revision and
public URL after deploy.

Before ending a turn, account for every check that ran (build, push, deploy,
status and HTTP requests): fix and re-run each one still failing, or report it
to the founder as open with its redacted command and exit status or error. Never
call the deployment done, live or verified while a check still fails. In
`egbe-os-product-build`, open `references/execution.md` and read “Before ending
a turn”.

## Publish without a terminal

Through the Egbe connector alone (for example in claude.ai, Cowork or ChatGPT),
publishing is: create or reuse the repository, commit the app's files as JSON,
deploy the returned SHA.

1. `POST /git/repos` (or reuse one from `GET /git/repos`).
2. Commit the source, a root `Dockerfile` and `.dockerignore` with
   `POST /git/repos/<owner>/<repo>/commits`, in batches for larger apps, as
   `/git/skill` describes under "Without a terminal". To update an existing app,
   read its files and head first with `GET /git/repos/<owner>/<repo>/tree` and
   `/file`.
3. `POST /deploy` with `"ref": "<sha from the commit result>"`, then check status,
   logs and the public URL as below.

The Docker build runs on Egbe, so dependencies install there (`npm ci` in the
Dockerfile); commit `package-lock.json`, not `node_modules/`. A static site can
be a Dockerfile that serves its files as a non-root user on 8080, for example
from `nginxinc/nginx-unprivileged:alpine`. Use `"db": true` for a database. A
Convex app needs no terminal either: see "Convex apps" below.

## Before you push or commit: .gitignore and .dockerignore

Exclude dependencies, build output and actual environment files in both
`.gitignore` and `.dockerignore`, for example:

```gitignore
node_modules/
.next/
dist/
**/.env
**/.env.*
!**/.env.example
!**/.env.sample
!**/.env.template
*.log
```

Example files must contain sanitized placeholders. Add `.git` to `.dockerignore`;
Docker does not inherit Git exclusions. Ignore rules do not remove tracked secrets:
if credentials were committed, remove them from tracked source and coordinate
rotation before publication. Let the Dockerfile install dependencies (`npm ci`).

Keep `/egbe-docs/**/.local/` Git-ignored. Add `/egbe-docs/` to
`.dockerignore` and exclude it from every non-Docker build/public-copy path.
For static sites, publish only the intended output directory, never the whole
project root.

## Deploy

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"slug":"my-app","business_name":"MyApp","repo":"my-app","ref":"<full-pushed-commit-SHA>","env":{"NODE_ENV":"production"}}'
```

- `slug` — your app's name; the live URL is returned by `GET /deploy/<slug>`.
- `business_name` — include the chosen business name exactly as branded, preserving
  spelling, spaces, acronyms and capitalization (for example, `FirstSignal` with
  slug `firstsignal`). This saves the name for the Dashboard business dropdown,
  header and settings. It initializes an unnamed business and preserves any
  existing chosen name; use Dashboard settings to rename a business. Do not
  derive the display name from the lowercase URL slug. Omit it only when no
  business name has been chosen yet.
- `repo` — the git repo to deploy (your Forgejo repo).
- `ref` — branch, tag or commit (default `main`). For your configured Forgejo,
  an unambiguous 4–39-character commit abbreviation is expanded to its full SHA
  before building. Hex-shaped names prefer a branch, then a tag, then a commit
  abbreviation; use `refs/heads/<name>` or `refs/tags/<name>` to choose explicitly.
  External repositories use BuildKit's native branch/tag or full 40-character
  commit SHA format; abbreviated commits are not supported there.
- `env` — optional runtime environment patch: supplied keys replace their saved
  values; omitted keys are preserved. Omit `env` for a code-only redeploy. This
  is not a replacement map or a way to remove an existing key.
- `db` — `true` to provision a co-located Postgres and inject `DATABASE_URL` (see above).
- `min_instances` — `1` to keep one instance running and avoid scale-to-zero cold starts.
  The running instance consumes wallet resources continuously, including while idle. The
  default is `0`; include `min_instances: 1` on every redeploy that should stay warm.

Returns `202` with the deploy info; the app builds in the background.

A 502, 503 or 504 with `data.error: "upstream_unavailable"` means Site Gateway did
not confirm the deploy. Do not resend it blindly: every accepted `POST /deploy`
starts another build. Wait briefly and make the read in `data.poll` first.

- `data.outcome: "not_started"`: once that read answers, repeat the deploy. A 404 is
  an answer: it is normal before an app's first build succeeds.
- `data.outcome: "unknown"`: a build may be running. Poll a queued or running build
  the read names, but any build it names may be from an earlier deploy. When it
  succeeds, compare its release's `source_commit` with the full SHA you deployed;
  repeat the deploy only if they differ (`null` means a branch or tag was built,
  so verify the change at the live URL). A live app shows a new release only when
  its build finishes, so allow several minutes for one newer than your request. If
  neither a build nor a new release appears, including a 404 that names no build,
  repeat the deploy once.

### Build-time public configuration

`env` is applied to the running container, not to the Docker build. Frameworks
that inline public variables during compilation (such as Next.js
`NEXT_PUBLIC_*`) will not pick them up from runtime env alone. Fetch the public
configuration from its owning OS capability before building, then either place
those non-secret values in a versioned public config consumed by the build, or
serve them through an explicit runtime-config endpoint. Verify the resulting
browser requests on the serving revision. Agent keys and server credentials
must never enter that public config or the image build context.

For ad pixels, follow the relevant advertising skill's setup and event contract;
deploy does not install pixels or discover their IDs automatically.

Use `"db": true` when first creating a DB-backed app or when explicitly
repairing/provisioning its database attachment. On later redeploys, the platform
preserves the existing `DATABASE_URL` runtime env automatically. Do not fetch,
store, or pass `DATABASE_URL` yourself.

## Check status, list, logs

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy" -s   # list your apps
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app" -s   # status
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app/logs?lines=200" -s  # logs
```

For a regular app, use `GET /deploy/<slug>` for current status and release
history. Track a build with the request in `data.poll` of the `POST /deploy`
response, `GET /deploy/<slug>/deploys/<deployId>`. A release ID cannot be used as a
deploy ticket. There is no `GET /deploy/<slug>/deploys` collection. No route
returns an app's settings or environment variables: `env` is set when you
deploy, and a settings page inside the app is part of its own code.

The status reads, the app list (`GET /deploy`) and the logs read
(`GET /deploy/<slug>/logs`) already retry a brief Site Gateway outage. A 502,
503 or 504 with `data.error: "upstream_unavailable"` means the read still
failed, not that the app or build failed: wait briefly and repeat the request in
`data.poll`. If a few spaced retries still answer `upstream_unavailable`, stop
and report the check as open; do not redeploy.

A 404 from `GET /deploy/<slug>` means regular app status is unavailable for that
slug. Its message names the exact recovery; make the request in `data.poll` or
`data.next` (or the `egbe-curl: next step:` line) instead of repeating the 404,
and pick a slug from `data.slug` or `data.slugs`. Without those fields:

- If you have the ticket for a first regular build, follow
  `GET /deploy/<slug>/deploys/<deployId>` while the build runs.
- Otherwise, list your apps with `GET /deploy` and use the `slug` from the
  matching entry. For a regular app, retry `GET /deploy/<slug>`.
- For `kind: "convex"`, `GET /deploy/<slug>/convex` returns backend connection
  details. To verify a site publish, follow the publish job at
  `GET /deploy/<slug>/convex/jobs/<jobId>` when you have its ticket. Match a
  successful job's `result.source_commit` to the intended commit and verify the
  change at the live URL.

If no entry matches or you still cannot verify the intended deployment,
report the status check as open.

A read that reports a finished release (a `succeeded` deploy ticket or Convex
publish job) carries a `next_step` with this business's
saved-loop lookup. Follow it before offering a Business Loop. On the saved
Quickstart shell connection, the successful poll also prints a
`Business Loop offer lookup` result. Use that result and read any candidate
plans before deciding whether to reuse or offer a loop. A failed or unavailable
lookup is not an empty result. The same poll opens a `loop-offer:` turn check
for that release; it stays open until you run Quickstart's
`scripts/turn_checks.py resolve <check>` with the loop you offered or
`none: <why>`. The founder sees the offer, or why there is none, only in your
reply.

App status returns `{host, runtime, lastDeploy}`. To tell a healthy app from one
whose latest deploy silently failed, compare the two revision fields:

- `runtime.running` — the newest revision is Ready (also `healthStatus`).
- `runtime.serving` / `runtime.servingRevision` — whether *any* revision is
  answering traffic, and which one.
- `runtime.latestRevision` / `runtime.latestRevisionLive` — the most recently
  built revision and whether it is the one serving.
- `lastDeploy.outcome` — `succeeded` (newest revision is live), `not_live` (your
  newest build failed readiness, so an **older** revision still serves — the host
  returns 200 but it is stale), or `failed` (nothing is serving).

The `releases` history in deploy, list and status responses includes
`source_commit`: the full immutable Git ref submitted to BuildKit for that
release. It is `null` for historical releases and native branch/tag refs that
were not resolved to a full SHA. Deploy the full pushed SHA when verification
needs source correspondence. Match the release `id` to `lastDeploy.release`
and check the live revision outcome before associating it with a serving update;
history alone does not prove which revision serves. This is build-input
provenance, not a server-filesystem attestation or a substitute for deployed
behavior and configuration checks. Never infer missing provenance from the
current branch tip or backfill an old release.

If `latestRevisionLive` is `false` or `outcome` is `not_live`, the last build
never went live even though the URL works. Use the build ticket if available,
or read `lastDeploy` and the app logs to diagnose the failure before redeploying.
If the build succeeded but readiness timed out, check the deploy ticket or logs
for a startup error from the failing revision. Fix any startup error before
retrying. If those diagnostics are inconclusive, compare the app's listening port
with the final image's exposed ports. With a local image,
`docker image inspect --format '{{json .Config.ExposedPorts}}' <image>` shows
those ports, including any inherited from the base image.

`logs` returns `{runtime, build, lines}` — `runtime` is the container's recent
stdout/stderr, `build` is the last build's output. Tail more with `?lines=N`
(1–1000, default 100). If the app scaled to zero, `runtime` says so — send it a
request to wake it, then retry.

Redeploy by calling `POST /deploy` again with the same `slug`.

## Convex apps

A Convex app (Vite + React SPA with a self-hosted Convex backend) has no
Dockerfile. Each business has one Convex backend; its site is served from
`siteUrl` (and your `<name>.egbe.app` domain when attached).

### 1. Provision the backend

`POST /deploy/<slug>/convex?async=true` returns `202` with a `jobId` at once
(the `Prefer: respond-async` header does the same). Poll
`GET /deploy/<slug>/convex/jobs/<jobId>` until `status` is `succeeded`
(usually under 4 minutes). The result has `deploymentUrl` and `siteUrl`.
Without `async` the call waits and returns the same connection metadata.
`GET /deploy/<slug>/convex` reads those addresses for an existing backend.
Re-provisioning returns the same backend.

Include the exact chosen business name in the optional JSON body:
`{"business_name":"FirstSignal"}`. It is saved independently of the URL slug;
existing chosen names are preserved.

### 2. Publish from Git through OS

Push through the OS Git remote from a terminal, or commit through an OS commit
session as in "Publish without a terminal". Include `package.json`,
`package-lock.json`, `convex/`, `src/` and `index.html`. Exclude
`node_modules/`, `dist/` and `.env*`. Publish the resulting full commit SHA.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/deploy/my-app/convex/deploy" -s -X POST \
 -H 'Content-Type: application/json' \
  -d '{"repo":"my-app","ref":"<sha from the commit result>","build_env":{"VITE_SUPPORT_EMAIL":"support@my-app.egbe.app"}}'
```

Egbe's build sandbox checks out `ref`, runs `npm ci`, `npx convex deploy -y`
against your backend, `npm run build` and
`npx @convex-dev/static-hosting upload -d dist`. The admin key stays inside
Egbe. The response is `202` with a `jobId`; poll
`GET /deploy/<slug>/convex/jobs/<jobId>` every ~15 seconds. Stages are
`preflight`, `convex-env`, `build-starting`, `building`; `succeeded` returns
`result.url` (the live address), `siteUrl`, `deploymentUrl`, `source_commit` and
the build log tail in `result.logs`. `failed` returns `stage`, `error` and `logs`
(for example a TypeScript or schema error from `convex deploy`): fix the code,
commit and start a new job. One Convex job runs per business at a time; a second
one gets `409 convex_job_in_progress` with the running job's poll URL.

- `env` — Convex backend environment variables (server-side, may be secrets),
  set before `convex deploy` like `npx convex env set`. Supplied names replace
  their values; omitted names are kept. `OS_URL` and `OS_API_KEY` are set by the
  platform on every publish to the product's own credential, as for Docker
  apps; your Convex actions read `process.env.OS_API_KEY`.
- `build_env` — public build-time values (for example `VITE_*`). They are
  inlined into the browser bundle; never put a secret here. `VITE_CONVEX_URL`
  is set to `deploymentUrl` for you. `CONVEX_*`, `EGBE_*`, `NODE_*`, `NPM_*`
  and `OS_*` names are reserved.
- `dist` — build output directory to upload (default `dist`); `upload: false`
  publishes the backend only.

Requirements: `package.json` and `package-lock.json` at the repository root,
`convex` and (for the upload) `@convex-dev/static-hosting` as dependencies,
a `build` script, and the static-hosting component set up in
`convex/convex.config.ts`, `convex/http.ts` and `convex/staticHosting.ts`.
Build-time public values must be passed in `build_env` (the sandbox has no
`.env` files). Verify the live URL in a browser after `succeeded`.

### Manual Convex CLI access

Use the managed publish above from a terminal as well. For workflows that need
the native Convex CLI, the project owner can explicitly request
`GET /deploy/<slug>/convex/credentials` with the primary OS key. Existing
locally configured Convex keys still work. Clients that used the key from the
old provisioning or metadata response should use this explicit endpoint.

Use the returned values in a private workspace. Run each command on its own and
start the next only after the previous one succeeds:

```bash
export CONVEX_SELF_HOSTED_URL='<deploymentUrl>'
export CONVEX_SELF_HOSTED_ADMIN_KEY='<adminKey>'
npx convex deploy -y
npm run build
npx @convex-dev/static-hosting upload -d dist
```

Keep the admin key out of the repository and logs; it contains a `|`, so quote
it in `.env` files. Both paths publish to the same backend.

To inspect Convex data, read `GET /db/skill` ("Convex").
