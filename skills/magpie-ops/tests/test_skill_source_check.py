#!/usr/bin/env python3
"""Fixture tests for skills/magpie-ops/scripts/skill-source-check.py.

Every fixture is built inside a TemporaryDirectory. The tests never read ~/.config/magpie,
~/.agents or the live repo: all three roots are redirected by the generated manifest or by
environment variables.

    python3 -m unittest discover -s skills/magpie-ops/tests -p 'test_skill_source_check.py' -v
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "scripts", "skill-source-check.py")
)


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(textwrap.dedent(text).lstrip("\n"))
    os.chmod(path, mode)


def skill_md(name, description):
    return "---\nname: %s\ndescription: %s\nmetadata:\n  version: \"1.0\"\n---\n\n# %s\n" % (
        name, description, name)


class Fixture:
    """repo/ + library/ + agents/ + a manifest whose roots stay inside the temp dir."""

    def __init__(self, root):
        self.root = root
        self.repo = os.path.join(root, "repo")
        self.library = os.path.join(root, "library")
        self.agents = os.path.join(root, "agents")
        os.makedirs(os.path.join(self.repo, "docs"))
        os.makedirs(self.library)
        os.makedirs(self.agents)

    def add_source(self, name, description="Owns the thing. Use when testing."):
        rel = "skills/%s/SKILL.md" % name
        write(os.path.join(self.repo, rel), skill_md(name, description))
        return rel

    def add_library_dir(self, name, description, extra="\n## Body\n"):
        write(os.path.join(self.library, name, "SKILL.md"), skill_md(name, description) + extra)

    def add_library_link(self, name, target):
        link = os.path.join(self.library, name)
        if os.path.isdir(link) and not os.path.islink(link):
            shutil.rmtree(link)
        os.symlink(target, link)

    def add_agents_link(self, name, target):
        os.symlink(target, os.path.join(self.agents, name))

    def manifest(self, skills, roots=None, extra=None):
        data = {
            "schemaVersion": 1,
            "roots": roots or {
                "repo": {"default": "repo"},
                "library": {"default": "library"},
                "agents": {"default": "agents"},
            },
            "linkCheck": {"globs": ["skills/**/*.md"]},
            "skills": skills,
        }
        if extra:
            data.update(extra)
        path = os.path.join(self.root, "manifest.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        return path


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.fx = Fixture(self._tmp.name)

    def run_gate(self, manifest_path, strict=False, env=None):
        full_env = {k: v for k, v in os.environ.items()
                    if k not in ("SKILLS_REPO", "MAGPIE_LIBRARY", "AGENTS_SKILLS", "SKILLS_REPO_ALIASES")}
        full_env.update(env or {})
        cmd = [sys.executable, SCRIPT, "--manifest", manifest_path]
        if strict:
            cmd.append("--strict")
        proc = subprocess.run(cmd, capture_output=True, text=True, env=full_env, cwd=self.fx.root)
        return proc.returncode, proc.stdout, proc.stderr

    def assertExit(self, expected, manifest_path, strict=False, env=None, contains=None):
        code, stdout, stderr = self.run_gate(manifest_path, strict=strict, env=env)
        detail = "exit=%d\nstdout:\n%s\nstderr:\n%s" % (code, stdout, stderr)
        self.assertEqual(expected, code, detail)
        if contains:
            self.assertIn(contains, stdout + stderr, detail)
        return stdout


class CleanSurfaceTests(Base):
    def test_source_with_symlinked_exposures_passes(self):
        rel = self.fx.add_source("alpha")
        target = os.path.join(self.fx.repo, os.path.dirname(rel))
        self.fx.add_library_link("alpha", target)
        self.fx.add_agents_link("alpha", target)
        manifest = self.fx.manifest({
            "alpha": {
                "owner": "source-repo",
                "source": rel,
                "descriptionMustContain": ["owns the thing"],
                "exposure": [
                    {"surface": "library", "type": "symlink", "path": "alpha",
                     "canonical": os.path.dirname(rel)},
                    {"surface": "agents", "type": "symlink", "path": "alpha",
                     "canonical": os.path.dirname(rel)},
                ],
            }
        })
        stdout = self.assertExit(0, manifest)
        self.assertIn("skill-source-check: OK (1 skill(s)", stdout)

    def test_roots_default_relative_to_manifest_dir(self):
        rel = self.fx.add_source("alpha")
        self.fx.add_library_link("alpha", os.path.join(self.fx.repo, os.path.dirname(rel)))
        manifest = self.fx.manifest({
            "alpha": {
                "owner": "source-repo",
                "source": rel,
                "exposure": [{"surface": "library", "type": "symlink", "path": "alpha",
                              "canonical": os.path.dirname(rel)}],
            }
        })
        self.assertExit(0, manifest)

    def test_env_override_wins_over_manifest_default(self):
        rel = self.fx.add_source("alpha")
        other = os.path.join(self.fx.root, "other-checkout")
        shutil.copytree(self.fx.repo, other)
        manifest = self.fx.manifest({
            "alpha": {
                "owner": "source-repo",
                "source": rel,
                "exposure": [{"surface": "library", "type": "symlink", "path": "alpha",
                              "canonical": os.path.dirname(rel)}],
            }
        })
        # Library link points at the second checkout, which the alias declares as the same collection.
        self.fx.add_library_link("alpha", os.path.join(other, os.path.dirname(rel)))
        stdout = self.assertExit(0, manifest, env={"SKILLS_REPO_ALIASES": other})
        self.assertIn("alternate checkout", stdout)
        # Without the alias the same link is drift.
        drifted = self.assertExit(1, manifest)
        self.assertIn("symlink resolves to", drifted)


class SymlinkDriftTests(Base):
    def _manifest(self, canonical):
        return self.fx.manifest({
            "alpha": {
                "owner": "source-repo",
                "source": self.fx.add_source("alpha"),
                "exposure": [{"surface": "library", "type": "symlink", "path": "alpha",
                              "canonical": canonical}],
            }
        })

    def test_link_to_another_skill_is_drift(self):
        self.fx.add_source("beta")
        self.fx.add_library_link("alpha", os.path.join(self.fx.repo, "skills", "beta"))
        stdout = self.assertExit(1, self._manifest("skills/alpha"))
        self.assertIn("symlink resolves to", stdout)

    def test_real_directory_where_symlink_expected_is_drift(self):
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        stdout = self.assertExit(1, self._manifest("skills/alpha"))
        self.assertIn("is not a symlink", stdout)

    def test_dangling_link_is_drift(self):
        self.fx.add_library_link("alpha", os.path.join(self.fx.repo, "skills", "ghost"))
        stdout = self.assertExit(1, self._manifest("skills/alpha"))
        self.assertIn("dangling symlink", stdout)

    def test_dangling_canonical_with_matching_link_is_drift(self):
        # The canonical names a directory that does not exist and the link points at that same path,
        # so realpath(link) == realpath(canonical). Equality alone must not accept a dead target.
        self.fx.add_library_link("alpha", os.path.join(self.fx.repo, "skills", "ghost"))
        stdout = self.assertExit(1, self._manifest("skills/ghost"))
        self.assertIn("dangling symlink", stdout)

    def test_absent_exposure_is_reported(self):
        stdout = self.assertExit(1, self._manifest("skills/alpha"))
        self.assertIn("alpha.exposure[0]", stdout)


class CopyTests(Base):
    """`_manifest` only builds the manifest; the source fixture is written by `setUp` or by the test.

    Keeping the two apart matters: `_manifest` used to call `add_source`, so a test that had just
    written a custom source fixture (folded description, other version) got it overwritten before the
    gate ran and ended up asserting against a plain scalar.
    """

    SOURCE = "skills/alpha/SKILL.md"

    def setUp(self):
        super().setUp()
        self.fx.add_source("alpha")

    def _manifest(self, syncState=None, source=None):
        exposure = {"surface": "library", "type": "copy", "path": "alpha", "fields": ["description"]}
        if syncState:
            exposure["syncState"] = syncState
        return self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": source or self.SOURCE,
                      "exposure": [exposure]}
        })

    def test_declared_field_equal_passes(self):
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        self.assertExit(0, self._manifest())

    def test_field_difference_is_drift(self):
        self.fx.add_library_dir("alpha", "Owns something completely different.")
        stdout = self.assertExit(1, self._manifest())
        self.assertIn("field 'description' differs", stdout)

    def test_pending_sync_downgrades_drift_to_note(self):
        self.fx.add_library_dir("alpha", "Owns something completely different.")
        stdout = self.assertExit(0, self._manifest("pending"))
        self.assertIn("NOTE", stdout)
        self.assertIn("syncState: pending", stdout)

    def test_pending_copy_with_missing_target_is_drift(self):
        # setUp wrote the source; the copy target was never created. `pending` may not excuse that.
        stdout = self.assertExit(1, self._manifest("pending"))
        self.assertIn("does not exist", stdout)
        self.assertNotIn("skill-source-check: OK", stdout)

    def test_whitespace_only_difference_is_not_drift(self):
        # Folded block scalar in the source vs a plain scalar in the copy: same description, and the
        # comparison must pass on the value alone -- no `pending`, no NOTE.
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              "---\nname: alpha\ndescription: >\n  Owns the thing.\n  Use when testing.\n---\n\n# alpha\n")
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        stdout = self.assertExit(0, self._manifest())
        self.assertNotIn("NOTE", stdout)
        self.assertIn("0 note(s)", stdout)

    def test_literal_block_scalar_is_folded_to_value(self):
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              "---\nname: alpha\ndescription: |\n  Owns the thing.\n  Use when testing.\nversion: \"1.0\"\n---\n\n# alpha\n")
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        stdout = self.assertExit(0, self._manifest())
        self.assertNotIn("NOTE", stdout)

    def test_undeclared_field_difference_is_not_drift(self):
        # The version really is different when the gate runs; it is simply not a declared field.
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              skill_md("alpha", "Owns the thing. Use when testing.").replace('"1.0"', '"9.9"'))
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        with open(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"), encoding="utf-8") as fh:
            self.assertIn('"9.9"', fh.read())
        with open(os.path.join(self.fx.library, "alpha", "SKILL.md"), encoding="utf-8") as fh:
            self.assertIn('"1.0"', fh.read())
        stdout = self.assertExit(0, self._manifest())
        self.assertNotIn("DRIFT", stdout)
        self.assertNotIn("NOTE", stdout)

    def test_description_assertion_on_copy(self):
        self.fx.add_source("alpha")
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        manifest = self.fx.manifest({
            "alpha": {
                "owner": "source-repo",
                "source": "skills/alpha/SKILL.md",
                "exposure": [{"surface": "library", "type": "copy", "path": "alpha",
                              "fields": ["description"],
                              "descriptionMustContain": ["delegates to the lead"]}],
            }
        })
        stdout = self.assertExit(1, manifest)
        self.assertIn("does not mention", stdout)

    def test_generated_surface_compares_actual_description(self):
        self.fx.add_source("alpha")
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        ok = self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": "skills/alpha/SKILL.md",
                      "exposure": [{"surface": "library", "type": "generated", "path": "alpha"}]}
        })
        self.assertExit(0, ok)
        self.fx.add_library_dir("alpha", "Stale generated description.")
        stdout = self.assertExit(1, ok)
        self.assertIn("field 'description' differs", stdout)


class LinkCheckTests(Base):
    def _manifest(self):
        return self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": self.fx.add_source("alpha")}
        })

    def test_missing_relative_link_is_drift(self):
        write(os.path.join(self.fx.repo, "skills/alpha/references/note.md"),
              "See [missing](./nope.md) and [present](../SKILL.md).\n")
        stdout = self.assertExit(1, self._manifest())
        self.assertIn("does not resolve", stdout)
        self.assertNotIn("SKILL.md'", stdout.split("does not resolve")[-1])

    def test_external_anchor_and_fenced_links_are_ignored(self):
        write(os.path.join(self.fx.repo, "skills/alpha/references/note.md"), """
            See [web](https://example.com/x.md), [anchor](#section), [mail](mailto:a@b.c).
            ```md
            [fenced](./missing.md)
            ```
            [present](../SKILL.md)
        """)
        self.assertExit(0, self._manifest())

    def test_link_with_fragment_resolves_on_path(self):
        write(os.path.join(self.fx.repo, "skills/alpha/references/note.md"),
              "[present](../SKILL.md#heading)\n")
        self.assertExit(0, self._manifest())


class IndexCheckTests(Base):
    """indexCheck: every source-repo skill dir must appear in README.md and the numbered SKILLS.md table,
    and its frontmatter must survive a strict YAML loader (no unquoted `: ` / ` #` in a plain scalar)."""

    def _setup(self, extra=None, skills=None):
        self.fx.add_source("alpha")
        self.fx.add_source("beta")
        write(os.path.join(self.fx.repo, "README.md"),
              "# Readme\n\n| [\`alpha\`](skills/alpha/SKILL.md) | `core` | a |\n"
              "| [\`beta\`](skills/beta/SKILL.md) | `core` | b |\n")
        write(os.path.join(self.fx.repo, "SKILLS.md"),
              "| # | Name | Category |\n|---|---|---|\n| 1 | `alpha` | `core` |\n| 2 | `beta` | `core` |\n")
        # The gate refuses a manifest with an empty 'skills' map, so one placeholder entry is kept;
        # neither alpha nor beta is listed there on purpose — the index walk must not depend on it.
        skills = skills if skills is not None else {"placeholder": {"owner": "third-party", "exposure": []}}
        return self.fx.manifest(skills, extra=dict({"indexCheck": {}}, **(extra or {})))

    def test_complete_indexes_pass(self):
        self.assertExit(0, self._setup())

    def test_readme_link_missing_is_drift(self):
        manifest = self._setup()
        write(os.path.join(self.fx.repo, "README.md"),
              "| [\`alpha\`](skills/alpha/SKILL.md) | `core` | a |\n")
        stdout = self.assertExit(1, manifest)
        self.assertIn("index: README.md does not link skills/beta/SKILL.md", stdout)
        self.assertNotIn("alpha", stdout)

    def test_index_row_missing_is_drift(self):
        manifest = self._setup()
        write(os.path.join(self.fx.repo, "SKILLS.md"),
              "| # | Name | Category |\n|---|---|---|\n| 1 | `alpha` | `core` |\n")
        stdout = self.assertExit(1, manifest)
        self.assertIn("index: SKILLS.md has no numbered row for `beta`", stdout)

    def test_exclude_and_non_source_owners_are_skipped(self):
        self.fx.add_source("gamma")
        manifest = self._setup(extra={"indexCheck": {"exclude": ["beta"]}})
        manifest_data = json.load(open(manifest, encoding="utf-8"))
        manifest_data["skills"]["gamma"] = {"owner": "third-party", "exposure": []}
        with open(manifest, "w", encoding="utf-8") as fh:
            json.dump(manifest_data, fh)
        self.assertExit(0, manifest)

    def test_unreadable_index_is_usage_error(self):
        manifest = self._setup(extra={"indexCheck": {"readme": "docs/NOPE.md"}})
        self.assertExit(2, manifest, contains="indexCheck: cannot read index file")

    def test_absent_key_leaves_gate_unchanged(self):
        write(os.path.join(self.fx.repo, "README.md"), "nothing\n")
        manifest = self.fx.manifest({"placeholder": {"owner": "third-party", "exposure": []}}, extra={})
        os.remove(os.path.join(self.fx.repo, "README.md"))
        self.assertExit(0, manifest)

    def test_unquoted_colon_space_in_description_is_drift(self):
        """A strict YAML loader rejects the whole frontmatter; the lenient parser alone would miss it."""
        manifest = self._setup()
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              "---\nname: alpha\ndescription: Policy for x (Enterprise Ops) work: Lead-owned, five phases.\n"
              "metadata:\n  version: \"1.0\"\n---\n\n# alpha\n")
        stdout = self.assertExit(1, manifest)
        self.assertIn("yaml: alpha/SKILL.md has an unquoted plain scalar", stdout)
        self.assertNotIn("beta", stdout)

    def test_quoted_and_block_scalar_descriptions_pass(self):
        manifest = self._setup()
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              "---\nname: alpha\ndescription: \"Policy for x (Enterprise Ops) work: Lead-owned.\"\n---\n\n# alpha\n")
        write(os.path.join(self.fx.repo, "skills/beta/SKILL.md"),
              "---\nname: beta\ndescription: >-\n  Policy for y. Output contract only: it does not open #1.\n---\n\n# beta\n")
        self.assertExit(0, manifest)

    def test_hash_in_flow_mapping_value_is_ignored(self):
        manifest = self._setup()
        write(os.path.join(self.fx.repo, "skills/alpha/SKILL.md"),
              "---\nname: alpha\ndescription: Fine.\nmetadata:\n  triggers: [\"a # b\"]\n---\n\n# alpha\n")
        self.assertExit(0, manifest)


class ClassificationTests(Base):
    def _manifest(self, skills=None):
        return self.fx.manifest(skills or {
            "alpha": {"owner": "source-repo", "source": self.fx.add_source("alpha")}
        })

    def test_unclassified_is_informational_by_default(self):
        self.fx.add_library_dir("mystery", "Unknown owner.")
        stdout = self.assertExit(0, self._manifest())
        self.assertIn("UNCLASSIFIED mystery", stdout)

    def test_unclassified_fails_under_strict(self):
        self.fx.add_library_dir("mystery", "Unknown owner.")
        stdout = self.assertExit(3, self._manifest(), strict=True)
        self.assertIn("FAIL (1 unclassified", stdout)

    def test_third_party_presence_only(self):
        self.fx.add_library_dir("vendor", "Anything the vendor ships, with its own roster.")
        manifest = self._manifest({
            "vendor": {"owner": "third-party",
                       "exposure": [{"surface": "library", "type": "copy", "path": "vendor"}]}
        })
        self.assertExit(0, manifest)

    def test_third_party_missing_is_drift(self):
        manifest = self._manifest({
            "vendor": {"owner": "third-party",
                       "exposure": [{"surface": "library", "type": "copy", "path": "vendor"}]}
        })
        stdout = self.assertExit(1, manifest)
        self.assertIn("does not exist", stdout)

    def test_local_copy_without_source_checks_description_assertion(self):
        self.fx.add_library_dir("local", "Owns the review checklist.")
        manifest = self._manifest({
            "local": {"owner": "copy", "exposure": [
                {"surface": "library", "type": "copy", "path": "local",
                 "descriptionMustContain": ["smallest change"]}]}
        })
        stdout = self.assertExit(1, manifest)
        self.assertIn("does not mention", stdout)

    def test_pending_local_copy_missing_target_is_drift(self):
        # No repo source at all: the existence check still runs and `pending` does not excuse it.
        manifest = self._manifest({
            "local": {"owner": "copy", "exposure": [
                {"surface": "library", "type": "copy", "path": "local",
                 "syncState": "pending", "descriptionMustContain": ["owns the thing"]}]}
        })
        stdout = self.assertExit(1, manifest)
        self.assertIn("does not exist", stdout)
        self.assertNotIn("skill-source-check: OK", stdout)


class ManifestErrorTests(Base):
    def test_invalid_json_is_usage_error(self):
        path = os.path.join(self.fx.root, "manifest.json")
        write(path, "{ not json")
        self.assertExit(2, path, contains="usage error")

    def test_unknown_owner_is_usage_error(self):
        manifest = self.fx.manifest({
            "alpha": {"owner": "somebody-elses-problem", "source": self.fx.add_source("alpha")}
        })
        self.assertExit(2, manifest, contains="expected one of")

    def test_source_repo_without_source_is_usage_error(self):
        manifest = self.fx.manifest({"alpha": {"owner": "source-repo"}})
        self.assertExit(2, manifest, contains="declares no 'source'")

    def test_symlink_without_canonical_is_usage_error(self):
        self.fx.add_source("alpha")
        manifest = self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": "skills/alpha/SKILL.md",
                      "exposure": [{"surface": "library", "type": "symlink", "path": "alpha"}]}
        })
        self.assertExit(2, manifest, contains="declares no 'canonical'")

    def test_unknown_surface_is_usage_error(self):
        self.fx.add_source("alpha")
        manifest = self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": "skills/alpha/SKILL.md",
                      "exposure": [{"surface": "cloud", "type": "copy", "path": "alpha"}]}
        })
        self.assertExit(2, manifest, contains="unknown surface")

    def test_fields_without_source_is_usage_error(self):
        self.fx.add_library_dir("local", "Owns something.")
        manifest = self.fx.manifest({
            "local": {"owner": "copy", "exposure": [
                {"surface": "library", "type": "copy", "path": "local", "fields": ["description"]}]}
        })
        self.assertExit(2, manifest, contains="need a repo 'source'")

    def test_model_roster_may_only_be_ignore(self):
        self.fx.add_source("alpha")
        self.fx.add_library_dir("alpha", "Owns the thing. Use when testing.")
        manifest = self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": "skills/alpha/SKILL.md",
                      "exposure": [{"surface": "library", "type": "copy", "path": "alpha",
                                    "model_roster": "sync"}]}
        })
        self.assertExit(2, manifest, contains="model_roster")

    def test_missing_source_is_drift(self):
        manifest = self.fx.manifest({
            "alpha": {"owner": "source-repo", "source": "skills/alpha/SKILL.md"}
        })
        stdout = self.assertExit(1, manifest)
        self.assertIn("declared source skills/alpha/SKILL.md does not exist", stdout)

    def test_manifest_without_skills_is_usage_error(self):
        manifest = self.fx.manifest({})
        self.assertExit(2, manifest, contains="no 'skills' map")


if __name__ == "__main__":
    unittest.main()
