# Skill selection — runtime and responsibility

Two questions decide which skill answers a request. Ask them in this order, because the first one is a
fact about the session and the second is a fact about the work.

1. **Which runtime is this session?** A skill that needs `Task` cannot run in a session that exposes only
   a different harness's tools, and the reverse. The harness name proves nothing; the tool schema does.
2. **What is the artefact?** A diff review, an implementation, and a report format are three different
   deliverables that look like the same request ("review this").

Related skills keep their own content. This page is the selector, not a re-implementation: it names the
owner and stops.

## 1. Review & deliberation — Lead-owned, no separate skill

**Review and deliberation are driven by the Lead with `subagent`; there is no separate debate skill, and
OpenCode no longer carries one either.** The `debate` skill and its harness-specific sibling were archived
to `archive/debate/` and `archive/debate-*/`; neither is a routing target any more. The full law lives in
the core §4 (the Lead chooses the roster, one `task` per reviewer, genuinely different questions when more
than one runs, verbatim packet, no round cap — stop when no new evidence remains, no voting, adjudication on
measured evidence, `## Review` receipt).

| If the session exposes… | Use | Its mechanism | Do not use |
|---|---|---|---|
| Pi `subagent` | the roster `reviewer-1..3` + `se-reviewer`, chosen by the Lead (1..N) | one `subagent` per role, read-only, same verbatim packet, verdict on re-measurable evidence | OpenCode `Task`; a debate skill |
| OpenCode `Task` (per-call `model` override) | the same roster, one `Task` per role | per-call `model` override, sequential, same packet | re-creating a debate head agent or reinstalling a debate skill |

`council-mode` ships with the installed `pi-subagents` npm package, not with this collection. Read it
where it is installed rather than copying it here:

```bash
# $PI_CODING_AGENT_DIR defaults to ~/.pi/agent
sed -n '1,40p' "${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}/npm/node_modules/pi-subagents/skills/council-mode/SKILL.md"
```

Rules that follow from the table:

- **Capability first.** A session with only Pi `subagent` drives the panel with `subagent`; it must not be
  told to call OpenCode `Task`, because that tool is not in its schema.
- **Never rewrite the npm skill.** Council's roster policy, memo shape and `/council` entry point are
  owned by that package. This collection only points at it.
- **Roster size is this collection's policy, not council's.** Do not carry a fixed three-head roster into
  `council`, and do not carry council's supervisor-memo shape back into the review roster.
- Review mode and verdict mode are two modes of the same `reviewer-N` role; neither is a separate routing
  target.

## 2. Review, implementation, report — three owners

| Request | Owner | It owns | It does not own |
|---|---|---|---|
| "review this diff", "is this change safe" | `code-review-and-quality` | the five-axis diff checklist: correctness, readability, architecture, security, performance — with `file:line` | writing the fix, choosing how much code the fix needs, authorizing more agents |
| "make this change", "implement it with as little code as possible" | `ponytail` | the smallest complete change: the least code that fully satisfies the requirement, no speculative abstraction | the review checklist, the report layout, the right to open an audit |
| "write the report", "make this consistent", any P0/P1/P2 output | `audit-report-format` | the output contract only: TL;DR verdict, severity markers, numbered findings, rule check, empty state, grouping | opening an audit, delegating work, deciding whether a finding is valid |

The three are additive in one direction only: a review may be *rendered* through
`audit-report-format`, and the fix it recommends may be *implemented* by `ponytail`. That is composition,
not authorization:

- `code-review-and-quality` **reviews**; it never grants itself delegation or mutation authority. A review
  that needs five parallel readers still needs the operator's authorization for them.
- `ponytail` **implements**; it does not re-open the review checklist and must not invent a second review
  pipeline to justify its own edits.
- `audit-report-format` **formats**; a report template never converts a request into an audit and never
  authorizes a subagent. If no audit was commissioned, a well-formatted document is still only a document.
- If the host repo states its own report law (an `AGENTS.md` report section), that law outranks
  `audit-report-format`, which is the cross-repo default.

Selection examples:

- "review diff này" → `code-review-and-quality`; add `audit-report-format` only if the user asked for a
  report artefact. `ponytail` is not the selector for a review and does not replace the checklist.
- "implement this, keep it small" → `ponytail`. It may consult the review checklist before handoff, but
  the checklist is not the deliverable it owns.
- "write up the findings" → `audit-report-format`, applied to findings someone else established.

## 3. Media and UI packages

These two are installed library skills with their own CLIs; they are used on demand, never preloaded and
never re-authored here.

| Request | Owner | Entry |
|---|---|---|
| video, timeline, frames, preview, render, share, project history | `hyperframes-cli` (HyperFrames CLI package) | its own `SKILL.md` in the library; keep the package body untouched, loaded only when the task is video work |
| a requested UI, component, or visual reference | `uizze-ui` (Uizze package) | its own `SKILL.md`; loaded only when UI work is actually requested |

Both are third-party content: this collection owns neither their body nor their version, so it never
copies them and never compares them byte-for-byte. Exposure is an operator decision recorded in the
manifest (`docs/skill-optimization-contract.json`, `owner: third-party`), not an edit.

## 4. Where the boundary is recorded

- Ownership and field-sync contract: [`docs/skill-optimization-contract.json`](../../../docs/skill-optimization-contract.json)
  is the source of truth (`owner`, `source`, `exposure[].fields`, `syncState`). The older
  [`archive/debate/references/source-sync.md`](../../../archive/debate/references/source-sync.md) is kept
  as the historical drift table of one past sync — read it for provenance, not for current ownership.
- The same manifest's `indexCheck` makes the gate fail when a skill directory under `skills/` is missing
  from `README.md` or the numbered `SKILLS.md` table.
- Drift check for the surfaces described here:
  `python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json`
  (query-only; it never mutates an exposure).
- Role/profile/group drift inside magpie is a different check: `skills/magpie-ops/scripts/drift-check.sh`.
