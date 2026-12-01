# Phase 0 — Design Gate (requirement clarification before planning)

> Reference for [`../SKILL.md`](../SKILL.md) §2. Phase 0 runs **before** Phase 1 and is owned by the
> Lead, because the Lead is the only role with a channel to the user. Its output is *input* to
> `brainstormer`, not a plan file: no `REQ`, no `AC`, no probe, no approval gate.

## When Phase 0 is mandatory

| Trigger | Phase 0? | Why |
|---|---|---|
| `critical`: auth, config, idempotency, settings, `.github/workflows/`, `package.json`, data or permission migration | yes | A wrong requirement on a critical path costs a full re-run of the strict pipeline |
| A feature the repo does not have yet | yes | Nothing measured exists to anchor the requirement on |
| A vague request: no acceptance example, no target file, or two readings of one sentence | yes | A guess produces a plan that passes its own gate and misses the goal |
| `read-only` or `standard` with a concrete request (docs-only, UI/CSS, localized bugfix) | no | The plan gate plus the approval stop already catch a wrong reading |

When a trigger is arguable, treat it as yes: one clarifying round is cheaper than one wrong plan.

## The six moves, in this order

1. **Ask one open question at a time.** No menu of options while the requirement is still unmeasured.
   Offering "do you want A or B" before knowing what must be true when the work is done makes the user
   choose between two of your own framings. That is an options steer, not a clarification.
2. **Play back the requirement in the user's words.** Two labelled blocks: *You said* (quoted, no
   paraphrase, no addition) and *My reading + why* (only inferences, each with the evidence that produced
   it). The user corrects the second block, never the first.
3. **Name the anti-goals.** What makes this change a failure even though it runs: the regression it must
   not cause, the file it must not touch, the promise it must not make. A requirement with no anti-goal
   accepts any green run as success.
4. **Offer 2 or 3 concrete approaches before any plan is written**, in a separate message: approach,
   trade-off, blast radius, and a recommendation with the reason. The user picks; only then is a plan
   document written.
5. **Size the work.** A small change gets a short plan (a few `REQ`/`AC` pairs); a project gets the full
   contract. Sizing reuses the existing tiers — `read-only` needs no plan, `standard` lean, `critical`
   strict — never a new scale.
6. **Sweep the open questions into three baskets** before Phase 1 starts.

## The three baskets

| Basket | Test | Action |
|---|---|---|
| Already answered | The answer exists in the user's message, in the repo, or in a measured command | Do not ask again; cite where it came from |
| Small enough for the builder | A wrong choice costs one line, and the plan gate or the review would catch it | Decide, and mark the choice **your call** in the plan's `## Assumptions` |
| Only the user can answer | A product decision, a promise to a third party, a permission, a scope cut | Collect into one message, most important first |

**At most one round.** Send the third basket as a single message, ordered by what blocks the most work.
If the reply leaves a gap, do not send a second round: record the gap as an assumption and let the plan
gate and the approval stop surface it (`## Việc cần user quyết` in a repo-schema plan, `## Assumptions`
in a machine-schema plan).

## Handover to Phase 1

`brainstormer` receives the playback, the agreed anti-goals, the chosen approach, the tier and the three
baskets. Phase 0 therefore ends with a message to the planner, not with a document: the Lead writes the
questions, the planner writes the plan. A read-only subagent has no channel to the user, so an "ask the
user" instruction inside a planner prompt is a dead instruction — see
[`phase-execution.md`](phase-execution.md) for the rule that replaced it.

## Explicitly not in Phase 0

- **Spike or prototype.** A throwaway experiment changes files before a plan exists and needs its own
  exemption from the plan gate; it is not a clarification technique.
- **A browser or visual companion.** The host has no browser surface (`browser_no_host`), so a Phase 0
  that depends on one cannot run.
- **A spec directory.** This policy writes plans, not `docs/superpowers/specs/`-style documents; a second
  spec surface would compete with the plan as the frozen contract.
- **Calling an external skill.** Phase 0 asks questions; work that needs another skill belongs to Phase 1,
  and routing it here would turn the design gate into a general-purpose dispatcher.
