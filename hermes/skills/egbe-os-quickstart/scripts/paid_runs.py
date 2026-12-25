"""The runs Egbe sends only with an approved spending ceiling (#6090).

Deep research, and a scrape run in its normalized or passthrough form. Other
metered calls, such as web search, are not checked here. egbe-curl.py loads this
file by path, so the check also holds under `python3 -I`; it is a separate file
because a connector workspace receives each file in one size-limited page. The
connector's `egbe_write` (os/app/agent_mcp.py) loads this file too.
"""
import re
import sys
from urllib.parse import unquote

RUN = re.compile(r"/research|/scrape/[^/]+/(?:run|raw/run(?:-sync)?)|/tools/apify/run(?:-sync)?")
# curl options whose value is the next word, or for a short one also the rest of its own word.
SHORT_VALUE_OPTIONS = frozenset("ACDEFHKPQTUXYbcdehmortuwxyz")
LONG_VALUE_OPTIONS = {"--data", "--data-ascii", "--data-binary", "--data-raw", "--data-urlencode", "--form",
                      "--form-string", "--header", "--json", "--output", "--url", "--user", "--user-agent", "--write-out"}
BODY_OPTIONS = {"-d", "-F"} | {option for option in LONG_VALUE_OPTIONS
                               if option.startswith(("--data", "--form", "--json"))}
OPTION = "--egbe-approved-usd"
# An amount above zero, not a placeholder or a note.
CEILING = re.compile(r"(?=.*[1-9])[0-9]{1,6}(?:\.[0-9]{1,2})?")


def refusal(caller, again, claim):
    """What `caller` says about an unapproved run: `again` repeats it with a ceiling, `claim` is the act of stating one."""
    return (
        f"{caller}: not sent. Nothing was charged. This run is paid from the Wallet, so it needs the founder's approval "
        "first. If they already approved spending that covers it (in this conversation, or in the accepted plan or "
        f"budget of this work), {again}, a plain number such as 0.50. Otherwise ask the founder once, with the likely "
        "total cost and one ceiling for the whole task, and wait for the answer. A request for research in general is "
        "not that approval. If nobody can answer now, leave the run out and report it. "
        f"Never {claim} without an approval.")


REFUSAL = refusal("egbe-curl", f"run the same command again with {OPTION} <approved ceiling in USD>", "add the option")
# How the connector's egbe_write states the ceiling, and its refusal. In `query`, not in a parameter of its own: a
# client holding an older copy of the tool's schema can still send it.
QUERY_KEY = "egbe_approved_usd"
CONNECTOR_REFUSAL = refusal(
    "egbe_write", f'repeat this call with "{QUERY_KEY}": <approved ceiling in USD> added to `query`', "state a ceiling")


def refuse(paths, ceiling):
    """Print REFUSAL when a POST to one of these API paths starts a paid run without an approved ceiling.

    No turn check is recorded: nothing failed, and an open one would press the agent to run it again.
    """
    # Match the path ASGI and downstream passthrough services decode, without
    # changing the URL curl sends. Keep the same bound as the connector.
    for _ in range(9):
        decoded = [unquote(path).rstrip("/") for path in paths]
        if decoded == paths:
            break
        paths = decoded
    else:
        print("egbe-curl: not sent. This path is percent-encoded too many times. Pass the plain path.", file=sys.stderr)
        return True
    refused = any(map(RUN.fullmatch, paths)) and not CEILING.fullmatch(ceiling or "")
    if refused:
        print(REFUSAL, file=sys.stderr)
    return refused


def take_approval(arguments, value_options):
    """Remove OPTION, which must not reach curl, from arguments and return its value or None."""
    ceiling, index = None, 0
    while index < len(arguments):
        option, equals, value = arguments[index].partition("=")
        if option == OPTION:
            ceiling = value if equals else "".join(arguments[index + 1:index + 2])
            del arguments[index:index + (1 if equals else 2)]
        else:
            index += 2 if arguments[index] in value_options else 1  # an option's value may be any text
    return ceiling


def spread(arguments):
    """curl arguments with compact short options written apart (`-sXPOST` as `-s -X POST`), only for reading them.

    With `--next` each transfer has its own method, so if any of them posts, every URL reads as a POST.
    """
    split, index = [], 0
    while index < len(arguments):
        word = arguments[index]
        takes_next = word.startswith("--") and word in LONG_VALUE_OPTIONS
        if re.match(r"-[^-]", word):
            for position, char in enumerate(word[1:], start=2):
                split.append("-" + char)
                if char in SHORT_VALUE_OPTIONS:
                    split += [word[position:]] if word[position:] else []
                    takes_next = position == len(word)
                    break
        else:
            split.append(word)
        if takes_next:
            split += arguments[index + 1:index + 2]
            index += 1
        index += 1
    posts = any(word.upper() in {"POST", "--REQUEST=POST"} or word.partition("=")[0] in BODY_OPTIONS for word in split)
    return split + ["-X", "POST"] if posts and {"--next", "-:"} & set(split) else split
