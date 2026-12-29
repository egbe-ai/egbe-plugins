# Meta uncertain-write recovery

Preserve exact request/spec, original plan token, IDs, timestamps, error and
last readback. An uncertain write is not a failed write. Apply answers
`data.error: apply_outcome_unknown` when it cannot tell whether the build
happened. Follow its `data.next_step` and report what happened to the apply.
After a timeout or connection loss without a reply, say the build's answer was
lost. For `409 apply_in_progress`, say the gateway replied that the same build
was already in progress. For another upstream error, report the error received.
Until `GET /ads/meta/campaigns/{id}/state?expect=PAUSED` returns the tree, say the
outcome is still being checked. Avoid claims that the campaign is built, paused,
not live or failed. Once the tree is read, include both the apply result and what
the read showed in the founder's report.

After timeout or `409 apply_rolled_back`, do not re-plan first: OS derives
apply idempotency from the token and a new token can build a duplicate.
Inspect owned campaigns and exact returned IDs through state/raw reads.
Rollback attempts deletion, but failed deletes are ignored. An empty owned
list does not prove no unregistered provider object exists.

Reuse an unambiguously confirmed complete paused tree. Keep partial objects
paused while reconciling. Remove proven leftovers only when cleanup is authorized,
via per-level status routes; preserve evidence. Unclear identity/ownership needs
Egbe team reconciliation, not guessing from names or another create.

Once reconciliation confirms no surviving tree, retry the same payload/token if
usable; if expired, re-plan the unchanged approved spec only after that
confirmation. A changed spec cannot be used for recovery. For a separate new
build, follow [build paused](build-paused.md) from the start. Repair local
validation failures locally, never with another campaign.

Resolve real locale/interest IDs for targeting errors; do not remove language
restrictions to bypass blockers. Missing binding, permissions or regulated-market
fields are explicit configuration/validation blockers.
