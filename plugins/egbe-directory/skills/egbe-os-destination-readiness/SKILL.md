---
name: egbe-os-destination-readiness
description: Audit landing-page claims, visitor journey, identity, terms and data handling without changing the product.
metadata:
  egbe-when: "Use before traffic or after page changes; offer when the promise or visitor path is unclear."
  egbe-visible: "true"
  egbe-title: "Destination readiness"
  egbe-description: "Check your landing page and signup, booking or purchase path before sending traffic. Find broken steps, confusing promises and missing disclosures, with concrete fixes."
  egbe-category: "Marketing & growth"
---

<!-- egbe-mcp-connection:v1 -->
This skill comes with the Egbe plugin. If this project has its own installed copy
of the skill, use that copy instead. Otherwise make every Egbe API call it
describes with the Egbe connector: `egbe_read` for GET and `egbe_write` for POST,
PUT, PATCH and DELETE (with `method`). Pass the API path (for example
`/me/limits`), query parameters in `query` and the JSON body in `body`. Leave out `OS_URL`, the Authorization header, `.env.local`,
`egbe-curl.py` and catalog update checks; the connection authenticates and
identifies the request. Also pass the `business` that `egbe_setup` returned.
Where this skill sends an `Idempotency-Key` header, pass the same value as
`idempotency_key` and reuse it when retrying. A result with a `continuation`
holds one part of a long body; read the next part with `egbe_read`, the same
`path` and `business`, and that `continuation`.
Read bundled files beside this `SKILL.md`. For published skill resources on
Egbe OS, use `egbe_skill`. Follow "Files downloaded on demand" for listed downloads.

Publishing works through the connector: commit the app's files with the JSON
commit requests in `egbe-os-git` ("Without a terminal") and deploy the returned
commit SHA; no git push or workspace setup is needed. A step that needs a local
project key or a bundled script, such as a local `npx convex deploy`, needs a
set-up project workspace. In a persistent
project workspace that is not set up yet, set it up as the `egbe-setup` skill's
project setup describes.
Without such a workspace, or if it refuses, tell the founder that this step needs
an agent with a set-up project folder, and continue with the rest of the work.

If the connector's tools (`egbe_read` and the other `egbe_*` tools) are not
available, the plugin's connector is not signed in on this Claude account. Tell
the founder how to connect it, as the `egbe-setup` skill describes, rather than
saying Egbe is unavailable.

The connector's tools work even where this environment's shell cannot reach
Egbe: their calls travel through Claude, not through the shell's network. A step
that runs in the shell, such as a bundled script, a `git push` to Egbe's Git
endpoint or a deploy upload, needs the shell to reach the Egbe host
(`egbe.dev`). If a proxy or allowlist refuses that request before Egbe
answers, for example HTTP 403 on CONNECT or curl status `000`, follow the Claude
network recovery in
`egbe_skill(name="egbe-os-quickstart", resource="references/environment.md")`:
the founder allows that host for Claude's code execution or continues in Claude
Code on their own computer. Code can also be published without the shell by
committing through the connector (`egbe-os-git`, "Without a terminal"). Until
the shell step or that commit and its deploy succeed, do not report the work as
published: a Claude Artifact or a local preview is not an Egbe deployment.

The harness can also refuse a step before Egbe answers: a denied file read or
command (`EPERM`, `operation not permitted`), a certificate error, or a connector
call that fails as a whole with HTTP 403. Read the affected operation's own
result. An explicit harness denial leaves that step pending even when an outer
tool reports exit 0 or other work succeeds. Egbe's own refusals of an API request
come back as a result with a `status` and Egbe's `message`, and the `egbe_skill`
tool never answers 403. Egbe refuses a whole call with 403 only for a browser
`Origin` it does not accept, so such a 403 most likely comes from the harness, a
proxy or a policy in front of Egbe. Don't retry it in a loop, route around it or
disable certificate verification. If `egbe_skill` was refused, read that skill
from an installed Egbe catalog or plugin copy, if this session has one. Name the
blocked file, command, host or tool and ask the founder to allow it, or to trust
the host through the environment's network setting. Then continue the work that
doesn't need it and say what waits on that permission. While `egbe_skill` works,
`egbe-os-quickstart`'s `references/environment.md` lists these cases.


# Destination readiness

Answer: **Can the intended visitor understand this offer and safely reach the
promised next step on the current site? What must change, and why?** Think as a
careful prospective customer, not a checklist scorer. A technically reachable
page can still make the wrong promise or ask for trust it has not earned.

This is the network-independent check. It requires the product URL, intended
offer and next action, not an ad account or performance data. A caller may add
advertising-network destination references and supply an existing work folder;
apply those to the same evidence and result. For named or already planned networks,
use [network requirements](references/network-requirements.md); otherwise label
coverage common-only.

For an acquisition test, take the intended audience, promise and next step from
the caller's concrete plan. Verify that
journey; do not select a new offer, audience or test. Return a material conflict
to the same method/plan decision rather than resolving it through a redesign.

## Through the Egbe connector

Through the connector you can read the project's source through `egbe-os-git`
and its deployments through `egbe-os-deploy`. Rendered-page and interactive
checks need a browser: use this environment's own browser tools, or a set-up
project workspace. In a persistent project workspace not set up yet, call
`egbe_local_setup`. Without either, read pages with `egbe-os-scrape` and HTTP
responses, label each interactive or visual claim unverified, and tell the
founder which check remains.

## Workflow

1. **Frame the actual path.** Identify the product repository and deployed URL,
   the visitor's promise and intended next action from the request, site and
   relevant product documents. Distinguish the advertised promise from what the
   current page says. Ask only when an ambiguity changes the check; give a
   recommended interpretation with the question. Prepare the run using
   [evidence and output](references/report.md).
2. **Map from the project first.** When application source is available, start
   with the [focused repository inspection](references/checks.md#start-with-the-project-source).
   Map each materially distinct route as promise → entry URL → primary CTA →
   signup, booking or purchase destination. Include meaningful offer, locale or
   device variants and where information, commitment or money is requested.
   With only documents or a URL, map the public path directly.
3. **Verify the deployed experience.** Read [checks](references/checks.md).
   Use the map for targeted checks of actual entry pages, links and next steps;
   capture evidence where expectations change or the implementation needs live
   confirmation. Use rendered pages for interactive or visual claims;
   source code and HTTP responses can corroborate but cannot prove those claims.
   Prior reports are leads, not evidence that today's deployment is unchanged.
4. **Explain the consequential gaps.** Separate observed failures, trust or
   clarity problems, policy requirements and uncertainties. For each finding
   explain the visitor consequence and the smallest coherent repair. A local
   mismatch may require aligning the promise and destination, not merely
   changing a label. Report the affected path, not a verdict about the whole
   product. Reuse common observations across supplied network checks.
5. **Check the conclusion.** Review the evidence before delivering: did a guessed URL become a claim of absence, a
   provider name become a false brand alarm, an inaccessible step become a
   failure, or a cosmetic preference become a blocker? Also check the reverse:
   did a 200 response or polished page hide missing substance or a broken CTA?
   Resolve contradictions where safe; otherwise preserve the uncertainty.
6. **Deliver a decision the founder can act on.** Use the
   [report contract](references/report.md): scope-specific conclusion, evidence,
   prioritized repairs and observable recheck conditions. Explain why each
   recommendation matters and link its supporting section in the founder brief.

## Inspection boundary

Browse and read existing authorized evidence only. Do not submit forms, create
accounts/bookings/checkout sessions, send messages, pay or alter the site or
campaigns to complete a check. Inspect a CTA's action before following it if it
could create state; stop at that boundary and name what remains unverified.
Use only public or task-authorized access, and sanitize evidence before saving.

The conclusion covers destination readiness, not targeting, bids, budgets,
campaign/ad-group/ad configuration, event instrumentation or optimization.
It is neither provider approval nor a legal certification or product-demand
assessment. Lack of traffic is not a reason to postpone this check.
