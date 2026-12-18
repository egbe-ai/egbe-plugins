# Check a post or reply

Identify the exact community, submission type, text and destination thread
if applicable. Reuse current rules for that community through edits. Refresh
when the venue changes or a rule may be stale. For collection see
[budget and access](../SKILL.md#before-paid-collection).

## Community metadata without posts or comments

```json
{
  "startUrls": [{"url": "https://www.reddit.com/r/gamedev/"}],
  "maxPostsCount": 0,
  "maxCommentsCount": 0,
  "crawlCommentsPerPost": false
}
```

Verify the `community` row's `name` and `url`. Keep the source link and check
date. Read `rules[].shortName`, `description` and `kind`: `all` applies to
both, `link` to submissions (including text posts), `comment` to replies.
Check the rule text for narrower conditions. Consult `submitText`,
`submissionType`, `restrictPosting` and `restrictCommenting` where present.
Flair support doesn't mean flair is required.

Check applicable site rules, the community's rules page, sidebar, pins and
any [thread-specific conditions](post-analysis.md#one-post-and-its-replies)
as applicable. A missing row, absent or empty rules array, truncated text
or conflicting sources can't establish that no restrictions apply. If the
source can't be verified, name what's unchecked; work from supplied rules
or ask for the relevant text when it would change the answer.

## Review the actual text

Check title, format, flair, body, disclosure, links and invitations as
applicable. For each rule distinguish a clear violation, a possible issue,
no visible conflict and insufficient information. Skip irrelevant rules.
Return the consequential findings first: source and rule, exact draft
fragment or missing requirement, and the smallest correction. Separate style
advice from requirements. Don't dump a checklist of passing rules. When
editing a selected passage, locate it in the current revision first; if it
is missing or ambiguous, clarify rather than changing similar text elsewhere.

For a factual condition, check the supplied materials and relevant public
pages before asking the author. Attribute product claims to their source;
they aren't independent verification. Silence or a truncated page proves
nothing. For example, “Start free” doesn't establish that the whole product
is free. Check the pricing terms, then ask only for a missing fact that
would change the finding.

Recheck the edited version against the applicable rules. A text change
cannot satisfy an external condition: if disclosure and prior approval
are required, adding the author's role still leaves moderator approval
pending until confirmed.
