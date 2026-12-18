# Compare posts or read a thread

Follow the [collection and budget instructions](../SKILL.md#before-paid-collection).
Choose the operation that answers the question. A supplied permalink doesn't
require a community search.

## Posts about a topic in one community

```json
{
  "searchTerms": ["playtesting"],
  "withinCommunity": "gamedev",
  "searchPosts": true,
  "searchCommunities": false,
  "searchComments": false,
  "searchSort": "new",
  "searchTime": "month",
  "maxPostsCount": 20,
  "crawlCommentsPerPost": false
}
```

To compare communities, use the same topic, window and one sort across
them: `new` for recency or `relevance` for topical matching. A separate
`top` run is useful when comparing popular posts with recent ones, not
required for audience fit. Sort order is not proof of relevance.

- Keep `dataType: post`. Check `communityName` and the subreddit in `postUrl`
  against the requested name ignoring case and the `r/` prefix. Check
  `createdAt` and actual `title` and `body` against the request. Exclude
  unrelated results. Deduplicate by post ID or canonical permalink across
  sorts; cross-posts of the same material aren't independent examples.
- Compare openings, structure, specifics and supporting evidence, product
  disclosure, link placement and endings. For each recurring practice,
  link independent posts and identify the passage or concrete detail in
  each that shows the same pattern. A question in a title isn't evidence
  of a question at the end. Don't infer a missing ending from a truncated
  body. Keep isolated observations distinct from recommendations.
  Note counterexamples and weak responses.
  Keep self-promotional examples identifiable; their presence doesn't prove
  permission. A high score alone doesn't explain what readers valued.

## One post and its replies

Replace the placeholder with the verified public **post** permalink. For a
particular reply keep its comment ID too. Use the same read after publication.

```json
{
  "startUrls": [{"url": "https://www.reddit.com/r/gamedev/comments/POST_ID/"}],
  "maxPostsCount": 1,
  "crawlCommentsPerPost": true,
  "maxCommentsPerPost": 10
}
```

Match the post to the requested URL. For `dataType: comment`, match `postId`
to the post ID (strip `t3_` for comparison). Follow `parentId` to distinguish
direct answers from nested replies (`t1_` + comment ID). Use `url` and
`body` for the actual exchange. Report any missing parent, requested reply
or context instead of guessing. Check whether the thread is still open.

Keep post score, reported `commentsCount` and the number of replies actually
read distinct, with the observation time. A bounded sample may miss the
target reply; absence doesn't establish deletion or no response. For
comments under a post, `maxCommentsPerPost` is the bound, **not** the
keyword-search field `maxCommentsCount`.
