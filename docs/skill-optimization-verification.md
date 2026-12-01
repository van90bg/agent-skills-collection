# Skill optimization — source verification

> **Historical record (read paths as of commit `540923e`).** The `skills/debate/` and `skills/debate-*/`
> directories referenced below were moved to `archive/debate/` and `archive/debate-*/` afterwards; the
> numbers and paths are kept verbatim as receipts, not as a description of the current tree. The current
> ownership source of truth is [`skill-optimization-contract.json`](skill-optimization-contract.json).

Source-only record for the skills optimization seam: what changed in this repo, what the
ownership gate checks, and the receipts taken in the isolated worktree. Exposure changes in the
magpie library (`library.json`, local copies) are **not** part of this pass — they belong to the
devops stage after independent review.

- Plan: `/tmp/opencode/skills-optimization/plan.md` (gate pass, `PLAN-CHECK: OK (0 errors)`)
- Worktree: `/tmp/skills-opt/wt` (detached at `859560c`, dirty source overlaid byte-for-byte)
- Baseline: `/tmp/skills-opt/baseline` (dirty working tree of the main checkout, copied before edit)
  — archive `/tmp/skills-opt/out/baseline.tar.gz` sha256 `4c59d95980de1ead878ac0daa91dd715d161e155915e8457aaacf9e36bc016a6`
- Incremental patch: `/tmp/skills-opt/out/incremental.patch` (`git apply --check` clean on the main repo).
  Its sha256 is deliberately **not** recorded here: this document is part of the patch, so embedding the
  digest would make it stale on every edit. Verify with `sha256sum /tmp/skills-opt/out/incremental.patch`
  and `git -C <repo> apply --check -p1 <patch>`.

## 0. Pi-only removal status — 2026-11-20

`debate-*` — the harness-specific sibling of `debate`, spelled out in full only inside the archive — is no longer an active exposure: `docs/skill-optimization-contract.json` has no entry for it, `magpie library` lists no such skill, and `/root/.config/magpie/library/skills/debate-*` is not a symlink. Its source tree remains on disk as inert archive material under `archive/debate-*/`; `README.md` and `SKILLS.md` now list it under retired/archive instead of the active index.

Probes run for this note:

```bash
grep -n 'debate-' docs/skill-optimization-contract.json        # no output
test ! -L /root/.config/magpie/library/skills/debate-*         # exit 0 (glob matches nothing)
magpie library                                                # skills list has no debate-* skill
```

This note records exposure state only. The Pi-only removal pipeline is still in verification: behaviour gates and independent review have not been run as part of this documentation update, so no test-count or gate-count claim is made here. Historical lines below that describe the earlier optimization pass keep their measured numbers unchanged; the retired sibling is written `debate-*` there and is spelled out only inside the archive.

## 1. What changed

| File | Change | Bytes |
|---|---|---|
| `skills/multi-agent-orchestration/SKILL.md` | core reduced to ownership / authorization / approval / evidence; detail moved to `references/` | 63,830 → 23,403 |
| `skills/multi-agent-orchestration/references/phase-execution.md` | new — five phases, worked example, context slimming | 6,371 |
| `skills/multi-agent-orchestration/references/runtime-adapters.md` | new — capability adapters; Pi section rewritten against the installed `pi-subagents` package | 20,083 |
| `skills/multi-agent-orchestration/references/progress-and-recovery.md` | new — progress law, receipts, budget boundary; measurements kept as labelled history | 16,516 |
| `skills/multi-agent-orchestration/references/skill-selection.md` | new — runtime/responsibility selector table | 6,288 |
| `skills/debate/SKILL.md` | description scoped to the OpenCode `Task` tool; runtime block; version `1.1.1` | 9,613 → 10,648 |
| `skills/debate-*/SKILL.md` | description scoped to that harness's MCP tools; runtime block; version `1.1.1` | 11,690 → 12,803 |
| `skills/audit-report-format/SKILL.md` | description states output-contract-only, no audit opening, no delegation | 7,012 → 7,673 |
| `skills/debate/references/source-sync.md` | new — ownership classes and the drift table | 5,909 |
| `skills/magpie-ops/SKILL.md` | new §13 "Skill source drift gate" | 12,823 → 14,731 |
| `skills/magpie-ops/scripts/skill-source-check.py` | new — query-only ownership/exposure/link gate | 17,685 |
| `skills/magpie-ops/tests/test_skill_source_check.py` | new — fixture tests, temp dirs only | 19,934 |
| `docs/skill-optimization-contract.json` | new — ownership manifest with configurable roots | 5,860 |

Not touched: `SKILLS.md` (generated router), any `package.json`/npm tree, `~/.config/magpie/*.json`,
`~/.agents/**`, model rosters, routing groups. Existing dirty work (`audit-pins.sh`,
`audit-pins.exceptions`, `progress-watchdog.sh`, the three `SKILL.md.bak-*` files) was carried into
the worktree unchanged and is still dirty.

## 2. Why the core shrank but the corpus grew

The acceptance criterion is that the **core** is smaller, not that the collection is. The core drops
from 63,830 to 23,403 bytes (−63%) because per-phase procedure, per-runtime API detail and recovery
mechanics moved into four references that a reader links into on demand. Total orchestration text is
72,661 bytes, i.e. the detail is preserved rather than deleted — but a session that only needs the
policy loads 23 KB instead of 64 KB.

## 3. The gate

`skills/magpie-ops/scripts/skill-source-check.py` reads the manifest and the filesystem only. It never
calls `magpie`, never imports a package, never writes.

```bash
python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json
python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json --strict
```

Exit codes: `0` ok, `1` drift, `2` usage/manifest error, `3` `UNCLASSIFIED` (only with `--strict`).

Ownership classes: `source-repo`, `symlink`, `copy`, `generated`, `third-party`. What each one is
allowed to be compared on:

| Class | Compared | Never compared |
|---|---|---|
| `source-repo` | declared description assertions | — |
| `symlink` | `realpath` equals the declared canonical path | file bodies (same inode) |
| `copy` | only the fields listed in the manifest (usually `description`) | roster, formatting, body |
| `generated` | the actual generated `description` | whole-file hash |
| `third-party` | presence of the surface | content, roster |

A library skill absent from the manifest prints `UNCLASSIFIED` and exits `0` unless `--strict`: a
hand-installed skill is a note, not a bug.

### Roots and aliases — why the manifest stores no absolute worktree path

Roots resolve in this order: environment variable, manifest `default`, built-in default, and a
relative value is joined to the manifest's own directory. So `repo: ".."` means "the collection this
manifest lives in" and the same file validates an isolated worktree and the live checkout.

`repoAliases` (`SKILLS_REPO_ALIASES`, `os.pathsep`-separated) exists because host symlinks in
`~/.agents/skills` and `~/.config/magpie/library/skills` point at the **primary** checkout. When the
gate runs from `/tmp/skills-opt/wt`, those links resolve to
`/home/dietpi/agent-skills-collection/skills/<name>`, which is the same canonical path in a different
root. That prints a `NOTE`, not `DRIFT`. Aliases are declared, never inferred from the filesystem.

## 4. Receipts (run in `/tmp/skills-opt/wt`)

Tests:

```
$ python3 -m unittest discover -s skills/magpie-ops/tests -p 'test_skill_source_check.py'
----------------------------------------------------------------------
Ran 35 tests in 2.224s

OK
```

Gate, worktree checkout (aliases declared so host links are not misread as drift):

```
$ SKILLS_REPO_ALIASES=/home/dietpi/agent-skills-collection \
  python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json
NOTE multi-agent-orchestration.exposure[0]: … resolves to alternate checkout /home/dietpi/agent-skills-collection (canonical skills/multi-agent-orchestration)
NOTE debate.exposure[0]: field 'description' differs from source (/root/.config/magpie/library/skills/debate) [syncState: pending]
NOTE debate.exposure[0]: description does not mention 'OpenCode Task' [syncState: pending]
… (7 more alias notes)
skill-source-check: OK (13 skill(s), 9 note(s), 0 unclassified)
EXIT=0
```

The `debate` note is the known pending sync: the library copy of `debate` is a real directory with the
old "through OpenCode subagents" description, and this stage may not mutate the library. It is declared
`syncState: "pending"`, so it is a note now and becomes drift the moment someone removes that flag.

Strict mode over the same tree also exits `0` — `--strict` only promotes `UNCLASSIFIED`, and every
library skill is classified.

### 4b. Review-fix receipts (F1/F2/F3)

Independent review found three product bugs in this gate; all three were fixed in the gate and in its
fixtures (no spec change). Probes live outside the repo, in `/tmp/opencode/fix-probes/run.py`.

| Fix | Defect | Probe | Before | After |
|---|---|---|---|---|
| F1 | `syncState: pending` downgraded a **missing** exposure target to a NOTE (both the source-backed and the no-source branch) | `probeC` (no repo source), `probeD` (source-backed) | exit `0` + NOTE | exit `1` + `DRIFT … does not exist` |
| F2 | a dangling symlink was accepted when `realpath(link) == realpath(canonical)` | `probeB` (canonical `skills/ghost`, link → same path) | exit `0` | exit `1` + `DRIFT … is a dangling symlink` |
| F3 | frontmatter parser kept the literal `>` / `|` marker, so a folded source never matched an equal scalar copy | `probeA` (folded source, scalar copy, **no** `pending`) | exit `1` + `DRIFT` (the old probe only looked green because `pending` hid it) | exit `0`, `0 note(s)` |

```
$ python3 /tmp/opencode/fix-probes/run.py           # fixed gate
probeA exit=0  skill-source-check: OK (1 skill(s), 0 note(s), 0 unclassified)
probeB exit=1  DRIFT alpha.exposure[0]: …/library/alpha is a dangling symlink, resolves to …/repo/skills/ghost
probeC exit=1  DRIFT alpha.exposure[0]: …/library/alpha does not exist
probeD exit=1  DRIFT alpha.exposure[0]: …/library/alpha does not exist
PROBES: PASS                                        EXIT=0

$ python3 /tmp/opencode/fix-probes/run_prefix.py    # same probes against the pre-fix script
exit=1 DRIFT field 'description' differs   (probeA)
exit=0 OK                                  (probeB)
exit=0 NOTE does not exist [pending]       (probeC)
exit=0 NOTE does not exist [pending]       (probeD)
PROBES: FAIL                                        EXIT=1
```

Fixture hygiene: `CopyTests._manifest()` no longer writes the source (it used to call `add_source`, which
overwrote a folded/other-version source a test had just written, so two tests were green against a plain
scalar). The source fixture is written by `setUp` or by the test itself, and the folded-vs-scalar test now
runs **without** `pending` and asserts `0 note(s)`; the undeclared-field test asserts the two files really
do differ on `version` while the gate runs.

Unchanged by the fix: core skill bytes still `23,403` (md5 `cf2a96de0ced0c7a1a6777306bb0ac8e`), and the
full gate over the worktree still reports `OK (13 skill(s), 9 note(s), 0 unclassified)` — the three fixes
introduce no new drift on the real tree.

Negative probes (each on a throw-away copy of the live library, so the real library is untouched):

```
$ MAGPIE_LIBRARY=$T <gate>                 # $T = live skills/ + hand-made hand-installed/SKILL.md
UNCLASSIFIED hand-installed (present in library root, absent from manifest)
skill-source-check: OK (13 skill(s), 9 note(s), 1 unclassified);  EXIT=0
$ MAGPIE_LIBRARY=$T <gate> --strict
skill-source-check: FAIL (1 unclassified, --strict);  EXIT=3

$ MAGPIE_LIBRARY=$D <gate>                 # $D = live skills/ + edited code-review description
DRIFT code-review-and-quality.exposure[0]: description does not mention 'code review';  EXIT=1
```

That is the required behaviour: a skill nobody classified is a maintenance note, while a declared
surface whose actual description violates its contract is drift.

Other checks:

```
$ git diff --check            # exit 0
$ FRONTMATTER-GATE: OK        # every skills/*/SKILL.md has ---name===dirname, non-empty description
$ UTF-8 decode: 37 files, 0 invalid   # skills/**/*.md + docs/**/*.md
```

Frontmatter gate as run (inline, not committed — it is a five-line loop, below the threshold for a
script of its own):

```bash
python3 - <<'PY'
import pathlib, re, sys
ok = True
for d in sorted(pathlib.Path('skills').iterdir()):
    if not d.is_dir(): continue
    f = d / 'SKILL.md'
    t = f.read_text(encoding='utf-8')
    fm = t.split('---\n', 2)[1]
    name = re.search(r'^name:\s*(.+)$', fm, re.M)
    desc = re.search(r'^description:\s*(.+)$', fm, re.M | re.S)
    if name.group(1).strip() != d.name or len(desc.group(1).strip()) < 20: ok = False
print("FRONTMATTER-GATE:", "OK" if ok else "FAIL")
PY
```

## 5. Rollback rehearsal

Rehearsed on a copy (`/tmp/skills-opt/rb`), never on the worktree or the main repo:

1. copy the edited tree;
2. restore every file present in `/tmp/skills-opt/baseline` byte-for-byte (`cp -a`);
3. delete every file that baseline never had;
4. prune the now-empty `references/` and `tests/` directories.

Result:

```
diff -r baseline/skills rb/skills   → SKILLS_IDENTICAL
diff -r baseline/docs   rb/docs     → DOCS_IDENTICAL
stat -c '%a %s %F %n'  baseline vs rb → MODES_IDENTICAL
42 files both sides; no symlinks inside the repo tree
md5 core SKILL.md: baseline 1c5f830294579dbaab1422d1b461ac56 = rb = main repo
```

The main repo's `git status --short --untracked-files=all` was read before and after the rehearsal and
is unchanged: the user's dirty work (`progress-watchdog.sh`, the three `SKILL.md.bak-*`, the
`audit-pins.*` edits) survives a rollback because it was copied into the baseline before any edit.

`git apply --check -p1 /tmp/skills-opt/out/incremental.patch` against
`/home/dietpi/agent-skills-collection` exits `0`, so the patch applies to the real dirty tree.
Patch shape: 2,848 lines across 14 files (5 modified, 9 added: 4 references, 1 sync contract,
1 gate script, 1 test module, 1 manifest, 1 verification doc) — `wc -l` and `grep -c '^diff --git'`
on the patch file. Generated from the baseline snapshot, so it carries no user dirty work:
`audit-pins.sh`, `audit-pins.exceptions`, `progress-watchdog.sh` and the three `SKILL.md.bak-*`
files are untouched by the patch.

**Staleness warning:** the patch on disk was generated before the F1/F2/F3 review fixes and the
final `source-sync.md` wording landed in this worktree. Its copies of `skill-source-check.py`,
`test_skill_source_check.py`, `source-sync.md` and this document predate those edits (e.g. the
patch carries a 332-line gate script vs the current 401-line file). `git apply --check` still
exits 0 because only file *contents* changed, not paths — so a clean apply check does **not**
prove the patch carries the fixes. Regenerate the patch from baseline-vs-worktree before applying
it to the main repo.

## 5b. Acceptance criteria, as measured here

| AC | Probe | Status |
|---|---|---|
| AC1 | descriptions of `debate` / `debate-*` + `references/skill-selection.md` routing table | passed |
| AC2 | `audit-report-format` description = output contract only; selector assigns review/ponytail/audit duties | passed |
| AC3 | core 63,830 → 23,403 bytes; every new relative link resolves (gate link check) | passed |
| AC4 | `rg -n 'examples/extensions/subagent|bg_wait|--poll-ms' skills/multi-agent-orchestration` — hits are prohibitions/history/backups only | passed |
| AC5 | `rg -n 'stepPrompt|cache|effort'` in the orchestration tree — single hit is a prohibition; DeepSeek linked, not copied | passed |
| AC6 | exposure mutation of `hyperframes-cli` / `uizze-ui` | **not-run** — deferred to devops (library mutation forbidden in this stage) |
| AC7 | `magpie library skill --help` scope measured; no global switch used | **not-run** (branch not executed) |
| AC8 | `skill-source-check.py --manifest docs/skill-optimization-contract.json` → exit 0, 13 skills, 9 notes, 0 unclassified | passed |
| AC9 | 35 fixture tests incl. `UNCLASSIFIED` non-strict exit 0 / `--strict` exit 3, drift exit 1, manifest error exit 2, dangling-canonical exit 1, pending-missing-target exit 1 (both branches) | passed |
| AC10 | baseline + patch + rollback rehearsal (bytes, modes, symlinks, main-repo status) | passed |

## 6. Deferred to the devops stage

- `magpie library skill agents <name> <a,b…|none>` / `off-here` / `on-here` for `hyperframes-cli`
  (`['opencode','pi','zcode']`) and `uizze-ui` (`['opencode','pi']`), with a read-only preimage and
  postimage of `library.json` and an explicit-invocation receipt. `how`/`where` are global and are
  **not** a narrowing lever.
- Syncing the library copy of `debate` to the new description, then flipping
  `syncState: "pending"` off in the manifest so the gate enforces it.

## 7. Note on the seam document location

The approved plan places the ownership/sync contract at
`skills/debate/references/source-sync.md`; a plan-audit remark suggested `docs/` instead. The plan's
boundary table is authoritative for this pass, so the file lives under `skills/debate/references/` and
is linked from `skill-selection.md`, `skills/debate/SKILL.md`, `skills/debate-*/SKILL.md` and
`skills/magpie-ops/SKILL.md`. Moving it later is a link-only change plus one path in this table.
