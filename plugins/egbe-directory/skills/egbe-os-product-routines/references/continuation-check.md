# Check continuation across runs

Use when assembling or debugging a recurring task. This checks the tools and
saved continuation, not the user's scheduler, uptime or notification transport.
It is not a required extra test before every routine run.

Use the task's existing purpose, action scope, method and plan. Keep evidence in
its existing work records. Read or prepare a bounded safe example; do not trigger
real purchases, send messages or mutate the business merely to test repetition.
Any synthetic inputs belong in an isolated check, not production metrics.

## Exercise the handoff

- Run the bounded work manually and retain the source record IDs, observation
  window or revision, actual action/result references, unfinished work and next
  checkpoint needed to resume. Reuse existing records rather than adding a
  parallel state schema.
- Start a continuation from those files. Confirm it can recover what completed,
  what remains pending and where the result can be checked. Chat history alone
  must not be necessary to reconstruct a completed action.
- Present the same source record again. Confirm completed effects are recognized
  rather than repeated. If an earlier write has an unknown outcome, check its
  external status before retrying; missing local confirmation is not failure.
- Present a later observation, with its source and time or revision. Confirm it
  is distinguishable from the earlier one and the updated work/result is saved
  for the next continuation. The caller's method owns its business interpretation.
- With no new observation, confirm the continuation retains pending work and
  checkpoint without fabricating new evidence or repeating completed effects.
- Present the same blocker again: a checkpoint whose last run stopped on a
  dependency only the founder or an external party can clear, still unchanged.
  Confirm the continuation makes only the saved cheap read for the blocked work,
  skips that work quietly without repeating the audit or the blocker report, and
  keeps the open blocker with its unchanged-run count. Confirm it proposes pausing
  or a lower frequency, with how to resume, at the third unchanged run and not
  again at the fourth, without changing the schedule itself. Then present the
  cleared condition with an unanswered pause proposal and confirm the agent's
  checks resume from the checkpoint with their sources and agreed cadence, without
  asking the founder for a new preview, and that holds and the unverified schedule
  are reported as saved.
- Present overlapping runs: two runs of the routine resuming together and
  acquiring the claim in an isolated workspace. Confirm exactly one holds it and
  the other ends at once and quietly, without synchronizing, auditing, reporting
  or changing the checkpoint; that the holder checks the claim before each write
  and releases it after saving; and that a later run whose occurrence is already
  done releases and ends quietly. Present a run cut off after its checkpoint
  without releasing: confirm the next run within 60 minutes ends quietly, a later
  one takes the claim over and continues from the checkpoint, and the old run's
  check then fails before any write. A leftover sync lock file with no holder
  does not stop the run.
- Present a locked machine for work that needs native access, such as browser
  verification. Confirm the continuation checks that access before the work,
  records the locked machine as the open blocker with its unblocking step, tells
  the founder once, skips only that work quietly and keeps the rest of the run
  going. Then present an unlocked run and a second locked night: confirm the
  work runs while unlocked and the founder is not told again.

Record what the check actually established and any unavailable operation.
Successful reads, resumed actions and saved outputs do not establish that a
native schedule will fire or that its notification was delivered. Nor does a
synthetic test establish an improvement in customer or business outcomes.
