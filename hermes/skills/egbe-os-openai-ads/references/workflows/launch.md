# Launch an existing campaign

Read [artifacts](../runtime/artifacts.md), [API operations](../runtime/api-reference.md)
and [monitoring](monitoring.md). This workflow does not create missing objects.

Before activation:

- confirm explicit spending authority or the applicable product policy, with the
  intended daily budget, bidding, geo, destination and allowed changes;
- verify current paused campaign and intended child IDs, review state, creative,
  destinations and budgets against recorded evidence; resolve unknown writes;
- compare each intended ad group's saved billing event, strategy and amount
  with the founder's approval. Resolve bid conflicts before activating any
  affected group, including approval to replace a maximum with a target average;
- confirm account/payment readiness and tracking limitations; optional provider
  conversions are required only if the chosen bidding/measurement needs them.

Journal each operation. While the campaign is paused, enable only intended ad
groups/ads via their status endpoints; intentionally excluded children remain paused.
Then call `/campaigns/{id}/launch`, which uses the wallet. Do not retry an insufficient
funds rejection by changing budgets or using a raw endpoint.

If an ad-group or ad status call returns a 4xx, read the reason in `data` and
`data.next_step`. The call did not confirm a status change: read that child and
count it as active only from readback; launch only if the active children still
match the authorized plan. HTTP 425 (too early) usually means OpenAI review is
unfinished: record the pending review and retry later, not in a loop; once
readback shows review finished, activate as a new operation with a new
Idempotency-Key. A refusal with code `ad_destination_domain_not_approved` means
an ad leads outside `egbe.app`: activate or launch nothing further, read back which
children are already active and follow
[destination choice](readiness.md#destination-choice); it is not a support case. Any other
HTTP 403 usually means Egbe's shared OpenAI Ads account lacks access, which the
founder cannot grant: tell the founder it is an Egbe-side blocker and, with their
authorization, report it with `egbe-os-support`.

Read the tree again independently. Record `active` only as observed configuration,
not proof of impressions. Record pending review/account blockers separately. On
partial or unknown activation preserve the actual state and saved operation;
do not report a successful launch from the intended action alone.

Update state/readback/change-log and run `--phase launch`. Return campaign IDs,
observed configuration, actual daily budget, delivery readiness limits and any
unconfirmed operation. Launching does not schedule future checks or stops.
