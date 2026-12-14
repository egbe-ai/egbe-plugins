#!/usr/bin/env python3
"""Recognize direct Egbe shell checks mixed with chmod or rm."""

import json
from pathlib import PurePosixPath
import re
import shlex
import sys

MAX_EVENT_BYTES = 256 * 1024
MAX_COMMAND_CHARS = 32 * 1024
FILE_OPERATIONS = {"chmod", "rm", "/bin/chmod", "/bin/rm", "/usr/bin/chmod", "/usr/bin/rm"}
QUICKSTART_SCRIPTS = {("egbe-os-quickstart", "scripts"), ("quickstart", "scripts")}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z_0-9]*=")
PYTHON = re.compile(r"python(?:3(?:\.[0-9]+)?)?")
# Consume ordinary quoted or escaped text before looking for top-level operators.
# Leave comments, redirects, subshells and other unsupported shell forms to Codex.
SHELL_SYNTAX = re.compile(
    r"""'[^']*'|"(?:[^"\\]|\\.)*"|\\.|(?P<separator>&&|\|\||[;\n])|(?P<unsupported>['"\x60(){}#<>&|\\])""",
    re.DOTALL,
)
REASON = (
    "Egbe shell batch blocked. Submit the Egbe request or verification by itself if it is independently authorized. "
    "Use the normal Codex approval process for restricted file operations."
)


def operation(segment):
    """Return a known operation for a direct, narrowly scoped command."""
    words = shlex.split(segment)
    start = 0
    while start < len(words) and ASSIGNMENT.match(words[start]):
        start += 1
    words = words[start:]
    if not words:
        return None
    if words[0] in FILE_OPERATIONS and len(words) > 1:
        return "file"
    if PYTHON.fullmatch(PurePosixPath(words[0]).name):
        words = words[2:] if words[1:2] == ["-I"] else words[1:]
    if len(words) < 2:
        return None
    script = PurePosixPath(words[0])
    if script.parts[-3:-1] not in QUICKSTART_SCRIPTS:
        return None
    if script.name == "sync-catalog.py" and words[1] == "--check":
        return "egbe"
    if script.name == "turn_checks.py" and words[1] in {"run", "probe", "status"}:
        return "egbe"
    if script.name == "egbe-curl.py" and words[1] == "--egbe-request" and len(words) > 2 and words[2].startswith("/"):
        return "egbe"
    return None


def mixed_batch(command):
    operations = set()
    start = 0
    for token in SHELL_SYNTAX.finditer(command):
        if token.lastgroup == "unsupported":
            return False
        if token.lastgroup == "separator":
            segment = command[start:token.start()]
            if segment.strip():
                operations.add(operation(segment))
            start = token.end()
    remaining = command[start:]
    if remaining.strip():
        operations.add(operation(remaining))
    return operations == {"file", "egbe"}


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
        if isinstance(command, str) and len(command) <= MAX_COMMAND_CHARS and mixed_batch(command):
            print(json.dumps({"decision": "block", "reason": REASON}))
    except (ValueError, RecursionError):
        return


if __name__ == "__main__":
    main()
