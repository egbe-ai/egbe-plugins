---
name: egbe-os-git
description: Create an Egbe repository, push local code or commit files without a terminal, and read code back.
metadata:
  egbe-when: "Use when code needs versioning or a repository for publication."
  egbe-visible: "true"
  egbe-title: "Code repositories"
  egbe-description: "Create an Egbe-hosted repository to store, version and publish your app's code."
  egbe-category: "Development & hosting"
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


# Git

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Native Git can push, fetch and clone through `https://egbe.dev/git/http/<repo>.git`
using `Authorization: Bearer $OS_API_KEY` with the `git` scope. OS resolves your
account's Forgejo owner and credential internally. The remote contains no secret;
no Forgejo token export or credential helper is required for this transport.
Git and Forgejo handle commits, history, branch protection and push conflicts.

## Start from your local project

A local branch such as `master`, uncommitted changes, a missing remote or absent
Vercel/Netlify files are normal setup, not evidence Egbe deployment is blocked.
Within the founder's existing publishing/deployment authorization:

1. Inspect `git status`, the current branch and remote names with `git remote`. Preserve existing
   history and remotes. Do not print remote URLs or Git config: older remotes may
   contain credentials. Initialize Git only if absent. Read `/deploy/skill` for the
   Dockerfile/build requirements; configure `.gitignore` and `.dockerignore` before
   staging so `.env.local`, credentials, dependencies and build output stay private.
2. List repositories with `GET /git/repos`; reuse the intended repository or create
   an empty private one with `POST /git/repos`. Paginate with `page` and `limit`
   (1–50, default 50) until a page has fewer than `limit` items; match the exact
   `owner`/`name` or `full_name`, not a substring. Check HTTP success before proceeding.
   Both operations return clean metadata and `os_http_url`. This URL is available
   for the authenticated account’s own namespace; it is null for collaborator-owned
   repositories, whose issues remain accessible according to repository permissions.
   Do not substitute a same-named repository from another owner.
   For an entry with a non-null `os_http_url`, resolve the Git remote URL as
   `<saved OS_URL>/git/http/<repository-name>.git` using the `OS_URL` from this
   workspace's `.env.local`, trimming any trailing slash, and the selected
   entry's exact `name`. The response may advertise a different public host.
   The Git helper requires the saved OS origin for the remote.
   Reuse the current branch's upstream remote when it tracks the intended branch
   of that repository and both effective URL lists contain exactly the resolved
   URL. For example, an existing `origin` connected to this OS repository can
   stay in use. Otherwise configure the dedicated `egbe` remote, preserving
   `origin` and any unrelated upstream. Verify both effective URL lists when
   using either path. Capture `git remote get-url` output privately.
3. Check the author and committer identities from the project folder with
   `python3 "<skill-root>/scripts/check-identity.py"`, where `<skill-root>` is the
   installed folder that contains this skill's `scripts/`. `not set` is a normal
   answer in a new repository. For a missing name or email, choose one approved for
   this project, save it with `git config --local user.name` / `user.email` and
   repeat the check. Preserve existing identities. These are commit metadata,
   never API credentials.
4. Review and commit the intended files, then push `HEAD` to the explicit
   intended branch through the selected OS HTTP remote. Add `-u` only when
   setting an intended upstream on a branch that has none. Use the exact full
   pushed SHA from `git rev-parse HEAD` as the `ref` in `POST /deploy`.
5. Verify deployment status, deployed revision and public URL per `/deploy/skill`.

```bash
# The helper loads OS_URL and OS_API_KEY from the project's .env.local (quickstart).
# List first; create only if the intended repository is absent.
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/git/repos" -fsS
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/git/repos" -fsS -X POST  \
 -H 'Content-Type: application/json' \
 -d '{"name":"my-app","private":true}'
# No Forgejo credentials or direct transport addresses are returned.

# Resolve the connected Git URL as above. Reuse it for each fresh shell call.
REMOTE="<saved OS_URL>/git/http/<repository-name>.git"
# For the dedicated fallback only, replace the local fetch and push targets.
# A legacy pushurl can override the fetch URL.
git config --local --replace-all remote.egbe.url "$REMOTE"
git config --local --replace-all remote.egbe.pushurl "$REMOTE"
git config --local --replace-all remote.egbe.fetch '+refs/heads/*:refs/remotes/egbe/*'
python3 "<skill-root>/scripts/check-identity.py"
# Review git status/diff, stage intended source files, and commit before pushing.
```

```bash
REMOTE="<saved OS_URL>/git/http/<repository-name>.git"
GIT_REMOTE="<verified remote name>"
GIT_BRANCH="<intended branch>"
# Check effective destinations in this shell, including Git URL rewrites.
if ! cmp -s <(git remote get-url --all "$GIT_REMOTE" 2>/dev/null) <(printf '%s\n' "$REMOTE") ||
   ! cmp -s <(git remote get-url --push --all "$GIT_REMOTE" 2>/dev/null) <(printf '%s\n' "$REMOTE"); then
  printf '%s\n' 'The selected Git remote does not resolve to one Egbe URL for both fetch and push.' >&2
  exit 1
fi
```

After the destination checks pass, push in the same shell:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-git "$REMOTE" push "$GIT_REMOTE" "HEAD:refs/heads/$GIT_BRANCH"
git rev-parse HEAD
```

The URL after `--egbe-git` only selects where the key is sent. Git pushes to the
remote named after `push`, so name the verified one; `origin` may not exist.

`--egbe-git <URL> <git arguments>` loads `OS_URL` and `OS_API_KEY` from
`.env.local` like `--egbe-request`, accepts only a URL under `OS_URL`'s
`/git/http/`, and passes each header to Git with
`--config-env="http.<URL>.extraHeader=<variable>"`: the bearer token plus the
same connection headers as Egbe requests, so Dashboard keeps showing this agent.
Without `OS_AGENT_NAME` or its saved connection ID it prints one `egbe-git:` notice
and Git still runs as an unidentified connection; a saved ID or nickname that is
invalid is refused with exit 2, as for `--egbe-request`. Git's exit code is kept. Do not
send Egbe Git requests with only an `Authorization` header: they replace the
agent shown in Dashboard with an unnamed connection.

For an existing project with a legacy Forgejo origin, select the same repository
from the paginated list and set the dedicated `egbe` remote using the saved OS
origin as above.
Keep `origin` unchanged; use `egbe` explicitly for push/fetch. Never expose a legacy
URL while comparing remotes, and do not rotate keys or recreate the repository.
Preserve the current branch name. For an intentional differently named remote
branch, use its approved name in the explicit ref above. On a rejected push,
fetch the exact intended `refs/heads/<branch>` from the same verified remote
and inspect `FETCH_HEAD` or publish a new branch. After a timeout or disconnect,
read back that exact remote ref before deciding whether to retry.

## Clone or fetch

Use the connected Git URL resolved above. Run every authenticated Git call
through the same helper from the workspace root:

```bash
REMOTE="<saved OS_URL>/git/http/<repository-name>.git"
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-git "$REMOTE" clone "$REMOTE"
```

In an existing checkout, set `REMOTE`, `GIT_REMOTE` and `GIT_BRANCH` and run the
destination checks from [Start from your local project](#start-from-your-local-project).
Then fetch the intended branch in that same shell and inspect `FETCH_HEAD`:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-git "$REMOTE" fetch "$GIT_REMOTE" "refs/heads/$GIT_BRANCH"
```

This requires Git with `--config-env` support (2.31+). Git smart HTTP uses raw
protocol responses, while repository management APIs use the normal OS envelope.
The adapter supports discovery, upload-pack and receive-pack only; Git LFS and
dumb HTTP are outside this transport. OS keys are valid here, not as direct
Forgejo passwords.

## One OS contract

Repository management, issues and comments use the same OS API and authentication
in REST and MCP. `GET /git/credentials` returns 410 and no credentials. Refresh
this skill and use the OS operations; do not request a Forgejo token, construct
a direct Forgejo URL or send the OS key to Forgejo. Internal credentials stay on
the server. Existing repositories and saved remotes are not deleted or revoked.

If a shell network policy blocks OS, follow quickstart’s environment recovery for
`egbe.dev` (or the configured OS host), or commit through the API below.
Direct Forgejo access is not required and is not the recovery path. MCP cannot
carry Git smart HTTP bytes, but it carries every repository, issue and commit
operation in this skill.

Escalate the actual redacted authorization/provisioning/network/build error,
not missing configuration. When the OS key cannot reach a Git process, commit
through the API below instead of reporting publication as blocked.

## Without a terminal: commit through the Egbe connector

Use this when the agent has no shell or Git, or its shell cannot reach Egbe (for
example a chat in claude.ai, Cowork or ChatGPT). Every step is a JSON request,
so it works through `egbe_read`/`egbe_write`; nothing contains `.git`. A
workspace with Git can keep using the push flow above.

1. Pick the repository from `GET /git/repos` (one with a non-null `os_http_url`,
   your own namespace) or create it with `POST /git/repos`.
2. Read what is there. `GET /git/repos/<owner>/<repo>/tree` with `ref` (default:
   the default branch) returns `commit`, the branch head's full SHA, and
   `entries` (`path`, `type`, `mode`, `size`, `sha`); request `page=<next_page>`
   until `next_page` is null. A repository without commits answers 404 with
   `data.empty: true`: its base is `""`. Read a file with
   `GET /git/repos/<owner>/<repo>/file` and `path`, `ref=<commit>`: `content` is
   UTF-8 text or, with `encoding: "base64"`, binary. Repeat with
   `offset=<next_offset>` until `next_offset` is null. Files over 10 MB are not
   readable here. There is no `contents`, `raw` or `blob` path, and `<owner>` is
   always required: take it from `GET /git/repos`.
3. Commit. A small change is one request:

   ```json
   POST /git/repos/<owner>/<repo>/commits
   {"base": "<commit>", "message": "Add pricing page",
    "files": [{"path": "src/pricing.html", "content": "<h1>Pricing</h1>\n"}],
    "delete": ["src/old.html"]}
   ```

   For more files, send the same request without `message` to open a session
   (response `session_id`), add batches with
   `POST /git/commit-sessions/<session_id>/files` (`files`, `delete`), then
   `POST /git/commit-sessions/<session_id>/commit` with `{"message": "..."}`.
   Nothing reaches the branch until that call, which makes one commit.
   - `base` is required: the branch head SHA you read, or `""` for an empty
     repository or a new branch. `branch` defaults to the repository's default
     branch. With `"base": ""` and `from_branch`, a new branch starts from that
     branch's head.
   - `encoding` is `utf-8` (default) or `base64` for images, fonts and other
     binary files. `executable: true` marks scripts; an existing file keeps its
     mode otherwise. `delete` removes files or whole folders of the base.
   - Paths are relative and `/`-separated, without `..` or `.git`. Send source
     files only: never `.env*` with real values, `node_modules/` or build output.
   - Keep each request under 700,000 bytes (base64 grows content by a third; aim
     for about 450 KB of file content per batch). For a larger file, send its
     first part, then the rest in later batches with `"append": true` on the same
     path. A later batch replaces a path staged earlier.
   - Optional `author: {"name", "email"}` on the commit uses an identity approved
     for this project; the default is Egbe OS.
   - A template or other file bundled with an Egbe skill is copied on the server
     instead of sent: give the entry `from_skill` in place of `content`, such as
     `{"path": "src/quiz/quiz-engine.mjs", "from_skill": {"skill": "egbe-os-quiz-funnel",
     "path": "assets/engine/quiz-engine.mjs"}}`. A `from_skill.path` ending in `/`
     copies every file of that skill folder into the folder `path` names (`""`
     for the repository root), each counting as one batch entry. The connector's
     `egbe_skill` with `resource: ""` (or a folder ending in `/`) lists a skill's
     files with their size and SHA-256; copies are byte-exact, keep a script's
     executable mode and count toward the same limits.
   - Product Build's shipped application and account foundations install into a
     session with `POST /git/commit-sessions/<session_id>/scaffold`; see its
     `references/foundations.md`.
4. The result's `sha` is the full commit SHA: pass it as `ref` to `POST /deploy`
   (see `/deploy/skill`). `changed: false` means the files matched the base and
   no commit was made.

Limits: 10 MB per file, 50 MB and 2,000 paths per commit, 500 entries per batch,
3 open sessions per business. A session expires 30 minutes after its last request
(2 hours at most); `GET /git/commit-sessions/<session_id>` shows its state, staged
paths and result, and `DELETE` discards it.

A failed commit call names its cause in `data.reason`, with `data.retryable`
saying whether repeating the same request later can succeed. Act on the reason,
not the HTTP status (a 403 with `data.reason` is a Git refusal, not a missing key
scope). Unless the reason says otherwise, nothing was written; a session's commit
call leaves the session open (discard it with `DELETE` if you will not retry it),
and a refused one-shot request keeps no session, so send it again in full.

- `moved` (409, `data.head` differs from your `base`): the branch moved. Read
  the changed files at `data.head`, reapply your edits where needed, then repeat
  the commit call with `"base": "<data.head>"`: the staged files replace those
  paths at that head. Egbe never force-pushes.
- `source_moved` (409, retryable): the `from_branch` you started a new branch
  from moved while committing. Repeat the same commit call; nothing was written.
- `protected_branch` (403): the branch is protected. Do not retry or work
  around it; ask the founder to allow the push or name another branch, then
  commit there with `"base": ""` and `from_branch`.
- `permission_denied` (403): the Git server denied Egbe access. Do not retry;
  contact Egbe support.
- `too_large` (422): the push was too large. Commit the change in smaller parts.
- `rejected` (409, `data.head` equals your base): a server hook or ref check
  declined the update. Read the branch head, retry once with it as base, and ask
  the founder if it is refused again.
- `unreachable` (502) or `git_unavailable` (503): the Git server or Egbe's Git
  could not be reached. Retry later. When the response has no `data.head`, the
  push outcome may be unknown: read the tree and check whether your change is
  already there before committing again. Contact Egbe support if it persists.
- `timeout` (504): the outcome is unknown. Repeat the same session's commit
  call: a finished session returns its commit again with `replayed: true`. For a
  one-shot request, read the tree first; if its `commit` differs from your base,
  check whether your change is already there before committing again.
- `refused` (502): an unrecognized refusal. Retry once later, then contact Egbe
  support with the time and repository.
- `internal` (500) or `configuration` (502): an Egbe-side fault. Do not retry;
  contact Egbe support with the time and repository.

## Product backlog

To read or update issues in this project's repository, follow
[Repository issues](references/issues.md). It uses the same OS connection; no direct Forgejo access is needed.

## Scripts and templates from Egbe

This skill's scripts and code templates are not bundled with the Egbe plugin
from Claude's directory. They need a persistent project folder set up for Egbe;
without one, tell the founder that the step needs it and continue with the rest
of the work.

In a set-up project folder, before a step that runs or copies one of them, get
this skill's whole bundle into `.egbe/skills/egbe-os-git/` as
`egbe_workspace_files(group="scripts")` describes: write that group's files,
which include Egbe's request helper, then download this skill's listed archive,
check its SHA-256 and extract it. Never download single files: scripts import
their sibling files and some use other skills' bundles, which come the same way.
When the `scripts` release changes, refresh the bundles already there.

Wherever this skill names a file by its path in the skill (for example `scripts/...`
or `assets/...`), use `.egbe/skills/egbe-os-git/<file>`; where it writes `<skills-directory>`, use
`.egbe/skills`. Run scripts from the project root with
`OS_AGENT_NAME="<your agent name>"` set inline. Where this skill says a script needs
`OS_URL` or `OS_API_KEY` in its environment, start it as
`python3 .egbe/skills/egbe-os-quickstart/scripts/egbe-curl.py --egbe-run <command>`, which loads `.env.local` without
executing it. Keep `.egbe/skills/` out of Git.

Files in the bundle that this plugin leaves out:

- `scripts/check-identity.py`
