#!/usr/bin/env python3
"""Scan the active surfaces for leftover references to the removed runtime.

``skills/debate-paseo/**`` is kept on disk as inert archive material: its source, its tests and
its references are allowed to name the runtime, because nothing loads them any more. Everything
else in the repo — skills, references, scripts, docs, root index files — must be clean, so a
regression (a new line re-introducing the runtime into a live surface) turns this scan red.

Allowlist (path prefixes / globs, matched against the repo-relative path):

* ``skills/debate-paseo/**``          — the archived skill itself (pre-archive location)
* ``archive/debate-paseo/**``         — the archived skill itself (current location)
* ``**/*.bak-*``, ``**/*.orig``       — editor/backup copies, never loaded
* ``**/LESSONS.md``                   — the operator's lesson log, historical record
* ``skills/magpie-ops/tests/scan_active_paseo.py`` — this scanner names the pattern on purpose
* ``skills/magpie-ops/tests/test_pi_only_orchestration.py`` — asserts the pattern is absent

Usage:

    python3 skills/magpie-ops/tests/scan_active_paseo.py            # repo default
    python3 skills/magpie-ops/tests/scan_active_paseo.py <root>

Exit 0 = no active reference. Exit 1 = at least one ``path:line: text`` hit outside the allowlist.
"""

from __future__ import annotations

import fnmatch
import os
import sys

REPO = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, os.pardir)
)
PATTERN = "paseo"
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache", ".pytest_cache"}
ALLOW_PREFIXES = ("skills/debate-paseo/", "archive/debate-paseo/")
ALLOW_GLOBS = (
    "*/.bak-*",
    "*.bak-*",
    "*.orig",
    "*/LESSONS.md",
    "LESSONS.md",
    "skills/magpie-ops/tests/scan_active_paseo.py",
    "skills/magpie-ops/tests/test_pi_only_orchestration.py",
)
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ico", ".zip", ".gz", ".pyc"}


def allowed(rel):
    if any(rel.startswith(prefix) for prefix in ALLOW_PREFIXES):
        return True
    return any(fnmatch.fnmatch(rel, glob) for glob in ALLOW_GLOBS)


def hits(root, pattern=PATTERN):
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if allowed(rel) or os.path.splitext(name)[1].lower() in BINARY_SUFFIXES:
                continue
            try:
                with open(full, "rb") as fh:
                    blob = fh.read()
            except OSError:
                continue
            if b"\x00" in blob:
                continue
            try:
                text = blob.decode("utf-8")
            except UnicodeDecodeError:
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                if pattern in line.lower():
                    found.append((rel, lineno, line.strip()[:200]))
    return found


def main(argv):
    root = os.path.abspath(argv[1] if len(argv) > 1 else REPO)
    if not os.path.isdir(root):
        print("not a directory: %s" % root)
        return 2
    found = hits(root)
    for rel, lineno, line in found:
        print("%s:%d: %s" % (rel, lineno, line))
    if found:
        print("\n%d active reference(s) to the removed runtime — fix the surface, not the scan"
              % len(found))
        return 1
    print("OK    no active reference outside the archive allowlist (%s)" % root)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
