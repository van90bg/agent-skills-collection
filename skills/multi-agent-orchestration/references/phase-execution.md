# Phase Execution — detail behind the pipeline

> Reference for [`../SKILL.md`](../SKILL.md) §2. The pipeline, the approval gate and the evidence contract
> are policy and stay in the core; this file only says how each phase is executed. If the two disagree,
> the core wins.

## Risk tiers

Risk tiers (`read-only`, `standard`, `critical`), their triggers and the reviewer context budget are defined
in the core §2 (`Risk Tiers`). The Lead decides the tier from consequence × scope;
`scripts/blast-radius.sh` is a supplementary signal, never the decider. A builder never self-reports its tier,
and a self-assigned label is never evidence of `standard`.

## Phase detail

### Detailed Phase Execution

1. **Phase 1 — Survey & Plan (`brainstormer`, read-only):**
   - **Clarification is Phase 0's job, owned by the Lead, not by this phase.** One-question-at-a-time
     clarification, the playback, the anti-goals and the 2 or 3 approaches live in
     [`phase-0-design.md`](phase-0-design.md). This role is read-only and has no channel to the user, so an
     "ask the user" instruction addressed to `brainstormer` is a dead instruction.
   - **A missing fact becomes a written assumption, never a question.** Put it in `## Assumptions`
     (machine schema) or in `## Việc cần user quyết` (repo schema) and escalate it to the Lead; never
     invent a requirement to fill the gap, and never block the pipeline on an unasked question.
   - **Spec Contract (`REQ` & `AC`):** measure the current state with real commands, never from memory;
     write the plan into the repo's plan directory using the repo's plan template. Document only changed
     behavior using `### REQ<n>: <Actor> MUST <capability>` (`Delta: added | modified | removed`, with a
     `Before:` baseline grounded in `file:line` when `modified`/`removed`, and `Verified by:` linking to
     `[AC<n>]`; an existing test file + scenario is only an annotation next to it). Number acceptance criteria continuously `AC1..ACn`, each with `GIVEN`,
     `WHEN`, `THEN` (measurable outcome) and a concrete `Example`.
   - Run the repo's plan gate until it passes. Once Phase 1.5 (`reviewer-1..3`, Chế độ C) passes and the user
     approves (`duyệt` / `LGTM` / `GREEN FLAG`), the `REQ`/`AC` contract is **frozen** — later phases must
     never alter or weaken `AC` scenarios to obtain a green run.
   - **Phase 1.5 — Plan audit (Chế độ C):** the auditor is a read-only `reviewer-N` from the roster, on a
     model family different from `brainstormer`'s. Its only write is the `## Thẩm định plan` section of the
     plan file: verdict, round, findings. `PA0`/`PA1` send the plan back to Phase 1; `PA2` is recorded, never
     blocking.
2. **Phase 2 — Implement (`builder`, the single writer per working tree):**
   - Work only inside the approved plan's scope; prefer an isolated branch or worktree; obey the repo's
     deterministic-edit rule and preserve its declared encoding and line-ending invariants.
   - **AC Probe Matrix:** run every `AC1..ACn` probe in scope and return the complete matrix (`AC<n>`,
     exact `probe` command, `probeStatus: passed | failed | not-run`).
   - **Structured Escalation (`E1..En`) instead of guessing:** if the frozen contract contradicts the
     codebase, lacks a required architectural decision, or hits a blocker that cannot be resolved inside the
     contract, the builder MUST stop and return `STATUS: ESCALATION` (`E1..En` with `question`, `context` +
     `file:line`, `options` with consequences, and `recommendation` or `null`) for the Lead/user to resolve.
   - **DeepSeek-routed roles:** the batching/cache/effort protocol is owned by
     [`../../deepseek-buff/SKILL.md`](../../deepseek-buff/SKILL.md) (its batch-injection and prompt sections).
     Carry only the policy — the role must batch tool calls and must never trade completeness or tests for
     apparent savings — and link that file instead of copying its prompt text or settings here.
3. **Phase 3 — Test & Quality (`builder` runs the suite, `tester` adjudicates the evidence):** `builder`
   runs the repo's full test suite and the gate chain listed in `AGENTS.md` and attaches the raw output it
   got (`command` + exit code + verbatim excerpt) to the phase. `tester` is read-only and **cannot execute
   the suite** — the read-only guard admits probe commands only, not `node --test` — so it never regenerates
   the run; it re-derives every `AC1..ACn` `probeStatus: passed | failed | not-run` **statically** from
   `builder`'s raw evidence (plus read commands such as `git diff`/`git status`) and reports every
   non-passing `AC` or gate failure through the four-part evidence contract (§3). A claim without its raw
   output is `not-run`, never `passed`.
4. **Phase 4 — Review (`reviewer-1..3`, roster chosen by the Lead, read-only):**
   - **Who assigns the work: the Lead.** `reviewer-1..3` are general-purpose reviewers
     with identical duties — no fixed viewpoints and no mandatory three. Each reviewer receives its own
     `task` naming the duty, the scope and the exact question; a reviewer never picks its own work and
     asks back in one line when the `task` is missing.
   - **Roster by tier** (core §2, `Risk Tiers`): `read-only` ⇒ no review; `standard` ⇒ **one** reviewer
     (`reviewer-1..3`, never mandatory) when logic/impact warrants it;
     `critical` ⇒ **≥2** from the roster, at least one from a model family different from the
     writer/planner, with the **AC-fidelity duty assigned explicitly** to one reviewer.
   - **When more than one reviewer runs, the questions must be genuinely different** — never the same
     question re-worded. That is the anti-correlation law, and it replaces the old viewpoint labels.
   - **Model assignment belongs to the Lead:** `group/reviewer-1|2|3` are set by the Lead with
     `magpie group set reviewer-N models=…` — the strongest model still holding quota, at least two
     reviewers in different families (outside the writer/planner's family when the review is `critical`).
     The served model goes into the `## Review` receipt, and an exhausted reviewer is reassigned, never
     silently dropped back into the planner's family.
   - **Input (Context-Slimming, Diff-First):** the same verbatim `git diff -U3`, host test evidence,
     `AC1..ACn` probe matrices, `blast-radius` metadata and evidence packet for every reviewer in a round.
     Do not reload entire repo documentation.
   - **Output (reviewer mode):** `F1..Fn`, each finding carrying severity (`P0`/`P1`/`P2`), `file:line`, what
     it is, why it matters and the proposed disposition (`fix-code`/`revise-spec`/`reject`), plus the
     mandatory closing coverage declaration `Phạm vi đã đọc: …` and `Không kiểm: …` (`Không kiểm: không`
     when nothing was missed). There is **no tool-call ceiling** — depth follows the assigned duty; no full
     gate suite, no file edits. The Lead judges complete vs. incomplete from the declared coverage, so a
     review that under-declares its coverage loses the findings it never declared.
   - **The AC-fidelity duty is a reviewer duty, not a role:** the Lead names one `reviewer-N` to own the
     contract/AC view, merge the other reviewers' findings into one decision per finding
     (`fix-code`/`revise-spec`/`reject`) and hand the Lead `adopt|reject|escalate`. Every other `reviewer-N`
     recommends; none of them disposes.
   - **Deliberation is inside the review, not a stage:** a second round happens only for new evidence or a
     real disagreement, **there is no round cap**, and deliberation stops when no new evidence remains. The
     one relief valve: the same class of finding recurring a second time ⇒ escalate to the user. **No
     voting** — the Lead adjudicates on evidence (command + exit code, verbatim excerpt, `file:line`) and
     records the outcome in the `## Review` receipt: roster · the duty given to each reviewer · the model
     actually served · deliberation `có/không` (+ rounds) · each verdict · dispositions · one
     `rejected: <F-id> | lý do | file:line phản ví dụ` line per rejected finding.
   - For `standard`: Focus on diff correctness, `REQ`/`Delta`/`AC` fidelity, edge cases, and test assertions.
   - For `critical`: Perform deep adversarial audit on permission bypasses, state mutations, and concurrency.
5. **Phase 5 — Docs & Release (`builder`):** take live numbers from the repo's single stats source
   instead of retyping them; update the progress log and docs in the same commit; bump SemVer per the
   repo's rule; keep 1 task = 1 commit = 1 push.


## Worked example — `soc-portal-gas` (the repo this policy was extracted from)


- **Gate chain:** 21 gates (`12 audit:*` + `9 verify:*`) plus the test suite — `npm run verify` and
  `npm test`; take the counts from `npm run stats`, never from memory.
- **Plan gate:** template `docs/templates/PLAN.template.md`, plans at `docs/plans/YYYY-MM-DD-<slug>.md`,
  machine check `npm run check:plan -- <file>` must print `PLAN-PASS`.
- **Working branch:** `dev` (build and deploy from `dev`; `main` only accepts PRs).
- **Docs to sync in the same commit:** `PROGRESS.md` + `README.md` + `SPECIFICATION.md` + `AGENTS.md`.
- **Role surfaces present:** 10 Pi agent files sharing one role-id set;
  OpenCode declares only the debate head role, so OpenCode falls back to Model 3.
- **Skill discovery is per harness, and the copies drift.** Each harness installs its own skill set into its
  own directory and refreshes it on its own schedule — never patch those files by hand. This policy lives
  in the `agent-skills-collection` repo and is symlinked into `~/.agents/skills/`, which is where Pi looks;
  OpenCode is configured to read `~/.config/opencode/skills/`. Check the inventory per harness instead of
  assuming the skill is visible everywhere.
- **Read-only drift measured per role:** the debate heads and the Lead Coordinator run with
  `modeId: build` / `full-access`, so they *can* write. The no-edit suffix in the prompt is the only
  guard — keep it in every analysis-only delegation.
- **Hardware:** Intel Pentium Silver J5005 (4 cores, 15 GB RAM) shared with the self-hosted `dietpi-dev`
  CI runner — the reason the sequential-by-default rule is strict (parallel exception B requires the CI runner to be idle).
- **Delegation paths, cheapest first:** (1) the Pi `subagent` extension — isolated context, still a
  separate process; (2) Model 3 in one session. Pick (1) when independence matters (Phase 4 review, debate
  heads), (2) only for small work.
