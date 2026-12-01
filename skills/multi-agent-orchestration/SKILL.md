---
name: multi-agent-orchestration
description: "Orchestration policy for multi-agent (Enterprise Ops) work and evidence adjudication — Lead Coordinator over exactly four role ids: `brainstormer` (read-only survey + plan), `builder` (the single writer per working tree: implementation, machine/`environment` work, docs and release), `tester` (read-only, adjudicates static evidence only — it cannot run the suite, so `builder` runs it), and the Lead-chosen read-only roster `reviewer-1..3` (general-purpose reviewers assigned per run, no fixed viewpoints, no mandatory three, which also runs the Phase 1.5 plan audit in Chế độ C). A five-phase pipeline with an independent plan audit and a mandatory approval gate, sequential-by-default scheduling with a measured, bounded parallel exception for read-only phases, evidence-first findings (4 parts), four-class bug triage, and Lead-owned review and deliberation inside the review (no separate debate skill, no round/tool-call ceiling — stop when no new evidence arrives) with capability-based adapters for Pi subagents / OpenCode / Antigravity. The core keeps ownership, authorization, approval and evidence; phase, runtime and recovery detail live in references/. Use when taking the Lead Coordinator role, delegating to subagents, or running a large audit/refactor that needs a plan gate."
license: MIT
metadata:
  author: van90bg
  version: "3.0"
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
  the sequential-by-default discipline, the four-part evidence contract, the bug classes and the Lead-owned review
  panel are invariant. Which tools you call to run them is the only thing that changes — see §5, and decide the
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
   - Heavy phases (the `builder` building, running the whole gate chain and driving headless Chromium/CDP,
     the self-hosted CI runner) **run one agent at a time**.
   - Never run several heavy subagents in parallel: it saturates the cores, times out CDP gates, or lets
     the OOM killer shoot down background processes.
   - **Parallel exception A — two read-only reviewers in parallel:** `reviewer-1..3` are read-only —
     they spend inference tokens only and no local CPU/RAM — so two of them may run concurrently, on the same
     read-only, inference-bound condition as exception B.
   - **Parallel exception B — at most two read-only phases, only when measured-safe.** The Lead MAY run two concurrent read-only phases (`brainstormer` / `reviewer-1..3` / `tester`) when it has measured, in the current run: (i) available RAM >= 4 GB, (ii) tool-wall share of a representative recent run <= 35%, and (iii) no local CI runner or headless/CDP gate is active. These phases are inference-bound, not CPU-bound. Never pair two heavy phases, never pair a heavy phase with the local CI runner, never exceed two concurrent children, and never use this to skip the plan-approval gate. Record the three measurements in the phase receipt; without them the default sequential rule stands. A read-only `reviewer-N` evidence dossier MAY be produced concurrently with `brainstormer` and then passed to the Phase 1.5 auditor (`reviewer-1..3`, Chế độ C), which consumes it instead of re-hunting anchors, and only where neither phase consumes the other's output; the intended pair is `reviewer-N` (evidence dossier) alongside `brainstormer`. `builder` is the one writer and is never part of a parallel pair.
3. **Check the model budget before you fan out.** Spend one cheap probe per model you are about to use,
   then dispatch. A phase that dies on a rate limit wastes the turn and — worse — tempts the Lead into
   writing the answer itself, which rule 1 forbids.
   - Free tiers and trial keys hit `429` on a schedule, not on demand. On a quota error: switch model or
     provider once, disclose the substitution, and never retry the same exhausted tier in a loop.
   - Never let a reviewer "work shorthanded" without saying so in the final report; a synthesised answer that
     silently drops a phase is worse than a short report that names the gap.

## 2. The Pipeline — Risk-Tiered Routing, Plan Gate & Context-Slimming

Not every change carries the same blast radius. To prevent pipeline exhaustion on constrained hardware
while guaranteeing zero regressions on security-critical paths, the **Lead decides the tier** from
consequence × scope. `scripts/blast-radius.sh` is a supporting signal, never the decider: a self-assigned
label is not evidence of `standard`, and an unclear risk raises the tier before any mutation.

```
                             [Task / Change]
                                    │
                                    ▼
                     ┌─────────────────────────────┐
                     │  Lead chốt tier:            │
                     │  hậu quả × phạm vi          │
                     │  (blast-radius.sh = tín     │
                     │  hiệu bổ sung, không chốt)  │
                     └──────────────┬──────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          ▼                         ▼                         ▼
       [read-only]               [standard]                [critical]
   - 0 mutation             - docs, UI/CSS, one view   - Auth, Config, Workflows,
   - Lead tự chạy, không    - 1 worker tự lo scope/AC    package.json, dữ liệu,
     trần số lệnh đọc       - Phase 1/1.5 = tuỳ Lead     quyền
   - báo cáo đủ 4 phần      - review có điều kiện      - Phase 1 + 1.5 bắt buộc,
                                                        review khác family
```

### Risk Tiers (decided by the Lead: consequence × scope; the host script is supplementary)

| Tier | Scope / Triggers | Pipeline Path | Reviewer Context |
|---|---|---|---|
| **read-only** | Audit/diagnosis with 0 mutation, any number of read commands | **No pipeline:** the Lead runs the probes itself and answers with four-part evidence | None (Bypassed) — no review roster |
| **standard** | Docs, UI/CSS, localized bugfix; no auth/config/workflow, data or permission surface | **Lean:** one worker (`builder`) owns scope + `REQ`/`AC` + verification commands and attaches its own self-test evidence → host test → diff-only review when logic/impact warrants it. Phase 1/1.5 are the Lead's call at this tier | The review roster is **not mandatory**: the Lead picks **one** reviewer (`reviewer-1..3`) when logic/impact warrants it, on `git diff -U3` + test evidence |
| **critical** | Touches `Auth`, `Config`, `Idempotency`, `Settings`, `.github/workflows/`, `package.json`; data or permission migration | **Full strict:** Phase 1 `brainstormer` → Phase 1.5 Chế độ C audit on a DIFFERENT model family → user approves → isolated worktree `builder` → `builder` runs the suite, `tester` adjudicates the evidence → Lead-chosen review roster | The Lead picks **≥2** from `reviewer-1..3`, at least one from a **different model family** than the writer/planner; the **AC-fidelity duty is assigned explicitly** to one reviewer; diff + source files + security invariants |

### The Pipeline Structure

```
Phase 0: Design Gate (Lead, with the user)   ← only if a trigger fires (see reference)
               │ one open question at a time, playback, anti-goals,
               │ 2 or 3 approaches, the three baskets, at most one round
               ▼
Phase 1: Survey & Plan (brainstormer, read-only)
               │ (Must pass host plan-check gate first)
               ▼
Phase 1.5: Plan Audit — Chế độ C (reviewer-1..3, read-only)
               │ ghi verdict vào `## Thẩm định plan` của file plan; PA0/PA1 = back to Phase 1
               ▼
   [MANDATORY STOP: USER APPROVES THE PLAN]
               │
               ▼
Phase 2: Implement (builder — writer duy nhất / cwd)
               │
               ▼
Phase 3: Test & Quality (builder chạy suite + tester thẩm định bằng chứng tĩnh)
               │ tester read-only: không chạy được node --test, chỉ chấm bằng chứng thô
               ▼
Phase 4: Review (Lead chọn roster từ reviewer-1..3) ← read-only, roster theo tier, ≥2 khác family
               │
               ▼
Phase 5: Docs & Release (builder)
```

**Four rules of the plan gate** (Phase 1.5 is mandatory only for a critical change):

1. **No self-approval.** The planner (`brainstormer`) never approves its own plan; `reviewer-1..3` does in
   Chế độ C, and it runs on a DIFFERENT model family from `brainstormer` (independence is the point).
2. **Fail-Fast Pre-check (Machine filter before LLM):** Before Phase 1.5 is invoked, `brainstormer` MUST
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

The pipeline above is the policy. How each phase is executed — the spec-contract fields `brainstormer`
writes, `builder`'s AC probe matrix and escalation shape, the tester's static-evidence adjudication over
`builder`'s raw run output, the reviewer's diff-first context budget, `builder`'s docs and release duties — lives in
[`references/phase-execution.md`](references/phase-execution.md). That file may change how a phase is
executed; it may never relax these invariants:

1. **No code change before the user approves the plan.** Phase 1 and 1.5 are mandatory only for a
   `critical` change; at `standard` the Lead decides whether an audit round earns its cost.
2. **The approved `REQ`/`AC` contract is frozen.** No later phase weakens a scenario to obtain a green run.
3. **Every phase proves its own claim** with the four-part evidence contract in §3 — a later phase never
   inherits a claim it did not see the raw output for.
4. **A builder that cannot proceed inside the contract escalates (`E1..En`) instead of inventing behavior.**
5. **One writer per working tree.** Isolation (`worktree`, branch or copy) is `builder`'s obligation; no
   other role of the four ever writes product source (`reviewer-1..3` and `tester` are read-only, and
   `brainstormer`'s only write is the plan document itself).
6. **Requirement clarification happens before Phase 1 and the Lead owns it.** For a `critical` change, a new
   feature, or a vague request, Phase 0 settles the playback, the anti-goals and the chosen approach before a
   plan document exists; `brainstormer` receives them and records any remaining gap as an assumption.

## 3. Evidence & Adjudication

A finding from `tester` is routed onward only when it is complete.

1. **Four mandatory evidence parts** — no finding reaches `builder` without all four:
   1. the exact reproduction command;
   2. the exit code it returned;
   3. a raw stdout/stderr excerpt, quoted verbatim and never paraphrased;
   4. a precise location (`file:line` or `file:function()`).
2. **Four classifications:**
   - `product-bug` — a real product logic defect → hand to `builder`.
   - `test-bug` — a wrong test or an assertion that drifted from the business requirement → return to
     `builder` (the only role that can rewrite or run the suite), then have a `reviewer-N` audit the
     assertion. **`builder` must never change product code
     to satisfy a wrong test.**
   - `environment` — a missing dependency, network, permissions or infrastructure problem → route to
     `builder` (machine scope, product source untouched).
   - `flaky` — rerun twice; if it does not reproduce, record it as known debt and do not block the pipeline.
3. **Testers do not diagnose root causes.** A tester records objective facts only; root-cause analysis
   and the fix belong to `builder` and the reviewer.
4. **Three explicit finding dispositions (Lead / User decision):**
   - `fix-code` — implementation defect inside the approved contract → route to `builder`, then re-verify.
   - `revise-spec` — the finding exposes a contradiction or gap in the approved plan/spec itself → reopen
     Phase 1 (`brainstormer` + `reviewer-1..3` in Chế độ C) to revise the contract before touching code.
   - `reject` — false positive or out-of-contract style preference → record the rejection rationale so
     later verification passes do not re-raise the same finding.

## 4. Lead-owned review & deliberation (không có skill debate riêng)

**There is no `debate` skill and no fixed review panel.** Review is work the Lead assigns to the roster,
and deliberation is *how* that review is done — not a stage, not a routing target, not a separate skill.

1. **The Lead decides the roster, 1..N.** `reviewer-1..3` are **general-purpose
   reviewers** with identical duties: there are no canned viewpoints and no mandatory three. The Lead
   chooses who this run's risk needs, or nobody at a read-only tier, and that choice is not a quality
   ritual and never replaces the plan gate or the user's approval.
2. **Duties are assigned per call.** Each reviewer gets its own `task` naming the duty, the scope and the
   exact question (review the diff, attack the security surface, audit the architecture, verify another
   reviewer's finding, argue against a design…). When more than one reviewer is dispatched, the questions
   must be **genuinely different — never the same question re-worded**: that is the anti-correlation law
   which replaces the old viewpoint labels. A reviewer with no `task` asks back in one line and stops; it
   never widens its scope.
3. **One identical verbatim evidence packet** (commands, exit codes, log excerpts, `file:line`) for every
   reviewer in the same round — no subjective summary, no framing that hints at the answer the Lead wants.
4. **Deliberation lives inside the review and stops on evidence.** A second round happens only when a
   reviewer produced new evidence or there is a real disagreement; there is **no cap on the number of
   rounds**. The single relief valve: **the same class of finding recurring a second time ⇒ escalate to the
   user** — that is the definition of "no new evidence left", not a budget ceiling.
5. **No voting; adjudication only on measured evidence** — a command with its exit code, a verbatim
   excerpt, or a `file:line`. A majority of opinions, preference and seniority are not evidence, and a
   finding may not be buried without a counterexample anchored in `file:line`.
6. **Receipt `## Review`** in the phase receipt: roster · the duty given to each reviewer · the model
   **actually served** to each (from `magpie usage`/run status, not from the recorded chain) · deliberation
   `có/không` (+ the round count when it ran) · each reviewer's verdict · disposition
   `adopt|reject|escalate` · and, for every rejected finding, one line
   `rejected: <F-id> | lý do | file:line phản ví dụ`.
7. **Forbidden:** using deliberation to replace the plan gate or user approval; silencing a finding
   without a counterexample; deliberating over a diff that has no evidence packet; treating "three
   reviewers ran" as a mandatory procedure.
8. **The Lead owns the model assignment for each reviewer.** `group/reviewer-1|2|3` is the Lead's choice:
   the **strongest model still holding quota** in the catalogue, with **at least two reviewers in
   different families** (and in a family different from the writer/planner when the review is `critical`).
   The Lead assigns with `magpie group set reviewer-N models=…` and records the model **actually served**
   (from `magpie usage`/the run's status) in the `## Review` receipt. When quota runs out or a model
   weakens, the Lead reassigns — it never lowers the independence bar and never silently lets a reviewer
   fall back into the planner's family.
9. **One rule for group-change rights (the Lead's only routing right).** The Lead owns
   `group/reviewer-1..3` — its own review panel — and may reassign them with
   `magpie group set reviewer-N models=…`. Everything else is forbidden: never change the group/routing of
   **another role** (`brainstormer`, `builder`, `tester`) or of the **default** group, and never let a role run on a **fallback that was
   not authorized**. Changing any group other than `reviewer-1..3` requires the **user's explicit approval**
   for this session — record that approval in the `## Review` receipt.
   **`skip` / `PLAN_GATE_FORCE=1` never exempts `critical`:** a missing plan at the critical tier is a
   **BLOCKER**, not a skip — the gate being bypassed is not the tier being lowered.

## 5. Capability-Based Harness Adapters

The core policy (five phases, approval gate, sequential-by-default discipline, four-part evidence, bug
classes, Lead-owned deliberation) is **harness-agnostic and invariant**. Only the execution layer adapts.

> **Golden rule:** never call a tool by assumption. An agent may call only the tools that actually exist
> in the tool schema the current harness exposes to this session.
>
> **Match tools by the trailing name, never by the prefix.** The same capability appears as `create_agent`
> (native), as `mcp__server__create_agent` (a harness given an MCP server) or as `vendor_create_agent`
> (some providers). Read the schema before the first delegation and use the names you see.

### Capability ladder (pick from the schema, never from the harness name)

| Model | Signal actually observed in the session | Mechanism |
|---|---|---|
| **1 — subagent-native** | a tool that creates independent child sessions: Pi `subagent`, Antigravity `invoke_subagent` | delegate phases in order; force read-only roles read-only; judge each child's evidence before advancing |
| **2 — mode/role switching** | one session that can switch mode or persona, no child creation | switch persona per phase, keep each role's boundary honestly, still stop for approval |
| **3 — single agent** | neither of the above | the Lead runs every phase itself and must not skip the approval stop |

The installed runtime that provides the Pi `subagent` tool owns its own contract: read
`$PI_CODING_AGENT_DIR/npm/node_modules/pi-subagents/skills/pi-subagents/SKILL.md` (default `~/.pi/agent/…`)
and the one guide section you need (`subagent({ action: "guide", options: { topic: "<section>" } })`). The
package version is a property of the host — read it from that package's `package.json`, never from this file.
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

> **The clock is only the last safety net; the stop signal is loss of progress or no new evidence,
> never the number of minutes elapsed.** Machine law `L-G-12`: a progress verdict
> must follow *real* progress (the run's process is alive, or an agent event is still flowing) and must
> **never** use the `pi` process's CPU/IO as the signal — `pi` is quiet while the model generates tokens,
> so low CPU does not mean a dead agent.

The invariant contract, which holds on every runtime:

1. **Wait natively.** A child launched async notifies the session when it settles; the Lead continues
   independent work or yields. Polling loops, `bg_wait` chains and sleep-and-check routines are not the
   wait path for ordinary children (installed `pi-subagents` contract, read from its own SKILL.md).
2. **Keep the latest run id.** `resume` keeps the child's agent, model, tools and transcript, and every
   resume returns a **new** id — always resume the newest one, never the original.
3. **Resume before relaunch.** A `failed` / `killed` / `cancelled` / `timedOut` run is not DONE: resume
   it (with a condensed handoff if the provider cache window has passed). Resume is the Lead's call and
   there is no cap on how many times; every resume returns a new id, so always resume the newest one.
   **Escalate to the user when one resume repeats the same class of failure a second time.**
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
| 6 | The tester reported facts only (it re-checks raw evidence statically and never runs the suite); root cause came from `builder` or a reviewer |
| 7 | Read-only/write drift between role config surfaces was checked by hand |
| 8 | Docs, progress log and version were updated in the same commit |
| 9 | The harness model (1/2/3) was chosen from the tool schema actually exposed, not from the harness name |
| 10 | Tool names were read from the live schema, including any `mcp__<server>__<tool>` namespacing |
| 11 | Each model was probed before dispatch, and every quota-driven substitution is disclosed in the report |
| 12 | Every role id used in a delegation exists on the surface that will launch it (the Pi agent file and the `group/<role-id>` routing group use the same string) |
| 13 | Every `model:` pin names an id the provider actually serves — verified against `/v1/models`, not remembered |
| 14 | Before declaring a delegation tool missing, the codemode namespace (`ALL_TOOLS` / `searchTools`) was also checked |
| 15 | Each role's reasoning level is the one its agent file declares and its group offers (`thinking:` ∈ the group's `levels`), and the level actually reached the wire (`effort=` in `magpie usage`) |
| 16 | The plan audit ran (Chế độ C, `reviewer-1..3`) and closed with 0 open PA0/PA1, and its verdict is written in the plan's `## Thẩm định plan` section |
| 17 | The plan auditor ran on a model family different from the planner's (`magpie group show reviewer-N` vs `brainstormer`) |
| 18 | Every plan requirement uses `REQ<n>` (`Delta: added\|modified\|removed` + `Verified by`) mapped to continuous `AC1..ACn` (`GIVEN`/`WHEN`/`THEN`/`Example`) |
| 19 | Both `builder` and `tester` returned a complete `AC1..ACn` `probeStatus` matrix (`passed`/`failed`/`not-run`), and any contract blocker used structured escalation (`E1..En`) or `revise-spec` rather than silent spec drift |
| 20 | For roles routed to DeepSeek, the batching protocol was applied from its single source (`../deepseek-buff/SKILL.md`) and was not restated, paraphrased or approximated here |
| 21 | Any deadline/checkpoint/watchdog setting was read from the installed runtime and verified against the run's own `status.json` — not from a remembered default, and not by editing a runtime config |
| 22 | Every long run carries a steering receipt or a phase receipt before the phase is called done; a receipt counts as evidence only when `verdict != ACTIVE`, and a restart skips only `state=complete` + `verdict=DONE` |
| 23 | Progress verdicts follow real progress only (process alive or agent event): a failed or timed-out run is never reported DONE, and the `pi` process's CPU/IO is never used as a signal |
| 24 | The reviewer roster was chosen by the Lead for this run's risk (1..N, no mandatory three), questions given to >1 reviewer were genuinely different, and the model actually served to each reviewer is recorded in the `## Review` receipt |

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
- `../systematic-debugging/SKILL.md` — used by `builder` once a finding is classified `product-bug`
- `../deepseek-buff/SKILL.md` — the single source of the DeepSeek batching/cache protocol
