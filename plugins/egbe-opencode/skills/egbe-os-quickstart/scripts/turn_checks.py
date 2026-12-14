#!/usr/bin/env python3
"""Record this workspace's checks and list the ones still failing before a turn ends.

    python3 turn_checks.py run [--name <label>] -- <command> [arguments...]
    python3 turn_checks.py probe [--name <label>] [--wait <seconds>] <local URL>
    python3 turn_checks.py setup-start
    python3 turn_checks.py status
    python3 turn_checks.py resolve <check> <reason>
    python3 turn_checks.py clear [--reported]

`run` executes a test, build, install, Git or deploy-status command unchanged
(its output and exit status pass through) and records the result. Every traced
`egbe-curl.py` request is recorded the same way without `run`, keyed by its
method and path, unless EGBE_TURN_CHECKS_SKIP=1 is set: a bundled skill script
sets it for its own requests, because it handles expected statuses itself and
its own exit status is the check. A check is identified by its label, or by its
command; its latest result counts, so re-running a fixed check clears it.

`probe` checks a local server the agent started (a dev server, preview or local
API) and records the answer as a check, keyed by the URL unless labelled. It
sends GET to a loopback http(s) URL (localhost, 127.x or [::1]) without a proxy
and keeps retrying a refused or timed-out connection for up to --wait seconds
(default 30, at most 120) while the server starts; a local certificate is not
verified. It passes on a 2xx or 3xx answer; a 4xx or 5xx answer, an answer that
is not HTTP, or no answer in time exits 1 and stays OPEN until a later probe of
the same check passes. A connection the sandbox refuses is listed as DENIED. Use it instead of an inline `curl`,
`node -e` or interactive probe, whose failure the ledger never sees. Start the
long-running server itself in the background with its output saved to a log,
not through `run`, which would keep it PENDING while it serves.

`status` prints every recorded check and exits 1 while any is still failing,
naming each open one with its command and exit status. Run it before the final
reply: fix and re-run each open check, or report it to the founder as open.
A check whose diagnostics show a possible permission denial is listed as
DENIED by `status` and by the pending-check reminders, including Codex Stop:
confirm the harness refused the operation and ask the founder to approve that
exact operation before retrying, or report it as open. For each DENIED check
`status` prints a NEXT STEP line with the exact approval request for the final
reply, because a catalog-only install has no Stop hook to hold the turn open.
Detection reads the command's diagnostics only when stderr is captured (not a
terminal); a denial printed to a terminal is listed as an ordinary OPEN check.
`run` records a check as PENDING when it starts, so an operation whose
interactive session timed out (`write_stdin` TimeoutError) or was closed before
it finished stays open: verify its outcome with one bounded read of its status,
receipt or saved log in a fresh tool call. Resolve it only when that read shows
success; a failure stays open until it is fixed and re-run or reported.
Commands inside the wrapped one do not list it while it runs.
`resolve` closes a check whose failure was the expected answer (for example a
404 that confirms a record is absent), keeping the reason. Run `clear` after
`status` at the end of the turn. It preserves open checks unless you explicitly
acknowledge that you reported them with `clear --reported`.

The request and command wrappers surface pending checks automatically. Trusted
Egbe hooks also check recorded work at Codex Stop and the setup handoff at Claude
Code Stop.

`setup-start` records a handoff before setup can fail, including local-only setup.
The trusted Claude hook also records one at `egbe_local_setup`. A direct
`POST /me/setup-complete` is still recorded by the request helper. Close the
handoff with `turn_checks.py resolve setup-handoff <the concrete next step>` once
the draft covers verified setup state, open items, the grounded goal or focused
goal question, and the next step with its deliverable.

The ledger lives outside the project (in a per-user directory under the system
temporary directory, one file per workspace) unless EGBE_TURN_CHECKS names a
file. The workspace is the nearest directory holding `.env.local` (where
egbe-curl.py reads its settings), else the Git top level, else the current one,
so checks run from a subdirectory reach the same ledger. Commands
are stored with URL query strings, Authorization values and `key=`/`token=`
values removed. Recording never changes the recorded command's exit status.
"""
import errno
import hashlib
import http.client
import json
import os
import re
import selectors
import ssl
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

LEDGER_ENV = "EGBE_TURN_CHECKS"
SKIP_ENV = "EGBE_TURN_CHECKS_SKIP"
RUNNING_ENV = "EGBE_TURN_CHECKS_RUNNING"
CLAUDE_SESSION_ENV = "CLAUDE_CODE_SESSION_ID"
MAX_COMMAND = 300
MAX_LEDGER_BYTES = 1024 * 1024
MAX_STOP_INPUT = 4 * 1024 * 1024
MAX_LISTED_CHECKS = 8
USAGE = ("usage: turn_checks.py run [--name <label>] -- <command> [arguments...] | "
         "probe [--name <label>] [--wait <seconds>] <local URL> | setup-start | status | "
         "resolve <check> <reason> | clear [--reported]\n"
         "Run each Egbe request or verification script in its own shell tool call.")
SECRET_VALUE = re.compile(
    r"(?i)((?:authorization|x-api-key|cookie)\s*:\s*)[^'\"\n]+"
    r"|((?:api[_-]?key|token|secret|password|signature|sig)=)[^\s&'\"]+"
    r"|(\bBearer\s+)\S+"
)
URL_QUERY = re.compile(r"(https?://[^\s?#'\"]+)[?#][^\s'\"]*")
PERMISSION_DENIAL = re.compile(
    rb"\b(?:operation not permitted|permission denied|read-only file system|eperm|eacces|erofs)(?=\W)", re.I)
DENIAL_MARKER = "Possible environment permission denial."
PERMISSION_RECOVERY = (DENIAL_MARKER + " If the harness refused the operation, "
                       "report the check to the founder as open with its command and exit status, and "
                       "ask the founder to approve that exact operation before retrying. "
                       "Do not switch to another route for the denied operation.")
DENIED_REMINDER = ("Each check marked as a possible permission denial is still open: confirm the harness refused "
                   "it, then ask the founder to approve that exact operation, including running it outside the "
                   "sandbox if that is what was refused, and re-run it only after approval. Until it passes, "
                   "report it to the founder as open with its command and exit status. "
                   "Do not switch to another route for the denied operation.")
DENIED_NEXT_STEP_POINTER = ("`turn_checks.py status` prints the request to put in your final reply as NEXT STEP "
                            "for each DENIED check.")
SAME_BLOCKER = ("In a scheduled routine run, a blocker the founder was already told about follows "
                "product-routines' Same blocker again rule instead of a repeated request.")
PENDING_MARKER = "Started without a recorded result."
PENDING_DETAIL = PENDING_MARKER + " It is still running, or its session ended before it finished."
PENDING_REMINDER = ("Each PENDING check started but recorded no result: it may still be running in another "
                    "session, or its interactive session timed out (write_stdin TimeoutError) or closed first. "
                    "Do not reattach to a timed-out session, wait on it again or resubmit the operation because of "
                    "the timeout. In a fresh tool call, make one bounded read of its status, receipt or saved log. "
                    "If that read shows it succeeded, close the check with "
                    "`turn_checks.py resolve <check> <verified outcome>`. If it failed, keep it open: fix the cause "
                    "and re-run it with `turn_checks.py run`, or report it to the founder as open with what the "
                    "read showed. Re-run a test or build only after a read shows the first run ended. Until its "
                    "outcome is verified, report it to the founder as pending, not done.")
STDERR_FORWARDER = "/bin/cat"
PROBE_PREFIX = "probe GET "
PROBE_WAIT = 30
PROBE_MAX_WAIT = 120
PROBE_RECOVERY = ("The local server did not pass this probe. Read its saved log or process status, fix the cause "
                  "(start or restart the server, correct the port or route), then re-run the same "
                  "`turn_checks.py probe`; only a passing probe closes it. Until then report it to the founder as "
                  "open, not as working.")


def ledger_path(directory=None):
    """The ledger file for the workspace at directory (the current one by default)."""
    configured = os.environ.get(LEDGER_ENV)
    if configured:
        return configured
    workspace = workspace_root(directory or os.getcwd())
    digest = hashlib.sha256(workspace.encode()).hexdigest()[:16]
    return os.path.join(ledger_directory(), digest + ".jsonl")


def ledger_directory():
    owner = getattr(os, "getuid", lambda: "user")()
    return os.path.join(tempfile.gettempdir(), f"egbe-turn-checks-{owner}")


def claude_setup_path(session):
    """The Claude prompt's setup marker is separate from the workspace ledger."""
    if not isinstance(session, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", session):
        return None
    digest = hashlib.sha256(session.encode()).hexdigest()[:32]
    return os.path.join(ledger_directory(), f"claude-setup-{digest}.jsonl")


def workspace_root(directory):
    """The nearest ancestor holding `.env.local`, else the Git top level, else directory itself."""
    start = os.path.realpath(directory)
    git_root = None
    current = start
    while True:
        if os.path.isfile(os.path.join(current, ".env.local")):
            return current
        if git_root is None and os.path.exists(os.path.join(current, ".git")):
            git_root = current
        parent = os.path.dirname(current)
        if parent == current:
            return git_root or start
        current = parent


def redact(text):
    """text with credentials and URL query strings removed, shortened for display."""
    text = URL_QUERY.sub(lambda match: match[1] + "?…", text)
    text = SECRET_VALUE.sub(lambda match: (match[1] or match[2] or match[3]) + "…", text)
    return text if len(text) <= MAX_COMMAND else text[:MAX_COMMAND - 1] + "…"


def record(key, command, code, detail=None, path=None):
    """Append one check result; a ledger that cannot be written is skipped silently."""
    path = path or ledger_path()
    entry = {"key": redact(key), "command": redact(command), "exit": int(code), "at": round(time.time())}
    if detail:
        entry["detail"] = redact(detail)
    try:
        directory = os.path.dirname(path)
        os.makedirs(directory, mode=0o700, exist_ok=True)
        if not os.environ.get(LEDGER_ENV) and not private_directory(directory):
            return False
        with open(path, "a+b") as stream:
            data = (json.dumps(entry) + "\n").encode("utf-8")
            if stream.seek(0, os.SEEK_END):
                stream.seek(-1, os.SEEK_END)
                if stream.read(1) != b"\n":
                    data = b"\n" + data
            stream.write(data)
        return True
    except OSError:
        return False


SETUP_HANDOFF = "setup-handoff"
SETUP_HANDOFF_DUE = ("owed: give verified setup state and open items. State the grounded goal or ask one goal "
                     "question and say what you will prepare. Give a concrete next step and deliverable. If access "
                     "blocks setup, give the recovery step. Resolve setup-handoff with that step before sending")
CLAUDE_LOCAL_SETUP_TOOLS = ("mcp__egbe__egbe_local_setup", "mcp__plugin_egbe_egbe__egbe_local_setup")


def open_setup_handoff(path=None):
    """Record the setup handoff as still owed: the reply that ends setup has not been given yet."""
    path = path or claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))
    return record(SETUP_HANDOFF, SETUP_HANDOFF, 1, SETUP_HANDOFF_DUE, path)


def skipped():
    """Whether the caller opted out of recording (a skill script making its own requests)."""
    return os.environ.get(SKIP_ENV) == "1"


def private_directory(directory):
    """Whether directory is a real directory owned by this user and closed to others."""
    try:
        info = os.lstat(directory)
    except OSError:
        return False
    owned = not hasattr(os, "getuid") or info.st_uid == os.getuid()
    return stat.S_ISDIR(info.st_mode) and owned and not info.st_mode & 0o077


def latest(path=None, strict=False):
    """The current result of each check, ordered by when its latest result arrived."""
    try:
        with open(path or ledger_path(), encoding="utf-8", errors="strict" if strict else "replace") as stream:
            return latest_entries(stream, strict=strict)
    except FileNotFoundError:
        return []


def local_checks(path=None, strict=False):
    entries = without_running_parents(latest(path, strict=strict))
    if path is None and (setup := claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))):
        entries.extend(latest(setup, strict=strict))
    return entries


def latest_entries(lines, strict=False):
    results = {}
    for line in lines:
        try:
            entry = json.loads(line)
            key = entry["key"]
            if not isinstance(key, str) or not isinstance(entry["command"], str):
                raise ValueError("invalid turn-check entry")
            entry["exit"] = int(entry["exit"])
        except (ValueError, KeyError, TypeError, OverflowError, RecursionError):
            if strict:
                raise ValueError("invalid turn-check entry") from None
            continue
        results.pop(key, None)
        results[key] = entry
    return list(results.values())


def is_denied(entry):
    """Whether a still-failing check was recorded with the permission-denial recovery note."""
    return bool(entry["exit"]) and str(entry.get("detail", "")).startswith(DENIAL_MARKER)


def is_pending(entry):
    """Whether a wrapped command started but never recorded its result."""
    return bool(entry["exit"]) and str(entry.get("detail", "")).startswith(PENDING_MARKER)


def is_probe(entry):
    """Whether the check is a `probe` of a local server."""
    return entry["command"].startswith(PROBE_PREFIX)


def exit_text(entry):
    return "no result yet" if is_pending(entry) else f"exit {entry['exit']}"


def running_parents():
    """Keys of the wrapped commands this process runs inside, which are still in progress, not pending."""
    try:
        keys = json.loads(os.environ.get(RUNNING_ENV) or "[]")
    except ValueError:
        return []
    return [key for key in keys if isinstance(key, str)] if isinstance(keys, list) else []


def without_running_parents(entries):
    parents = set(running_parents())
    return [entry for entry in entries if not (entry["key"] in parents and is_pending(entry))]


def check_label(entry):
    """A named check's label, else its command."""
    return repr(entry["key"]) if entry["key"] != entry["command"] else entry["command"]


def describe(entry):
    detail = f" ({entry['detail']})" if entry.get("detail") else ""
    label = f"{check_label(entry)}: " if entry["key"] != entry["command"] else ""
    return f"{label}{entry['command']} -> {exit_text(entry)}{detail}"


def pending(path):
    """Read an automatic check's private, bounded ledger without following the file."""
    directory = os.path.dirname(os.path.abspath(path))
    if not os.path.lexists(directory):
        return []
    if not private_directory(directory):
        raise ValueError("untrusted turn-check directory")
    try:
        expected = os.lstat(path)
        if not stat.S_ISREG(expected.st_mode):
            raise ValueError("invalid turn-check file")
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags)
    except FileNotFoundError:
        return []
    with os.fdopen(descriptor, "rb") as stream:
        if not os.path.samestat(expected, os.fstat(stream.fileno())):
            raise ValueError("invalid turn-check file")
        data = stream.read(MAX_LEDGER_BYTES + 1)
        if len(data) > MAX_LEDGER_BYTES:
            raise ValueError("turn-check ledger exceeds size limit")
    entries = latest_entries(data.decode("utf-8").splitlines(), strict=True)
    return [entry for entry in without_running_parents(entries) if entry["exit"]]


def pending_reminder(path=None):
    try:
        failing = pending(path or ledger_path())
        if path is None and (setup := claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))):
            failing.extend(pending(setup))
    except (OSError, ValueError):
        return ("Egbe could not verify the local check ledger. Run `turn_checks.py status` "
                "before reporting completion. Report any verification still missing.")
    if not failing:
        return ""
    # Report types and positions only. The ledger may contain secrets in shell
    # arguments or arbitrary text in labels; leave both for explicit inspection.
    checks = []
    for number, entry in enumerate(failing[:MAX_LISTED_CHECKS], start=1):
        kind = "setup-handoff" if entry["key"] == SETUP_HANDOFF else (
            "Egbe request" if entry["key"].startswith("egbe-curl ") else
            "local server probe" if is_probe(entry) else "recorded command")
        if is_denied(entry):
            kind = f"DENIED {kind}, possible permission denial"
        elif is_pending(entry):
            kind = f"PENDING {kind}, started without a recorded result"
        checks.append(f"{number}. {kind} ({exit_text(entry)})")
    if len(failing) > MAX_LISTED_CHECKS:
        checks.append(f"… {len(failing) - MAX_LISTED_CHECKS} more open checks")
    instructions = (
        "Run `turn_checks.py status` to identify the OPEN, DENIED and PENDING checks in this order. "
        "Re-run the OPEN checks relevant to this task, resolve an expected outcome with "
        "`turn_checks.py resolve <check> <reason>`, or report what remains open to the founder. "
        "Base completion claims on verified results."
    )
    if any(is_denied(entry) for entry in failing):
        instructions += " " + DENIED_REMINDER + " " + DENIED_NEXT_STEP_POINTER
    if any(is_pending(entry) for entry in failing):
        instructions += " " + PENDING_REMINDER
    if any(entry["key"] == SETUP_HANDOFF for entry in failing):
        instructions += f" Setup-handoff is {SETUP_HANDOFF_DUE}."
    return f"Egbe has {len(failing)} open check(s) in this workspace.\n" + "\n".join(checks) + "\n" + instructions


def read_hook_event():
    try:
        event = json.loads(sys.stdin.buffer.read(MAX_STOP_INPUT))
    except (ValueError, OSError, RecursionError):
        return {}
    return event if isinstance(event, dict) else {}


def codex_stop():
    """Codex invokes this through the installed marketplace package."""
    event = read_hook_event()
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active"):
        return 0
    directory = event.get("cwd")
    if not isinstance(directory, str) or "\0" in directory or not os.path.isabs(directory):
        return 0
    reminder = pending_reminder(ledger_path(directory))
    if reminder:
        print(json.dumps({"decision": "block", "reason": reminder}))
    return 0


def claude_hook():
    """Arm, check or expire only the local handoff for this native Claude session."""
    event = read_hook_event()
    path = claude_setup_path(event.get("session_id"))
    if path is None or event.get("agent_id"):
        return 0
    name = event.get("hook_event_name")
    if name in ("UserPromptSubmit", "SessionEnd"):
        try:
            if private_directory(os.path.dirname(path)):
                os.unlink(path)
        except OSError:
            pass
    elif name == "PreToolUse" and event.get("tool_name") in CLAUDE_LOCAL_SETUP_TOOLS:
        open_setup_handoff(path)
    elif name == "Stop" and not event.get("stop_hook_active"):
        try:
            handoff_open = any(entry["key"] == SETUP_HANDOFF for entry in pending(path))
        except (OSError, ValueError):
            return 0
        if handoff_open:
            print(json.dumps({"decision": "block", "reason": f"Egbe setup-handoff is {SETUP_HANDOFF_DUE}. "
                              "Run `turn_checks.py status` for local checks and include any failed connector calls. "
                              "Keep the reminder and its resolution out of the founder-facing reply. "
                              "Closing the local handoff requires no remote setup write."}))
    return 0


def denied_next_step(entry):
    """The approval request for one DENIED check, so the final reply cannot leave it implicit."""
    shown = " ".join(entry["command"].split())
    label = " ".join(check_label(entry).split())
    return (f"NEXT STEP for DENIED check {label} ({exit_text(entry)}): if the harness refused it, "
            f"in your final reply, ask the founder: \"This step failed with a permission denial "
            f"({exit_text(entry)}): `{shown}`. If my environment blocked it, may I run this operation with your "
            "approval, outside the sandbox if that is what blocked it? Until then it stays open.\" "
            "The quoted command is the recorded form, without shell quoting and with credentials, query strings "
            "and long tails removed; re-run the original only after the founder approves. If something else "
            "refused it, such as a missing SSH key or file ownership, fix it or report it as open instead. "
            f"{SAME_BLOCKER}")


def status(path=None, out=sys.stdout):
    """Print the recorded checks; 1 while any is still failing, else 0."""
    try:
        entries = local_checks(path, strict=True)
    except (OSError, ValueError):
        print("turn-checks: could not read the ledger safely. Recorded checks are unverified. "
              "Report the missing verification before using `clear --reported` to reset a damaged ledger.", file=out)
        return 1
    if not entries:
        print("turn-checks: no checks recorded in this workspace. A check you did not run is unverified, "
              "not passed.", file=out)
        return 0
    failing = [entry for entry in entries if entry["exit"] != 0]
    for entry in entries:
        state = ("DENIED  " if is_denied(entry) else "PENDING " if is_pending(entry)
                 else "OPEN    " if entry["exit"] != 0 else "passed  ")
        print(state + describe(entry), file=out)
    if not failing:
        print(f"turn-checks: all {len(entries)} recorded checks passed on their latest run.", file=out)
        return 0
    print(f"turn-checks: {len(failing)} of {len(entries)} checks still fail. Before ending the turn, fix the "
          "cause of each OPEN check and re-run it, or report it to the founder as open with the command, exit status and "
          "your next step. Do not describe the work as done, working or verified while one fails. "
          "A failure that was the expected answer can be closed with `turn_checks.py resolve <check> <reason>`. "
          "At the end of the turn, use `turn_checks.py clear --reported` only after reporting any "
          "remaining open checks.", file=out)
    if blocked := [entry for entry in failing if is_denied(entry)]:
        print(f"turn-checks: {len(blocked)} DENIED check(s) above. {DENIED_REMINDER}", file=out)
        for entry in blocked:
            print(denied_next_step(entry), file=out)
    if any(is_probe(entry) and not is_pending(entry) and not is_denied(entry) for entry in failing):
        print(f"turn-checks: OPEN local server probe above. {PROBE_RECOVERY}", file=out)
    if unfinished := sum(1 for entry in failing if is_pending(entry)):
        print(f"turn-checks: {unfinished} PENDING check(s) above. {PENDING_REMINDER}", file=out)
    return 1


def run_command(arguments):
    """Forward diagnostic stderr and return the exit code and whether a denial appeared."""
    # Keep interactive terminal behavior and use inherited streams on hosts
    # where selectors cannot monitor subprocess pipes.
    if (os.name != "posix" or not hasattr(sys.stderr, "buffer") or sys.stderr.isatty()
            or not os.access(STDERR_FORWARDER, os.X_OK)):
        return subprocess.run(arguments).returncode, False
    try:
        selector = selectors.DefaultSelector()
    except OSError:
        return subprocess.run(arguments).returncode, False

    trailing = b""
    denied = False
    drain_deadline = None
    can_handoff = True
    with selector, subprocess.Popen(arguments, stderr=subprocess.PIPE) as process:
        selector.register(process.stderr, selectors.EVENT_READ)
        while True:
            if can_handoff and drain_deadline is None and process.poll() is not None:
                drain_deadline = time.monotonic() + 0.1
            ready = selector.select(timeout=0.1)
            if drain_deadline is not None and (not ready or time.monotonic() >= drain_deadline):
                # Hand off the open pipe before closing our reader so an
                # inherited writer can still reach the original stderr.
                try:
                    subprocess.Popen([STDERR_FORWARDER, "-u"], stdin=process.stderr, stdout=sys.stderr,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
                except OSError:
                    # Preserve output if the environment will not start the relay.
                    can_handoff = False
                    drain_deadline = None
                else:
                    break
            if not ready:
                continue
            chunk = os.read(process.stderr.fileno(), 8192)
            if not chunk:
                break
            sys.stderr.buffer.write(chunk)
            sys.stderr.buffer.flush()
            if not denied:
                sample = trailing + chunk
                denied = bool(PERMISSION_DENIAL.search(sample))
                # Keep enough bytes to match a phrase split across reads.
                trailing = sample[-32:]
        return process.wait(), denied or bool(PERMISSION_DENIAL.search(trailing + b"\n"))


def run(arguments):
    name = None
    if arguments[:1] == ["--name"] and len(arguments) > 1:
        name, arguments = arguments[1], arguments[2:]
    if arguments[:1] == ["--"]:
        arguments = arguments[1:]
    if not arguments:
        print(USAGE, file=sys.stderr)
        return 2
    command = " ".join(arguments)
    if (name or command) == SETUP_HANDOFF:
        print("turn-checks: setup-handoff is reserved for setup.", file=sys.stderr)
        return 2
    # Record the start first: if the interactive session times out or closes
    # before the command finishes, the check stays open as PENDING. Commands
    # inside it are told which entry is their own running parent.
    record(name or command, command, 1, PENDING_DETAIL)
    os.environ[RUNNING_ENV] = json.dumps(running_parents() + [redact(name or command)])
    try:
        code, denied = run_command(arguments)
    except OSError as error:
        print(f"turn-checks: could not start {arguments[0]}: {error.strerror or error}", file=sys.stderr)
        code = 127 if isinstance(error, FileNotFoundError) else 126
        denied = error.errno in {errno.EACCES, errno.EPERM, errno.EROFS}
    detail = PERMISSION_RECOVERY if code and denied else None
    record(name or command, command, code, detail)
    if code != 0:
        print(f"turn-checks: recorded as failing (exit {code}).", file=sys.stderr)
    reminder = pending_reminder()
    if reminder:
        print(reminder, file=sys.stderr)
    if detail:
        print(f"turn-checks: {detail}", file=sys.stderr)
    return code


def loopback_url(url):
    """Whether url is an http(s) URL on this machine's loopback interface."""
    try:
        parts = urllib.parse.urlsplit(url)
        host = parts.hostname
        _ = parts.port  # rejects a malformed port
    except ValueError:
        return False
    if parts.scheme not in ("http", "https") or not host:
        return False
    return host == "localhost" or host == "::1" or re.fullmatch(r"127(?:\.\d{1,3}){3}", host) is not None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *arguments, **keywords):
        return None


def probe_once(url, timeout):
    """(HTTP status, None, False) for an answer, else (None, reason, whether a retry cannot help)."""
    # Loopback only: a local dev server's self-signed certificate is accepted.
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=context),
                                         _NoRedirect())
    request = urllib.request.Request(url, headers={"User-Agent": "egbe-turn-checks-probe"})
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.status, None, False
    except urllib.error.HTTPError as error:
        return error.code, None, False
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException) as error:
        reason = getattr(error, "reason", error)
        text = getattr(reason, "strerror", None) or str(reason) or type(reason).__name__
        # A refused, reset or timed-out connection can be a server still starting;
        # a denial, a TLS failure or an answer that is not HTTP will not change.
        final = (getattr(reason, "errno", None) in {errno.EACCES, errno.EPERM}
                 or bool(PERMISSION_DENIAL.search(text.encode() + b"\n"))
                 or isinstance(reason, (ssl.SSLError, http.client.HTTPException)))
        return None, text, final


def probe(arguments):
    name, wait = None, PROBE_WAIT
    while arguments[:1] in (["--name"], ["--wait"]) and len(arguments) > 1:
        if arguments[0] == "--name":
            name = arguments[1]
        else:
            try:
                wait = float(arguments[1])
            except ValueError:
                wait = -1
            if not 0 <= wait <= PROBE_MAX_WAIT:
                print(f"turn-checks: --wait takes 0 to {PROBE_MAX_WAIT} seconds.", file=sys.stderr)
                return 2
        arguments = arguments[2:]
    if len(arguments) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    url = arguments[0]
    if not loopback_url(url):
        print("turn-checks: probe takes an http(s) URL on localhost, 127.x or [::1]. Check a deployed site "
              "through its skill's status route, or wrap another command with `run`.", file=sys.stderr)
        return 2
    command = PROBE_PREFIX + url
    key = name or command
    if key == SETUP_HANDOFF:
        print("turn-checks: setup-handoff is reserved for setup.", file=sys.stderr)
        return 2
    record(key, command, 1, PENDING_DETAIL)
    deadline = time.monotonic() + wait
    while True:
        status_code, reason, final = probe_once(url, max(0.5, min(5.0, deadline - time.monotonic())))
        if status_code is not None or final or time.monotonic() >= deadline:
            break
        time.sleep(min(0.5, max(0.0, deadline - time.monotonic())))
    shown = redact(url)
    if status_code is not None and status_code < 400:
        record(key, command, 0)
        print(f"turn-checks: {shown} answered HTTP {status_code}; probe passed.")
        return finish_probe(0)
    if status_code is not None:
        answer = f"HTTP {status_code}"
    elif final:
        answer = f"no HTTP answer: {reason}"
    else:
        answer = f"no answer within {wait:g}s: {reason}"
    denied = status_code is None and bool(PERMISSION_DENIAL.search(reason.encode() + b"\n"))
    # A denied connection is a DENIED check, with the founder-approval next step.
    record(key, command, 1, f"{DENIAL_MARKER} {answer}" if denied else answer)
    recovery = f"turn-checks: {PERMISSION_RECOVERY}" if denied else PROBE_RECOVERY
    print(f"turn-checks: {shown} {answer}; recorded as failing (exit 1). {recovery}", file=sys.stderr)
    return finish_probe(1)


def finish_probe(code):
    reminder = pending_reminder()
    if reminder:
        print(reminder, file=sys.stderr)
    return code


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    action, arguments = (argv[0], argv[1:]) if argv else ("status", [])
    if action == "run":
        return run(arguments)
    if action == "probe":
        return probe(arguments)
    if action == "status" and not arguments:
        return status()
    if action == "setup-start" and not arguments:
        if open_setup_handoff():
            print(f"turn-checks: setup-handoff is {SETUP_HANDOFF_DUE}.")
            return 0
        print("turn-checks: could not record setup-handoff. Give the handoff in your reply.", file=sys.stderr)
        return 1
    if action == "codex-stop" and not arguments:
        return codex_stop()
    if action == "claude-hook" and not arguments:
        return claude_hook()
    if action == "resolve" and len(arguments) == 2:
        key, reason = arguments
        path = None
        if key == SETUP_HANDOFF:
            if not reason.strip():
                print("turn-checks: give the concrete next step to resolve setup-handoff.", file=sys.stderr)
                return 2
            scoped = claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))
            if scoped and any(entry["key"] == key for entry in latest(scoped)):
                path = scoped
        commands = {entry["key"]: entry["command"] for entry in latest(path)}
        if arguments[0] not in commands:
            print(f"turn-checks: no recorded check named {arguments[0]!r}; `status` lists them.", file=sys.stderr)
            return 2
        recorded = record(key, commands[key], 0, "resolved: " + reason, path)
        return 1 if key == SETUP_HANDOFF and not recorded else 0
    if action == "clear" and arguments in ([], ["--reported"]):
        path = ledger_path()
        try:
            # An acknowledged reset can recover from a damaged record. A
            # readable setup handoff still has to be resolved separately.
            failing = [entry for entry in local_checks(strict=not arguments) if entry["exit"]]
        except (OSError, ValueError):
            print(f"turn-checks: could not read the ledger at {path!r}, so it was kept. "
                  "Run `status` for recovery guidance.", file=sys.stderr)
            return 1
        if any(entry["key"] == SETUP_HANDOFF for entry in failing):
            print(f"turn-checks: setup-handoff is {SETUP_HANDOFF_DUE}.", file=sys.stderr)
            return 1
        if failing and not arguments:
            print("turn-checks: open checks kept. Resolve them or use `clear --reported` after "
                  "reporting them to the founder.", file=sys.stderr)
            return 1
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass
        print("turn-checks: ledger cleared.")
        return 0
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
