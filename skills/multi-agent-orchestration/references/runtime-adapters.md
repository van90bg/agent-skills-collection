# Runtime Adapters — role ids, groups, pins and churn

> Reference for [`../SKILL.md`](../SKILL.md) §5. The capability ladder and the ownership table stay in the
> core; this file holds the per-runtime detail. A runtime package's own SKILL.md always wins for how that
> runtime is called.

The core policy (five phases, approval gate, sequential-by-default discipline, four-part evidence, bug classes,
Lead-owned deliberation) is **harness-agnostic and invariant**. Only the execution layer adapts:

> **Golden rule:** never call a tool by assumption. An agent may call only the tools that actually exist
> in the tool schema the current harness exposes to this session.
>
> **Match tools by the trailing name, never by the prefix.** The same capability appears as `create_agent`
> (native), as `mcp__server__create_agent` (a harness given an MCP server) or as `vendor_create_agent`
> (some providers). Read the schema before the first delegation and use the names you see.


### Model 1 — Subagent-native harness
- **Signal:** the harness exposes a tool that creates independent child sessions/subagents (Pi
  `subagent`, Antigravity CLI `invoke_subagent`).
- **Mechanism:** read the role definitions from whichever config surface the harness really reads (or use
  its profile-listing tool); delegate phases strictly in order; force read-only mode for `brainstormer`,
  `tester` and `reviewer-1..3`; judge each subagent's evidence before advancing a phase.

#### Pi sessions (the subagent tool)

A Pi session gets `subagent` from the **installed npm package** `pi-subagents`
(`$PI_CODING_AGENT_DIR/npm/node_modules/pi-subagents`, default `~/.pi/agent/…`; version in its
`package.json`), not from a copy of `examples/extensions/subagent`. Read that package's own skill before
delegating:

- `subagent({ agent: "…", task: "…" })` — one child, async by default;
- `subagent({ workflow: "parallel", args: { tasks: [...] } })` — independent children;
- `subagent({ action: "status" | "resume" | "steer" | "stop" | "list" | "models" | "doctor" })`;
- `subagent({ action: "guide", options: { topic: "<section>" } })` — one guide section, not a whole topic.

Contract points that outrank habits written here: the parent works directly by default and delegates only
when the operator authorized it for this request; the parent keeps intent, routing, decisions, final
acceptance and publication authority; a native completion notification wakes the session, so **do not
sleep, poll, or `bg_wait` for ordinary children** (`bg_wait` is only for provider/detached work that has no
native notification and whose result this turn needs); resume a completed child and steer a live one;
`worktree: true` needs a clean checkout (untracked files count); reviewers get fresh context.

Do **not** install, copy or patch a sample extension, and do **not** invent a `thinking` patch for it: the
installed package takes the reasoning level from the agent file and the routing group (see below), and an
edited copy is only loaded by a new process — which is exactly the drift `scripts/audit-pins.sh` exists to
catch.

#### The agent file owns the reasoning level — the delegation copies it verbatim

A pin is launch configuration, not a suggestion. When you delegate, name the role id and let the installed
package read `model:` and `thinking:` from the agent file. Do not round the level up "because this looks
hard", and do not leave the level out — the child then runs at the caller's level, which is how a `high`
reviewer ends up at `max` and a `low` tester at `high` (measured: three live agents drifted to `max`
against agent files that said `high`).

After any pin change, verify — one line, no guessing:

```bash
grep -H -E '^(name|model|thinking):' "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"/agents/*.md
```

Every row must match the role table below. `audit-pins.sh` checks the same thing against the live
catalogue; run it after any model, provider or agent-file change, and on a weekly timer, because nothing
else warns you when a routing group's members move under a role.

#### Role ids are the contract — one name per role, on every surface

The phase ids in §2 (`brainstormer`, `builder`, `tester`, plus the review roster `reviewer-1`/
`reviewer-2`/`reviewer-3`; `builder` also absorbs the `environment` findings that used to have their own
role) must be the **same string** on every surface
that can launch them: the Pi agent file, **and the magpie routing group**. Otherwise the
Lead writes a delegation the harness cannot resolve — the child never starts and the pipeline dies at
Phase 1. Keep one row per role and reconcile it when any surface moves:

| Phase / role | Pi agent file (`$PI_CODING_AGENT_DIR/agents/`) | magpie routing group |
|---|---|---|
| 1 survey & plan (read-only) | `brainstormer.md` | `group/brainstormer` |
| 1.5 plan audit — Chế độ C (read-only) | `reviewer-1.md` / `reviewer-2.md` / `reviewer-3.md` | `group/reviewer-1` / `-2` / `-3` |
| 2 implement — the single writer per working tree | `builder.md` | `group/builder` |
| 3 test-evidence adjudication (read-only, never runs the suite) | `tester.md` | `group/tester` |
| 4 review (read-only) | `reviewer-1.md` / `reviewer-2.md` / `reviewer-3.md` | `group/reviewer-1` / `-2` / `-3` |
| 5 docs & release | `builder.md` | `group/builder` |
| `environment` findings (machine scope) | `builder.md` | `group/builder` |
| reviewer-1 — general-purpose reviewer, duty assigned by the Lead (read-only) | `reviewer-1.md` | `group/reviewer-1` |
| reviewer-2 — general-purpose reviewer, duty assigned by the Lead (read-only) | `reviewer-2.md` | `group/reviewer-2` |
| reviewer-3 — general-purpose reviewer, duty assigned by the Lead (read-only) | `reviewer-3.md` | `group/reviewer-3` |
| Lead (this session) | — | `group/lead-coordinator` |

> **The three reviewer groups carry the same duties and differ only in model family, assigned by the Lead
> per run.** The same three ids also run the Phase 1.5 plan audit in Chế độ C — that duty is assigned per
> call, not a separate role. The model behind
> `group/reviewer-1|2|3` is the Lead's decision, not a default pin: pick the strongest model still holding
> quota, keep at least two reviewers in different families (outside the writer/planner's family when the
> review is `critical`), record the model **actually served** in the `## Review` receipt, and reassign when
> quota dries up — never silently let a reviewer fall back into the planner's family.

#### One routing group per role — capability is encoded in the group, not in the role name

A role id that also names a magpie routing group (`group/<role-id>`) makes the model policy editable in one
place, without touching a single agent file or profile:

```bash
magpie group set builder models=workbuddy-ai/deepseek-v4.1-flash,tokenharbor/deepseek-v4.1-flash:free,...
magpie group set brainstormer models=autoclaw/zai_glm-5.3-flash,workbuddy-ai/glm-5.3-flash,...
magpie groups                       # every role's chain, in order
```

Two consequences worth stating out loud:

- **Order is policy.** `routing=order` walks the list front to back, so the first member is the role's
  primary and the rest are failover. Put a quota-exhausted model *last*, not first: a member that answers
  `429 … free quota used up` costs a wasted round-trip on every single call (measured: `tries=3` before the
  first usable member, versus `tries=1` after reordering).
- **Family separation is a group decision.** “GLM plans, DeepSeek builds” is expressed by putting only GLM
  models in `brainstormer` and only DeepSeek models first in `builder`. Never enforce it by renaming a role or
  by editing an agent file per model change.

Verify the policy landed, don't assume it — the router records which member actually served each call:

```bash
magpie usage --csv 7d | grep 'group/'     # requested_model=group/builder  served_model=deepseek-v4.1-flash
```

A role whose requests show a *different family* than its group intends is a group-ordering bug, not a
model-quality judgement.

#### Enforcement mode: who may write — `strict` vs `repo`

Tier says *how much pipeline* a change needs; the enforcement mode says *who is allowed to write*. They
are independent: `standard` does not mean "the Lead may self-implement" unless the repo's own policy
opted into it.

| Mode | Who writes | Plan gate |
|---|---|---|
| `strict` (default, fail-closed) | the Lead must not write — implementation goes through `builder` | mandatory when the repo has a plan directory; a delegation passes only with an `issue_ref` that resolves to a plan file whose audit section shows an open-PA0/PA1-free verdict. A missing `issue_ref`, an unresolvable plan file, or a FAIL/no-verdict denies |
| `repo` (opt-in, single-owner) | the Lead owns the work and writes directly; a worker is the exception (independent review of a critical change, narrow expertise, two independent parallel pieces, an explicit user request) | the host repo's law decides |

How to know which mode you are in — read it, never assume it:

- `strict` is returned when the project is untrusted, the repo has no `origin`, the repo has no valid
  orchestration-policy file, or the policy's `remote` does not match `origin`.
- `repo` requires a valid policy file (`schema: 1`, `ownerMayWrite: true`, `remote` matching `origin`) on a
  trusted project.
- The exact file names, schemas and line numbers of the extension that resolves the mode are **host
  properties, not this policy's** — resolve them from the installed runtime's own docs, not from memory.

Consequence for the tier table in the core: the `standard` row ("one worker") applies to `strict` repos
with an approved plan. The deny is deliberate fail-closed, not permission for the Lead to self-implement.
The `read-only` tier and question/design work never route through a worker either way.

#### Editing group members needs no follow-up edit — but four things can still bite

Because every pin (the agent file) names `group/<role-id>` and never a member, changing what a role runs is
**one command and nothing else** — no agent-file edit, no restart:

```bash
magpie group set builder models=<new chain>   # pins still say group/builder → they keep working
```

What does *not* follow automatically:

1. **A member id can lie about the model it serves.** `autoclaw/zai_auto` answers as
   `deepseek/deepseek-v4-flash-vision-exp`; the router happily reports the id you asked for, so a group can
   silently break its own family policy. Probe identity, don't trust the label:
   `bash scripts/audit-pins.sh --probe` (or read `served_model` in `magpie usage --csv`).
2. **Thinking levels are per member and get downgraded silently.** A group's `levels` is what agents are
   *offered*; a member that lacks the level is sent its nearest (measured: profile pinned `xhigh`, the
   served request logged `effort=high` on a member whose max is `high`). If a role's reasoning level is part
   of the contract, put a member that actually supports it first — or set `effort=agent` so the agent file's
   level is the one that gets sent (see the classifier section below).
3. **A dead primary costs a round-trip on every call.** Quota-exhausted members answer `429` before
   failover; keep them last or drop them.
4. **Advertised context can shrink.** A group's context is derived from its members, so adding a small-context
   model can lower the window the agent is told it has — set `context=` explicitly if that matters.

Structural pins (does the id exist, is it the role's own group, is the thinking level offered) are cheap to
re-check and catch 1, 3 and 4 partially: run `audit-pins.sh` after any member edit; run it with `--probe`
when you changed a *provider*, not just a model.

A member whose id lies **on purpose** (kept because the family is what matters, not the label) is declared
once, next to the machine, and the probe then checks the declared family instead of the label:

```bash
# ~/.config/magpie/audit-pins.exceptions   (template: scripts/audit-pins.exceptions)
group/builder autoclaw/zai_auto -> deepseek     # AutoClaw's auto router answers as deepseek-v4-flash-vision-exp
```

Without that line the probe fails the member; with a line whose expectation is wrong, it fails too
(`declared to serve a 'glm' model but actually serves …`) — so the exception cannot rot silently.

#### Effort can be delegated to a classifier — decide deliberately

`effort=auto` hands the per-turn reasoning level to a classifier model instead of the agent file:

```bash
magpie group set builder effort=auto classifier=opencode-zen/jev-1.13-free
magpie group set reviewer-1 effort=agent     # opt one role back to its agent file's thinking level
```

What that actually means, measured on this pipeline:

- The classifier is a **routing-only model** — it holds no conversation (`only decides a routing group's
  model and effort; it holds no conversation`), so it can never be a group *member*.
- It is called **once per turn**, not per request: 3 classifier calls covered 6 group calls in one probe, and
  each turn's follow-ups reused the decision (`kind=routing` rows in `magpie usage --csv`).
- The chosen level **overrides the agent file's `thinking:`**: a trivial “reply with X” turn was sent
  `effort=low` on a role pinned `high`, and a multi-file comparison turn was sent `effort=high`. So the
  `thinking:` line only governs a group whose `effort=agent`.
- Keep at least one deterministic role if the level is part of an audit contract (reviewer, panel reviewers):
  a classifier that answers “low” to a subtle review question quietly weakens the gate.

#### Model ownership of the DeepSeek protocol (pointer, not a copy)

When a role (`builder`, or a `reviewer-N` the Lead routed to a DeepSeek model) is routed to a DeepSeek model, the batching, JSON-repair, cache and
effort rules are **owned by [`../../deepseek-buff/SKILL.md`](../../deepseek-buff/SKILL.md)**. Read it there
(its batch-injection section, its JSON repair script, its cache/compaction section). Do not restate its
prompt text, `stepPrompt` string or settings in this file or in an agent prompt: a second copy is a second
source of truth, and the copy silently ages while the model behaviour moves.

The only policy this repo keeps is the invariant: *batched execution is about fewer round trips, never
about doing less* — every part of the request still runs, every AC is still probed, and cost/budget wording
is never used to justify skipping a test.

#### Probe the model pin before the first delegation

A `model:` line in a Pi agent file is a **claim about the provider's catalogue**, and a stale claim fails
instantly and loudly — the child never starts:

```
404: magpie knows no model "group/free"; did you mean group/glm-free …?
```

So list what the provider really serves (`curl -s "$BASE/v1/models" | jq -r '.data[].id'`, or
`pi --list-models`) and match the pin to an id that is actually there, *including the routing group's
real name*. Do not invent a `group/<adjective>` because it looks consistent with its neighbours; one
probe per pin (`pi -p --model <pin> "reply OK"`) is cheaper than a phase that dies mid-pipeline.

#### Surviving model / provider churn

Two things are hard-coded and **none of them is edited by picking a model for the *current* agent** in a
model picker:

1. the `model:` and `thinking:` lines in each `$PI_CODING_AGENT_DIR/agents/*.md`
2. the routing group behind each of those pins (`group/<role-id>`) and the group's `levels` list

| You change | Does delegation still work? |
|---|---|
| The Lead agent's own model (per-agent picker) | ✅ profiles and agent files are untouched — children keep their own pins |
| An agent file's model / thinking level | ✅ if the id is real for `provider: pi`; a typed id still routes even when Pi's picker (a snapshot) does not list it |
| Magpie routing-group **members** | ✅ `routing: "order"` fails over to the next member |
| Magpie routing-group **id** renamed or deleted | ❌ every pin pointing at it dies with `404 … knows no model` |
| `models.json` drops the `magpie` provider | ⚠️ the pin still routes (Pi warns `Using custom model id`), but context-window and thinking metadata go stale |
| The Lead switched to another provider (opencode / codex / …) | ✅ the child pins are unchanged; only the Pi-specific notes above stop applying |
| A group's `levels` narrowed | ⚠️ an agent file whose `thinking:` fell out of the list is launched at the nearest level (a group with `levels=low,high,xhigh,max` has no `medium`) |

After any of those changes, audit every pin in one shot instead of discovering the break at Phase 2:

```bash
bash scripts/audit-pins.sh        # exit 0 = all pins resolve; exit 1 = names the dead pin + a suggestion
```

It checks each agent file's model id against the router catalogue, whether that id is the role's own routing
group, whether its `thinking:` is offered by the group's `levels`, and whether the id is listed in
`models.json`. Pi's own `models.json` is **metadata only**: an id it does not list still routes (Pi warns
`Using custom model id`), so the router — not `models.json` — is the source of truth; add new ids to
`models.json` anyway to keep context-window and thinking-level handling correct.

### Model 2 — Mode / role switching inside one session
- **Signal:** the harness runs a single chat session but can switch persona/mode with permission limits.
- **Mechanism:** load the role definitions from the config surface the harness actually reads, then switch
  before each phase — Phase 1 `brainstormer` (read-only) → Phase 1.5 plan audit (Chế độ C, read-only) →
  Phase 2 `builder` (after approval) → Phase 3 `builder` runs the gates and `tester` adjudicates the
  evidence → Phase 4 `reviewer-N` → Phase 5 `builder`.

| Harness | Config surface | Notes / constraints |
|---|---|---|
| OpenCode | the `agent` key in `opencode.json`, or `~/.config/opencode/agents/<role>.md` | if the roles are not declared here, Model 2 cannot run — fall back to Model 3 |
| Antigravity CLI | `~/.gemini/antigravity-cli/settings.json` (`model`, `agentMode`) | **no read-only mode exists** (it starts with `--dangerously-skip-permissions`), `thinkingOptions` is empty so the reasoning level is baked into the model id (`gemini-3.8-flash-high`), and it reads no per-role agent file — paste the role's prompt into the initial prompt |

- **Read-only drift warning.** A role marked read-only on one surface may be write-enabled on another
  (e.g. a profile whose `modeId` is `build` or `full-access`). **Never infer a read-only boundary from the
  role name** — state the prohibition explicitly in the role's prompt. Measured example: the Antigravity
  CLI exposes exactly one mode, `full-access` (`--dangerously-skip-permissions`), so a planner launched
  there is *not* read-only no matter what the role is called.
- **No cross-surface sync gate is possible.** Global harness config lives outside the repo, so a CI test
  cannot read it. Drift between surfaces is a known risk: review both by hand whenever either changes.

### Model 3 — Single-agent sequential fallback
- **Signal:** the harness has neither a subagent tool nor mode switching (e.g. a **standalone** `pi` CLI
  session with no `subagent` extension, Aider, a plain CLI chat). Pi ships no native subagent tool and no
  mode switch, so it lands here *unless* the installed `subagent` extension is loaded. Inspect the tool
  schema before choosing: an empty `pi mcp list` does not rule Model 1 out.
- **Mechanism:** the same agent runs the whole pipeline by context-shifting between roles, and must hold
  each role's boundary honestly:
  - Phase 1 — act as `brainstormer` (read-only; plan per the repo template; run the plan gate).
  - **Stop and ask the user.**
  - Phase 1.5 — act as `reviewer-N` in Chế độ C: audit the plan on your own assumptions' blind spots and
    write the verdict into `## Thẩm định plan`.
  - Phase 2 — only after approval, act as `builder`.
  - Phase 3 — act as `builder` and run the full gate chain, then act as `tester` and re-adjudicate that raw
    evidence statically (you cannot re-run the suite under the read-only boundary; mark it `not-run` if the
    raw output is missing).
  - Phase 4 — act as `reviewer-N`; attack your own diff and rebut your own decisions.
  - Phase 5 — act as `builder` again; sync metrics from the live source and bump the version.
