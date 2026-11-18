# Runtime Adapters — role ids, groups, pins and churn

> Reference for [`../SKILL.md`](../SKILL.md) §5. The capability ladder and the ownership table stay in the
> core; this file holds the per-runtime detail. A runtime package's own SKILL.md always wins for how that
> runtime is called.

The core policy (five phases, approval gate, sequential-by-default discipline, four-part evidence, bug classes,
two-head debate) is **harness-agnostic and invariant**. Only the execution layer adapts:

> **Golden rule:** never call a tool by assumption. An agent may call only the tools that actually exist
> in the tool schema the current harness exposes to this session.
>
> **Match tools by the trailing name, never by the prefix.** The same Paseo tool appears as `create_agent`
> (Paseo's own agents), `paseo_create_agent` (some providers) or `mcp__paseo__create_agent` (a harness
> given the Paseo MCP server). Read the schema before the first delegation and use the names you see.


### Model 1 — Subagent-native harness
- **Signal:** the harness exposes a tool that creates independent child sessions/subagents (Paseo
  `create_agent`, Antigravity CLI `invoke_subagent`, or a Pi session whose declared tools include
  `subagent`).
- **Mechanism:** read the role definitions from whichever config surface the harness really reads (or use
  its profile-listing tool); delegate phases strictly in order; force read-only mode for the planner, the
  reviewer and both debate heads; judge each subagent's evidence before advancing a phase.

#### Pi sessions without Paseo

A Pi session on this host gets `subagent` from the **installed npm package** `pi-subagents`
(`/root/.pi/agent/npm/node_modules/pi-subagents`, version in its `package.json`), not from a copy of
`examples/extensions/subagent`. Read that package's own skill before delegating:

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

#### Materialize a profile exactly — the profile owns the reasoning level

A profile is launch configuration, not a suggestion. When you delegate, copy **`model` and
`thinkingOptionId` verbatim** into `create_agent` (or `update_agent`). Do not round the level up "because
this looks hard", and do not leave `thinkingOptionId` out — the child then runs at the caller's level, which
is how a `high` reviewer ends up at `max` and a `low` tester at `high` (measured: three live agents drifted
to `max` against profiles that said `high`).

`update_agent` only accepts **live** agents (`idle`/`running`); a `closed` agent answers
`Unknown agent '<id>'` even though it still appears in `list_agents`, so fix drift while the agent is alive.

After creating or updating, verify — one line, no guessing:

```bash
paseo ls --json | jq -r '.[] | select(.provider|test("magpie/group")) | "\(.shortId) \(.provider) \(.thinking)"'
```

Every row must match its profile's `thinkingOptionId`. `audit-pins.sh` checks the same thing across
surfaces; run it after any model, provider or profile change, and on a weekly timer, because nothing else
warns you when a routing group's members move under a role.

#### Role ids are the contract — one name per role, on every surface

The phase ids in §2 (`se-planner`, `se-coder`, `se-tester`, `se-reviewer`, `se-documenter`, plus
`se-devops` for `environment` findings and the debate heads) must be the **same string** on every surface
that can launch them: the Paseo profile, the Pi agent file, **and the magpie routing group**. Otherwise the
Lead writes a delegation the harness cannot resolve — the child never starts and the pipeline dies at
Phase 1. Keep one row per role and reconcile it when any surface moves:

| Phase / role | Paseo profile id | Pi agent file (`~/.pi/agent/agents/`) | magpie routing group | Bash fallback |
|---|---|---|---|---|
| 1 planner (read-only) | `se-planner` | `se-planner.md` | `group/se-planner` | `paseo run --provider pi/magpie/group/se-planner --title plan "…"` |
| 1.5 plan auditor (read-only) | `se-plan-reviewer` | `se-plan-reviewer.md` | `group/se-plan-reviewer` | same, `--title plan-audit` |
| 2 coder | `se-coder` | `se-coder.md` | `group/se-coder` | same, `--title code` |
| 3 tester | `se-tester` | `se-tester.md` | `group/se-tester` | same, `--title test` |
| 4 reviewer (read-only) | `se-reviewer` | `se-reviewer.md` | `group/se-reviewer` | same, `--title review` |
| 5 documenter | `se-documenter` | `se-documenter.md` | `group/se-documenter` | same, `--title docs` |
| `environment` routing | `se-devops` | `se-devops.md` | `group/se-devops` | same, `--title env` |
| debate head 1 — systems | `debate-h1-systems` | `debate-h1-systems.md` | `group/debate-h1-systems` | same, `--title h1` |
| debate head 2 — adversarial | `debate-h2-adversarial` | `debate-h2-adversarial.md` | `group/debate-h2-adversarial` | same, `--title h2` |
| debate head 3 — pragmatism (tie-break only) | `debate-h3-pragmatism` | `debate-h3-pragmatism.md` | `group/debate-h3-pragmatism` | same, `--title h3` |
| recon (optional) | `scout` | `scout.md` | `group/scout` | same, `--title recon` |
| Lead (this session) | `lead-coordinator` | — | `group/lead-coordinator` | — |

#### One routing group per role — capability is encoded in the group, not in the role name

A role id that also names a magpie routing group (`group/<role-id>`) makes the model policy editable in one
place, without touching a single agent file or profile:

```bash
magpie group set se-coder models=workbuddy-ai/deepseek-v4.1-flash,tokenharbor/deepseek-v4.1-flash:free,…
magpie group set se-planner models=autoclaw/zai_glm-5.3-flash,workbuddy-ai/glm-5.3-flash,…
magpie groups                       # every role's chain, in order
```

Two consequences worth stating out loud:

- **Order is policy.** `routing=order` walks the list front to back, so the first member is the role's
  primary and the rest are failover. Put a quota-exhausted model *last*, not first: a member that answers
  `429 … free quota used up` costs a wasted round-trip on every single call (measured: `tries=3` before the
  first usable member, versus `tries=1` after reordering).
- **Family separation is a group decision.** “GLM plans, DeepSeek codes” is expressed by putting only GLM
  models in `se-planner` and only DeepSeek models first in `se-coder`. Never enforce it by renaming a role or
  by editing an agent file per model change.

Verify the policy landed, don't assume it — the router records which member actually served each call:

```bash
magpie usage --csv 7d | grep 'group/se-'     # requested_model=group/se-coder  served_model=deepseek-v4.1-flash
```

A role whose requests show a *different family* than its group intends is a group-ordering bug, not a
model-quality judgement.

#### Editing group members needs no follow-up edit — but four things can still bite

Because every pin (Paseo profile, Pi agent file) names `group/<role-id>` and never a member, changing what a
role runs is **one command and nothing else** — no profile edit, no agent-file edit, no restart:

```bash
magpie group set se-coder models=<new chain>   # pins still say group/se-coder → they keep working
```

What does *not* follow automatically:

1. **A member id can lie about the model it serves.** `autoclaw/zai_auto` answers as
   `deepseek/deepseek-v4-flash-vision-exp`; the router happily reports the id you asked for, so a group can
   silently break its own family policy. Probe identity, don't trust the label:
   `bash scripts/audit-pins.sh --probe` (or read `served_model` in `magpie usage --csv`).
2. **Thinking levels are per member and get downgraded silently.** A group's `levels` is what agents are
   *offered*; a member that lacks the level is sent its nearest (measured: profile pinned `xhigh`, the
   served request logged `effort=high` on a member whose max is `high`). If a role's reasoning level is part
   of the contract, put a member that actually supports it first — or set `effort=agent` so the profile's
   level is the one that gets sent (see the classifier section below).
3. **A dead primary costs a round-trip on every call.** Quota-exhausted members answer `429` before
   failover; keep them last or drop them.
4. **Advertised context can shrink.** A group's context is derived from its members, so adding a small-context
   model can lower the window the agent is told it has — set `context=` explicitly if that matters.

Structural pins (does the id exist, is it the role's own group, is the thinking level offered, does every
profile have a Pi twin) are cheap to re-check and catch 1, 3 and 4 partially: run `audit-pins.sh` after any
member edit; run it with `--probe` when you changed a *provider*, not just a model.

A member whose id lies **on purpose** (kept because the family is what matters, not the label) is declared
once, next to the machine, and the probe then checks the declared family instead of the label:

```bash
# ~/.config/magpie/audit-pins.exceptions   (template: scripts/audit-pins.exceptions)
group/se-coder autoclaw/zai_auto -> deepseek      # AutoClaw's auto router answers as deepseek-v4-flash-vision-exp
```

Without that line the probe fails the member; with a line whose expectation is wrong, it fails too
(`declared to serve a 'glm' model but actually serves …`) — so the exception cannot rot silently.

#### Effort can be delegated to a classifier — decide deliberately

`effort=auto` hands the per-turn reasoning level to a classifier model instead of the profile:

```bash
magpie group set se-coder effort=auto classifier=opencode-zen/jev-1.13-free
magpie group set se-reviewer effort=agent     # opt one role back to its profile's thinkingOptionId
```

What that actually means, measured on this pipeline:

- The classifier is a **routing-only model** — it holds no conversation (`only decides a routing group's
  model and effort; it holds no conversation`), so it can never be a group *member*.
- It is called **once per turn**, not per request: 3 classifier calls covered 6 group calls in one probe, and
  each turn's follow-ups reused the decision (`kind=routing` rows in `magpie usage --csv`).
- The chosen level **overrides the profile's `thinkingOptionId`**: a trivial “reply with X” turn was sent
  `effort=low` on a role pinned `high`, and a multi-file comparison turn was sent `effort=high`. So
  `thinkingOptionId` in a Paseo profile only governs a group whose `effort=agent`.
- Keep at least one deterministic role if the level is part of an audit contract (reviewer, debate heads):
  a classifier that answers “low” to a subtle review question quietly weakens the gate.

#### Model ownership of the DeepSeek protocol (pointer, not a copy)

When a role (`se-coder`, `se-devops`) is routed to a DeepSeek model, the batching, JSON-repair, cache and
effort rules are **owned by [`../../deepseek-buff/SKILL.md`](../../deepseek-buff/SKILL.md)**. Read it there
(its batch-injection section, its JSON repair script, its cache/compaction section). Do not restate its
prompt text, `stepPrompt` string or settings in this file or in an agent prompt: a second copy is a second
source of truth, and the copy silently ages while the model behaviour moves.

The only policy this repo keeps is the invariant: *batched execution is about fewer round trips, never
about doing less* — every part of the request still runs, every AC is still probed, and cost/budget wording
is never used to justify skipping a test.

#### Probe the model pin before the first delegation

A `model:` line in a Pi agent file, or a `model` in a Paseo profile, is a **claim about the provider's
catalogue**, and a stale claim fails instantly and loudly — the child never starts:

```
404: magpie knows no model "group/free"; did you mean group/glm-free …?
```

So list what the provider really serves (`curl -s "$BASE/v1/models" | jq -r '.data[].id'`, or
`pi --list-models`) and match the pin to an id that is actually there, *including the routing group's
real name*. Do not invent a `group/<adjective>` because it looks consistent with its neighbours; one
probe per pin (`pi -p --model <pin> "reply OK"`) is cheaper than a phase that dies mid-pipeline.

#### Surviving model / provider churn

Three things are hard-coded and **none of them is edited by picking a model for the *current* agent** in a
daemon UI:

1. `daemon.agentProfiles[].provider` + `.model` + `.thinkingOptionId` (Paseo)
2. the `model:` line in each `~/.pi/agent/agents/*.md`
3. the routing group behind each of those pins (`group/<role-id>`) and the group's `levels` list

| You change | Does delegation still work? |
|---|---|
| The Lead agent's own model (per-agent picker) | ✅ profiles and agent files are untouched — children keep their own pins |
| A profile's model / thinking level | ✅ if the id is real for `provider: pi`; a typed id still routes even when Pi's picker (a snapshot) does not list it |
| Magpie routing-group **members** | ✅ `routing: "order"` fails over to the next member |
| Magpie routing-group **id** renamed or deleted | ❌ every pin pointing at it dies with `404 … knows no model` |
| `agents.providers.pi.enabled = false` in the Paseo config | ❌ all roles are `provider: pi` — nothing launches |
| The Lead switched to another provider (opencode / codex / …) | ✅ MCP is injected per harness, so `create_agent` still works; only the Pi-specific notes above stop applying |
| A group's `levels` narrowed | ⚠️ a profile whose `thinkingOptionId` fell out of the list fails on launch (a group with `levels=low,high,xhigh,max` has no `medium`) |

After any of those changes, audit every pin in one shot instead of discovering the break at Phase 2:

```bash
bash scripts/audit-pins.sh        # exit 0 = all pins resolve; exit 1 = names the dead pin + a suggestion
```

It checks each profile's provider against `agents.providers.<name>.enabled`, each model id against the live
`/v1/models`, each thinking level against that model's `reasoning_levels`, and that every profile id has a
Pi agent twin. Pi's own `models.json` is **metadata only**: an id it does not list still routes (Pi warns
`Using custom model id`), so the router — not `models.json` — is the source of truth; add new ids to
`models.json` anyway to keep context-window and thinking-level handling correct.

#### When the MCP tools are not in the declared tool list

A Paseo-hosted Pi session gets `mcp__paseo__create_agent`, `mcp__paseo__list_profiles`,
`mcp__paseo__send_agent_prompt`, `mcp__paseo__get_agent_status`, … — but depending on the Pi build they are
**codemode-only**: callable from a `codemode` script via `ALL_TOOLS` / `searchTools("agent")` /
`describeTool(...)`, and absent from the top-level tool list. Never conclude "the tool does not exist"
from the declared list alone; enumerate the codemode tool namespace first. If the server is genuinely
unreachable, drop to the bash fallback, which needs no MCP at all:

```bash
paseo run --provider pi/magpie/group/se-planner --thinking high --title "phase-1-plan" \
  --label role=se-planner "…task…"      # waits for completion, prints agent id + status only
paseo logs <id>                          # the child's transcript — final answer on the last line
paseo ls --label role=se-planner         # find a run started with --no-wait
paseo inspect <id>                       # status, model, token usage, parent agent
```

`paseo run` does **not** print the answer — it returns the table row (`agent id / status`). Always read the
child's output back with `paseo logs <id>`; treating an empty `run` result as "no answer" is how a phase
gets silently skipped.

### Model 2 — Mode / role switching inside one session
- **Signal:** the harness runs a single chat session but can switch persona/mode with permission limits.
- **Mechanism:** load the role definitions from the config surface the harness actually reads, then switch
  before each phase — Phase 1 planner (read-only) → Phase 2 coder (after approval) → Phase 3 tester →
  Phase 4 reviewer → Phase 5 documenter.

| Harness | Config surface | Notes / constraints |
|---|---|---|
| OpenCode | the `agent` key in `opencode.json`, or `~/.config/opencode/agents/<role>.md` | if the roles are not declared here, Model 2 cannot run — fall back to Model 3 |
| Antigravity CLI | `~/.gemini/antigravity-cli/settings.json` (`model`, `agentMode`) | **no read-only mode exists** (Paseo starts it with `--dangerously-skip-permissions`), `thinkingOptions` is empty so the reasoning level is baked into the model id (`gemini-3.8-flash-high`), and it reads no per-role agent file — paste the role's prompt into the initial prompt |
| Paseo | `daemon.agentProfiles` in `~/.paseo/config.json`, invoked via `create_agent` / `send_agent_prompt` | profiles ship ready-made and are the SSOT for role ids; `create_agent` has no `profile` parameter — materialize one as `provider: "<provider>/<model>"` plus `settings.thinkingOptionId` / `settings.modeId`, and check the profile's model still exists in the provider catalogue |

- **Read-only drift warning.** A role marked read-only on one surface may be write-enabled on another
  (e.g. a profile whose `modeId` is `build` or `full-access`). **Never infer a read-only boundary from the
  role name** — state the prohibition explicitly in the role's prompt. Measured example: Paseo's
  `antigravity` provider exposes exactly one mode, `full-access` (`--dangerously-skip-permissions`), so a
  planner launched there is *not* read-only no matter what the profile is called.
- **No cross-surface sync gate is possible.** Global harness config lives outside the repo, so a CI test
  cannot read it. Drift between surfaces is a known risk: review both by hand whenever either changes.

### Model 3 — Single-agent sequential fallback
- **Signal:** the harness has neither a subagent tool nor mode switching (e.g. a **standalone** `pi` CLI
  session with no Paseo MCP server and no `subagent` extension, Aider, a plain CLI chat). Pi ships no
  native subagent tool and no mode switch, so it lands here *unless* something hands it a subagent tool —
  Paseo and the `subagent` extension both do. Inspect the tool schema before choosing: an empty
  `pi mcp list` does not rule Model 1 out.
- **Mechanism:** the same agent runs the whole pipeline by context-shifting between roles, and must hold
  each role's boundary honestly:
  - Phase 1 — act as the planner (read-only; plan per the repo template; run the plan gate).
  - **Stop and ask the user.**
  - Phase 2 — only after approval, act as the coder.
  - Phase 3 — act as the tester and run the full gate chain.
  - Phase 4 — act as the reviewer; attack your own diff and rebut your own decisions.
  - Phase 5 — act as the documenter; sync metrics from the live source and bump the version.
