# Pause Meta delivery

A request like “turn off the Facebook ad” names the channel. List owned Meta
campaigns when the intended target is unclear. With multiple plausible targets,
show their names and IDs and ask the founder to pick before pausing any campaign,
ad set or ad. Urgency does not select a target. A named target, a selected set,
or an explicit request for all campaigns can be paused directly.

An exact owned campaign ID is enough to start. Read selected child IDs through
OS if needed; missing local campaign records do not block an authorized pause.

Pause through `POST /ads/meta/campaigns/{campaign_id}/pause`; when the task
includes the whole tree, also pause selected ads/ad sets through status routes.
Do not archive/delete as a substitute.

The response returns the requested status in `requested_status` and its older
alias `status`. Read `configured_status`, `effective_status` and `status_confirmed`
for the provider result. Confirmation requires both statuses to read `PAUSED`
for the selected campaign. After an unconfirmed response, read the same campaign's
state. If it is still effectively `ACTIVE`, retry that campaign's pause once and verify.

Read `/ads/meta/campaigns/{id}/state?expect=PAUSED` and preserve statuses/drift.
A parent pause can stop serving while children remain configured ACTIVE: report
what actually changed, not that every child paused. Failed readback leaves
confirmation pending.

Save actual confirmation time, IDs, receipts and known stop reason beside the
campaign. Do not substitute the planned deadline for factual time or infer a
past stop's cause. Report the selected campaign and what its readback confirmed.
Daily budgets describe configuration. Use campaign results for actual spend.
Missing analytics must not block an authorized pause.
