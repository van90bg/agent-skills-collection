# Phase Execution — detail behind the pipeline

> Reference for [`../SKILL.md`](../SKILL.md) §2. The pipeline, the approval gate and the evidence contract
> are policy and stay in the core; this file only says how each phase is executed. If the two disagree,
> the core wins.

## Risk tiers

Risk tiers, their triggers and the reviewer context budget are defined in the core §2 (`Risk Tiers`). A
coder never self-reports its tier: `scripts/blast-radius.sh` computes it from the actual diff.

## Phase detail

### Detailed Phase Execution

1. **Phase 1 — Survey & Plan (`se-planner`, read-only):**
   - **Clarification is Phase 0's job, owned by the Lead, not by this phase.** One-question-at-a-time
     clarification, the playback, the anti-goals and the 2 or 3 approaches live in
     [`phase-0-design.md`](phase-0-design.md). This role is read-only and has no channel to the user, so an
     "ask the user" instruction addressed to `se-planner` is a dead instruction.
   - **A missing fact becomes a written assumption, never a question.** Put it in `## Assumptions`
     (machine schema) or in `## Việc cần user quyết` (repo schema) and escalate it to the Lead; never
     invent a requirement to fill the gap, and never block the pipeline on an unasked question.
   - **Spec Contract (`REQ` & `AC`):** measure the current state with real commands, never from memory;
     write the plan into the repo's plan directory using the repo's plan template. Document only changed
     behavior using `### REQ<n>: <Actor> MUST <capability>` (`Delta: added | modified | removed`, with a
     `Before:` baseline grounded in `file:line` when `modified`/`removed`, and `Verified by:` linking to
     `[AC<n>]`; an existing test file + scenario is only an annotation next to it). Number acceptance criteria continuously `AC1..ACn`, each with `GIVEN`,
     `WHEN`, `THEN` (measurable outcome) and a concrete `Example`.
   - Run the repo's plan gate until it passes. Once Phase 1.5 (`se-plan-reviewer`) passes and the user
     approves (`duyệt` / `LGTM` / `GREEN FLAG`), the `REQ`/`AC` contract is **frozen** — later phases must
     never alter or weaken `AC` scenarios to obtain a green run.
2. **Phase 2 — Implement (`se-coder`):**
   - Work only inside the approved plan's scope; prefer an isolated branch or worktree; obey the repo's
     deterministic-edit rule and preserve its declared encoding and line-ending invariants.
   - **AC Probe Matrix:** run every `AC1..ACn` probe in scope and return the complete matrix (`AC<n>`,
     exact `probe` command, `probeStatus: passed | failed | not-run`).
   - **Structured Escalation (`E1..En`) instead of guessing:** if the frozen contract contradicts the
     codebase, lacks a required architectural decision, or hits a blocker that cannot be resolved inside the
     contract, the coder MUST stop and return `STATUS: ESCALATION` (`E1..En` with `question`, `context` +
     `file:line`, `options` with consequences, and `recommendation` or `null`) for the Lead/user to resolve.
   - **DeepSeek-routed roles:** the batching/cache/effort protocol is owned by
     [`../../deepseek-buff/SKILL.md`](../../deepseek-buff/SKILL.md) (its batch-injection and prompt sections).
     Carry only the policy — the role must batch tool calls and must never trade completeness or tests for
     apparent savings — and link that file instead of copying its prompt text or settings here.
3. **Phase 3 — Test & Quality (`se-tester` or Host Runner):** independently regenerate every `AC1..ACn`
   proof (`probeStatus: passed | failed | not-run`) without trusting the coder's report, and run the repo's
   full test suite and gate chain listed in `AGENTS.md`; report every non-passing `AC` or gate failure
   through the four-part evidence contract (§3).
4. **Phase 4 — Independent Review (`se-reviewer`, read-only):**
   - **Context-Slimming (Diff-First):** Provide `git diff -U3`, host test evidence, `AC1..ACn` probe
     matrices, and `blast-radius` metadata. Do not reload entire repo documentation.
   - For Tier 1: Focus on diff correctness, `REQ`/`Delta`/`AC` fidelity, edge cases, and test assertions.
   - For Tier 2: Perform deep adversarial audit on permission bypasses, state mutations, and concurrency.
   - Recommend an explicit disposition for each finding (`F1..Fn`): `fix-code`, `revise-spec`, or `reject`.
5. **Phase 5 — Docs & Release (`se-documenter`):** take live numbers from the repo's single stats source
   instead of retyping them; update the progress log and docs in the same commit; bump SemVer per the
   repo's rule; keep 1 task = 1 commit = 1 push.


## Worked example — `soc-portal-gas` (the repo this policy was extracted from)


- **Gate chain:** 21 gates (`12 audit:*` + `9 verify:*`) plus the test suite — `npm run verify` and
  `npm test`; take the counts from `npm run stats`, never from memory.
- **Plan gate:** template `docs/templates/PLAN.template.md`, plans at `docs/plans/YYYY-MM-DD-<slug>.md`,
  machine check `npm run check:plan -- <file>` must print `PLAN-PASS`.
- **Working branch:** `dev` (build and deploy from `dev`; `main` only accepts PRs).
- **Docs to sync in the same commit:** `PROGRESS.md` + `README.md` + `SPECIFICATION.md` + `AGENTS.md`.
- **Role surfaces present:** 10 Paseo `daemon.agentProfiles` and 10 Pi agent files sharing one role-id set;
  OpenCode declares only `debate-head`, so OpenCode falls back to Model 3.
- **Skill discovery is per harness, and the copies drift.** Paseo installs `/paseo`, `/paseo-handoff`,
  `/paseo-committee` and `/paseo-advisor` into each harness's own skill directory and refreshes them when
  the daemon starts — never patch those files by hand. This policy and `debate-paseo` live in the
  `agent-skills-collection` repo and are symlinked into `~/.agents/skills/`, which is where Pi looks;
  OpenCode is configured to read `~/.config/opencode/skills/`. Check the inventory per harness instead of
  assuming the skill is visible everywhere.
- **Read-only drift measured per profile:** the debate heads and the Lead Coordinator run with
  `modeId: build` / `full-access`, so they *can* write. The no-edit suffix in the prompt is the only
  guard — keep it in every analysis-only delegation.
- **Hardware:** Intel Pentium Silver J5005 (4 cores, 15 GB RAM) shared with the self-hosted `dietpi-dev`
  CI runner — the reason the sequential-by-default rule is strict (parallel exception B requires the CI runner to be idle).
- **Delegation paths, cheapest first:** (1) Paseo `create_agent` — real model diversity per phase; (2) the
  Pi `subagent` extension — same model, isolated context, still a separate process; (3) Model 3 in one
  session. Pick (1) when independence matters (Phase 4 review, debate heads), (3) only for small work.
