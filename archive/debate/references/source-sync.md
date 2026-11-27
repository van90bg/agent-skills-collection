# Source ↔ library sync contract

Every skill in this collection reaches a harness through one of five surfaces. Only one of them is a
copy of this repo, and only two of them may ever be edited from here. Getting the surface wrong is how a
"fix" lands on a generated file, an alias, or a third-party package body.

## 1. The five ownership classes

| Owner | What it means | Where it lives | Can this repo write it? |
|---|---|---|---|
| `source-repo` | this collection is the original | `skills/<name>/SKILL.md` in the repo | yes — it is the source of truth |
| `symlink` | an alias pointing back into the repo | `~/.agents/skills/<name>`, `~/.config/magpie/library/skills/<name>` | no — editing it edits the repo through the alias |
| `copy` | an independent local copy that has drifted on purpose | `~/.config/magpie/library/skills/<name>` (a real directory) | only the declared fields, listed below |
| `generated` | rewritten by a generator (`SKILLS.md`, router JSON, hashes) | repo root index, `~/.config/magpie/*.json` | no — regenerate, never hand-edit |
| `third-party` | upstream package content, MIT credit line kept | library package dir | no — version and body belong upstream |

Resolution rule: a symlink is judged by its **target**, never by its own bytes. `readlink -f` the path
first; a symlink whose target is the repo path is correct even though its `HEAD`-relative content differs
from the library copy of the same name.

## 2. Version and field contract

- The repo copy carries `metadata.version`. Bump it on a breaking checklist change and patch it on wording
  fixes (see `docs/publishing.md`), in the same commit as the edit it describes.
- A `copy` is **not** compared file-by-file. Only the declared fields are compared, and each entry in
  [`docs/skill-optimization-contract.json`](../../../docs/skill-optimization-contract.json) lists them
  (normally `description`). Whole-file equality across an independent copy is not a requirement and a
  difference outside the declared fields is **not** drift.
- A `generated` surface is compared by the value the generator would produce — the actual rendered
  description, the actual router entry — never by a stored hash of the whole file.
- Model rosters, routing groups, providers, quotas and per-agent effort are **operator state**, not skill
  content. They are never synchronized from this repo and never "fixed" to match it.

## 3. Editing sequence

1. Edit the repo copy (`source-repo`). That is the only place a wording change is authored.
2. For a `symlink`, there is nothing to sync: the alias already resolves to the edit.
3. For a `copy`, apply the change to the declared fields only, and leave the rest of that file — roster,
   body, local notes — exactly as it was.
4. Re-run the gate and confirm both surfaces read back the new value:

   ```bash
   python3 skills/magpie-ops/scripts/skill-source-check.py \
     --manifest docs/skill-optimization-contract.json
   ```

5. Exit `0` means every declared surface agrees. Drift (wrong symlink target, declared-field mismatch,
   unresolved local link, missing declared source) exits `1` in both modes — that is the point of the gate.
   An in-progress migration is not silenced by ignoring drift; it is declared as `syncState: "pending"` on
   that one exposure, which reports a `NOTE` instead. The exemption covers the declared-field comparison
   only: a missing target, a dangling symlink, or a target that is not the declared link type stays drift
   even when the entry is `pending`. `--strict` additionally turns `UNCLASSIFIED`
   (a library skill the manifest has not been taught about) into exit `3`.

## 4. Exposure is an operator action, not an edit

Whether a skill is *visible* to an agent is separate from where its bytes live. On this host that state is
held in `~/.config/magpie/library.json` and is changed only through the CLI:

```bash
magpie library skill agents <name> <a,b,c|none>   # per-skill, reversible; inverse = restore the list
magpie library skill off-here <name>              # per-skill inverse pair
magpie library skill on-here <name>
```

- Never hand-edit `library.json`. The CLI validates, locks and rewrites the agents' configs to match.
- The CLI has no state getter: read the preimage read-only from `library.json` before a change, and read it
  again afterwards, because the only proof that exactly one skill changed is the diff of that file.
- `how link|copy` and `where agents|shared` are **global** and therefore cannot narrow a single skill. A
  request that needs per-skill narrowing and cannot be served by the per-skill subcommands above is
  reported as unsupported rather than approximated with a global switch.
- Changing exposure never changes content, and changing content never changes exposure. If a task needs
  both, they are two separate steps with two separate receipts.

## 5. What counts as drift

| Observation | Verdict |
|---|---|
| symlink resolves to the repo path | correct, whatever the file content at that path |
| symlink resolves elsewhere | drift — report the real target |
| symlink target does not exist, even when the link points at the declared canonical string | drift — a dangling link is never accepted by canonical equality |
| `copy` differs outside its declared fields | not drift (local state is allowed to differ) |
| `copy` differs in a declared field | drift, unless the entry is `syncState: pending` |
| generated description differs from the source description | drift — regenerate, do not hand-edit |
| a skill exists in the library but not in the manifest | `UNCLASSIFIED` — informational, not a bug |
| parallel or orphan API, or an unused label | not drift — no ownership claim was made |

`UNCLASSIFIED` output means the manifest has not been taught about a skill yet. It is a maintenance
prompt, and the gate exits 0 unless `--strict` was asked for.
