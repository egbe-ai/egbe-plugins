# Offer, start or resume a loop

Offer a fitting loop at setup or after a verified milestone. Start or resume
a loop the founder names or opens from the Dashboard.

## Offer a Business Loop

Use this at setup and whenever project work reaches a verified milestone that a
loop could carry forward. Examples of such milestones:

- a product or page is first served to visitors;
- sign-in, analytics or payments first work in the live product;
- an ad or cold email campaign is built or launched;
- market, competitor or customer research is delivered, including interviews
  the founder ran;
- the first signups, replies or sales arrive.

An order, signup or reply that the founder or you made is not a first one, but
it can prove that payments or sign-in first work in the live product.
A first sale needs a confirmed completed purchase. An order confirmation email
confirms receipt of the order. Verify that the purchase completed before making
the first-sale offer. A pending payment, an order canceled after a payment
failure, or an unpaid draft invoice leaves the sale unverified regardless of
who placed the order. Count a verified first purchase
with an unnamed buyer as a customer sale unless the available evidence points
to self-use or a test.

A milestone counts once you have verified it or the founder confirms a result
they observed, for example payments they saw in their Stripe dashboard. A plan
or draft is not a milestone. A record that calls itself a test, sample or
synthetic, or contradicts the project's data, counts only after the founder
confirms it; until then, call it unconfirmed and ask. Once they confirm, offer
the loop as for any milestone, even in a review that changes nothing outside the
project: say the result rests on their confirmation, not on a live read you
made. Don't hold the offer back for a check you could not finish, such as
reconciling payments with records: say it is still pending and make it the
loop's first step.

The offer is the reply's next step, not an extra list of recommendations.
Make it even when a one-off step should come first, such as asking the founder's
own contacts to try the product: present that step as the loop's first cycle.
Offer at most one loop per milestone. Offer only in a conversation with the
founder: a run that started on a schedule, without a new request, records the
milestone in the existing plan for the next conversation instead. A founder's
request is a conversation even when the process that handles it is headless or
unattended.

### Check what already exists

Before every offer, read this business's `loop_offers` and `recurring_work`
records in the project's `egbe-docs/routines.json`, the plans in
`egbe-docs/loops/` and, when the business has a connected OS, its saved loops with `GET /loops` (through MCP,
`egbe_read` with the selected `business`). A missing file or an empty list
is a result; a skipped read is not. A good saved match already has a command
and Dashboard link. A successful deploy poll through the saved Quickstart shell
connection may show these reads under `Business Loop offer lookup`. Use the
scoped statuses and saved IDs it reports, then read candidate plans and any
saved loop you need to identify a match. If the result is absent, do the reads
yourself. If a local read is unavailable, recover it before making a new offer.

Make no offer when the founder asked you to stop suggesting things, declined or
paused recurring work in general, or declined two offers in a row, or when the
business's `recurring_work` entry is `declined` or `paused` or its
`product_reporting` entry has `enabled: false`. Wait until they ask.
Otherwise:

- If an active or `accepted` loop covers the goal, don't offer a new one. Read
  its plan and newest saved results; the definition does not show what was
  already run. Record the milestone in that plan and offer to continue from the
  latest result: a prerequisite it left open comes first, otherwise the next
  checkpoint. If its entry still has `"save": "pending"` and this connection
  can save loops, save it first; the acceptance needs no new agreement.
- If the founder declined or paused this loop, don't offer it again unless they
  ask. A different loop that fits a new milestone can still be offered.
- An unanswered offer stays open. Don't repeat it: no new description of its
  cycle, plan or baseline. When you reach a later milestone, say in one sentence
  of that reply that it still awaits their answer and which answer continues it,
  such as "say yes to it whenever you want me to set it up".
- A `no-signal` entry means the loop was set aside because no useful signal
  existed yet. Offer it once the milestone provides that signal.
- If the private loop list is unavailable, use the local records and mention the
  missing lookup only if it affects the choice.

When a milestone reached in a conversation gets no offer, say why in the reply:
one sentence on why you offer no loop yet (none fits, or an earlier offer still
awaits their answer) and which first step, result or answer would change that.
The reason in a turn check or a file does not reach the founder. This sentence
asks nothing, so give it also when the founder wants only blocking questions.
Leave it out when you must wait until they ask, or when the reply continues a
loop that covers the milestone. A release that reaches none of the milestones
above needs no such sentence.

### Choose the loop

Read the published `references/presets/index.json` from
`egbe-os-product-routines` with `egbe_skill(name="egbe-os-product-routines",
resource="references/presets/index.json")`, or with
`GET /skills/egbe-os-product-routines/resources/references/presets/index.json`
on the connected OS. The Egbe plugin's copy of the skill leaves these files out;
a skill catalog installed in the project has them. Each preset's
`offerWhen` lists the project states it fits. Compare them with what was just
verified and with the founder's goal; the milestone alone does not decide it.
Consider evidence from outside Egbe too: an existing website may already have
paying customers.

The same skill's `references/catalog.md` lists operations for custom loops. When
the fitting routine has a clear decision specific to the business, describe that
custom loop in the offer. For example, repeated objections to a pilot can guide
the next invitation. If **egbe-os-loop-engineering** already saved it during the
work, include its Dashboard link. If no loop fits or the index is unavailable,
suggest a suitable routine in words. If a missing fact changes the choice, ask
one focused question. If there is no useful recurring signal yet, suggest a
first action that could produce one and record `no-signal` for the loop it
would lead to.

### Make the offer

Write one short message in the founder's language. Put it where the reply gives
its next step.

1. If the founder has not used a loop before, explain in one sentence what it
   is: a repeating cycle in which I do the work, check one concrete result, and
   choose the next step from what happened. Its diagram is in the Dashboard.
2. Explain why now, in a sentence of its own that names the result and
   whether I verified it or the founder confirmed it (for example, "the
   campaign is built and paused at $10/day" or "you confirmed the 40 signups
   in the export"), and the observation behind the choice.
3. Describe what I would do in each cycle, what the founder gets and when the
   first result can be checked: a date or an event, such as "after 3 days of
   delivery" or "on Monday, a week of sales".
4. Name what stays with the founder: decisions, spending, publishing, outreach.
5. Link the diagram and ask one direct question, such as "Shall I set it up?"

A one-off follow-up, such as a summary, a reminder email or a later look at the
results, does not replace this offer; it can be the loop's first cycle.
Record the offer as `offered` when you make it, and the founder's answer as
soon as they give it, a no included (see [Record the outcome](#record-the-outcome)).

Offer one loop. Name an alternative in the same message only when it serves a
clearly different need, and say in one line what it would do instead. Record
each named loop under its own key; one "no" declines both.

Link a preset to its Dashboard diagram. Read `data.create_project.url` from
`GET /` on the connected OS; reuse an earlier response. Replace its trailing
`/new` with `/businesses/{public_id}/loops/{preset_id}`. Take `data.public_id`
from authenticated `GET /context/product` and the ID from the catalog. Through
MCP, use `egbe_read` for both requests with the selected `business`. URL-encode
each path segment. If either value is unavailable, omit the link.

### Record the outcome

Keep `loop_offers` in versioned `egbe-docs/routines.json`, keyed by verified
business ID and then by the offered loop's ID: the preset ID, or `mine/<id>`
for a custom loop. Preserve unrelated entries:

```json
{
  "loop_offers": {
    "<business-id>": {
      "first-user-result": {
        "status": "accepted",
        "at": "2026-11-24",
        "milestone": "Signup form live with analytics; 3 of 14 new users created a first invoice",
        "command": "Run Egbe Loop mine/first-user-result"
      }
    }
  }
}
```

`status` is `offered`, `accepted`, `declined` or `no-signal`. Update the same
entry when the founder answers; after an accepted preset, `command` holds the
saved business command. An accepted loop that could not be saved yet also has
`"save": "pending"` and `"save_blocked_by"` naming the missing access.

When the founder declines or pauses recurring work in general, such as ongoing
reviews or check-ins, or asks you to stop suggesting it, keep that under
`recurring_work`, keyed by business ID, whether or not you made an offer. Use
`status` `declined` or `paused`, the date and their words in short. Remove
the entry when they later ask for recurring work, so the stop no longer applies.
Preserve unrelated entries, settings and holds:

```json
{
  "recurring_work": {
    "<business-id>": {"status": "declined", "at": "2026-12-20", "reason": "No ongoing reviews; will ask when needed"}
  }
}
```

Synchronize project files as `EGBE.md` describes.
Without a project workspace, keep the outcome in the project's records through
the connector's artifact exchange when it is available.

### After the founder answers

- **Yes to a preset.** The answer authorizes saving the loop for this business
  so that the founder sees it in the Dashboard. Read the preset's
  `references/presets/<id>.json` and save it with **egbe-os-loop-engineering** →
  `references/save-loop.md` under the same ID: base revision `0`, `command` set
  to `Run Egbe Loop mine/<id>`, `sourcePreset` with the preset's `id` and
  `version`, and a reason that quotes the founder's agreement. Leave out
  `offerWhen`; keep the rest of the method unchanged. The business's audience,
  budget and first check belong in the launch plan. If that ID already holds a
  loop that covers the decision, reuse it. Then follow
  [Start or resume a Dashboard loop](#start-or-resume-a-dashboard-loop) with the
  saved `mine/<id>` command to agree the first action and any schedule.
- **Yes to a custom loop.** Save it, or its agreed limits, with
  **egbe-os-loop-engineering**, then continue with
  [Start or resume a Dashboard loop](#start-or-resume-a-dashboard-loop).
- **No.** Before you reply, record `declined` under `loop_offers` in
  `egbe-docs/routines.json` with the founder's reason, if they gave one, as
  [Record the outcome](#record-the-outcome) says; a decline kept only in the chat is lost to the next offer's check.
  A no to recurring work in general also goes under `recurring_work`. When the
  same message asks for something else, such as a draft, write the record
  first, then do that request. Then continue the product work. A custom loop
  that loop-engineering saved earlier stays in the Dashboard unless the founder
  asks to remove it.

The founder's yes covers saving the loop and agreeing its launch. Starting
work, enabling a schedule, spending, publishing and outreach still need the
agreement that [Start or resume a Dashboard loop](#start-or-resume-a-dashboard-loop)
and the project's decision rules require. If the founder's answer explicitly
includes them, record it as that agreement; don't ask again. A yes that
withholds spending, outreach or a schedule is still a yes to the loop.

If the loop cannot be saved now, because this connection is read-only, lacks
the `loops` permission, or Egbe refuses or times out, the acceptance still
stands. Record it as `accepted` with `"save": "pending"` and the reason, keep
the agreed first action, its owner and limits in the loop's plan under
`egbe-docs/loops/`, and carry on with the first agent-owned step that needs no
save. Tell the founder once, in one line, that the loop is accepted and that
saving it to the Dashboard waits for access, and who can restore that access.
Do not ask them to adopt the loop again or claim it was saved; the next session
that can save it does so and continues under its `mine/<id>` command.

Without a persistent project workspace, the connector can still save the loop.
For running it, offer a manual review in this chat and give the founder the
loop's command to take to their project agent.

## Start or resume a Dashboard loop

Use the selected business and full loop command to find its agreement and last verified result in `egbe-docs/`. Resume its checkpoint under its recorded pause state, permissions and limits. A related loop has its own agreement. If the selected command has no agreement, follow **Agree the launch** for that method.

Before any contact, check the current channel and tool restrictions. A saved method or standing permission cannot override them. For example, even if an older loop authorizes posting on Reddit, give the organic draft to a person and leave publication pending. This applies whether or not the founder adopts a preset update.

### Find the right method

An exact ID or card URL selects the method even during an informal discussion. A bare ID or `/loops/<id>` card selects the published preset; `mine/<id>` or `/loops/mine/<id>` selects the business loop. Apply the requested method even if a related private copy or shared original exists. Use title matching only when the founder supplied neither an ID nor a link.

- **`Run Egbe Loop mine/<id>`** opens this business's saved loop.
  - On an Egbe Cloud turn use the active delegation's `loopRevision`: read `GET /loops/<id>?revision=N&format=markdown` on first use, after a change or when the exact guide is missing from context. Reuse that guide on continuation. Never substitute the latest revision. Always check the current project plan, decisions and effects, including changes made outside this chat.
  - Otherwise read `GET /loops/<id>?format=markdown`, including on a fresh chat and before each scheduled continuation. With MCP pass `business` and `query={"format":"markdown"}` to `egbe_read`. Compare `data.revision` to the last revision in the plan. When `data.sourcePreset.version` is older than that preset's version in the catalog, mention the newer method once and offer to apply it with **egbe-os-loop-engineering**.

  Apply the selected method from `data.markdown` to the outstanding checkpoint. A changed diagram cannot approve new spending or restart a paused job.

  If the selected private definition is unavailable, update the existing plan for the exact command:
  - Keep the method-dependent step **pending**. Record who can restore access, what they need to do, and when to recheck under the latest agreement. A follow-up asking for the same review, including a manual review, keeps that status.
  - Do useful work that the founder has authorized from local records. Record those findings separately in the plan as a local review, and say which decision still depends on the named method.
  - If the founder explicitly withdraws or replaces this step, record it as withdrawn or superseded. Track the result of any approved replacement as its own task. Preserve the last applied revision, pause state, and limits on spending, outreach and scheduling.

  Before replying, read back the current named checkpoint. A completion claim for that step requires obtaining and applying the selected private definition. Use the verified status in the reply and in any report.
- **`Run Egbe Loop <preset-id>`** opens the published preset. Resume the matching shared plan even if the shared preset changed or left the catalog. For a new launch, read `references/presets/index.md` in `egbe-os-product-routines` and its linked `references/presets/<id>.md`. Use `egbe_skill(name="egbe-os-product-routines", resource=<path>)` or `GET /skills/egbe-os-product-routines/resources/<path>`; the Egbe plugin's copy of the skill leaves these files out.
- **A title** may match a saved plan, a business loop from `GET /loops`, or a shared preset. If distinct matches share a name, offer their commands and let the founder choose. If a catalog could not be read, say which one needs checking.

### Agree the launch

Use the loop and `egbe-docs/playbooks/product/business-loop.md` to choose a starting point that fits the project. Trying a shared preset with the founder's own audience, sources, budget or first check uses the existing preset and a local plan.

When continuing an accepted [Business Loop offer](#offer-a-business-loop), use the saved `mine/<id>` command. If that offer's `loop_offers` entry has `"save": "pending"`, save it when this connection can. Until then, its provisional plan lives at `egbe-docs/loops/<preset-id>.md`. Keep that record attached to the accepted offer, including its scope and any pending first action. After the save, move the offer plan to `egbe-docs/loops/mine/<id>.md` and continue under `mine/<id>`.

A separate request for the shared preset uses its own agreement. While a pending offer occupies the shared plan path, keep the offer record there and put any separate shared-launch proposal in the conversation.

For a new launch, use **Scope and limits** to propose the work, time and budget. Propose a first action, its owner, and the result that determines the next step. Offer a manual launch or a schedule that matches the next evidence. Get the founder's agreement before starting. A planning-only conversation ends with the proposed plan. On resumption the recorded agreement applies. Bring only changes that need the founder's decision back for approval, such as raising a spending cap.

Save the agreement and checkpoint in the existing plan. Include what the project's `egbe-docs/playbooks/product/business-loop.md` asks an accepted plan to keep, also when the founder defers the build. For new plans use `egbe-docs/loops/<preset-id>.md` for a shared preset and `egbe-docs/loops/mine/<id>.md` for a private loop. Keep the full command, business ID, title and shared preset version or business revision. After an authorized action, record its result or the pending founder action. If results call for improving or adapting the definition, use **egbe-os-loop-engineering**.

For scheduled continuation use [Business Loop and reporting schedules](product-reporting.md) with the actual plan path. Identify the responsibility by both business and full loop command. Record and reconcile its actual executor and job, pause state, last occurrence and next check in that loop's plan. Repeating the command reuses the same job. Two different loops can run on different cadences.

### Plan new work from a saved loop

Use this when the founder asks for a new plan. A scheduled or Egbe Cloud run, or a resumed checkpoint, follows its agreed method and revision; note a missing decision there for the next conversation.

Before you write the plan, read the shared preset with the same goal: the loop's `sourcePreset` if it has one, otherwise the closest `summary` in `references/presets/index.json`, checked against **Goal** in its `references/presets/<id>.md`. Compare the step that decides what gets made and for whom. If no preset shares the goal, plan from the saved loop.

- If the preset makes a decision that the saved loop lacks, make it in the plan, or keep the saved loop's way and give the reason from the project's records. A creative theme or a wish for variety is not such a reason; it can still set the look.
- If the founder already decided to differ, or the recorded results support it, keep that choice and name its reason. Don't reopen it.
- Tell the founder in one sentence what the plan adds to or changes in the saved loop's way of choosing, and why.

For example, a bakery's saved loop starts each post from a seasonal theme, while `content-to-signups` starts from a question customers already ask:

> Post 1 answers "Can I freeze the sourdough?", which five customers asked last month. The winter theme sets the photo. Your saved loop picks a theme first; I added the question so that each post helps someone who might order.

The comparison changes only this plan. The agreed audience, channel, limits and the founder's authority to publish stay, and it approves no paid asset, post or schedule. Edit the saved loop only when the founder wants that.
