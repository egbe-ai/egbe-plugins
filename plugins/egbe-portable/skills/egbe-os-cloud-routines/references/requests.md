# Requests and limits

Use the usual authenticated OS client. Every write except preview needs a fresh
`Idempotency-Key` (`idempotency_key` for MCP). Retry ambiguous writes with the
**same** key and unchanged body. On 409 read current state before reconciling.
Do not place credentials in a request body. Founder connection or workspace
with `loops`, `routines`, `git` required. Only a founder connection can activate,
resume, manually start or reconcile a turn. A workspace's saved key gets 403: send
the same request with `egbe_write`, or ask the founder to connect you from the Egbe
Connect page. In paths replace `{id}` with the stable
slug for the responsibility (not `mine/`, not `options`).

## Configure

`PUT /routines/{id}` replaces the draft. Example for a business loop with two
roles (substitute the actual versions, future deadline and agreed limits):

```json
{
  "baseRevision": 0, "loopRevision": 3,
  "plan": "Draft and verify posts for founder review using egbe-docs/marketing/content-plan.md. No publication or spending.",
  "until": "2027-03-01T00:00:00Z",
  "timeoutSeconds": 1800,
  "bindings": [
    {"role":"writer",
     "schedule":{"localTime":"09:00","timezone":"Europe/Lisbon","weekdays":[1]}},
    {"role":"editor",
     "schedule":{"localTime":"14:00","timezone":"Europe/Lisbon","weekdays":[1]}}
  ]
}
```

- `baseRevision` is 0 for creation, otherwise the routine's latest draft revision. `loopRevision` pins the separately saved business method, not the working files. Omit it for a simple task. Bind each declared role once. A task without named roles has one default binding: omit `bindings` for manual work or use e.g. `"bindings":[{"schedule":{"everyMinutes":5}}]`.
- `plan` is the standing assignment: agreed scope, limits and paths to the current working records. Keep changing next steps, results and evidence in the project, not in this field. Do not copy the method or chat here.
- Omit `logging` by default. New routines log session messages and tool calls to Egbe's Langfuse; edits keep the saved choice. If the founder opted out, send `"logging": false`. This includes the project's local `EGBE_SESSION_LOGGING=off` with `EGBE_SESSION_LOGGING_OFF_BY=founder`: the cloud cannot read the founder's local settings. Verify `logging` in the preview before activation.
- Select `model` and `effort` per binding from `GET /routines/options`, or accept defaults. Each check can cost money, even without new work. `timeoutSeconds` is a technical per-turn ceiling (30–14400, default 1800), not a cost cap.
- Set `until` for a time-limited agreement. Omit only with approval to continue until stopped. Use a one-time schedule for one check. For a conditional stop, agree which role can pause the entire assignment and what evidence is sufficient.
- Schedule: local 24-hour time plus IANA timezone and optional ISO weekdays 1–7; or `{"at":"2027-02-01T10:00:00Z"}`; or `{"everyMinutes":5}`. Omission means manual only. Each scheduled role checks the project independently; a file change does not wake it. The example uses two turns per Monday, even when there is no draft to review.

## Control and verify

Use the project's normal Git and artifact sync. Before activation verify that required inputs are available to the business, not just on the founder's laptop. Files may change between turns; changes never grant broader authority. External effects need evidence from the tool that performed them. Read referenced project records normally. A completed process is not proof of a business outcome.

Under `/routines/{id}`:

- `POST /check` with `{"revision":1}` previews the draft. `POST /activate` with `{"revision":1,"confirmed":true}` activates that exact draft. Editing a draft does not stop or change active work.
- Read `workspace` on the routine after activation. The first activation requests a workspace for the business; other routines share it. `pending` and `preparing` do not mean the agent has run. `ready` confirms the last setup, not access to a particular site or an outcome. If `failed`, check the connection and worker; do not create a duplicate loop. Public browsing does not carry over the founder's logged-in browser sessions.
- Activation cancels **all** queued turns of the previous revision, including manual requests. Inspect `cancelledRuns` and report any manual request that needs a fresh decision. Running or uncertain work blocks replacement. Read history after a conflict. Changing the time of an already paused job is not permission to start it. Save the draft, keep it paused and ask before activation.
- `GET` reads the current routine. `GET /routines/{id}?revision=N` reads the approved `agreement` in effect for that run; use its `loopRevision` to recover the guide. `GET /runs` lists up to 50 runs, newest created first.
  Page with `?offset=50`, `?offset=100`, etc. (also on the routine list).
  `GET /runs/{run}` reads a single result. `state: succeeded` means the turn
  finished. Check `result.outcome` and `result.summary`: `waiting` can mean
  publication is unverified. A check with nothing new needs no file.
- For a stopped schedule read `stop.reason` in the routine or list. When
  present, `stop.runId` identifies the relevant run even if a newer request
  appears in `lastRun`. A temporary Wallet pause preserves queued work.
  Funding alone does not resume a paused routine. Check the queue first.
  For scheduled work, `lateSeconds` measures delay from the first covered
  check until the worker claimed it, including time queued behind other roles.
- `POST /runs` with `{"revision":1,"role":"writer"}` queues a real turn. Take both from the active agreement (`active.revision`, `active.bindings`); the role is `default` only when it names none. `POST /runs/{run}/cancel` stops just that turn.
  Until `started` is set the worker is preparing. If setup failed, fix the cause and resume the approved revision; check the queue before
  requesting a new turn. If the agreed model is unavailable, propose a revision
  rather than silently switching models.
- `POST /pause` **without a body** freezes pending work and requests termination of running work. Verify the stop and reconcile any interrupted activity. `POST /resume` with `{"revision":1}` resumes the paused active revision (`active.revision` in `GET /routines/{id}`); start a run only after it succeeds. `DELETE` retires the routine, keeping audit history. Pausing cannot undo actions already sent.
- **From the cloud role only**, when authorized and the whole assignment's stop condition is verified, first save and verify the evidence. Then `POST /pause` with `{"afterCurrentRun":true,"runId":"<current run ID>","reason":"<verified stop and evidence reference>"}`. Use the ID in this turn's assignment. `pausePending` is a request, not a confirmed stop. On rejection check status; never fall back to interrupting the run.
- `pauseRequested` records the request even if interrupted. Only `result.pauseReason`
  confirms a normal stop after the turn: queued work was cancelled. If the
  requested stop ends with `waiting`, the schedule is paused for recovery:
  check the shared records against the service evidence, not just the summary.
  Never repeat a business action to recover its report. Manual requests stay
  queued; either kind of deferred pause discards stale timers.
- For `needs_reconciliation`, verify the effect independently, then use a founder connection to `POST /runs/{run}/reconcile` with `applied` (boolean) and `evidence` (what record verified it). If unknown, keep it blocked. Reconciliation does not resume work.
