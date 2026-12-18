# Find communities

Use the [collection and budget instructions](../SKILL.md#before-paid-collection)
before running this example. Replace the term with a public phrase in the
audience's language. Try the problem, reader's role, category or a related
interest when useful; don't send the founder's full request.

```json
{
  "searchTerms": ["game development"],
  "searchCommunities": true,
  "searchPosts": false,
  "searchComments": false,
  "maxCommunitiesCount": 5,
  "maxPostsCount": 0,
  "maxCommentsCount": 0,
  "crawlCommentsPerPost": false
}
```

Keep `dataType: community` rows. Match the bare `name` to the subreddit in
`url`; normalize case and the `r/` prefix before deduplicating. Retain the
originating term and link. Use `title`, `description` and access restrictions
to narrow candidates, not as evidence of who participates. Reuse any current
rules returned with the row.

Verify candidates against [actual topical posts](post-analysis.md) before
recommending them. Give a discussion link and the specific reader need it
shows. Separate verified matches from leads still missing examples or rules.
If the search is noisy, try different wording within the agreed scope or use
communities found in the discussion links. Don't silently widen the audience
or fill a quota.
