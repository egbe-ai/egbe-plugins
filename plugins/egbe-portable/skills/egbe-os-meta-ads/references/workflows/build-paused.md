# Build a paused Meta tree

Read the [API](../runtime/api-reference.md) and save
[execution records](../runtime/artifacts.md). Resolve existing IDs or uncertain
attempts before creating. Do not recreate objects to repair local documentation.

Prepare the requested `CampaignSpec`: `name`, `product_slug`,
`objective`, `optimization_goal`, positive `daily_budget_usd`,
`budget_level` (`campaign` or `adset`), `destination_url`, `segment`,
`destination_language`, `destination_language_locales`, `targeting` and
`creatives`. Each image creative has an uploaded Meta `image_ref` hash,
`headline`, `primary_text` and supported `cta`. Resolve locale IDs through
targeting search and include matching IDs in `targeting.locales`.
Conversion optimization requires the verified product `custom_conversion_id`.
Complete any requested destination/policy check and resolve resulting approved
copy changes before apply reserves funds. If an approved copy change arrives
after the paused build, use the existing ad's [update operation](../runtime/api-reference.md#update-existing-ad)
and verify its creative; do not recreate the campaign merely to change a headline.

1. Send the `CampaignSpec` directly as the JSON body of `POST /ads/meta/plan`.
   In MCP `egbe_write`, put `name`, `objective`, `creatives` and the other
   campaign fields directly under `body`. Validation consumes no quota, places
   no wallet hold and makes no Meta writes. Resolve the blockers it reports.
   When the plan reports an exact Wallet shortfall (`INSUFFICIENT_WALLET_BALANCE`
   with `shortfall_cents`), its `data.next_step` states the shortfall. When that
   is the only blocker, the step names the one top-up link that funds the
   requested budget, fee included; while other blockers remain, resolve them and
   re-run the plan first. Without `shortfall_cents`, read `GET /wallet/balance`
   and the blocker's `detail`.
2. Preserve the exact clean spec, returned plan and token. Check targeting,
   assets and budget against the authorized inputs. For an image, that check
   is that `image_ref` is the hash the upload returned or the notes recorded;
   do not call `GET /ads/meta/raw/adimages`, which is upload-only and returns
   405 ([recorded hash](../runtime/api-reference.md#reuse-a-recorded-image-hash)).
   The token does not
   establish consent. A clean plan verifies configuration; its conversion
   eligibility does not prove live event matching. Use the
   [pixel checks](../runtime/pixel-install.md#verification) for tracking evidence.
3. Before apply, check [execution constraints](../../SKILL.md#execution-constraints)
   for this exact clean plan. If not covered, show the founder the spec,
   daily budget, targeting, creatives, destination and hold, quote new or
   changed copy verbatim and wait for the missing approval. Under delegated
   review, record the exact copy and why it passes instead. Earlier approval
   of a different text does not transfer. Before quoting any cost, read `GET /wallet/policy` and
   `GET /wallet/balance` (`egbe-os-wallet`, "Read the operating policy")
   and take the usage fee from `commercial_pricing`; state daily spend
   including that fee, never the bare budget. Say that apply holds Wallet funds
   while the tree is paused: the gateway reserves 1.75 times the daily budget
   and the Wallet adds the usage fee on that reserve; at the 15% fee the hold
   is about 2.01 times the daily budget ($10/day: about $20.13; $12/day: about
   $24.15). Budget plus fee is not the hold. Present it as a reservation, not spend, and
   confirm the actual amount in step 5. Only then send `POST /ads/meta/apply` with
   `{"spec": {...}, "plan_token": "...", "approved": true}`.
   OS derives the retry key from this token. Exactly one ad set is supported
   because there is no per-ad ad-set mapping. To test several audiences or
   budgets, tell the founder about this limit and propose one paused campaign
   per audience at its stated budget; plan, approve and apply each spec
   separately. Do not use raw campaign or ad-set creates instead. Each apply
   uses the monthly `meta-ads:campaign_creates`, `meta-ads:adset_creates` and
   `meta-ads:ad_creates` quotas; if apply reports any of them exhausted or not
   configured, stop and report which campaigns were built.
4. Save campaign/ad-set/ad IDs immediately. Apply contains campaign-level
   readback only. Read `/ads/meta/campaigns/{id}/state?expect=PAUSED` plus
   raw configuration to verify parent IDs, budget, media and destination.
   Keep requested values separate from observations.
5. Read `GET /wallet/balance` after apply. A paused tree can already hold funds.
   Report the returned settled, held and available amounts separately; a hold
   is neither ad spend nor money still available. Refresh again after any launch
   or budget mutation before the final handoff. Do not reuse the pre-build or
   top-up balance as current availability. If the hold differs from what you
   stated, say so with the amount read.
6. A verified paused build is a milestone. Before writing the reply that
   reports it, read **egbe-os-product-routines** → `references/run-preset.md`,
   "Offer a Business Loop", and end that reply as it says.

Per-operation budget guards and wallet reserves are server-owned. Do not impose
a local daily cap or bypass a rejected budget via raw calls.
Apply compensation is best-effort, not proof of an empty account.
When apply refuses the request with a 409 or 422, stop and report the refusal.
Keep the agreed spec and plan token. After timeout, `data.error: apply_outcome_unknown`
(any status, including 409) or `apply_rolled_back`, use
[recovery](recovery.md) before its same-spec retry. The final report includes
what happened to the apply and what the readback showed. A timeout calls for
disclosing the lost answer. A `409 apply_in_progress` reply means the same build
was already in progress. After `apply_rolled_back`, report the failed build,
the rollback attempt and what the recovery reads showed. Building keeps the
tree PAUSED.
