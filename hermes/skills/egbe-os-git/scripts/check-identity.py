#!/usr/bin/env python3
"""Show the author and committer identities Git would use in this repository.

A missing identity is an answer, not a failure: it prints "not set" and exits 0.
Any other Git error keeps Git's own message and exit code. Nothing is saved.
"""
import os
import subprocess
import sys


def git(*arguments):
    # Untranslated messages, so a missing identity can be told from other errors.
    return subprocess.run(["git", *arguments], env={**os.environ, "LC_ALL": "C"}, capture_output=True,
                          encoding="utf-8", errors="replace")


def main():
    # Names can be non-ASCII; a Windows or C-locale stream may not encode them.
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    # Outside a repository Git also reports a missing identity, so check that first.
    repository = git("rev-parse", "--git-dir")
    if repository.returncode:
        sys.stderr.write(repository.stderr)
        return repository.returncode
    code, missing = 0, False
    for role in ("author", "committer"):
        result = git("var", f"GIT_{role.upper()}_IDENT")
        if result.returncode == 0:
            print(f"{role}: {result.stdout.strip()}")
        elif "Please tell me who you are" in result.stderr:
            missing = True
            reason = result.stderr.strip().splitlines()[-1].replace("fatal: ", "", 1)
            print(f"{role}: not set ({reason})")
        else:
            code = result.returncode
            print(f"{role}: {result.stderr.strip()}", file=sys.stderr)
    if missing:
        print("Keep any value already configured. Save only what is missing, approved for this project, "
              "in this repository only:\n"
              '  git config --local user.name "<name>"\n'
              '  git config --local user.email "<email>"')
    return code


if __name__ == "__main__":
    sys.exit(main())
