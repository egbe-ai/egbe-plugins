---
name: egbe-os-quiz-funnel
description: Plan, implement and verify an interactive quiz, its answer-dependent results, conversion handoffs and measurement.
metadata:
  egbe-when: "Use when planning, taking over or building a quiz, or inspecting reference funnels for a UX question."
  egbe-visible: "true"
  egbe-title: "Quiz funnels"
  egbe-description: "Build an interactive quiz with personalized results, booking, signup or payment handoffs and reliable measurement."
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


# Quiz Funnel

Plan a quiz, or implement the accepted one in the product's application. This skill owns
the executable specification, quiz runtime, integration and technical checks;
it does not choose whether the product needs a quiz or prescribe its UX method.
To choose between a quiz and another page for visitors, use "Choosing where to
send people" in `egbe-docs/playbooks/market-and-acquisition.md` (without a
workspace, or if an older copy lacks it,
`GET /playbooks/resources/market-and-acquisition.md`).

## Through the Egbe connector

Through the connector alone, you can write the specification, keeping
`quiz.json` in Egbe's artifact store (`egbe-os-quickstart` →
`references/artifact-sync.md` ("Through the Egbe connector")), and change and
publish product code with `egbe-os-git` ("Without a terminal") and
`egbe-os-deploy`.

Through the Egbe connector, compile with `POST /quiz/compile {spec}` (step 2): it
returns the same files `scripts/compile-quiz-spec.py` writes, byte for byte, so
no workspace is needed for compilation. The runtime checks still need a set-up
project workspace: in a persistent project workspace not set up yet, call
`egbe_local_setup`; otherwise tell the founder which step needs it. The runtime
reads the compiler's output, so an uncompiled quiz is not ready to release.

## Start from the task

Reuse the request and accepted project decisions for the audience, questions,
results and intended next action. Resolve only missing or conflicting inputs
needed for the current work; see [inputs](references/inputs.md). Planning,
reference research, local implementation and release are distinct scopes, not
mandatory stages of every request.

When the founder makes a goal yours, write in the saved plan that you own it;
that approves neither the design nor the build. If the plan lists an unfinished
design review before a held build, that review is the next step, unless the
founder asks for something else or explicitly approves the build; do not add one
the plan does not list. Write the questions, answers, results and next action
out in your reply, not only a link, and ask only whether they approve that
design. Ask to lift the build hold once the design is approved, unless the
founder already said that approval lifts it.

A quiz plan also says how its results will change the next action, even when
the founder asks only for questions or defers the build. Before you propose a
quiz, or take over a plan that leaves this open, read "Turn the decision into
work" in the project's `egbe-docs/playbooks/product/business-loop.md` (without a
workspace, `GET /playbooks/resources/product/business-loop.md`). Write out the
fields it lists in your reply as a proposal, a line for each, not only in the
file. By default: evidence basis; visitor access and who checks it;
observations, their window and the action each result leads to; who assesses and
who decides; the next trigger and its first step; holds. Do not leave them as
"later" or to a future document: propose a value, or write `unknown` with the
check and its owner.

Save a new plan once the founder accepts it. If it must be saved sooner, mark it
proposed, and on acceptance update or move that file so no older draft remains.
In an existing plan, mark the values you add as proposed until the founder
accepts them; approving only the design does not. Accepted terms and holds keep
their status. An open design review the plan lists comes first and stays your
only question; an approved design needs no second approval. A plan lifts no hold.

For a focused reference investigation, use the optional
[competitor teardown](references/competitor-teardown.md) and its local
[observation contract](references/walk-mechanics.v2.json). Research is not a
compiler prerequisite and need not be repeated to correct an existing quiz.

## Implement the accepted experience

If a saved plan held this work and the founder has just approved it, first
write that approval, with its date and scope, in the plan: before any quiz file,
install or compile. The plan's other holds stay (`egbe-os-quickstart` →
`resources/EGBE.md`, "Founder decisions and delegation").

1. Write `egbe-docs/product/quizzes/<quiz-slug>/quiz.json` using the
   [specification contract](references/spec-contract.md). Reuse existing project
   context; the specification needs no approval ledger of its own. Check that the bundled
   runtime supports the accepted behavior before choosing it. If it does not,
   explain the mismatch and use the product's implementation path rather than
   silently changing the experience to fit this engine.
2. Compile the specification:

   ```bash
   python3 <skill-root>/scripts/compile-quiz-spec.py \
     --workspace <workspace-root> --quiz-slug <quiz-slug>
   ```

   The compiler writes `QUIZ.md`, `quiz.public.json` and `validation.json`;
   do not edit these outputs by hand. It checks structure, references and
   configured constraints, not whether a claim is true or an experience is good.
   Read diagnostics, especially reachability that could not be verified.

   Without a terminal, such as through the Egbe connector (`egbe_write`), send
   the parsed specification to the same compiler:

   ```bash
   POST $OS_URL/quiz/compile
   {"spec": <contents of quiz.json>, "quiz_slug": "<quiz-slug>"}
   ```

   `quiz_slug` defaults to `spec.quiz_slug`. When ready, `response.data.files`
   maps each output name to its exact text, identical to the script's output,
   and `response.data.report` holds the diagnostics. Write each file unchanged
   into `response.data.folder`. A `422` with `status: not_ready` lists
   `problems`, returns only `validation.json` in `files` and names the page
   files in `delete`: remove those, fix `quiz.json` and compile again. Nothing
   is stored or charged.
3. Bind the runtime to the product's framework following
   [implementation](references/implementation.md). Follow
   [conversion handoffs](references/conversion-handoff.md) for the chosen
   destination and [measurement](references/measurement.md) for event semantics
   and delivery. Keep authentication, checkout and analytics under their existing
   Egbe contracts.
4. Use [verification](references/verification.md) for the changed behavior.
   Local work does not require a commit or deployment. When release is in scope,
   use the product's established release workflow and `egbe-os-deploy`, then
   verify the live route without creating unintended real conversions or
   polluting production analytics.

## Handoff

Keep the quiz folder with the product's source. Return what changed, validation
performed, remaining gaps and the artifact or route the caller can inspect.
Distinguish a local build, a released route and an observed real conversion.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-quiz-funnel/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-quiz-funnel/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `assets/engine/quiz-engine.d.mts`
- `assets/engine/quiz-engine.mjs`
- `assets/engine/quiz-engine.test.mjs`
- `assets/engine/quiz-history.d.mts`
- `assets/engine/quiz-history.mjs`
- `assets/engine/quiz-history.test.mjs`
- `assets/engine/quiz-reference.test.mjs`
- `assets/reference/index.html`
- `assets/reference/quiz-bootstrap.js`
- `assets/reference/quiz-early-actions.mjs`
- `assets/reference/quiz-first-screen.mjs`
- `assets/reference/quiz-page.mjs`
- `assets/reference/quiz.css`
- `scripts/compile-quiz-spec.py`
- `scripts/prepare-research-identity.py`
