#!/usr/bin/env python3
"""skill-source-check.py — query-only ownership/exposure/link gate for this skill collection.

The collection reaches harnesses through five different surfaces (source repo, symlink, local copy,
generated index, third-party package). Hashing every file and calling the differences "drift" is wrong
on four of those five. This gate instead reads a manifest that *declares* the owner of each skill and
the fields that must stay equal, then checks exactly that.

Reads the filesystem and the manifest. Never calls magpie, never imports a package, never writes.

    python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json
    python3 skills/magpie-ops/scripts/skill-source-check.py --manifest ... --strict   # UNCLASSIFIED fails too

When the manifest carries an ``indexCheck`` object, the gate also walks ``skills/*/SKILL.md`` and fails
if a source-repo skill is missing from README.md or from the numbered SKILLS.md table — the manifest
only covers skills exposed to a harness, so it is never the list of what the repo ships. The same walk
rejects a frontmatter plain scalar with ``: `` or `` #`` inside: the lenient in-house parser accepts it,
a strict YAML loader (pi, Claude, Cursor) refuses the whole block, so the skill would never load.

Exit codes: 0 ok, 1 drift, 2 usage/manifest error, 3 unclassified entries (only with --strict).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

OWNERS = {"source-repo", "symlink", "copy", "generated", "third-party"}
EXPOSURE_TYPES = {"symlink", "copy", "generated"}
ROOT_DEFAULTS = {
    "repo": {"env": "SKILLS_REPO", "default": ".."},
    "library": {"env": "MAGPIE_LIBRARY", "default": "~/.config/magpie/library/skills"},
    "agents": {"env": "AGENTS_SKILLS", "default": "~/.agents/skills"},
}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
FM_KEY_RE = re.compile(r"^([A-Za-z0-9_.-]+):\s*(.*)$")
BLOCK_SCALAR_RE = re.compile(r"^([|>])([+-]?)(\d*)$")
INDEX_NAME_COLUMN_RE = r"^\|\s*\d+\s*\|\s*`%s`\s*\|"


class ManifestError(Exception):
    pass


def norm_ws(value):
    return " ".join(str(value).split())


def block_scalar_value(style, chomp, raw_lines):
    """Fold a YAML block scalar's indented lines into the value they denote.

    `>` folds single line breaks into spaces (a blank line stays a break) and `|` keeps them.
    """
    body = list(raw_lines)
    while body and not body[-1].strip():
        body.pop()
    indent = None
    for line in body:
        if line.strip():
            indent = len(line) - len(line.lstrip(" \t"))
            break
    if indent is None:
        return ""
    body = [line[indent:] for line in body]
    if style == "|":
        text = "\n".join(body)
    else:
        parts = []
        previous_blank = True
        for line in body:
            if not line.strip():
                parts.append("\n")
                previous_blank = True
                continue
            if parts and not previous_blank:
                parts.append(" ")
            parts.append(line)
            previous_blank = False
        text = "".join(parts)
    if chomp == "-":
        return text.strip()
    return text.rstrip("\n") + "\n" if text else text


def parse_frontmatter(path):
    """Return the top-level scalar keys of a YAML frontmatter block (enough for name/description).

    Block scalars (`description: >` / `|` plus their indented lines) are returned as the folded text
    they denote. Keeping the literal marker would compare `>` against the copy's real description and
    report drift between two identical descriptions.
    """
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    except OSError as exc:
        raise ManifestError("cannot read %s: %s" % (path, exc))
    if not lines or lines[0].strip() != "---":
        return {}
    out = {}
    key = None
    index = 1
    while index < len(lines):
        line = lines[index]
        if line.strip() == "---":
            return out
        if not line.strip():
            index += 1
            continue
        match = FM_KEY_RE.match(line)
        if match and not line.startswith((" ", "\t")):
            key = match.group(1)
            raw = match.group(2).strip()
            block = BLOCK_SCALAR_RE.match(raw)
            if not block:
                out[key] = raw.strip('"').strip("'")
                index += 1
                continue
            style, chomp = block.group(1), block.group(2)
            body = []
            index += 1
            while index < len(lines):
                candidate = lines[index]
                if candidate.strip() and not candidate.startswith((" ", "\t")):
                    break
                body.append(candidate)
                index += 1
            out[key] = block_scalar_value(style, chomp, body)
            continue
        if key and line.startswith((" ", "\t")):
            out[key] = (out.get(key, "") + " " + line.strip()).strip()
        index += 1
    return out


def markdown_links(path):
    """Yield (line_no, target) for every inline Markdown link outside fenced code."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        in_fence = False
        for lineno, line in enumerate(fh, 1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in LINK_RE.finditer(line):
                yield lineno, match.group(1)


def is_external(target):
    return target.startswith(("http://", "https://", "mailto:", "#", "tel:"))


class Checker:
    def __init__(self, manifest_path, strict=False):
        self.manifest_path = os.path.abspath(manifest_path)
        self.strict = strict
        self.drift = []
        self.notes = []
        self.unclassified = []
        try:
            with open(self.manifest_path, encoding="utf-8") as fh:
                self.manifest = json.load(fh)
        except OSError as exc:
            raise ManifestError("cannot read manifest %s: %s" % (manifest_path, exc))
        except ValueError as exc:
            raise ManifestError("manifest is not valid JSON: %s" % exc)
        self.roots = self._resolve_roots()
        self.aliases = self._resolve_aliases()

    # ---- roots -------------------------------------------------------------
    def _resolve_roots(self):
        declared = self.manifest.get("roots") or {}
        base = os.path.dirname(self.manifest_path)
        roots = {}
        for name, defaults in ROOT_DEFAULTS.items():
            entry = declared.get(name) or {}
            env = entry.get("env", defaults["env"])
            raw = os.environ.get(env) or entry.get("default") or defaults["default"]
            path = os.path.expanduser(raw)
            if not os.path.isabs(path):
                path = os.path.normpath(os.path.join(base, path))
            roots[name] = path
        return roots

    def _resolve_aliases(self):
        """Additional checkouts of this same collection that aliases may legitimately point at.

        A symlink in ~/.agents or the magpie library targets one checkout of the collection. When the
        gate is run from an isolated worktree, those links still point at the primary checkout; that is
        the same canonical path in a different root, not drift. Aliases are declared (never inferred).
        """
        declared = self.manifest.get("repoAliases") or {}
        env = declared.get("env", "SKILLS_REPO_ALIASES")
        raw = os.environ.get(env)
        values = raw.split(os.pathsep) if raw else (declared.get("default") or [])
        aliases = []
        for value in values:
            path = os.path.expanduser(value)
            if not os.path.isabs(path):
                path = os.path.normpath(os.path.join(os.path.dirname(self.manifest_path), path))
            aliases.append(os.path.realpath(path))
        return aliases

    def surface_path(self, surface, rel):
        if surface not in self.roots:
            raise ManifestError("exposure uses unknown surface %r" % (surface,))
        return os.path.normpath(os.path.join(self.roots[surface], rel))

    @staticmethod
    def skill_file(target):
        """An exposure 'path' names a skill directory; content lives in its SKILL.md."""
        if os.path.isdir(target) and os.path.isfile(os.path.join(target, "SKILL.md")):
            return os.path.join(target, "SKILL.md")
        return target

    # ---- checks ------------------------------------------------------------
    def run(self):
        skills = self.manifest.get("skills")
        if not isinstance(skills, dict) or not skills:
            raise ManifestError("manifest has no 'skills' map")
        for name, entry in skills.items():
            self._check_skill(name, entry)
        self._check_links()
        self._check_index(skills)
        self._check_unclassified(skills)
        return self

    def _check_skill(self, name, entry):
        owner = entry.get("owner")
        if owner not in OWNERS:
            raise ManifestError("skill %r has owner %r, expected one of %s"
                                % (name, owner, sorted(OWNERS)))
        source_rel = entry.get("source")
        if not source_rel:
            if owner in ("source-repo", "symlink", "generated"):
                raise ManifestError("skill %r is %s but declares no 'source'" % (name, owner))
            # No repo counterpart (local copy or third-party package): content is never compared,
            # only the declared surface, the declared description assertions and existence.
            for index, exposure in enumerate(entry.get("exposure") or []):
                label = "%s.exposure[%d]" % (name, index)
                target = self.surface_path(exposure.get("surface"), exposure.get("path") or "")
                if not os.path.exists(target):
                    # A missing target is drift whatever syncState says: `pending` only postpones
                    # the declared-field comparison, never the existence check.
                    self.drift.append("%s: %s does not exist" % (label, target))
                    continue
                if exposure.get("fields"):
                    raise ManifestError("%s: fields need a repo 'source' to compare against" % label)
                target_fields = parse_frontmatter(self.skill_file(target))
                self._check_description_assertions(label, exposure, target_fields,
                                                   exposure.get("syncState") == "pending")
            return
        source = self.surface_path("repo", source_rel)
        if not os.path.isfile(source):
            self.drift.append("%s: declared source %s does not exist" % (name, source_rel))
            return
        source_fields = parse_frontmatter(source)
        self._check_description_assertions(name, entry, source_fields, False)
        for index, exposure in enumerate(entry.get("exposure") or []):
            self._check_exposure(name, index, exposure, source, source_fields)

    def _check_description_assertions(self, label, entry, fields, pending):
        description = norm_ws(fields.get("description") or "")
        for needle in entry.get("descriptionMustContain") or []:
            if norm_ws(needle).lower() not in description.lower():
                self._report(pending, "%s: description does not mention %r" % (label, needle))
        for needle in entry.get("descriptionMustNotContain") or []:
            if norm_ws(needle).lower() in description.lower():
                self._report(pending, "%s: description still mentions %r" % (label, needle))

    def _check_exposure(self, name, index, exposure, source, source_fields):
        label = "%s.exposure[%d]" % (name, index)
        surface = exposure.get("surface")
        kind = exposure.get("type")
        rel = exposure.get("path")
        if kind not in EXPOSURE_TYPES:
            raise ManifestError("%s has type %r, expected one of %s"
                                % (label, kind, sorted(EXPOSURE_TYPES)))
        if not rel:
            raise ManifestError("%s has no 'path'" % label)
        target = self.surface_path(surface, rel)
        pending = exposure.get("syncState") == "pending"

        if kind == "symlink":
            canonical = exposure.get("canonical")
            if not canonical:
                raise ManifestError("%s is a symlink but declares no 'canonical'" % label)
            expected = self.surface_path("repo", canonical)
            if not os.path.islink(target):
                self.drift.append("%s: %s is not a symlink" % (label, target))
                return
            actual = os.path.realpath(target)
            # realpath() still returns a path for a dangling link, so existence has to be checked
            # before canonical equality or an alias match can accept the link.
            if not os.path.exists(actual):
                self.drift.append("%s: %s is a dangling symlink, resolves to %s"
                                  % (label, target, actual))
                return
            if actual == os.path.realpath(expected):
                return
            for alias in self.aliases:
                if actual == os.path.normpath(os.path.join(alias, canonical)):
                    self.notes.append("%s: %s resolves to alternate checkout %s (canonical %s)"
                                      % (label, target, alias, canonical))
                    return
            self._report(pending, "%s: symlink resolves to %s, expected %s"
                         % (label, actual, os.path.realpath(expected)))
            return

        if not os.path.exists(target):
            self.drift.append("%s: %s does not exist" % (label, target))
            return
        fields = exposure.get("fields") or []
        if kind == "generated" and not fields:
            fields = ["description"]
        if exposure.get("model_roster") not in (None, "ignore"):
            raise ManifestError("%s: model_roster may only be 'ignore' (roster is never synced)" % label)
        target_fields = parse_frontmatter(self.skill_file(target))
        for field in fields:
            want = source_fields.get(field)
            got = target_fields.get(field)
            if want is None:
                self._report(pending, "%s: source %s has no %r field" % (label, os.path.basename(source), field))
                continue
            if norm_ws(want) != norm_ws(got):
                self._report(pending, "%s: field %r differs from source (%s)" % (label, field, target))
        self._check_description_assertions(label, exposure, target_fields, pending)

    def _report(self, pending, message):
        if pending:
            self.notes.append(message + " [syncState: pending]")
        else:
            self.drift.append(message)

    def _check_links(self):
        patterns = self.manifest.get("linkCheck") or {}
        globs = patterns.get("globs") or ["skills/**/*.md"]
        import fnmatch
        repo = self.roots["repo"]
        for glob in globs:
            for dirpath, _dirnames, filenames in os.walk(repo):
                for filename in filenames:
                    full = os.path.join(dirpath, filename)
                    rel = os.path.relpath(full, repo)
                    if not fnmatch.fnmatch(rel, glob):
                        continue
                    for lineno, target in markdown_links(full):
                        if is_external(target):
                            continue
                        clean = target.split("#", 1)[0]
                        if not clean:
                            continue
                        resolved = os.path.normpath(os.path.join(os.path.dirname(full), clean))
                        if not os.path.exists(resolved):
                            self.drift.append("%s:%d: link target %r does not resolve"
                                              % (rel, lineno, target))

    def _check_index(self, skills):
        """Every source-repo skill directory must be listed in the published indexes.

        The manifest deliberately covers only the skills that are exposed to a harness, so it is not
        the list of what the repo ships — this check walks ``skills/*/SKILL.md`` directly. Opt in
        through the manifest (``indexCheck: {"readme": ..., "skillsIndex": ..., "exclude": [...]}``);
        a missing or empty ``indexCheck`` key keeps the gate exactly as it was.
        """
        spec = self.manifest.get("indexCheck")
        if spec is None:
            return
        if not isinstance(spec, dict):
            raise ManifestError("indexCheck must be an object, got %s" % type(spec).__name__)
        repo = self.roots["repo"]
        readme = os.path.normpath(os.path.join(repo, spec.get("readme") or "README.md"))
        index = os.path.normpath(os.path.join(repo, spec.get("skillsIndex") or "SKILLS.md"))
        excluded = set(spec.get("exclude") or [])
        try:
            readme_text = open(readme, encoding="utf-8").read()
            index_lines = open(index, encoding="utf-8").read().splitlines()
        except OSError as exc:
            raise ManifestError("indexCheck: cannot read index file: %s" % exc)
        listed = set()
        for lineno, line in enumerate(index_lines, 1):
            match = re.match(r"^\|\s*\d+\s*\|\s*`([A-Za-z0-9_.-]+)`\s*\|", line)
            if match:
                listed.add(match.group(1))
        skills_dir = os.path.join(repo, "skills")
        if not os.path.isdir(skills_dir):
            raise ManifestError("indexCheck: %s is not a directory" % skills_dir)
        for name in sorted(os.listdir(skills_dir)):
            if name in excluded:
                continue
            if not os.path.isfile(os.path.join(skills_dir, name, "SKILL.md")):
                continue
            entry = skills.get(name) or {}
            if entry.get("owner", "source-repo") != "source-repo":
                continue
            target = "skills/%s/SKILL.md" % name
            if ("(%s)" % target) not in readme_text:
                self.drift.append("index: README.md does not link %s" % target)
            if name not in listed:
                self.drift.append("index: %s has no numbered row for `%s`" % (os.path.basename(index), name))
            offending = self._check_yaml_plain_scalar(os.path.join(skills_dir, name, "SKILL.md"))
            if offending is not None:
                self.drift.append("yaml: %s/SKILL.md has an unquoted plain scalar with ': ' or ' #' inside "
                                 "(not valid YAML; quote it or use a block scalar): %s"
                                 % (name, offending[:60].rstrip() + "…"))

    @staticmethod
    def _check_yaml_plain_scalar(path):
        """A top-level plain scalar with `: ` or ` #` inside is not valid YAML (BLOCK_AS_IMPLICIT_KEY).

        `parse_frontmatter` is intentionally lenient so it can compare copies; a strict YAML loader
        (pi, Claude, Cursor) refuses such a frontmatter outright, so the skill never loads. Quote the
        value or use a block scalar (`description: >-`) instead.
        """
        try:
            lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            return
        if not lines or lines[0].strip() != "---":
            return
        for line in lines[1:]:
            if line.strip() == "---":
                break
            match = FM_KEY_RE.match(line)
            if not match or line.startswith((" ", "\t")):
                continue
            raw = match.group(2)
            if not raw or raw[0] in "\"'" or BLOCK_SCALAR_RE.match(raw) or raw[0] in "[{":
                continue
            if ": " in raw or " #" in raw:
                return line
        return None

    def _check_unclassified(self, skills):
        library = self.roots["library"]
        if not os.path.isdir(library):
            return
        known = set(skills)
        for entry in sorted(os.listdir(library)):
            path = os.path.join(library, entry)
            if not (os.path.isdir(path) or os.path.islink(path)):
                continue
            if entry in known:
                continue
            if os.path.isfile(os.path.join(path, "SKILL.md")) or os.path.islink(os.path.join(path, "SKILL.md")):
                self.unclassified.append(entry)

    # ---- output ------------------------------------------------------------
    def report(self, stream=sys.stdout):
        for note in self.notes:
            stream.write("NOTE %s\n" % note)
        for item in self.drift:
            stream.write("DRIFT %s\n" % item)
        for item in self.unclassified:
            stream.write("UNCLASSIFIED %s (present in library root, absent from manifest)\n" % item)
        if self.drift:
            stream.write("skill-source-check: FAIL (%d drift)\n" % len(self.drift))
            return 1
        if self.unclassified and self.strict:
            stream.write("skill-source-check: FAIL (%d unclassified, --strict)\n" % len(self.unclassified))
            return 3
        stream.write("skill-source-check: OK (%d skill(s), %d note(s), %d unclassified)\n"
                     % (len(self.manifest.get("skills") or {}), len(self.notes), len(self.unclassified)))
        return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Query-only ownership/exposure/link gate for skills.")
    parser.add_argument("--manifest", required=True, help="path to the ownership manifest (JSON)")
    parser.add_argument("--strict", action="store_true", help="treat UNCLASSIFIED entries as failure")
    args = parser.parse_args(argv)
    try:
        checker = Checker(args.manifest, strict=args.strict).run()
    except ManifestError as exc:
        sys.stderr.write("skill-source-check: usage error: %s\n" % exc)
        return 2
    return checker.report()


if __name__ == "__main__":
    sys.exit(main())
