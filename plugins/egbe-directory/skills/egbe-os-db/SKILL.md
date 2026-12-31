---
name: egbe-os-db
description: Read stored product data in Convex or attached PostgreSQL. Query or export PostgreSQL data and correct individual rows by primary key.
metadata:
  egbe-when: "Choose the backend for the requested records before reading data. Convex tables use GET /db/convex/tables/<table>. POST /db/query requires attached PostgreSQL."
  egbe-visible: "true"
  egbe-title: "Database access"
  egbe-description: "Read your app's Convex or PostgreSQL data and correct individual PostgreSQL records."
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


# Work with your database

## Identify where the requested records live

Use the product's repository, schema or deployment evidence to choose the
backend before sending a database request. When you need deployment evidence,
`GET /deploy` can confirm Convex for a matching app with `kind: "convex"`.
For a regular app, confirm a PostgreSQL attachment from the project's records
before using SQL. A project can use more than one store, so follow the schema
for the records you were asked to inspect.

- **Convex.** Look in `convex/schema.ts` or existing project records for the
  table holding the requested records. When the table name is unknown, call
  `GET /db/convex/tables` for the connected backend's table and column names.
  Before reading a candidate table, check the repository or saved project
  artifacts for what its records represent. Skip tables that project records
  identify as a different population. Read the identified table with
  `GET /db/convex/tables/<table>` and continue with its pagination when needed.
- **Attached PostgreSQL.** Use `POST /db/query` with the product's PostgreSQL
  schema.
- **Backend unknown.** Check the product evidence first. If you still cannot
  tell where the records are stored, say what is missing.

If the backend or table remains unknown and the founder's scope allows it,
use `egbe-os-analytics` to check whether tracking measures the same outcome.
Confirm the event, what it counts and the requested window before using its
total. For example, a count of form submissions can include retries and failed
registrations. Identify analytics as the source and explain what remains
unverified in the database. If the evidence supports only a count of tracked
events, label that unit. If the requested count remains unverified, explain the
specific evidence gap. Keep SQL probes, credential export and provisioning out
of backend discovery.

A request to check or count records is read-only. Report the result in your
reply. Save a report only when the founder asks for one or an agreed workflow
calls for it.

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Use the founder's existing `OS_API_KEY` and configured `OS_URL` (normally
`https://egbe.dev`). No additional key or scope is needed. Requests use
`Authorization: Bearer $OS_API_KEY` and return the usual `{code,message,data}` envelope.

The attached PostgreSQL/Supabase schema is shared by your account's apps. OS
selects it from your key. Without one, the SQL routes return 404
`database_not_provisioned` with `data.next_step`. Provision PostgreSQL through
`POST /deploy/<slug>/db` (see `/deploy/skill`) only if the product needs one.

## Read and inspect

`POST /db/query` accepts one read SQL query and a `params` array. Use `$1`, `$2`,
etc. for values. SELECT, joins, aggregates and read-only CTEs work; other keys
have narrower limits (see Read-only keys). Supply SQL without a trailing comment
after its final semicolon.

In the Egbe connector, call `egbe_write` with `method: "POST"` and
`path: "/db/query"`. Put `sql` and any `params` in the JSON body. OS enforces
read-only SQL for this route.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/db/query" -s  \
 -H 'Content-Type: application/json' \
  -d '{"sql":"SELECT id, email FROM leads WHERE email = $1 ORDER BY id","params":["test@example.com"]}'
```

Results contain `rows`, `row_count`, `truncated` and `limits`. Default limits:
1,000 rows, 1 MiB of response data, 5 seconds per statement and 1 second waiting
for a lock. A request body is limited to 64 KiB and 100 SQL parameters. Too many
concurrent requests return 429. An oversized single row returns 413; select
fewer columns or shorter values. Limits may be configured by the platform.

Large integers and fractional numbers are returned as strings to preserve
precision. Send large IDs and exact decimals as strings in parameters/changes
as well. Alias same-named columns when joining tables.

For exports, query ordered pages using a unique key: `WHERE id > $1 ORDER BY id
LIMIT 500`, then pass the last ID to the next call. Composite keys need matching
ordering/continuation on all key columns. A `truncated: true` response is
incomplete: reduce the page size/selected fields and repeat that page. Separate
requests do not share a snapshot; concurrent changes may affect an export.

The repository normally describes the schema. If needed, the owner's key can
inspect `information_schema.columns` or PostgreSQL catalogs using `/db/query`;
there is no separate schema-discovery endpoint. Filter it with
`WHERE table_schema = current_schema()`, or system rows can fill the row limit.

### Read-only keys

Any key other than the owner's full `OS_API_KEY`, such as an evaluation key or a
key allowed to read but not change the database, gets a stricter query check.
It accepts one SELECT, including joins, aggregates, window functions, UNION and
read-only CTEs, using common built-in functions, operators and casts. Each
referenced table must be a plain table in this project's schema whose every
column, selected or not, has a common built-in type (boolean, numbers, text,
bytea, date/time/interval, uuid, json/jsonb, network addresses, bit) or an array
of one. It rejects views, partitioned, foreign or inherited tables, row-level
security, other column types, expression/partial indexes or other stored custom
logic, PostgreSQL catalogs, other schemas, `SELECT INTO`, row locks and overly
complex queries.

Schema discovery is limited to reduced `information_schema.tables`
(`table_schema`, `table_name`, `table_type`) and `information_schema.columns`
(`table_name`, `column_name`, `ordinal_position`, `is_nullable`, `data_type`,
`udt_name`). `data_type` is the PostgreSQL type name, such as `int4` or
`timestamptz`; other fields return 400. These lists can include views and other
tables this check rejects.

A rejected query returns 403 `database_read_query_unsupported` without running
it. When a table causes it, `refused_tables` names that table and
`readable_tables` names the others in the same query that this key can read:
query those next and use what they show. Read any `unchecked_tables` on their
own. Without these fields follow the message: rewrite an unsupported expression
with built-in ones, or leave out a table outside this project's schema. If the
needed data lives only in an ineligible table or view, report that data as
unavailable and its value as unknown, not as zero or absent. Do not look for
another key or admin credentials, and do not write or copy data to work around
the check.

### When a read is unavailable

An empty result is a 200 with `rows: []` (or `documents: []`); a restriction is
a 403 such as `database_read_query_unsupported` or `database_operation_denied`.
It covers that query, not the whole database; follow its `next_step`.
Any 5xx, 408 `database_timeout` or 429 `database_busy` read is neither: the
value is unknown. Its `data` names the failed boundary and a recovery:

- `error`: for example `database_connection_failed` (the database host refused
  or did not answer), `database_credentials_rejected` (it refused the account's
  stored login), `database_credential_lookup_failed`, `database_identity_invalid`,
  `database_unavailable`, `database_api_unavailable`, `database_gateway_auth_failed`
  (the gateway did not accept the platform credential), `database_timeout` (the
  query passed its time or lock limit), `database_busy` (too many requests at
  once), or a `convex_*` code.
- `stage`: `authentication` (the gateway could not check the platform
  credential), `credentials`, `prepare`, `connect`, `query`, `backend` or
  `gateway`; `null` when the gateway did not name one.
- `failure`, when the call to the gateway itself failed: `not_reached`,
  `no_response` (connected, but no complete answer) or `http_error`.
- `retryable` and `next_step`: follow `next_step`, and retry once only when
  `retryable` is true; otherwise report the code and stage to the Egbe team.

When no HTTP response arrives at all (for example curl exit 28 after a short
`--max-time`), a read is still safe to run once more, including
`POST /db/query`. Allow it 60 seconds. This does not apply to row changes.

Report the requested value as unknown with that code and stage. Do not switch
keys or credentials, and do not write data to work around the failure.

Do not promise that a restored read will answer the question; state the limits
that `next_step` names.

## Correct one record

Read the target record first. Supply every primary-key column in `key`.
Tables without a primary key are not supported for these operations.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/db/rows/update" -s  \
 -H 'Content-Type: application/json' \
  -d '{"table":"leads","key":{"id":"42"},"values":{"name":"Corrected name"}}'

OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/db/rows/delete" -s  \
 -H 'Content-Type: application/json' \
  -d '{"table":"leads","key":{"id":"42"}}'
```

Changes accept literal values, not SQL expressions. Primary-key/generated
columns cannot be changed. For JSON/JSONB columns, strings remain strings;
send objects and arrays as JSON values. A request value of `null` sets SQL NULL.
Each request commits one direct row change;
database triggers and foreign-key cascades still apply. Missing rows return
404; constraint violations return 409 and roll back. Change activity records
the operation/table/outcome without storing row contents.

If the response says `database_write_outcome_unknown`, read the record before
retrying. A disconnected request can lose the acknowledgement of a committed
change. There is no automatic retry or undo history.

A query or row change that returned an error stays a failing check until it is
re-run successfully: before the final reply, run
`python3 <skills-directory>/egbe-os-quickstart/scripts/turn_checks.py status` and fix or
report each open request it lists (Quickstart's "End no turn with a failing
check" rule). This applies to `egbe-curl.py` requests; connector calls are not
recorded.

## CLI

Use the same key with the existing CLI environment variable:

```bash
EGBE_API_KEY="$OS_API_KEY" EGBE_OS_URL="$OS_URL" egbe db skill
EGBE_API_KEY="$OS_API_KEY" EGBE_OS_URL="$OS_URL" egbe --json db query \
  --body '{"sql":"SELECT id, email FROM leads ORDER BY id LIMIT 20","params":[]}'
EGBE_API_KEY="$OS_API_KEY" EGBE_OS_URL="$OS_URL" egbe db update \
  --body '{"table":"leads","key":{"id":"42"},"values":{"name":"Corrected name"}}'
EGBE_API_KEY="$OS_API_KEY" EGBE_OS_URL="$OS_URL" egbe db delete \
  --body '{"table":"leads","key":{"id":"42"}}'
```

Generic database inspection and cleanup use this capability. Product admin
features that enforce business workflows can remain in the application.
Migrations stay in the product's existing deployment workflow; this API does
not execute arbitrary write SQL, INSERT, bulk changes or DDL.

## Convex

### Read Convex documents through OS

`GET /db/convex/tables` lists the root app's user tables and inferred top-level
columns. It returns metadata without documents. Inferred columns can be
incomplete. For a signup check, a documented user/account table and its
registration timestamp are stronger evidence than a table name. When the
evidence supports a count of new account records only, state that unit, the
table and window, and any assumption linking record creation to registration.
Use any documented completion field for completed signups. Invitations,
staff accounts, and retries can represent different populations. Keep names,
email addresses, and other individual details out of an aggregate answer.

`GET /db/convex/tables/<table>` returns one page of a table of the account's
Convex backend, like `npx convex data <table>`, with the same key and no admin
key:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/db/convex/tables/users" -s
```

The result has `documents`, `count`, `hasMore`, `cursor` and `snapshot`. While
`hasMore` is true, request the next page with `?cursor=<cursor>&snapshot=<snapshot>`;
keep the first page's `snapshot` so every page reads the same point in time.
Table names come from the Convex catalog or the repository's `convex/schema.ts`.
When the backend reports an unknown table, OS returns 404. System tables
such as `_storage` can be read by name and are omitted from discovery. A page
too large to return gives 413; export from a workspace instead.

Each page also has `read_at`: the read's time (`utc`, `ms`, `weekday`) and
the starts of the current UTC calendar week and of the last 7 days, as UTC text
and in `_creationTime` milliseconds (`utc_week_start_ms`, `utc_7d_start_ms`).
The week starts on Monday in UTC; compute another boundary when the report's
time zone or week start differs.
For a time-bounded count, confirm the record timestamp field and the report's
time zone, start and cutoff. Apply that window across all pages and give the
source and window with the count. Use the calendar boundary for a calendar
week and the requested duration before the cutoff for a rolling window. If
you report more than one count, verify each against its own boundaries.

### Export, run functions and change data: workspace only

`npx convex export`, `npx convex run <function> <args>`, `npx convex import` and
direct document edits use the project's installed Convex CLI. Reuse the
configured credentials when present. The project owner can explicitly fetch
`deploymentUrl` and `adminKey` through `GET /deploy/<slug>/convex/credentials`
with the primary OS key and set `CONVEX_SELF_HOSTED_URL` and
`CONVEX_SELF_HOSTED_ADMIN_KEY` in a private workspace.
Function execution uses deployed queries, mutations or actions. Check the
installed CLI/backend versions before relying on newer options such as inline
queries. Without a workspace, correct data through the product's own functions:
change the code and publish it with `POST /deploy/<slug>/convex/deploy`.
