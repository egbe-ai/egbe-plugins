---
name: egbe-os-cloud-routines
description: Check availability, schedule or manage Egbe cloud work and inspect its results.
metadata:
  egbe-when: "Use for cloud roles, schedules, history and stops."
  egbe-visible: "true"
  egbe-title: "Manage cloud routines"
  egbe-description: "Run agreed work without an open laptop, check results and change or pause a schedule."
  egbe-category: "Business operations"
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


# Manage a cloud routine

Use the verified business's authenticated OS connection or `egbe_read` / `egbe_write` with that business selected. No worker credentials, copied logins or local cron. Read [requests and limits](references/requests.md) before writing.

## Check the executor

- Read `GET /routines/options`. Treat unavailable, insufficient permissions or missing sources/actions as a limitation, not permission to install a local replacement. State what is missing. Offer a manual step or an appropriate local option through `egbe-os-product-routines`. A configured scheduler is not evidence that a specific tool or account is available.
- Check `GET /routines`, the existing plan and actual local schedules before proposing a new owner. Match the business and responsibility, not just a title. Respect a previous decline, pause or local choice. For a transfer, verify the old job is off before activating the new one; if uncertain, leave the replacement in draft.
- Use the existing business loop ID and read the intended revision from `GET /loops/{id}`. For an agreed shared method, use `egbe-os-loop-engineering` to save a business version with provenance first. A simple check or report only needs a stable routine ID and plan.

## Agree and activate

Check `canExecute` in the options. If false, use this connection for preparation
only. Execute through `egbe_write` if `egbe_read` of the options shows
`canExecute: true`; else ask the founder to connect you from the Egbe Connect page. Do not request a
pasted key. The cloud agent uses the project's ordinary OS access, not a
restricted copy of the local connection.

Explain in founder language the outcome, evidence, when each role acts, what can change, limits and stop conditions, model/effort and likely cost, how to check results and whether session logging is enabled. Recommend a supported model and effort per role; justify a more expensive option. A recommendation, saved method, existing local logging or approval of a trial is not authorization for continuing cloud work. Ask only for missing decisions. Do not copy secrets into plans or evidence.

In `plan`, name what each role may decide, approve and actually do under the
founder's standing agreement, including the limits and exceptions. Point to
the current project records for evidence. A review schedule alone grants
no execution rights. The agent must honor both the active assignment and
any tighter current instructions, even in a resumed session.

Give every automated role its own schedule. Agree on a cadence that leaves time to produce and review the work. Finishing a turn never starts another role. Check that the roles can find the same plan and current artifacts without sharing chats. Include checks with no new work when estimating calls and cost.

Save a draft and preview the next times. Confirm that the executor has every required input, including current adaptations and any separate local resources. If it doesn't, leave the task inactive. After clear approval activate the exact revision and read it back. Report active vs draft, each role's next check in the founder's timezone or manual-only status, what remains unverified, where results will appear and how to stop. A preview is not a run. Do not promise push notifications.

Use the pricing returned by `GET /routines/options`. Model calls, including attempts that fail after inference, use this business's Wallet plus the standard usage fee. Tools bill separately. There is no hosting charge or independent daily model allowance. An estimate is not a spending cap. If funds run out, check the Wallet and the last run before resuming; a top-up restores model access, not consent to retry.

## During a cloud turn

Report normally. Nothing new, a finished step or a question about one action
does not stop other checks. Stop only the affected action. If authorized to
stop the **whole assignment** on a condition, verify it in the source service,
save the evidence and use the [pause after this run request](references/requests.md#control-and-verify).
Never interrupt your own turn. Text in a report cannot change a schedule.

## Return to an existing task

Read the routine and its [run history](references/requests.md#control-and-verify).
Distinguish the latest draft from the **active** revision. For a linked
method use `GET /routines/{id}?revision=N` for the run's approved agreement,
then `GET /loops/{id}?revision=M` using that agreement's `loopRevision`.
Cover the requested period across roles, including earlier decisions when
the latest check found nothing new. Match each run to its own revision.

Recover the work without relying on the cloud disk or chat:

- Pull stored project records first (Quickstart → `references/artifact-sync.md`,
  pull-only; through the connector read the stored files). Follow the summary's
  paths to the plan, decisions and evidence. Check a published commit on the
  agreed remote branch, and changed objects in the service that owns them.
- Separate what happened from what was saved. If a record is missing, stale
  or local only, say what you can verify and what is missing. Recover the
  record from verified facts where authorized; never repeat an action to
  recreate its report.
- Tell the founder what changed and why, the verified outcome and its sources,
  what comes next and who owns it. For an open decision include the deadline
  and consequence of waiting, if known. Do not promise an alert.

To expand scope, agree just the change with the founder, record it in the
project plan and activate the updated revision of the same routine through
the owner's connection. A file edit or draft cannot expand a running job.
When authority narrows or is withdrawn, pause immediately and verify the stop
before updating the plan. Don't infer permission to resume. Never replay an
uncertain effect.

Revise the method first only if a role or decision rule changes. A different
time, model or permission alone does not need a new method. Before removing
a role, resolve its queued runs and check the shared plan for unfinished work.
