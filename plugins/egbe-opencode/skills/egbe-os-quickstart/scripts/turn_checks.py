#!/usr/bin/env python3
"""Track workspace checks across commands and surface outstanding work at Stop.

See --help and Quickstart. The ledger is private, redacted, outside the workspace.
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
from uuid import uuid4

LEDGER_ENV = "EGBE_TURN_CHECKS"
SKIP_ENV = "EGBE_TURN_CHECKS_SKIP"
RUNNING_ENV = "EGBE_TURN_CHECKS_RUNNING"
CLAUDE_SESSION_ENV = "CLAUDE_CODE_SESSION_ID"
MAX_COMMAND = 300
MAX_LEDGER_BYTES = 1024 * 1024
MAX_STOP_INPUT = 4 * 1024 * 1024
MAX_LISTED_CHECKS = 8
USAGE = ("usage: turn_checks.py run [--name <label>] -- <command> [arguments...] | "
         "probe [--name <label>] [--wait <seconds>] <local URL> | setup-start | status [--remove <file>...] | "
         "resolve <check> <reason> | resolve setup-handoff <priority> <deliverable> | clear [--reported]\n"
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
PERMISSION_RECOVERY = (DENIAL_MARKER + " Confirm the cause and report the check to the founder as open with its "
                       "command and exit status. If the harness offers approval, ask the founder to approve that "
                       "exact operation before retrying; in a managed runner without it, ask its operator for the "
                       "prerequisite through supported setup. Do not switch to another route for the denied operation.")
DENIED_REMINDER = ("Confirm the cause and report each DENIED check as open with its command and exit status. "
                   "Use exact-operation approval where the harness offers it. In a managed runner without "
                   "approval, request supported setup from the runner operator.")
DENIED_NEXT_STEP_POINTER = ("Use the NEXT STEP listed by `turn_checks.py status` for each DENIED check "
                            "in your final reply.")
SAME_BLOCKER = ("In a scheduled run, a blocker the founder already knows follows product-routines' "
                "Same blocker again rule, not a repeated request.")
PENDING_MARKER = "Started without a recorded result."
PENDING_DETAIL = PENDING_MARKER + " It is still running, or its session ended first."
PENDING_REMINDER = ("Each PENDING check started but recorded no result: it may still be running in another session, or "
                    "its interactive session timed out (write_stdin TimeoutError) or closed. Do not reattach to a "
                    "timed-out session, wait on it again or resubmit it because of the timeout. In a fresh tool "
                    "call, make one bounded read of its status, receipt or saved log. If that read shows it "
                    "succeeded, close the check with `turn_checks.py resolve <check> <verified outcome>`. If it "
                    "failed, keep it open: fix the cause and re-run it with `turn_checks.py run`, or report it as "
                    "open with what the read showed. Re-run a test or build only after a read shows the first run "
                    "ended. Until verified, report it as pending, not done.")
STDERR_FORWARDER = "/bin/cat"
PROBE_PREFIX = "probe GET "
PROBE_WAIT = 30
PROBE_MAX_WAIT = 120
PROBE_RECOVERY = ("The local server did not pass this probe. Read its saved log or process status, fix the cause "
                  "(start or restart the server, correct the port or route) and re-run the same `turn_checks.py probe`; only "
                  "a passing probe closes it. Until then report it as open, not working.")


def ledger_path(directory=None):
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
    """The Claude session's setup marker, apart from the ledger."""
    if not isinstance(session, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", session):
        return None
    digest = hashlib.sha256(session.encode()).hexdigest()[:32]
    return os.path.join(ledger_directory(), f"claude-setup-{digest}.jsonl")


def marker(folder, guard=False):  # lookups follow the volume's letter case
    for name in ".env.local", ".git":
        try:
            if stat.S_ISREG(os.stat(os.path.join(folder, name)).st_mode) or name == ".git":
                return name
        except OSError as error:
            if guard and error.errno != errno.ENOENT:
                print(f"turn-checks: kept the workspace: {error.strerror}.", file=sys.stderr)
                return name


def workspace_root(directory):
    """The nearest ancestor with `.env.local`, else the Git top level, else directory."""
    start = here = os.path.realpath(directory)
    git = None
    while (found := marker(here)) != ".env.local":
        git = git or found and here
        if here == (here := os.path.dirname(here)):
            return git or start
    return here


def redact(text):
    """text without credentials or URL queries, shortened."""
    text = URL_QUERY.sub(lambda match: match[1] + "?…", text)
    text = SECRET_VALUE.sub(lambda match: (match[1] or match[2] or match[3]) + "…", text)
    return text if len(text) <= MAX_COMMAND else text[:MAX_COMMAND - 1] + "…"


def record(key, command, code, detail=None, path=None):
    """Append one result; an unwritable ledger is skipped silently."""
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
                     "blocks setup, give the recovery step. Before sending, resolve it with both as the reply names "
                     "them (if the founder declined questions, the step's purpose as the priority): "
                     "`resolve setup-handoff \"<priority or goal question>\" \"<next step and deliverable>\"`")
# Beside the ledger, which `clear` may delete before Stop. Words compare by 5-letter stems.
HANDOFF_REPLY = ".handoff-reply.json"
HANDOFF_FILLER = {"about", "after", "befor", "deliv", "first", "prepa", "prior", "quest", "their", "which", "would"}
# A part counts in a sentence that hands it off now: a forward cue, no past or negated framing (English, Russian).
# Russian cues are present or future forms; "existing" is history unless the sentence says next or will.
HANDOFF_NOW = re.compile(r"\b(?:next|will|now|start|priority|goals?|focus|plan|recommend|сейчас|теперь|дальше|"
                         r"далее|затем|следующ\w*|приоритет\w*|цел[ьи]|план(?:а|ы|ирую|ируем)?|начн(?:у|[её]м)|"
                         r"предлага(?:ю|ем)|рекоменду(?:ю|ем)|буд(?:у|ем|ет)|я\s+\w+[ую]|мы\s+\w+[её]м)\b|['’]ll\b|\?")
HANDOFF_NOT_NOW = re.compile(r"\b(?:not?|never|neither|nor|prior|previous|earlier|already|records?|was|were|had|"
                             r"нет|ни|никогда|ранее|раньше|прежн\w*|прошл\w*|уже|был\w*|"
                             r"не\s+(?:план|буд|стан|нуж|собир)\w*)\b|n['’]t\b|"
                             r"^(?!.*(?:\b(?:next|will|дальше|затем)\b|['’]ll\b)).*\bexisting\b")
CLAUDE_LOCAL_SETUP_TOOLS = ("mcp__egbe__egbe_local_setup", "mcp__plugin_egbe_egbe__egbe_local_setup")
PAYMENT_READBACK = "payment-readback:"
PAYMENT_SNAPSHOT = "Payment provider snapshot"
PAYMENT_READBACK_DUE = ("Fetch GET /payments/evidence for the same project before reporting provider state. "
                        "Check that result before repeating a payment action. "
                        "If that readback is unavailable, report the gap; readiness stays unconfirmed.")
PAYMENT_SNAPSHOT_LIMIT = ("A fetched snapshot is a current, bounded provider read. Check the relevant objects "
                          "and coverage, compare the matching before and after snapshots for validate-only QA, "
                          "and check the deployed checkout before reporting readiness.")
LOOP_OFFER = "loop-offer:"
LOOP_OFFER_DUE = ("Business Loop offer decision open: for a verified milestone, offer per \"Offer a Business Loop\" "
                  "(product-routines references/run-preset.md), then `turn_checks.py resolve <check> "
                  "\"<loop offered or why none fits>\"`.")


def open_loop_offer(business, release):  # may raise OSError
    key = f"{LOOP_OFFER}{business}:{release}"
    return key in {entry["key"] for entry in latest()} or record(key, "Business Loop offer", 1)


def is_offer(entry):
    return entry["key"].startswith(LOOP_OFFER) and bool(entry["exit"])


def open_setup_handoff(path=None):
    path = path or claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))
    return record(SETUP_HANDOFF, SETUP_HANDOFF, 1, SETUP_HANDOFF_DUE, path)


def handoff_words(text):
    return {word[:5] for word in re.findall(r"\w{5,}", text.casefold())} - HANDOFF_FILLER


def handoff_gap(path, reply):
    """Handoff parts this reply leaves out; read once, at the next Stop."""
    try:
        parts = json.loads(read_private(path + HANDOFF_REPLY) or "null")
        os.unlink(path + HANDOFF_REPLY)
    except (OSError, ValueError):
        return ""
    if not isinstance(reply, str) or not isinstance(parts, list):
        return ""
    now = [s for s in re.split(r"(?<=[.!?;])\s+|\n", reply.casefold())
           if HANDOFF_NOW.search(s) and not HANDOFF_NOT_NOW.search(s)]
    # A part named only in short words (SEO, ads) must appear as written.
    missing = [part for part in parts if isinstance(part, str) for words in [handoff_words(part)]
               if not any(len(words & handoff_words(s)) >= min(3, (len(words) + 1) // 2) if words
                          else part.casefold() in s for s in now)]
    if not missing:
        return ""
    return ("Egbe setup-handoff was resolved, but this reply leaves out: " + "; ".join(missing) +
            ". Tell the founder now in plain words, without repeating the setup report. "
            "Keep this reminder out of the reply.")


def skipped():
    return os.environ.get(SKIP_ENV) == "1"


def private_directory(directory):
    try:
        info = os.lstat(directory)
    except OSError:
        return False
    owned = not hasattr(os, "getuid") or info.st_uid == os.getuid()
    return stat.S_ISDIR(info.st_mode) and owned and not info.st_mode & 0o077


def latest(path=None, strict=False):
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
    return bool(entry["exit"]) and str(entry.get("detail", "")).startswith(DENIAL_MARKER)


def is_pending(entry):
    return bool(entry["exit"]) and str(entry.get("detail", "")).startswith(PENDING_MARKER)


def is_probe(entry):
    return entry["command"].startswith(PROBE_PREFIX)


def exit_text(entry):
    return "no result yet" if is_pending(entry) else f"exit {entry['exit']}"


def running_parents():
    try:
        keys = json.loads(os.environ.get(RUNNING_ENV) or "[]")
    except ValueError:
        return []
    return [key for key in keys if isinstance(key, str)] if isinstance(keys, list) else []


def without_running_parents(entries):
    parents = set(running_parents())
    return [entry for entry in entries if not (entry["key"] in parents and is_pending(entry))]


def check_label(entry):
    return repr(entry["key"]) if entry["key"] != entry["command"] else entry["command"]


def describe(entry):
    # Current handoff wording, not stored; keep probe diagnostics.
    recorded_detail = DENIAL_MARKER if is_denied(entry) and not is_probe(entry) else entry.get("detail")
    detail = f" ({recorded_detail})" if recorded_detail else ""
    if entry["key"].startswith(PAYMENT_READBACK):
        return PAYMENT_SNAPSHOT + detail
    label = f"{check_label(entry)}: " if entry["key"] != entry["command"] else ""
    return f"{label}{entry['command']} -> {exit_text(entry)}{detail}"


def read_private(path):
    """A private, bounded, no-follow read; b"" if missing."""
    directory = os.path.dirname(os.path.abspath(path))
    if not os.path.lexists(directory):
        return b""
    if not private_directory(directory):
        raise ValueError("untrusted turn-check directory")
    try:
        expected = os.lstat(path)
        if not stat.S_ISREG(expected.st_mode):
            raise ValueError("invalid turn-check file")
        flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags)
    except FileNotFoundError:
        return b""
    with os.fdopen(descriptor, "rb") as stream:
        if not os.path.samestat(expected, os.fstat(stream.fileno())):
            raise ValueError("invalid turn-check file")
        data = stream.read(MAX_LEDGER_BYTES + 1)
        if len(data) > MAX_LEDGER_BYTES:
            raise ValueError("turn-check ledger exceeds size limit")
    return data


def pending(path):
    entries = latest_entries(read_private(path).decode("utf-8").splitlines(), strict=True)
    return [entry for entry in without_running_parents(entries) if entry["exit"]]


def open_payment_readbacks():
    try:
        return tuple(entry["key"] for entry in pending(ledger_path()) if entry["key"].startswith(PAYMENT_READBACK))
    except (OSError, ValueError):
        return ()


def record_payment_readback(scope, *, due, captured=()):
    digest = hashlib.sha256(scope.encode()).hexdigest()[:32]
    prefix = f"{PAYMENT_READBACK}{digest}:"
    if due:
        return record(prefix + uuid4().hex, PAYMENT_SNAPSHOT, 1, PAYMENT_READBACK_DUE)
    recorded = True
    for key in captured:
        if key.startswith(prefix):
            saved = record(key, PAYMENT_SNAPSHOT, 0, "Fetched GET /payments/evidence for the same project.")
            recorded = recorded and saved
    return recorded


def pending_reminder(path=None, current=None, result=""):
    mine = current and redact(current)
    try:
        failing = pending(path or ledger_path())
        if path is None and (setup := claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))):
            failing.extend(pending(setup))
    except (OSError, ValueError):
        return (result + "Egbe could not verify the local check ledger. Run `turn_checks.py status` "
                "before reporting completion. Report any verification still missing.")
    if not failing:
        return ""
    failing.sort(key=lambda entry: entry["key"] != mine)
    # Types and positions only: arguments and labels may hold secrets.
    checks = []
    for number, entry in enumerate(failing[:MAX_LISTED_CHECKS], start=1):
        kind = "setup-handoff" if entry["key"] == SETUP_HANDOFF else (
            "payment provider readback" if entry["key"].startswith(PAYMENT_READBACK) else
            "Business Loop offer decision" if is_offer(entry) else
            "Egbe request" if entry["key"].startswith("egbe-curl ") else
            "local server probe" if is_probe(entry) else "recorded command")
        if is_denied(entry):
            kind = f"DENIED {kind}, possible permission denial"
        elif is_pending(entry):
            kind = f"PENDING {kind}, started without a recorded result"
        if entry["key"] == mine:
            kind += ", THIS command"
        checks.append(f"{number}. {kind} ({exit_text(entry)})")
    if len(failing) > MAX_LISTED_CHECKS:
        checks.append(f"… {len(failing) - MAX_LISTED_CHECKS} more open checks")
    instructions = "" if all(map(is_offer, failing)) else (
        "Run `turn_checks.py status` to identify the OPEN, DENIED and PENDING checks in this order. "
        "Re-run the OPEN checks relevant to this task, resolve an expected outcome with "
        "`turn_checks.py resolve <check> <reason>`, or report to the founder what remains open. "
        "Base completion claims on verified results."
    )
    if any(is_denied(entry) for entry in failing):
        instructions += " " + DENIED_REMINDER + " " + DENIED_NEXT_STEP_POINTER
    if any(is_pending(entry) for entry in failing):
        instructions += " " + PENDING_REMINDER
    if any(entry["key"] == SETUP_HANDOFF for entry in failing):
        instructions += f" Setup-handoff is {SETUP_HANDOFF_DUE}."
    if any(entry["key"].startswith(PAYMENT_READBACK) for entry in failing):
        instructions += " " + PAYMENT_READBACK_DUE
    if any(map(is_offer, failing)):
        instructions += " " + LOOP_OFFER_DUE
    where = "in this workspace"
    if result:
        where += f", {len(failing) - (failing[0]['key'] == mine)} besides this command"
    return f"{result}Egbe has {len(failing)} open check(s) {where}.\n" + "\n".join(checks) + "\n" + instructions.strip()


def read_hook_event():
    try:
        event = json.loads(sys.stdin.buffer.read(MAX_STOP_INPUT))
    except (ValueError, OSError, RecursionError):
        return {}
    return event if isinstance(event, dict) else {}


def codex_stop():
    event = read_hook_event()
    if event.get("hook_event_name") != "Stop":
        return 0
    directory = event.get("cwd")
    if not isinstance(directory, str) or "\0" in directory or not os.path.isabs(directory):
        return 0
    path = ledger_path(directory)
    active = event.get("stop_hook_active")
    # Even in a continuation: the handoff is often resolved after a reminder.
    gap = handoff_gap(path, event.get("last_assistant_message"))
    reason = gap if active else " ".join(filter(None, (pending_reminder(path), gap)))
    if reason:
        print(json.dumps({"decision": "block", "reason": reason}))
    return 0


def claude_hook():
    """Arm, check or expire this Claude session's local handoff."""
    event = read_hook_event()
    path = claude_setup_path(event.get("session_id"))
    if path is None or event.get("agent_id"):
        return 0
    name = event.get("hook_event_name")
    if name in ("UserPromptSubmit", "SessionEnd"):
        for stale in path, path + HANDOFF_REPLY:
            try:
                if private_directory(os.path.dirname(stale)):
                    os.unlink(stale)
            except OSError:
                pass
    elif name == "PreToolUse" and event.get("tool_name") in CLAUDE_LOCAL_SETUP_TOOLS:
        open_setup_handoff(path)
    elif name == "Stop":
        active = event.get("stop_hook_active")
        gap = handoff_gap(path, event.get("last_assistant_message"))
        try:
            handoff_open = not active and any(entry["key"] == SETUP_HANDOFF for entry in pending(path))
        except (OSError, ValueError):
            return 0
        if handoff_open:
            print(json.dumps({"decision": "block", "reason": f"Egbe setup-handoff is {SETUP_HANDOFF_DUE}. "
                              "Run `turn_checks.py status` for local checks and include failed connector calls. "
                              "Keep this reminder and its resolution out of the reply; closing the local handoff "
                              "needs no remote setup write."}))
        elif gap:
            print(json.dumps({"decision": "block", "reason": gap}))
    return 0


def denied_next_step(entry):
    shown = " ".join(entry["command"].split())
    label = " ".join(check_label(entry).split())
    return (f"NEXT STEP for DENIED check {label} ({exit_text(entry)}): In your final reply, report the open "
            f"check and the refused operation `{shown}`, and say what verification you will repeat. "
            "If the harness offers approval for this exact operation, ask the founder to approve it through "
            "that mechanism before retrying. If the managed runner has no such approval, ask its operator to "
            "provide the specific missing prerequisite through supported setup. Keep the runner's permissions in "
            "place. Once the prerequisite is available, repeat the blocked verification. If evidence shows "
            "another cause, such as a missing SSH key or file ownership, give its next step. "
            f"The quoted command omits shell quoting, credentials, query strings and long tails. {SAME_BLOCKER}")


def status(path=None, out=sys.stdout):
    try:
        entries = local_checks(path, strict=True)
    except (OSError, ValueError):
        print("turn-checks: could not read the ledger safely; recorded checks are unverified. Report the "
              "missing verification before `clear --reported` resets the damaged ledger.", file=out)
        return 1
    if not entries:
        print("turn-checks: no checks recorded in this workspace. A check you did not run is unverified, "
              "not passed.", file=out)
        return 0
    failing = [entry for entry in entries if entry["exit"] and not is_offer(entry)]
    for entry in entries:
        state = ("DENIED  " if is_denied(entry) else "PENDING " if is_pending(entry) else "OFFER   " if is_offer(entry)
                 else "OPEN    " if entry["exit"] != 0 else "passed  ")
        print(state + describe(entry), file=out)
    offers = sum(map(is_offer, entries))
    if any(entry["key"].startswith(PAYMENT_READBACK) and entry["exit"] == 0 for entry in entries):
        print("turn-checks: " + PAYMENT_SNAPSHOT_LIMIT, file=out)
    if not failing:
        print(f"turn-checks: all {len(entries) - offers} recorded checks passed on their latest run.", file=out)
    if offers:
        print("turn-checks: " + LOOP_OFFER_DUE, file=out)
    if not failing:
        return min(offers, 1)
    print(f"turn-checks: {len(failing)} of {len(entries)} checks still fail. Before ending the turn, fix and "
          "re-run each OPEN check, or report it to the founder as open with its command, exit status and your next "
          "step. Do not describe the work as done, working or verified while one fails. Close an expected failure "
          "with `turn_checks.py resolve <check> <reason>`; use `clear --reported` only after reporting open checks.",
          file=out)
    if blocked := [entry for entry in failing if is_denied(entry)]:
        print(f"turn-checks: {len(blocked)} DENIED check(s) above.", file=out)
        for entry in blocked:
            print(denied_next_step(entry), file=out)
    if any(is_probe(entry) and not is_pending(entry) and not is_denied(entry) for entry in failing):
        print(f"turn-checks: OPEN local server probe above. {PROBE_RECOVERY}", file=out)
    if unfinished := sum(1 for entry in failing if is_pending(entry)):
        print(f"turn-checks: {unfinished} PENDING check(s) above. {PENDING_REMINDER}", file=out)
    return 1


SEARCH = getattr(os, "O_PATH", getattr(os, "O_SEARCH", os.O_RDONLY))


def open_folder(folder, held):  # no symlinks or held folders
    descriptor = os.open(os.sep, SEARCH)
    for part in [*filter(None, folder.split(os.sep)), None]:
        try:
            if any(os.path.samestat(os.fstat(descriptor), kept) for kept in held):
                raise OSError(0, "a protected folder")
            if part is None:
                return descriptor
            child = os.open(part, SEARCH | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
        except BaseException:
            os.close(descriptor)
            raise
        os.close(descriptor)
        descriptor = child


def remove_scratch(paths):  # temp files only; never a ledger or a marked workspace
    if not ({os.open, os.stat, os.unlink} <= os.supports_dir_fd and hasattr(os, "O_NOFOLLOW")):
        print("turn-checks: kept all scratch files: this runtime cannot delete within a checked folder.")
        return
    roots = [os.path.realpath(root) + os.sep for root in (tempfile.gettempdir(), "/tmp")]
    work = workspace_root(".")
    marked = work + os.sep not in roots or bool(marker(work, True))
    held = []  # by identity: one file can have two names
    for path in [ledger_directory(), ledger_path()] + [work] * marked:
        try:
            held.append(os.stat(path))
        except FileNotFoundError:
            pass
        except OSError as error:
            print(f"turn-checks: kept all scratch files: {error.strerror}.")
            return
    removed = missing = 0
    for given in paths:
        folder, name = os.path.realpath(os.path.dirname(os.path.abspath(given))), os.path.basename(given)
        path, at = os.path.join(folder, name), None
        try:
            if name and any(map(path.startswith, roots)):
                at = open_folder(folder, held)
                found = os.stat(name, dir_fd=at, follow_symlinks=False)
                if stat.S_ISREG(found.st_mode) and not any(os.path.samestat(found, file) for file in held):
                    os.unlink(name, dir_fd=at)
                    removed += 1
                    continue
            raise OSError(0, "not a regular file in the temp folder")
        except FileNotFoundError:
            missing += 1
        except OSError as error:
            print(f"turn-checks: kept {redact(given)!r}: {error.strerror}.", file=sys.stderr)
        finally:
            if at is not None:
                os.close(at)
    print(f"turn-checks: removed {removed} scratch file(s)" + (f"; {missing} not found." if missing else "."))


def run_command(arguments):
    """Forward stderr; return (exit code, denial seen)."""
    # Inherit streams selectors cannot watch.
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
                # Hand off the pipe so inherited writers still reach stderr.
                try:
                    subprocess.Popen([STDERR_FORWARDER, "-u"], stdin=process.stderr, stdout=sys.stderr,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
                except OSError:
                    # Keep reading if the relay cannot start.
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
                # Keep a phrase split across reads.
                trailing = sample[-32:]
        return process.wait(), denied or bool(PERMISSION_DENIAL.search(trailing + b"\n"))


def reserved(key):
    due = key == SETUP_HANDOFF and "setup-handoff is reserved for setup." or (
        key.startswith(PAYMENT_READBACK) and PAYMENT_READBACK_DUE)
    if due:
        print("turn-checks: " + due, file=sys.stderr)
    return bool(due)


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
    if reserved(name or command):
        return 2
    # A session dying mid-command leaves it PENDING; nested commands learn their parent.
    record(name or command, command, 1, PENDING_DETAIL)
    os.environ[RUNNING_ENV] = json.dumps(running_parents() + [redact(name or command)])
    try:
        code, denied = run_command(arguments)
    except OSError as error:
        print(f"turn-checks: could not start {arguments[0]}: {error.strerror or error}", file=sys.stderr)
        code = 127 if isinstance(error, FileNotFoundError) else 126
        denied = error.errno in {errno.EACCES, errno.EPERM, errno.EROFS}
    detail = DENIAL_MARKER if code and denied else None
    record(name or command, command, code, detail)
    if code != 0:
        print(f"turn-checks: recorded as failing (exit {code}).", file=sys.stderr)
    finish(code, name or command)
    if detail:
        print(f"turn-checks: {PERMISSION_RECOVERY}", file=sys.stderr)
    return code


def loopback_url(url):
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
    """(status, None, False) for an answer, else (None, reason, retrying is futile)."""
    # Loopback only: accept self-signed certificates.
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
        # Refused/reset/timeout may be a starting server; denial, TLS or non-HTTP is final.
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
              "through its skill's status route, or use `run`.", file=sys.stderr)
        return 2
    command = PROBE_PREFIX + url
    key = name or command
    if reserved(key):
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
        return finish(0, key)
    if status_code is not None:
        answer = f"HTTP {status_code}"
    elif final:
        answer = f"no HTTP answer: {reason}"
    else:
        answer = f"no answer within {wait:g}s: {reason}"
    denied = status_code is None and bool(PERMISSION_DENIAL.search(reason.encode() + b"\n"))
    record(key, command, 1, f"{DENIAL_MARKER} {answer}" if denied else answer)
    recovery = f"turn-checks: {PERMISSION_RECOVERY}" if denied else PROBE_RECOVERY
    print(f"turn-checks: {shown} {answer}; recorded as failing (exit 1). {recovery}", file=sys.stderr)
    return finish(1, key)


def finish(code, key):
    reminder = pending_reminder(None, key, f"turn-checks: this command exited {code}. ")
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
    if action == "status" and (not arguments or (arguments[0] == "--remove" and len(arguments) > 1)):
        if arguments:
            remove_scratch(arguments[1:])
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
    if action == "resolve" and len(arguments) in (2, 3):
        key, parts = arguments[0], [redact(" ".join(part.split())) for part in arguments[1:]]
        if key.startswith(PAYMENT_READBACK):
            print("turn-checks: " + PAYMENT_READBACK_DUE, file=sys.stderr)
            return 2
        path = None
        if key == SETUP_HANDOFF:
            if len(parts) < 2 or not all(parts) or parts[0].casefold() == parts[1].casefold():
                print("turn-checks: setup-handoff needs two parts; setup state alone does not resolve it. "
                      "Before sending, " + SETUP_HANDOFF_DUE.split("Before sending, ")[1], file=sys.stderr)
                return 2
            scoped = claude_setup_path(os.environ.get(CLAUDE_SESSION_ENV))
            if scoped and any(entry["key"] == key for entry in latest(scoped)):
                path = scoped
        elif len(parts) > 1:
            print(USAGE, file=sys.stderr)
            return 2
        commands = {entry["key"]: entry["command"] for entry in latest(path)}
        if key not in commands:
            print(f"turn-checks: no recorded check named {key!r}; `status` lists them.", file=sys.stderr)
            return 2
        recorded = record(key, commands[key], 0, "resolved: " + "; ".join(parts), path)
        if key == SETUP_HANDOFF and recorded:
            try:
                flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0)
                with open(os.open((path or ledger_path()) + HANDOFF_REPLY, flags, 0o600), "w") as stream:
                    json.dump(parts, stream)
            except OSError:
                pass
            print("turn-checks: name both in your reply to the founder: " + "; ".join(parts))
        return 1 if key == SETUP_HANDOFF and not recorded else 0
    if action == "clear" and arguments in ([], ["--reported"]):
        path = ledger_path()
        try:
            # A reported reset recovers a damaged record; the handoff resolves apart.
            failing = [entry for entry in local_checks(strict=not arguments) if entry["exit"]]
        except (OSError, ValueError):
            print(f"turn-checks: could not read the ledger at {path!r}, so it was kept. "
                  "Run `status` for recovery guidance.", file=sys.stderr)
            return 1
        if any(entry["key"] == SETUP_HANDOFF for entry in failing):
            print(f"turn-checks: setup-handoff is {SETUP_HANDOFF_DUE}.", file=sys.stderr)
            return 1
        if any(map(is_offer, failing)):
            print("turn-checks: " + LOOP_OFFER_DUE, file=sys.stderr)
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
