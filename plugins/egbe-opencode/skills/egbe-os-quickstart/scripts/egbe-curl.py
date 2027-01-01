#!/usr/bin/env python3
"""Send saved workspace identity with requests and Git calls to Egbe.

See Quickstart's references/connection.md for request tracing, HTTP exit
codes, saved settings and recovery. Trace output excludes credentials and
query strings. Recorded failures and due payment readbacks reach turn_checks.
"""
from contextlib import suppress
import os
import json
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import re
from runpy import run_path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from urllib.parse import quote, urlsplit
from uuid import UUID

# Keep the installed catalog as published, even if the caller drops PYTHONDONTWRITEBYTECODE.
sys.dont_write_bytecode = True

try:  # by path: `python3 -I` leaves this script's folder off the import path
    turn_checks_spec = spec_from_file_location("turn_checks", Path(__file__).with_name("turn_checks.py"))
    turn_checks = module_from_spec(turn_checks_spec)
    turn_checks_spec.loader.exec_module(turn_checks)
except (ImportError, OSError):  # a copy saved alone
    turn_checks = None

try:
    paid_runs = run_path(str(Path(__file__).with_name("paid_runs.py")))
    paid_runs["refuse"]
except Exception:
    paid_runs = {"take_approval": lambda *_: None, "spread": list, "refuse": lambda paths, _: any(
        re.search("/(research|run(-sync)?)$|%", path) for path in paths) and not print(
        "egbe-curl: not sent. paid_runs.py is missing or bad: refresh the installed skills.", file=sys.stderr)}

SETUP_COMPLETE = "/me/setup-complete"
CATALOG_DIGEST = re.compile(r"[a-f0-9]{64}")
MAX_MANIFEST_BYTES = 8 * 1024 * 1024
DATA_OPTIONS = {"-d", "--data", "--data-raw", "--data-binary", "--data-urlencode", "-F", "--form", "--form-string"}
SUPPORTED_VALUE_OPTIONS = DATA_OPTIONS | {"-H", "--header", "-X", "--request", "-o", "--output", "-w", "--write-out",
                                          "--max-time", "--connect-timeout", "--retry", "--retry-delay",
                                          "--retry-max-time", "-A", "--user-agent", "--url"}


class SettingsDenied(PermissionError):
    """This environment denied reading the project settings."""


def project_environment(settings_file=None, *, saved_credentials=False):
    values = {}
    try:
        path = Path(settings_file) if settings_file else Path.cwd() / ".env.local"
        # lstat, not is_file(): Python 3.14 reports a denied stat as a missing file.
        mode = path.lstat().st_mode
        text = path.read_text() if stat.S_ISREG(mode) else ""
    except (FileNotFoundError, NotADirectoryError):
        mode, text = 0, ""
    except PermissionError as error:
        raise SettingsDenied(error.errno, error.strerror, error.filename) from error
    if stat.S_ISLNK(mode):
        raise ValueError("Load connection settings from a regular project-local .env.local file")
    if text:
        for line in text.splitlines():
            match = re.match(r"(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=(.*)", line.strip())
            if match and (match[1] in {"OS_URL", "OS_API_KEY", "OS_WORKSPACE_NAME"} or match[1].startswith("OS_CONNECTION_ID_")
                          or (settings_file and match[1] == "OS_AGENT_NAME")):
                parts = shlex.split(match[2], comments=True)
                if len(parts) <= 1:
                    values[match[1]] = parts[0] if parts else ""
    # Saved scheduler snapshots own their agent name. Interactive credential
    # files keep the actual agent shell-local; only that name may fall back.
    # UUIDs, nicknames and destination always belong to the selected file.
    if settings_file:
        values.setdefault("OS_AGENT_NAME", os.environ.get("OS_AGENT_NAME", ""))
        return values
    # Identity belongs to this workspace, never an ambient previous project.
    values.update({key: value for key, value in os.environ.items()
                   if not (key.startswith("OS_CONNECTION_ID_") or key == "OS_WORKSPACE_NAME"
                           or (saved_credentials and key in {"OS_URL", "OS_API_KEY"}))})
    return values


def saved_environment():
    values = project_environment(saved_credentials=True)
    if not values.get("OS_URL") or not values.get("OS_API_KEY"):
        raise ValueError("Save OS_URL and OS_API_KEY in the project-local .env.local first; see the Egbe quickstart")
    return values


def catalog_release(script=__file__):
    """The skills catalog release of this installation, or None.

    `.egbe-catalog/manifest.json` beside the installed skills records the
    published skills archive digest the last refresh reconciled. While a refresh
    kept some skills at an earlier release (local edits or conflicts) it records
    only its target, reported with `+partial`. A helper outside an installed
    catalog, or an unreadable manifest, sends no release.
    """
    parents = Path(os.path.abspath(script)).parents
    if len(parents) < 3:
        return None  # e.g. a pre-install copy saved directly in /tmp
    path = parents[2] / ".egbe-catalog" / "manifest.json"
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_MANIFEST_BYTES:
            return None
        manifest = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if not isinstance(manifest, dict):
        return None
    reconciled, target = manifest.get("reconciled"), manifest.get("target")
    if isinstance(reconciled, str) and CATALOG_DIGEST.fullmatch(reconciled):
        return reconciled
    if isinstance(target, str) and CATALOG_DIGEST.fullmatch(target):
        return target + "+partial"
    return None


def curl_destinations(arguments):
    # Consume curl option values before classifying URLs. Extra known options
    # remain pass-through for other hosts, but are not enabled for identity calls.
    value_options = set("""
        --abstract-unix-socket --alt-svc --aws-sigv4 --cacert --capath --cert --cert-type --ciphers
        --config --connect-timeout --connect-to --continue-at --cookie --cookie-jar
        --create-file-mode --crlfile --curves --data --data-ascii --data-binary --data-raw
        --data-urlencode --delegation --dns-interface --dns-ipv4-addr --dns-ipv6-addr --dns-servers
        --doh-url --dump-header --egd-file --engine --etag-compare --etag-save --expect100-timeout
        --form --form-string --ftp-account --ftp-alternative-to-user --ftp-method --ftp-port
        --ftp-ssl-ccc-mode --happy-eyeballs-timeout-ms --haproxy-clientip --header --help
        --hostpubmd5 --hostpubsha256 --hsts --interface --ipfs-gateway --json --keepalive-time --key
        --key-type --krb --libcurl --limit-rate --local-port --login-options --mail-auth --mail-from
        --mail-rcpt --max-filesize --max-redirs --max-time --netrc-file --noproxy --oauth2-bearer
        --output --output-dir --parallel-max --pass --pinnedpubkey --preproxy --proto
        --proto-default --proto-redir --proxy --proxy-cacert --proxy-capath --proxy-cert
        --proxy-cert-type --proxy-ciphers --proxy-crlfile --proxy-header --proxy-key
        --proxy-key-type --proxy-pass --proxy-pinnedpubkey --proxy-service-name
        --proxy-tls13-ciphers --proxy-tlsauthtype --proxy-tlspassword --proxy-tlsuser --proxy-user
        --pubkey --quote --random-file --range --rate --referer --request --request-target --resolve
        --retry --retry-delay --retry-max-time --sasl-authzid --service-name --socks4 --socks4a
        --socks5 --socks5-gssapi-service --socks5-hostname --speed-limit --speed-time --stderr
        --telnet-option --tftp-blksize --time-cond --tls-max --tls13-ciphers --tlsauthtype
        --tlspassword --tlsuser --trace --trace-ascii --trace-config --unix-socket --upload-file
        --url --url-query --user --user-agent --variable --write-out
    """.split()) | {"-" + char for char in "ACDEFHKPQTUXYbcdehmortuwxyz"}
    flags = {"--disable", "--silent", "--show-error", "--fail", "--fail-with-body", "--include",
             "--head", "--get", "--verbose", "--no-buffer", "--globoff", "--compressed",
             "--http1.1", "--http2", "--no-progress-meter"}
    destinations, unsupported = [], False
    index = 0
    while index < len(arguments):
        arg = arguments[index]
        option, equals, value = arg.partition("=")
        if arg == "--":
            destinations.extend(arguments[index + 1:])
            break
        if option in value_options:
            unsupported |= option not in SUPPORTED_VALUE_OPTIONS
            if not equals:
                index += 1
                if index == len(arguments):
                    unsupported = True
                    break
                value = arguments[index]
            if option == "--url":
                destinations.append(value)
        elif arg in flags or (arg.startswith("-") and not arg.startswith("--")
                              and set(arg[1:]) <= set("sSfIivNgG")):
            pass
        elif arg.startswith("-"):
            unsupported = True
            if not arg.startswith("--"):
                # A value-taking short option consumes the rest of its cluster,
                # or the next argument: e.g. -sdURL and -sd URL.
                for position, char in enumerate(arg[1:], start=1):
                    if "-" + char in value_options:
                        if position == len(arg) - 1:
                            index += 1
                        break
        else:
            destinations.append(arg)
        index += 1
    return destinations, unsupported


def egbe_base(environment):
    return urlsplit(environment.get("OS_URL", "https://egbe.dev").rstrip("/"))


def origin(value):
    port = value.port if value.port is not None else {"http": 80, "https": 443}.get(value.scheme)
    return value.scheme, value.hostname, port


def is_egbe_url(url, base):
    try:
        target = urlsplit(url)
        return target.hostname == base.hostname and origin(target) == origin(base) and (
            not base.path or target.path == base.path or target.path.startswith(base.path + "/"))
    except ValueError:
        return False


def egbe_destinations(arguments, environment):
    """The URLs of a request made only to the Egbe URL with supported options, else []."""
    destinations, unsupported = curl_destinations(arguments)
    base = egbe_base(environment)
    if unsupported or not destinations or not all(is_egbe_url(url, base) for url in destinations):
        return []
    return destinations


ANALYTICS_REGISTER_SCRIPT = "EGBE_ANALYTICS_REGISTER_SCRIPT"


def analytics_register_refusal(script=__file__):
    """The refusal naming register_site.py beside this quickstart (installed or source layout)."""
    quickstart = Path(script).resolve().parents[1]
    folders = ("egbe-os-analytics", "analytics") if quickstart.name.startswith("egbe-os-") else ("analytics", "egbe-os-analytics")
    for folder in folders:
        path = quickstart.parent / folder / "scripts/register_site.py"
        if path.is_file():
            return ("egbe-curl: not sent. Register an analytics site with the analytics skill's script, which builds the "
                    f"exact JSON body:\n  python3 {shlex.quote(str(path))} <app-slug> "
                    "<deployed-public-host, e.g. my-app-abc1234.n.egbe.app>")
    return "egbe-curl: not sent. Open the installed Analytics skill and use its scripts/register_site.py to register the site."


# The OS's only POSTs below /analytics/; any other POST there is a hand-built
# registration the OS answers 404 or 405 (#5801). A test keeps this in sync.
ANALYTICS_SITE_WRITES = re.compile(r"/analytics/[^/]+/(replay|share)")


def posted_paths(arguments, environment):
    """The OS API paths a command POSTs to."""
    method = request_method(arguments)
    if method == "GET" and any(arg.startswith(("--json", "--data-ascii")) for arg in arguments):
        method = "POST"
    base = egbe_base(environment)
    return [urlsplit(url).path[len(base.path):].rstrip("/") for url in curl_destinations(arguments)[0]
            if method == "POST" and is_egbe_url(url, base)]


def is_inline_analytics_registration(arguments, environment):
    """The path of a hand-built POST /analytics or to an unserved analytics path, else None."""
    if environment.get(ANALYTICS_REGISTER_SCRIPT) == "1":
        return None
    return next((path for path in posted_paths(arguments, environment) if path == "/analytics" or (
        path.startswith("/analytics/") and not ANALYTICS_SITE_WRITES.fullmatch(path))), None)


def connection_variable(agent):
    """The `.env.local` key holding this agent's saved connection ID."""
    return "OS_CONNECTION_ID_" + re.sub(r"[^A-Z0-9]+", "_", agent.upper()).strip("_")


def unsaved_connection(agent, environment):
    """The refusal of an agent name without a saved connection ID. It lists the saved names, never their IDs."""
    saved = sorted(match[1] for key, value in environment.items()
                   if value and (match := re.fullmatch(r"OS_CONNECTION_ID_([A-Z0-9_]{1,80})", key)))
    register = "save a new UUID for your own name as the Egbe quickstart's references/connection.md describes"
    return (f"No connection is saved for this OS_AGENT_NAME ({connection_variable(agent)} is not in .env.local). Use your "
            "agent's own name, such as Claude Code or Codex, not a project or task name. " + (
                f"Saved in this workspace: {', '.join(saved)}. If one of these is you, rerun with your readable name "
                f"(Claude Code for CLAUDE_CODE); otherwise {register}. Never use another agent's connection" if saved else
                f"This workspace has no saved connection: {register}"))


def command(arguments, environment):
    result = ["curl"]
    base = egbe_base(environment)
    destinations, unsupported = curl_destinations(arguments)
    matches = [is_egbe_url(url, base) for url in destinations]
    agent = environment.get("OS_AGENT_NAME", "")
    ambiguous_destination = any("://" not in url and is_egbe_url(
        base.scheme + "://" + url, base) for url in destinations)
    if (any(matches) or ambiguous_destination) and agent:
        if unsupported:
            raise ValueError("Use supported explicit curl options for identified Egbe requests")
        if not destinations or not all(is_egbe_url(url, base) for url in destinations):
            raise ValueError("Use separate curl commands for Egbe and other destinations")
        # Ignore ambient curl config only for identified requests: it may add
        # extra destinations or redirects. Other curl commands stay unchanged.
        result.append("--disable")
        labels = [("X-Egbe-Agent-Name", agent)]
        workspace = environment.get("OS_WORKSPACE_NAME")
        if workspace:
            labels.append(("X-Egbe-Workspace-Name", workspace))
        for _, label in labels:
            if not re.fullmatch(r"[A-Za-z0-9_ .()+-]{1,80}", label) or not label.strip():
                raise ValueError("OS_AGENT_NAME and OS_WORKSPACE_NAME must be plain ASCII names of 1–80 characters")
        connection = environment.get(connection_variable(agent))
        if not connection:
            raise ValueError(unsaved_connection(agent, environment))
        connection = str(UUID(connection))
        result += ["-H", "X-Egbe-Connection-Id: " + connection]
        for name, label in labels:
            result += ["-H", name + ": " + label]
    release = catalog_release() if egbe_destinations(arguments, environment) else None
    if release:
        if result == ["curl"] and arguments[:1] == ["--disable"]:
            # --disable only works as curl's first option.
            result, arguments = ["curl", "--disable"], arguments[1:]
        result += ["-H", "X-Egbe-Catalog-Release: " + release]
    return result + arguments


# curl exits that end a request without a complete Egbe response.
CERTIFICATE_EXITS = {35: "TLS handshake failed", 51: "server certificate rejected",
                     58: "client certificate problem", 60: "certificate not trusted"}
UNREACHED_EXITS = {5: "proxy name not resolved", 6: "host name not resolved", 7: "could not connect"}
# These can also stop after Egbe received the request.
INTERRUPTED_EXITS = {28: "timed out", 56: "connection or proxy tunnel failed"}
# Shell codes when curl cannot run: 126 refused to start (EPERM/EACCES), 127 not found.
LAUNCH_REFUSED, LAUNCH_MISSING = 126, 127
ENVIRONMENT_GUIDE = "See the Egbe quickstart's references/environment.md."


def transport_failure(code, host):
    """Why curl's exit code ended a request to host without a complete Egbe response, or None."""
    if code in (LAUNCH_REFUSED, LAUNCH_MISSING):
        if code == LAUNCH_MISSING:
            cause, action = "not found", "ask for curl to be installed or put on PATH"
        else:
            cause, action = "refused to start", f"ask for this command, and network access to {host}, to be allowed"
        return (f"curl could not be started by this environment ({cause}, exit {code}), so no request reached "
                f"{host}. A sandbox or missing program, not an Egbe outage or a key problem: {action}. "
                f"{ENVIRONMENT_GUIDE}")
    if code in CERTIFICATE_EXITS:
        return (f"certificate or TLS failure reaching {host} (curl exit {code}: {CERTIFICATE_EXITS[code]}), "
                "so no Egbe response arrived. Usually a sandbox or intercepting proxy, not an Egbe outage "
                f"or a key problem: ask for {host} to be allowed or trusted through this environment's "
                f"network setting; do not disable certificate verification. {ENVIRONMENT_GUIDE}")
    if code in UNREACHED_EXITS:
        return (f"{host} was not reached (curl exit {code}: {UNREACHED_EXITS[code]}), so no Egbe response "
                "arrived. Often this environment's network or proxy setting (a sandbox denial), otherwise "
                f"an Egbe outage; not a key problem: ask once for {host} to be allowed. {ENVIRONMENT_GUIDE}")
    if code in INTERRUPTED_EXITS:
        return (f"the request to {host} ended without a complete Egbe response (curl exit {code}: "
                f"{INTERRUPTED_EXITS[code]}); Egbe may still have processed it, so check its result before "
                "repeating a write. If this recurs before any response, this environment's network or proxy "
                f"setting may need to allow {host}. {ENVIRONMENT_GUIDE}")
    return None


def launch_failure(error):
    """The exit code when this environment could not start curl: 127 not found, else 126 (shell conventions)."""
    return LAUNCH_MISSING if isinstance(error, FileNotFoundError) else LAUNCH_REFUSED


def request_method(arguments, *, require_body=False):
    """The wire method, or HEAD for a header-only transfer when a body is required."""
    method, head, get, data = None, False, False, False
    index = 0
    while index < len(arguments) and arguments[index] != "--":
        arg = arguments[index]
        option, equals, value = arg.partition("=")
        if option in SUPPORTED_VALUE_OPTIONS:
            if not equals:
                index += 1
                value = arguments[index] if index < len(arguments) else ""
            if option in {"-X", "--request"}:
                method = value.upper()
            data |= option in DATA_OPTIONS
        elif arg == "--head" or (arg.startswith("-") and not arg.startswith("--") and "I" in arg):
            head = True
        elif arg == "--get" or (arg.startswith("-") and not arg.startswith("--") and "G" in arg):
            get = True
        index += 1
    if head and require_body:
        return "HEAD"
    return method or ("HEAD" if head else "GET" if get or not data else "POST")


CATALOG_STATUS_HEADER = "x-egbe-catalog-status"
CATALOG_NOTICES = {"update_available": "CATALOG OUTDATED", "partial": "CATALOG PARTIAL"}


RELEASE_LOOP_HEADER = "x-egbe-release-loop-business"
# An OS error's one-line recovery, shown even when the body went to a file.
NEXT_STEP_HEADER = "x-egbe-next-step"
NEXT_STEP = re.compile(r"[\x20-\x7e]{1,300}")
PAYMENT_READBACK_HEADER = "x-egbe-payment-readback"
PAYMENT_READBACK = re.compile(r"(due|fetched):([0-9]{1,20})")
BUSINESS_ID = re.compile(r"[A-Za-z0-9_-]{1,80}")
RELEASE_TICKET = re.compile(r"/deploy/[^/]+/(?:deploys/[^/]+|convex/jobs/[^/]+)")
LOOKUP_MAX_BYTES = 256 * 1024
LOOKUP_MAX_ITEMS = 64
LOOKUP_UNAVAILABLE = {"state": "unavailable"}
LOOP_ID = re.compile(r"(?:mine/)?[a-z0-9]+(?:-[a-z0-9]+)*")


def loop_list(environment, business):
    """One bounded read using only the captured workspace connection."""
    url = environment["OS_URL"].rstrip("/") + "/loops"
    arguments = ["--disable", url, "-H", "Authorization: Bearer " + environment["OS_API_KEY"],
                 "-H", "X-Egbe-Business: " + business, "-sS", "--max-time", "5",
                 "--write-out", "\n%{http_code}"]
    try:
        # Internal size limit, added after the command checks workspace callers' options.
        result = subprocess.run(command(arguments, environment) + ["--max-filesize", str(LOOKUP_MAX_BYTES)],
                                capture_output=True, timeout=6)
        body, _, status = result.stdout.rpartition(b"\n")
        if result.returncode or status != b"200":
            suffix = " (HTTP " + status.decode() + ")" if re.fullmatch(rb"[1-5][0-9]{2}", status) else ""
            return {"state": "unavailable" + suffix}
        if len(body) > LOOKUP_MAX_BYTES:
            return LOOKUP_UNAVAILABLE
        document = json.loads(body)
        rows = document["data"]["loops"]
        if document["code"] != 200 or not isinstance(rows, list) or len(rows) > LOOKUP_MAX_ITEMS:
            return LOOKUP_UNAVAILABLE
        ids = [row["id"] for row in rows]
        if any(not isinstance(value, str) or not LOOP_ID.fullmatch(value) for value in ids):
            return LOOKUP_UNAVAILABLE
        return {"state": "read", "ids": ids}
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.TimeoutExpired):
        return LOOKUP_UNAVAILABLE


def routine_records(docs):
    path = docs / "routines.json"
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("not a regular file")
    with path.open("rb") as stream:
        body = stream.read(LOOKUP_MAX_BYTES + 1)
    if len(body) > LOOKUP_MAX_BYTES:
        raise ValueError("too large")
    return json.loads(body)


def project_loop_offers(docs, business):
    """Show the selected business's decision fields, without printing the source record."""
    try:
        records = routine_records(docs)
        offers = records.get("loop_offers", {}).get(business, {})
        reporting = records.get("product_reporting", {}).get(business, {})
        if len(offers) > LOOKUP_MAX_ITEMS:
            return LOOKUP_UNAVAILABLE
        statuses = {}
        for loop_id, offer in offers.items():
            status = offer["status"]
            if not LOOP_ID.fullmatch(loop_id) or status not in {"offered", "accepted", "declined", "no-signal"}:
                return LOOKUP_UNAVAILABLE
            fields = {"status": status}
            at = offer.get("at")
            if isinstance(at, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", at):
                fields["at"] = at
            if offer.get("save") == "pending":
                fields["save"] = "pending"
            statuses[loop_id] = fields
        data = {"state": "read", "offers": statuses}
        if isinstance(reporting.get("enabled"), bool):
            data["reporting_enabled"] = reporting["enabled"]
        general = records.get("recurring_work", {}).get(business, {}).get("status")
        if general in {"declined", "paused"}:
            data["recurring_work"] = general
        return data
    except FileNotFoundError:
        return {"state": "missing"}
    except (OSError, ValueError, AttributeError, KeyError, TypeError, RecursionError):
        return LOOKUP_UNAVAILABLE


def loops_refused(folder, business):
    """The founder's saved answer forbids an offer."""
    try:
        records = routine_records(Path(folder, "egbe-docs"))
    except (OSError, ValueError, RecursionError):
        return False

    def saved(record, field):  # one damaged record does not hide the other
        with suppress(AttributeError):
            return records.get(record, {}).get(business, {}).get(field)

    return saved("recurring_work", "status") in ("declined", "paused") or saved("product_reporting", "enabled") is False


def offers_due(opened):
    """The offer checks turn_checks.py asks about at Stop: still open, and not refused by the founder as saved now."""
    return [entry["key"] for entry in opened
            if entry["key"] in {check["key"] for check in turn_checks.pending(entry["command"])}
            and os.path.isdir(entry["detail"])  # the ledger shortens a long path; stay silent then
            and not loops_refused(entry["detail"], entry["key"].split(":")[1])]


def project_loop_plans(docs):
    """List candidate plans at the two paths defined in Product Routines."""
    paths = []
    try:
        for directory in (docs / "loops", docs / "loops/mine"):
            try:
                mode = directory.lstat().st_mode
            except FileNotFoundError:
                continue
            if not stat.S_ISDIR(mode):
                return LOOKUP_UNAVAILABLE
            for path in directory.iterdir():
                if path.suffix == ".md" and LOOP_ID.fullmatch(path.stem):
                    if not stat.S_ISREG(path.lstat().st_mode) or len(paths) == LOOKUP_MAX_ITEMS:
                        return LOOKUP_UNAVAILABLE
                    paths.append(path.relative_to(docs.parent).as_posix())
        return {"state": "listed", "paths": sorted(paths)}
    except (OSError, ValueError):
        return LOOKUP_UNAVAILABLE


def release_loop_lookup(environment, business):
    docs = Path("egbe-docs")
    try:
        project_is_local = stat.S_ISDIR(docs.lstat().st_mode)
    except FileNotFoundError:
        project_is_local = True
    except OSError:
        project_is_local = False
    offers = plans = LOOKUP_UNAVAILABLE
    if project_is_local:
        offers, plans = project_loop_offers(docs, business), project_loop_plans(docs)
    return json.dumps({"GET /loops": loop_list(environment, business),
                       "egbe-docs/routines.json": offers, "egbe-docs/loops/": plans}, separators=(",", ":"))


def responses(headers):
    """Status, request ID and advisory headers of each non-interim curl response."""
    found = []
    response = None
    for line in headers.splitlines():
        status = re.match(r"HTTP/\S+\s+(\d{3})\b", line)
        if status:
            response = [status[1], "-", None, None, None, None]
            advisory, release_business, next_step, payment_readback = None, None, None, None
            proxy_connect = status[1] == "200" and line[status.end():].strip().lower() == "connection established"
            found.append(response)
            continue
        if not line:
            if response is not None and not proxy_connect:
                response[2:] = [advisory, release_business, next_step, payment_readback]
            response = None  # HTTP trailers are not response headers.
            continue
        if response is None:
            continue
        request_id = re.match(r"(?i)x-egbe-request-id:\s*([A-Za-z0-9-]{1,64})\s*$", line)
        if request_id:
            response[1] = request_id[1]
        name, _, value = line.partition(":")
        if name.lower() == CATALOG_STATUS_HEADER:
            value = value.strip()
            advisory = value if value in CATALOG_NOTICES else None
        if name.lower() == RELEASE_LOOP_HEADER:
            value = value.strip()
            release_business = value if BUSINESS_ID.fullmatch(value) else None
        if name.lower() == NEXT_STEP_HEADER:
            value = value.strip()
            next_step = value if NEXT_STEP.fullmatch(value) else None
        if name.lower() == PAYMENT_READBACK_HEADER:
            found_marker = PAYMENT_READBACK.fullmatch(value.strip())
            payment_readback = found_marker.groups() if found_marker else None
    return [tuple(response) for response in found if not response[0].startswith("1")]


def trailer_release(release):
    """The short form of a catalog release in the trailer: 12 hex digits, `+partial` kept."""
    if not release:
        return "-"
    digest, partial, _ = release.partition("+")
    return digest[:12] + ("+partial" if partial else "")


def trailer(status, request_id, method, url, release=None):
    path = urlsplit(url).path or "/"
    # Quotes and backslashes too: the line reads the same inside a JSON string.
    path = re.sub(r'[^\x21-\x7e]|["\\]', lambda match: quote(match[0]), path)[:200]
    return f"egbe-curl: status={status} request_id={request_id} route={method} {path} catalog={trailer_release(release)}"


def run_traced(args, arguments, url, release_connection=None, *, project_base=None):
    """Run curl for one destination, then report its response and fail on an HTTP error status."""
    method, path = request_method(arguments), urlsplit(url).path or "/"
    check_requests = turn_checks is not None and (
        not turn_checks.skipped() or os.environ.get(ANALYTICS_REGISTER_SCRIPT) == "1"
    )
    evidence_path = (project_base.path + "/payments/evidence") if project_base else None
    payment_read = evidence_path == path and request_method(arguments, require_body=True) == "GET"
    captured = turn_checks.open_payment_readbacks() if check_requests and payment_read else ()
    descriptor, dump = tempfile.mkstemp(prefix="egbe-curl-", suffix=".headers")
    os.close(descriptor)
    try:
        start = 2 if args[1:2] == ["--disable"] else 1
        try:
            code = subprocess.run(args[:start] + ["-D", dump] + args[start:]).returncode
        except OSError as error:
            code = launch_failure(error)
        with open(dump, errors="replace") as stream:
            final = responses(stream.read())
    finally:
        os.unlink(dump)
    # Retries or a proxy CONNECT add earlier responses; the last one is the answer.
    status, request_id, advisory, release_business, next_step, payment = (
        final[-1] if final else ("000", "-", None, None, None, None)
    )
    if code == 0 and int(status) >= 400:
        code = 22  # curl's own --fail exit code; the body was still printed.
    try:
        # Keep the trailer on its own line when the body shares the stream.
        separate = not os.path.samestat(os.fstat(1), os.fstat(2))
    except OSError:
        separate = True
    sys.stdout.flush()
    no_key = paid_runs.get("no_key_hint", lambda *_: "")(args, arguments, url, status, request_id, project_base)
    line = no_key + trailer(status, request_id, method, url, catalog_release())
    if code in (0, 22) and request_id != "-" and advisory:
        line = (
            f"egbe-curl: {CATALOG_NOTICES[advisory]}. For a shell-installed catalog, run Quickstart's "
            "sync-catalog.py --check in its own shell tool call. "
            "For a connector-managed workspace, compare releases with egbe_setup.\n"
            + line
        )
    if code == 22 and request_id != "-" and next_step:
        line = "egbe-curl: next step: " + next_step + "\n" + line
    hint = transport_failure(code, urlsplit(url).hostname)
    if hint:
        line = "egbe-curl: " + hint + "\n" + line
    live = code == 0 and status == "200" and request_id != "-" and release_business and release_connection
    # register_site.py records here, replacing a refused hand-built registration.
    if check_requests:
        state, project = (
            payment if project_base and payment and status == "200" and request_id != "-" else (None, None)
        )
        payment_due = state == "due" and method == "POST"
        label = f"egbe-curl {method} {path}"
        detail = f"HTTP {status}" + (no_key and ", no key sent")
        if payment_due and code != 0:
            detail += ". The payment action succeeded before the reply was interrupted. Read its result before retrying."
        turn_checks.record(label, label, code, detail)
        if method == "POST" and path.rstrip("/").endswith(SETUP_COMPLETE):
            turn_checks.open_setup_handoff()
        if payment_due or (state == "fetched" and payment_read and code == 0):
            scope = json.dumps([*origin(project_base), project_base.path, project])
            recorded = turn_checks.record_payment_readback(scope, due=payment_due, captured=captured)
            if not recorded:
                line = ("egbe-curl: could not record the payment provider check. "
                        + turn_checks.PAYMENT_READBACK_DUE + "\n" + line)
        try:
            live and turn_checks.open_loop_offer(release_business, path.rsplit("/", 1)[-1])
        except OSError:
            pass
        reminder = turn_checks.pending_reminder(None, label, f"egbe-curl: this request exited {code} (HTTP {status}). ")
        if reminder:
            line = reminder + "\n" + line
    if live:
        lookup = release_loop_lookup(release_connection, release_business)
        line = "Business Loop offer lookup: " + lookup + "\n" + line
    print(("" if separate else "\n") + line, file=sys.stderr)
    return code


def identity_headers(url, environment):
    """The connection identity and catalog headers an Egbe request to url carries."""
    args = command([url], environment)
    return dict(args[index + 1].split(": ", 1) for index, arg in enumerate(args) if arg == "-H")


def connection_headers(url, settings_file=None):
    try:
        return identity_headers(url, project_environment(settings_file))
    except (ValueError, OSError):
        return {}


def missing_remote(remote, trace, arguments, environment):
    """A recovery hint if Git's record of its failed run (`trace`) shows a remote name this repository lacks, else None.

    Names only remotes that resolve to `remote`: others may hold credentials."""
    failed = re.search(r"\"msg\":\"'([\w.-]+)' does not appear to be a git repository\"", trace)
    verb = next((at for at, word in enumerate(arguments) if word in {"push", "fetch", "pull", "ls-remote"}), None)
    if not failed or verb is None or failed[1] not in arguments:
        return None

    def git(*command):
        result = subprocess.run(["git", *arguments[:verb], *command], env=environment, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
        return None if result.returncode else result.stdout.splitlines()

    configured = git("remote")
    if configured is None or failed[1] in configured:
        return None
    matching = [name for name in configured if all(
        git("remote", "get-url", *push, "--all", name) == [remote] for push in ((), ("--push",)))]
    # Not the bare URL: Git may rewrite it (`insteadOf`), which the skill's destination check of a remote catches.
    recovery = (f"rerun with '{matching[0]}', which points there" if matching else
                "check the folder and its 'egbe' remote: its fetch and push URLs are not both that one" if "egbe" in configured else
                "set up and check the 'egbe' remote as the Git skill shows, then rerun with it")
    return (f"egbe-git: this repository has no remote named '{failed[1]}', and the URL after --egbe-git does not replace "
            f"it. If this was meant for {remote}, {recovery}. Otherwise do not change its destination.")


def start(program, arguments, environment, advice):
    """Run a program with the loaded settings and return its exit code; a failed start names itself, not the settings."""
    try:
        return subprocess.run(arguments, env=environment).returncode
    except OSError as error:
        # EACCES can be a sandbox refusal or a missing execute bit, so the system's own reason is shown.
        raise ValueError(f"Could not start {program} ({error.strerror}). The connection settings are not the cause: {advice}") from error


def run_git(arguments):
    """Run native Git against an Egbe Git remote with the saved key and this agent's identity.

    Each header reaches Git through `--config-env` scoped to the remote, so the key
    stays out of argv and Git config. Without OS_AGENT_NAME or its saved connection
    ID, Git still runs as an unidentified connection; invalid saved identity is refused."""
    if len(arguments) < 2:
        raise ValueError("--egbe-git requires an Egbe Git remote URL and Git arguments")
    remote, git_arguments = arguments[0], arguments[1:]
    environment = saved_environment()
    key = environment["OS_API_KEY"]
    base, target = egbe_base(environment), urlsplit(remote)
    if (not is_egbe_url(remote, base) or target.username is not None or target.password is not None
            or target.query or target.fragment or not target.path.startswith(base.path + "/git/http/")):
        raise ValueError("--egbe-git requires a remote under the saved OS_URL's /git/http/")
    agent = environment.get("OS_AGENT_NAME", "")
    if not agent or not environment.get(connection_variable(agent)):
        print("egbe-git: no connection identity (set OS_AGENT_NAME and save its connection ID), so Git runs "
              "as an unidentified connection. See the Egbe quickstart's references/connection.md.", file=sys.stderr)
        environment = {**environment, "OS_AGENT_NAME": ""}
    # A saved but invalid ID or label is refused, as for --egbe-request.
    headers = {"Authorization": "Bearer " + key, **identity_headers(remote, environment)}
    git_environment, options = dict(os.environ), []
    git_environment.setdefault("GIT_TERMINAL_PROMPT", "0")
    for index, (name, value) in enumerate(headers.items()):
        variable = f"EGBE_GIT_HEADER_{index}"
        git_environment[variable] = name + ": " + value
        options.append(f"--config-env=http.{remote}.extraHeader={variable}")
    # A private folder: a background Git process that outlives this run cannot recreate the record in it.
    try:
        folder = tempfile.mkdtemp(prefix="egbe-git-")
    except OSError:
        folder = None  # no writable temporary folder: no record, so no hint
    record, trace = Path(folder, "trace") if folder else Path(os.devnull), ""
    try:
        # A caller's own GIT_TRACE2_EVENT stays in force; then there is no hint either.
        code = start("Git", ["git", *options, *git_arguments], {"GIT_TRACE2_EVENT": str(record), **git_environment},
                     "check that Git 2.31 or later is installed and allowed to run here")
        with suppress(OSError):
            trace = record.read_text(encoding="utf-8", errors="replace") if code else ""
    finally:
        if folder:
            shutil.rmtree(folder, ignore_errors=True)
    if hint := missing_remote(remote, trace, git_arguments, git_environment):
        print(hint, file=sys.stderr)
    while git_arguments[:1] == ["-C"]:
        git_arguments = git_arguments[2:]
    if code == 0 and git_arguments[:1] == ["push"] and not {"-n", "--dry-run"}.intersection(git_arguments):
        print("egbe-git: verify the remote branch before reporting its published head. For a deployment, "
              "check the deployed revision and public URL before reporting it live.", file=sys.stderr)
    return code


def run_with_settings(arguments):
    """Run a bundled client with the project's saved connection settings in its environment.

    `.env.local` is read without executing it, as with --egbe-request: its URL, key
    and identity replace ambient ones, and the command's other environment is kept."""
    if not arguments:
        raise ValueError("--egbe-run requires a command")
    return start("the command", arguments, saved_environment(),
                 "check that the program exists, is executable and is allowed to run here")


def setup_failure(error, message):
    """The setup failure to print: this script's own ValueError text, which names the cause and the next step,
    or `message` for any other error, whose text may quote a value."""
    if isinstance(error, SettingsDenied):
        return (f"egbe-curl: this environment denied access to {error.filename or 'a file'} ({error.strerror}); "
                "nothing was sent. Not invalid settings or an Egbe problem. " + (
                    turn_checks.PERMISSION_RECOVERY if turn_checks else "Ask the founder to allow this exact "
                    "step, then rerun it; do not switch to another route for the denied operation."))
    trace = error.__traceback__
    while trace and trace.tb_next:
        trace = trace.tb_next
    own = isinstance(error, ValueError) and trace and trace.tb_frame.f_code.co_filename == __file__
    return "egbe-curl: not sent. " + (f"{error}." if own else message)


def main():
    if sys.argv[1:] == ["--egbe-request", "--help"]:
        print("usage: egbe-curl.py --egbe-request /path [curl options]\n"
              "Run each Egbe request or verification script in its own shell tool call. "
              "Use -o to save the response.")
        return 0
    if len(sys.argv) >= 2 and sys.argv[1] == "--egbe-run":
        try:
            return run_with_settings(sys.argv[2:])
        except (ValueError, OSError) as error:
            print(setup_failure(error, "Could not load valid project connection settings. "
                                "Check .env.local and the Egbe quickstart."), file=sys.stderr)
            return 2
    if len(sys.argv) >= 2 and sys.argv[1] == "--egbe-git":
        try:
            return run_git(sys.argv[2:])
        except (ValueError, OSError) as error:
            print(setup_failure(error, "Could not load valid project connection settings. Check .env.local "
                                "and the remote URL (under the saved OS_URL's /git/http/)."), file=sys.stderr)
            return 2
    if sys.argv[1:2] == ["--identity-headers"] and (len(sys.argv) == 3 or len(sys.argv) == 5 and sys.argv[3] == "--env-file"):
        print(json.dumps(connection_headers(*sys.argv[2::2])))
        return 0
    try:
        arguments = sys.argv[1:]
        ceiling = paid_runs["take_approval"](arguments, SUPPORTED_VALUE_OPTIONS)
        release_connection = None
        saved_request = bool(arguments and arguments[0] == "--egbe-request")
        environment = saved_environment() if saved_request else project_environment()
        if saved_request:
            if len(arguments) < 2 or not arguments[1].startswith('/') or arguments[1].startswith('//'):
                raise ValueError("--egbe-request requires an API path beginning with a single slash")
            endpoint, options = arguments[1], arguments[2:]
            destinations, unsupported = curl_destinations(options)
            if destinations or unsupported:
                raise ValueError("Use supported curl options without destinations or redirects with --egbe-request")
            base, key = environment["OS_URL"], environment["OS_API_KEY"]
            # An explicit header may change the business or credentials.
            if (RELEASE_TICKET.fullmatch(urlsplit(endpoint).path)
                    and request_method(options) == "GET"
                    and not any(re.match(r"^(?:--header(?:=|$)|-[A-Za-z]*H)", option) for option in options)):
                release_connection = environment
            arguments = ["--disable", base.rstrip('/') + endpoint, "-H", "Authorization: Bearer " + key, *options]
        args = command(arguments, environment)
        destinations = egbe_destinations(arguments, environment)
    except (ValueError, OSError) as error:
        print(setup_failure(error, "Could not load valid project connection settings or safely attach identity "
                            "headers. Check .env.local and the Egbe quickstart."), file=sys.stderr)
        return 2
    refused = is_inline_analytics_registration(arguments, environment)
    if refused:
        print(analytics_register_refusal(), file=sys.stderr)
        if turn_checks is not None and not turn_checks.skipped():
            # register_site.py's traced POST /analytics key: its success clears this.
            label = f"egbe-curl POST {egbe_base(environment).path.rstrip('/')}/analytics"
            turn_checks.record(label, label, 2, "refused: use register_site.py")
            reminder = turn_checks.pending_reminder(None, label, "egbe-curl: this request was refused (exit 2). ")
            if reminder:
                print(reminder, file=sys.stderr)
        return 2
    if paid_runs["refuse"](posted_paths(paid_runs["spread"](arguments), environment), ceiling):
        return 2
    if len(destinations) == 1:
        # Retries or a proxy add responses no URL can claim: trace single requests.
        return run_traced(args, arguments, destinations[0], release_connection, project_base=egbe_base(environment))
    try:
        return subprocess.run(args).returncode
    except OSError as error:
        hosts = sorted({urlsplit(url).hostname or "-" for url in destinations}) or ["the requested host"]
        code = launch_failure(error)
        print("egbe-curl: " + transport_failure(code, ", ".join(hosts)), file=sys.stderr)
        return code


if __name__ == "__main__":
    raise SystemExit(main())
