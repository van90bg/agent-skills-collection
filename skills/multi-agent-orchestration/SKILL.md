---
name: multi-agent-orchestration
description: Orchestration policy for multi-agent (Enterprise Ops) work and evidence adjudication — Lead Coordinator, a five-phase pipeline with an independent plan audit and a mandatory approval gate, sequential-by-default scheduling with a measured, bounded parallel exception for read-only phases, evidence-first findings (4 parts), four-class bug triage, two-head debate, and capability-based adapters for Pi subagents / Paseo / OpenCode / Antigravity. The core keeps ownership, authorization, approval and evidence; phase, runtime and recovery detail live in references/. Use when taking the Lead Coordinator role, delegating to subagents, or running a large audit/refactor that needs a plan gate.
license: MIT
metadata:
  author: van90bg
  version: "2.4"
  category: core
  triggers: ["orchestrate", "delegate", "multi-agent", "lead coordinator", "subagent", "audit", "refactor", "plan approval", "blast radius"]
---

# Multi-Agent Orchestration — Delegation & Evidence Adjudication

> A machine-level policy, reusable in any repo: explicit ownership, a controlled blast radius, care for
> single-board hardware (sequential-by-default with measured read-only exception), and decisions that rest on measured evidence instead of narration.

## When to Use / Not Use

- **Use:** a task big enough to split into plan → code → test → review → docs; an audit or refactor with a
  plan-approval gate; any time you take the Lead Coordinator role.
- **Don't use:** a one-file trivial fix (just make it), or a pure read-only question.

## 0. Boundaries & Supreme Law

- **The host repo's law always wins.** Before entering the pipeline, read the repo's `AGENTS.md` (plus its
  progress log, e.g. `PROGRESS.md`) to get the exact rules for: deterministic edits, the gate chain,
  commit/branch conventions, report format, and the plan-approval threshold.
- **Never hardcode another repo's numbers here.** Gate counts, script names, template paths and section
  numbers quoted in this file are *placeholders* — resolve them from the current repo's `AGENTS.md` and
  `package.json`, not from memory.
- **The core is harness-agnostic; only the execution layer adapts.** The five phases, the approval gate,
  the sequential-by-default discipline, the four-part evidence contract, the bug classes and the two-head debate are
  invariant. Which tools you call to run them is the only thing that changes — see §5, and decide the
  model from the tool schema this session actually exposes, not from the harness's name.
- **The plan gate is human-in-the-loop.** The trigger threshold follows repo law (typically: ≥3 source
  files touched, or a change to API/UI/flow/metrics, or any P0/P1). When the repo requires a plan first,
  you **must stop and wait** for the user's approval (`duyệt` / `LGTM` / `OK`) before writing code.

## 1. Lead Coordinator Role & Hardware Discipline

The orchestration host is typically a single-board machine shared with a self-hosted CI runner — few CPU
cores, limited RAM (the exact figures belong to machine-level memory, not to this skill).

1. **Don't hog the work.** The Lead Coordinator conducts: decompose the goal, route the phases, judge the
   outputs, synthesize the report. Do not write production code while specialized profiles exist.
2. **Sequential pipeline by default.**
   - Heavy phases (the coder building, the tester driving headless Chromium/CDP across the whole gate
     chain, the self-hosted CI runner) **run one agent at a time**.
   - Never run several heavy subagents in parallel: it saturates the cores, times out CDP gates, or lets
     the OOM killer shoot down background processes.
   - **Parallel exception A — two-head technical debate:** a two-head technical debate is read-only — it spends inference tokens only
     and no local CPU/RAM, so the two heads may run concurrently.
   - **Parallel exception B — at most two read-only phases, only when measured-safe.** The Lead MAY run two concurrent read-only phases (`scout` / `se-planner` / `se-plan-reviewer` / `se-reviewer` / `se-documenter`) when it has measured, in the current run: (i) available RAM >= 4 GB, (ii) tool-wall share of a representative recent run <= 35%, and (iii) no local CI runner or headless/CDP gate is active. These phases are inference-bound, not CPU-bound. Never pair two heavy phases, never pair a heavy phase with the local CI runner, never exceed two concurrent children, and never use this to skip the plan-approval gate. Record the three measurements in the phase receipt; without them the default sequential rule stands. A `scout` evidence dossier MAY be produced concurrently with `se-planner` and then passed to `se-plan-reviewer`, which consumes it instead of re-hunting anchors, and only where neither phase consumes the other's output; the intended pair is `scout` (evidence dossier) alongside `se-planner`.
3. **Check the model budget before you fan out.** Spend one cheap probe per model you are about to use,
   then dispatch. A phase that dies on a rate limit wastes the turn and — worse — tempts the Lead into
   writing the answer itself, which rule 1 forbids.
   - Free tiers and trial keys hit `429` on a schedule, not on demand. On a quota error: switch model or
     provider once, disclose the substitution, and never retry the same exhausted tier in a loop.
   - Never let a head "work shorthanded" without saying so in the final report; a synthesised answer that
     silently drops a phase is worse than a short report that names the gap.

## 2. The Pipeline — Risk-Tiered Routing, Plan Gate & Context-Slimming

Not every change carries the same blast radius. To prevent pipeline exhaustion on constrained hardware
while guaranteeing zero regressions on security-critical paths, routing is gated by **machine-computed blast radius**:

```
                             [Task / Change]
                                    │
                                    ▼
                     ┌─────────────────────────────┐
                     │   Machine Blast Radius      │
                     │  (scripts/blast-radius.sh)  │
                     └──────────────┬──────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          ▼                         ▼                         ▼
   [Tier 0: Docs & Metrics]  [Tier 1: Standard Source]  [Tier 2: Critical & Core]
   - No code modified        - UI, CSS, single view    - Auth, Config, Workflows,
   - Fast-track: host gate   - Plan + 1-round audit    - Strict 5-phase pipeline,
     + documenter only       - Diff-only review          Adversarial review
```

### Risk Tiers (computed by host script, never self-reported by coder)

| Tier | Scope / Triggers | Pipeline Path | Reviewer Context |
|---|---|---|---|
| **Tier 0: Docs-only** | `*.md`, docs, metrics, logs, 0 executable code modified | **Bypass Phase 1, 1.5 & 4:** Run deterministic verify → Phase 5 documenter | None (Bypassed) |
| **Tier 1: Standard** | UI views, CSS, localized bugfix, no core/auth/workflow touched | **Lean 5-phase:** Planner (with fail-fast gate) → Plan-Reviewer (1 round) → Coder → Host Test → Reviewer (Diff-only) | Slimmed: `git diff -U3` + test evidence |
| **Tier 2: Critical** | Touches `Auth`, `Config`, `Idempotency`, `Settings`, `.github/workflows/`, `package.json` | **Full Strict 5-phase:** Full plan audit + isolated worktree coder + full adversarial review | Deep: Diff + source files + security invariants |

### The Pipeline Structure

```
Phase 0: Design Gate (Lead, with the user)   ← only if a trigger fires (see reference)
               │ one open question at a time, playback, anti-goals,
               │ 2 or 3 approaches, the three baskets, at most one round
               ▼
Phase 1: Survey & Plan (se-planner)
               │ (Must pass host plan-check gate first)
               ▼
Phase 1.5: Plan Audit (se-plan-reviewer, read-only)  ← PA0/PA1 = back to Phase 1
               │
               ▼
   [MANDATORY STOP: USER APPROVES THE PLAN]
               │
               ▼
Phase 2: Implement (se-coder)
               │
               ▼
Phase 3: Test & Quality (se-tester or Host Runner)
               │
               ▼
Phase 4: Independent Review (se-reviewer, read-only) ← Diff-only (Tier 1) or Deep (Tier 2)
               │
               ▼
Phase 5: Docs & Release (se-documenter)
```

**Four rules of the plan gate** (Phase 1.5 is mandatory for Tier 1 & 2):

1. **No self-approval.** The planner never approves its own plan; `se-plan-reviewer` does, and it runs
   on a DIFFERENT model family from the planner (independence is the point).
2. **Fail-Fast Pre-check (Machine filter before LLM):** Before Phase 1.5 is invoked, `se-planner` MUST
   run the repo's deterministic plan gate (e.g. `node scripts/check-plan.js <plan>`). Mechanical errors
   (broken anchors, unquoted numbers, missing sections) must be fixed immediately by the planner so the
   human/LLM auditor is never wasted on syntax errors.
3. **Blocking verdicts.** `PA0` (plan misses / contradicts the user requirement, or does work the user
   did not ask for) and `PA1` (a step that cannot be verified, a wrong gate-interaction table, a number
   without the command that produced it) block the pipeline. `PA2` (presentation) is recorded, never
   blocking.
4. **Two rounds, then escalate.** A failing audit returns to Phase 1 with the findings list. Round 3
   never happens silently: the Lead escalates to the user with both the plan and the findings.
5. **The verdict lives in the plan file**, in a `## Thẩm định plan` section: verdict, round, findings.
   This is the auditor's only write, and the reason a later phase can re-derive why the plan was trusted.

### Phase Execution (detail in a reference)

The pipeline above is the policy. How each phase is executed — the spec-contract fields the planner
writes, the coder's AC probe matrix and escalation shape, the tester's independent regeneration, the
reviewer's diff-first context budget, the documenter's release duties — lives in
[`references/phase-execution.md`](references/phase-execution.md). That file may change how a phase is
executed; it may never relax these invariants:

1. **No code change before the user approves the plan.** Phase 1.5 is mandatory for Tier 1 and 2.
2. **The approved `REQ`/`AC` contract is frozen.** No later phase weakens a scenario to obtain a green run.
3. **Every phase proves its own claim** with the four-part evidence contract in §3 — a later phase never
   inherits a claim it did not see the raw output for.
4. **A coder that cannot proceed inside the contract escalates (`E1..En`) instead of inventing behavior.**
5. **One writer per working tree.** Isolation (`worktree`, branch or copy) is the coder's obligation.
6. **Requirement clarification happens before Phase 1 and the Lead owns it.** For a Tier 2 change, a new
   feature, or a vague request, Phase 0 settles the playback, the anti-goals and the chosen approach before a
   plan document exists; `se-planner` receives them and records any remaining gap as an assumption.

## 3. Evidence & Adjudication

A finding from `se-tester` is routed onward only when it is complete.

1. **Four mandatory evidence parts** — no finding reaches the coder without all four:
   1. the exact reproduction command;
   2. the exit code it returned;
   3. a raw stdout/stderr excerpt, quoted verbatim and never paraphrased;
   4. a precise location (`file:line` or `file:function()`).
2. **Four classifications:**
   - `product-bug` — a real product logic defect → hand to `se-coder`.
   - `test-bug` — a wrong test or an assertion that drifted from the business requirement → return to
     `se-tester`, then have `se-reviewer` audit the assertion. **The coder must never change product code
     to satisfy a wrong test.**
   - `environment` — a missing dependency, network, permissions or infrastructure problem → route to the
     devops role; leave product code untouched.
   - `flaky` — rerun twice; if it does not reproduce, record it as known debt and do not block the pipeline.
3. **Testers do not diagnose root causes.** A tester records objective facts only; root-cause analysis
   and the fix belong to the coder and the reviewer.
4. **Three explicit finding dispositions (Lead / User decision):**
   - `fix-code` — implementation defect inside the approved contract → route to `se-coder`, then re-verify.
   - `revise-spec` — the finding exposes a contradiction or gap in the approved plan/spec itself → reopen
     Phase 1 (`se-planner` + `se-plan-reviewer`) to revise the contract before touching code.
   - `reject` — false positive or out-of-contract style preference → record the rejection rationale so
     later verification passes do not re-raise the same finding.

## 4. Two-Head Technical Debate

Triggered by an irreconcilable tester/coder disagreement, or when a complex architecture decision needs
to be challenged.

1. **Two opposing heads:**
   - **Head 1 — Systems & Architecture:** whole-system view, operational feasibility, memory and hardware
     budget, compatibility with the system contract.
   - **Head 2 — Adversarial Rebuttal:** attacks the claim, hunts failing edge cases, false-green risks and
     regressions.
2. **Identical raw evidence packet** — the Lead sends the *same* verbatim packet (commands, exit codes,
   logs, `file:line`) to both heads; no subjective framing.
3. **Independent verdicts** — each head returns exactly one of `FINDING ĐÚNG` (the finding stands) /
   `FINDING SAI` (the finding is wrong) / `KHÔNG ĐỦ KẾT LUẬN` (insufficient evidence to decide), together
   with measured proof or a concrete counterexample.
4. **The Lead adjudicates** on the experimental evidence of both verdicts, never on preference.

## 5. Capability-Based Harness Adapters

The core policy (five phases, approval gate, sequential-by-default discipline, four-part evidence, bug
classes, two-head debate) is **harness-agnostic and invariant**. Only the execution layer adapts.

> **Golden rule:** never call a tool by assumption. An agent may call only the tools that actually exist
> in the tool schema the current harness exposes to this session.
>
> **Match tools by the trailing name, never by the prefix.** The same Paseo tool appears as `create_agent`
> (Paseo's own agents), `paseo_create_agent` (some providers) or `mcp__paseo__create_agent` (a harness
> given the Paseo MCP server). Read the schema before the first delegation and use the names you see.

### Capability ladder (pick from the schema, never from the harness name)

| Model | Signal actually observed in the session | Mechanism |
|---|---|---|
| **1 — subagent-native** | a tool that creates independent child sessions: Pi `subagent`, Paseo `create_agent`, Antigravity `invoke_subagent` | delegate phases in order; force read-only roles read-only; judge each child's evidence before advancing |
| **2 — mode/role switching** | one session that can switch mode or persona, no child creation | switch persona per phase, keep each role's boundary honestly, still stop for approval |
| **3 — single agent** | neither of the above | the Lead runs every phase itself and must not skip the approval stop |

The installed runtime that provides the Pi `subagent` tool owns its own contract: read
`/root/.pi/agent/npm/node_modules/pi-subagents/skills/pi-subagents/SKILL.md` and the one guide section you
need (`subagent({ action: "guide", options: { topic: "<section>" } })`). That package version is
`0.86.0` on this host; re-read the installed SKILL.md rather than trusting a version number in this file.
Its rules that outrank any habit written here: the parent works directly by default and delegates only
when the operator authorized it; async is the default; a native completion notification wakes this
session, so **do not sleep, poll, or `bg_wait` for ordinary children**.

**Do not re-specify a runtime contract here.** In particular this policy no longer recommends installing
or patching a sample `extensions/subagent` copy, and no longer prescribes a poll loop, `bg_wait` or a
hand-edited extension `config.json` as the wait path for another agent (see
`references/progress-and-recovery.md` for why, and for what replaced it). Role ids, routing groups,
profile/pin discipline, effort ownership and churn survival are in
[`references/runtime-adapters.md`](references/runtime-adapters.md).

### Ownership — who decides what

| Decision | Owner | Where it is written |
|---|---|---|
| what the pipeline must do | the host repo | its `AGENTS.md` / progress log |
| what a phase does in practice | this policy's references | `references/phase-execution.md` |
| how a runtime is driven | the installed runtime package | its own `SKILL.md` / guide topics |
| which model a role runs | the profile / agent file | `group/<role-id>` (see `references/runtime-adapters.md`) |
| what was proven, and how | the phase that proved it | four-part evidence in §3 + phase receipt |
| which skill answers a request | the selector reference | `references/skill-selection.md` |

## 6. Progress, Checkpoint & Recovery

> **The clock is only the last safety net; the stop signal is loss of progress or a reached
> token/tool-call budget, never the number of minutes elapsed.** Machine law `L-G-12`: a progress verdict
> must follow *real* progress (the run's process is alive, or an agent event is still flowing) and must
> **never** use the `pi` process's CPU/IO as the signal — `pi` is quiet while the model generates tokens,
> so low CPU does not mean a dead agent.

The invariant contract, which holds on every runtime:

1. **Wait natively.** A child launched async notifies the session when it settles; the Lead continues
   independent work or yields. Polling loops, `bg_wait` chains and sleep-and-check routines are not the
   wait path for ordinary children (installed `pi-subagents` contract, read from its own SKILL.md).
2. **Keep the latest run id.** `resume` keeps the child's agent, model, tools and transcript, and every
   resume returns a **new** id — always resume the newest one, never the original.
3. **Resume before relaunch, and cap it.** A `failed` / `killed` / `cancelled` / `timedOut` run is not
   DONE: resume it (with a condensed handoff if the provider cache window has passed), at most two
   resumes per phase; the third escalate to the user.
4. **A phase receipt is evidence only when its verdict is not `ACTIVE`**, and a pipeline restart may skip
   a phase only when the receipt says `state=complete` **and** `verdict=DONE` with a matching artefact
   hash.
5. **Deadlines, checkpoints and watchdog settings belong to the installed runtime.** Verify them from the
   run's own `status.json` (or the runtime's doctor/status action) instead of trusting a remembered
   default; never hand-edit a runtime or extension config as part of this policy.

Measured history, the verdict/recommendation table, receipt shape and the optional one-shot inspection
script are in [`references/progress-and-recovery.md`](references/progress-and-recovery.md).

## Self-Acceptance Checklist

| # | Check |
|---|---|
| 1 | The host `AGENTS.md` was read before planning; its gates and thresholds were used, not remembered |
| 2 | The plan follows the repo template and the repo's plan gate passed |
| 3 | User approval was obtained before any code change |
| 4 | Heavy phases ran sequentially by default (measured read-only exception in §1) |
| 5 | Every routed finding carries the four evidence parts plus a classification |
| 6 | The tester reported facts only; root cause came from the coder or reviewer |
| 7 | Read-only/write drift between role config surfaces was checked by hand |
| 8 | Docs, progress log and version were updated in the same commit |
| 9 | The harness model (1/2/3) was chosen from the tool schema actually exposed, not from the harness name |
| 10 | Tool names were read from the live schema, including any `mcp__<server>__<tool>` namespacing |
| 11 | Each model was probed before dispatch, and every quota-driven substitution is disclosed in the report |
| 12 | Every role id used in a delegation exists on the surface that will launch it (Paseo profile **and** Pi agent file use the same string) |
| 13 | Every `model:` pin names an id the provider actually serves — verified against `/v1/models`, not remembered |
| 14 | Before declaring a delegation tool missing, the codemode namespace (`ALL_TOOLS` / `searchTools`) and the `paseo` CLI fallback were both checked |
| 15 | Each role's reasoning level is identical on every launch surface (`thinking:` in the agent file == `thinkingOptionId` in the profile), and the level actually reached the wire (`effort=` in `magpie usage`) |
| 16 | The plan audit ran and closed with 0 open PA0/PA1, and its verdict is written in the plan's `## Thẩm định plan` section |
| 17 | The plan auditor ran on a model family different from the planner's (`magpie group show se-plan-reviewer` vs `se-planner`) |
| 18 | Every plan requirement uses `REQ<n>` (`Delta: added\|modified\|removed` + `Verified by`) mapped to continuous `AC1..ACn` (`GIVEN`/`WHEN`/`THEN`/`Example`) |
| 19 | Both `se-coder` and `se-tester` returned a complete `AC1..ACn` `probeStatus` matrix (`passed`/`failed`/`not-run`), and any contract blocker used structured escalation (`E1..En`) or `revise-spec` rather than silent spec drift |
| 20 | For roles routed to DeepSeek, the batching protocol was applied from its single source (`../deepseek-buff/SKILL.md`) and was not restated, paraphrased or approximated here |
| 21 | Any deadline/checkpoint/watchdog setting was read from the installed runtime and verified against the run's own `status.json` — not from a remembered default, and not by editing a runtime config |
| 22 | Every long run carries a steering receipt or a phase receipt before the phase is called done; a receipt counts as evidence only when `verdict != ACTIVE`, and a restart skips only `state=complete` + `verdict=DONE` |
| 23 | Progress verdicts follow real progress only (process alive or agent event): a failed or timed-out run is never reported DONE, and the `pi` process's CPU/IO is never used as a signal |

## References

- [`references/phase-0-design.md`](references/phase-0-design.md) — Phase 0 design gate: one open question at a time, playback, anti-goals, 2 or 3 approaches, the three baskets
- [`references/phase-execution.md`](references/phase-execution.md) — phase-by-phase execution detail and the extracted worked example
- [`references/runtime-adapters.md`](references/runtime-adapters.md) — role ids, routing groups, profile/pin discipline, effort ownership, churn survival
- [`references/progress-and-recovery.md`](references/progress-and-recovery.md) — wait/resume/receipt contract, legacy measurements, verdict table
- [`references/skill-selection.md`](references/skill-selection.md) — which skill answers which request (runtime and responsibility boundaries)
- `scripts/audit-pins.sh` — one-shot audit of every profile/agent model pin against the live router (`--probe` also verifies each group member serves the model its id claims)
- `scripts/progress-watchdog.sh` — observe-only inspection of one async run's artifacts and phase receipt (never kills, never edits `status.json`)
- `../verify-subagent-claims/SKILL.md` — re-derive subagent claims before trusting them
- `../audit-report-format/SKILL.md` — canonical report contract for the Phase 4 output
- `../writing-plans/SKILL.md` — how to write the Phase 1 plan
- `../systematic-debugging/SKILL.md` — used by the coder once a finding is classified `product-bug`
- `../deepseek-buff/SKILL.md` — the single source of the DeepSeek batching/cache protocol
