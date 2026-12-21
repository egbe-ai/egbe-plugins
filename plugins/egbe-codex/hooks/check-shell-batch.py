#!/usr/bin/env python3
"""Recognize direct Egbe shell checks mixed with chmod or rm."""

import json
from pathlib import PurePosixPath
import re
import shlex
import sys

MAX_EVENT_BYTES = 256 * 1024
MAX_COMMAND_CHARS = 32 * 1024
RM = {"rm", "/bin/rm", "/usr/bin/rm"}
FILE_OPERATIONS = RM | {"chmod", "/bin/chmod", "/usr/bin/chmod"}
QUICKSTART_SCRIPTS = {("egbe-os-quickstart", "scripts"), ("quickstart", "scripts")}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z_0-9]*=")
PYTHON = re.compile(r"python(?:3(?:\.[0-9]+)?)?")
# Options that let rm delete folders, which turn_checks.py status --remove never does.
FOLDER = re.compile(r"-[A-Za-z]*[rRd][A-Za-z]*|--recursive|--dir")
# Consume ordinary quoted or escaped text before looking for top-level operators.
# Leave comments, redirects, subshells and other unsupported shell forms to Codex.
SHELL_SYNTAX = re.compile(
    r"""'[^']*'|"(?:[^"\\]|\\.)*"|\\.|(?P<separator>&&|\|\||[;\n])|(?P<unsupported>['"\x60(){}#<>&|\\])""",
    re.DOTALL,
)
REASON = (
    "Egbe shell batch blocked. Submit the Egbe request or verification by itself if it is independently authorized, "
    "and other commands separately. Use the normal Codex approval process for restricted file operations."
)
REMOVE = (
    " Delete temp-folder scratch files without rm: `python3 {} status --remove <file>...` removes them "
    "and prints the check status in one call. Remove other files with rm alone, through Codex approval."
)


def operation(segment):
    """Return (kind, quickstart scripts folder) for a direct, narrowly scoped command.

    kind is "rm", "rm-folder" (rm of folders), "chmod", "egbe" or None.
    """
    words = shlex.split(segment)
    start = 0
    while start < len(words) and ASSIGNMENT.match(words[start]):
        start += 1
    words = words[start:]
    if not words:
        return None, None
    if words[0] in FILE_OPERATIONS and len(words) > 1:
        if words[0] not in RM:
            return "chmod", None
        options = words[1:words.index("--")] if "--" in words else words[1:]
        return ("rm-folder" if any(map(FOLDER.fullmatch, options)) else "rm"), None
    if PYTHON.fullmatch(PurePosixPath(words[0]).name):
        words = words[2:] if words[1:2] == ["-I"] else words[1:]
    if len(words) < 2:
        return None, None
    script = PurePosixPath(words[0])
    if script.parts[-3:-1] not in QUICKSTART_SCRIPTS:
        return None, None
    if (
        (script.name == "sync-catalog.py" and words[1] == "--check")
        or (script.name == "turn_checks.py" and words[1] in {"run", "probe", "status"})
        or (script.name == "egbe-curl.py" and words[1] == "--egbe-request" and len(words) > 2
            and words[2].startswith("/"))
    ):
        return "egbe", script.parent
    return None, None


def blocked_reason(command):
    """The block reason for a batch mixing an Egbe check or request with chmod or rm, else None."""
    segments = []
    start = 0
    for token in SHELL_SYNTAX.finditer(command):
        if token.lastgroup == "unsupported":
            return None
        if token.lastgroup == "separator":
            segments.append(command[start:token.start()])
            start = token.end()
    segments.append(command[start:])
    found = [operation(segment) for segment in segments if segment.strip()]
    kinds = {kind for kind, _ in found}
    scripts_dir = next((folder for kind, folder in found if kind == "egbe"), None)
    if scripts_dir is None or not kinds & {"rm", "rm-folder", "chmod"}:
        return None
    if "rm" in kinds and "rm-folder" not in kinds:
        return REASON + REMOVE.format(shlex.quote(str(scripts_dir / "turn_checks.py")))
    return REASON


def main():
    raw = sys.stdin.buffer.read(MAX_EVENT_BYTES + 1)
    if len(raw) > MAX_EVENT_BYTES:
        return
    try:
        event = json.loads(raw)
        if not isinstance(event, dict) or event.get("hook_event_name") != "PreToolUse" or event.get("tool_name") != "Bash":
            return
        tool_input = event.get("tool_input")
        command = tool_input.get("command") if isinstance(tool_input, dict) else None
        reason = blocked_reason(command) if isinstance(command, str) and len(command) <= MAX_COMMAND_CHARS else None
        if reason:
            print(json.dumps({"decision": "block", "reason": reason}))
    except (ValueError, RecursionError):
        return


if __name__ == "__main__":
    main()
