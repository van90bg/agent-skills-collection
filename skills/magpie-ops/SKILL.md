---
name: magpie-ops
description: Operate, diagnose and tune an existing magpie (usemagpie.ai) setup — probe which routing-group members actually answer, find expired logins and exhausted free tiers, check that agent profiles, pi agent files and routing groups still agree, measure cost per role, and change routing safely with backup and revert. Use when a role answers badly or returns 404, when a group ignores the model it names, before or after changing group members, when the user asks to tune routing, cut cost, cap concurrency or audit drift, or when several agents share one provider and burn it in parallel. For first-time setup use magpie-setup instead.
license: MIT
metadata:
  author: van90bg
  version: "1.0"
  category: core
  triggers: ["magpie", "routing group", "magpie group", "429", "quota", "free tier", "audit-pins", "served_model"]
---

# magpie ops — routing groups under load

[magpie](https://usemagpie.ai) routes one agent request through **three layers**. Most routing
problems are a layer fighting another, not a bad model.

```
agent ──► group/<id>            rules (per turn) → routing (order of members)
            └─ member           provider/model[:effort][:fast]
                 └─ provider    its own routing over accounts/keys, concurrency, queue, rpm
```

Ownership, so nothing is decided twice:

| Decision | Owner | Lever |
|---|---|---|
| which model a role uses | the agent profile / agent file | `group/<role-id>` |
| reasoning level | the **profile** (`thinkingOptionId`) | group `effort=agent` + `levels` |
| level per turn when it varies | the **group** | `effort=auto` + `classifier` |
| failover, spread, cost | the group | `routing`, `weight`, `stays` |
| account/key spread, parallelism | the provider | `routing`, `pool`, `account-concurrency` |

Precedence for effort, highest first: **member `:effort` pin → rule `use-effort` → group `effort=auto`
→ the agent's own level**. A pin on a member silently beats everything the profile asked for; an
`effort=auto` group silently replaces the profile's level every turn. Pick one owner per role and
write it into the profile's `notes`.

## 1 · Read before you change

```sh
magpie groups                     # every group: routing, rules count, members in order, who uses it
magpie group <id>                 # members with resolved names, rules, levels, effort, classifier
magpie group rule <id>            # numbered rules + the classifier
magpie providers                  # which vendors are on, how many models exposed
magpie quota                      # what is left of each subscription and key
magpie ls                         # each agent and the model it is set to
```

A group line ending in `(not served)` has no agent pointing at it. `← OpenCode, Pi` names the agents
that do.

## 2 · Health check — is the primary alive?

A dead **primary** costs a wasted round-trip on every single call; a dead *last* member costs nothing.
This is the highest-value check and the one nothing warns you about.

```sh
bash scripts/probe-groups.sh          # first 2 members of every group
bash scripts/probe-groups.sh --all    # every member
```

Read the answer by its error:

| Answer | Means | Do |
|---|---|---|
| `OK served=<other name>` | the id lies (a router behind the name) | declare it in `~/.config/magpie/audit-pins.exceptions` or drop it |
| `401 authentication_error` | login expired | re-sign-in: `magpie plugin login <provider>` / `magpie accounts add <agent>` |
| `429` + `free`/`limit` | free tier spent for this window | move that member **last**, not first |
| `502`/`origin` | vendor-side fault, transient | leave it, but not as primary |
| timeout / no answer | hung channel | remove from primary slot |

Rules of order: **alive first, exhausted last.** A 429 on the first member is paid on every request,
before the member that would have answered. Reordering a group is free and needs no restart.

## 3 · Routing cheat-sheet

| `routing=` | Picks | Use for |
|---|---|---|
| `smart` (default) | of subscriptions with quota, the one renewing soonest; resting ones last | many subscriptions of the same kind |
| `order` | member 1 until it cannot answer | one clear workhorse + standbys (the usual choice) |
| `rotate` | next account/key each turn | spread load, at the cost of cache |
| `usage` | most allowance left first | keep accounts level |
| `pace` | most week left per hour until reset | weekly windows: lose less quota at reset |
| `weight` | share by `weight=` (1..1000), spread out | 2 free providers at 70/30 |
| `free` | members its vendor serves at no cost first | a pool that is all free models |
| `fast` | fastest lately by TTFT + write speed | mixed fast/slow relays |
| `manual` | only `pick=`; **no failover** | incident pinning, benchmarks |
| `<plugin>/<name>` | a JS strategy you wrote (`strategies[name](pool, seats)`, 20 ms) | cost/budget/folder logic of your own |

`stays=`: `auto` (default, keeps the account while the vendor's cache is worth it) · `session` ·
`turn` · `off` · `strict` (**never** moves, so a capped account errors to the agent).

Nesting: a group in a group routes by **its own** routing; the outer group weighs it as one member.
No loops, at most 8 deep, and a group cannot be removed while another contains it.

## 4 · Rules — where a role stops being one model

```sh
magpie group rule add <g> use=<member>[,<member2>] [use-effort=low|…|max] [tokens=200k] [images]
      [effort=on|low|…|max] [agents=a,b] [intent="…"] [classifier=<model>] [compact]
      [time=09:00-18:00[@TZ]] [days=mon-fri] [tz=<IANA>] [folders=…] [except-folders=…] [at=<n>]
magpie group rule add <g> pause=<member> [time|days|tz|agents|folders|except-folders]
```

Facts that change decisions:

- Rules are read **top first at the start of a turn**; the first match puts its model first, the
  group's others stay behind it as failover. A rule **outranks `stays`**.
- The turn is **frozen**: tool results keep the turn's model (so the vendor cache survives). It moves
  only if the model fails, or the conversation passes 95 % of its context and a rule points at a
  model with more.
- The intent classifier is skipped entirely when a rule **without** `intent` matches above the intent
  rules — order your cheap, certain rules first.
- `compact` is the cheapest win available: the summary goes to a cheap model while the conversation
  stays where it is. Put it on every role that compacts.
- `pause=` is evaluated on **every request** and removes the member completely (no failover to it).
  Only `time/days/tz/agents/folders/except-folders` apply to a pause.
- `use=<model>:high` needs that exact `:high` member to exist in the group; to pin an effort without
  adding a member, use `use-effort=high`.

## 5 · Member syntax that pays

| Syntax | Effect |
|---|---|
| `provider/model:high` | pin the level, whatever the agent asks |
| `provider/model:low+high` | offer the agent a choice of levels |
| `provider/model:high:fast` | vendor fast mode (Codex Fast, Cursor `-fast`, Claude fast mode) |
| `tokenharbor/x:free:low` | `:free` stays part of the id; `:low` is the pin |
| `openrouter/*:free`, `re:…(?-i)…` | pattern: models the vendor adds join by themselves, dropped ones leave |
| `group/<id>` | nested group |

## 6 · Knobs the CLI cannot set

`sink`, `firstToken`, `patience` exist in the group record and in the app only — `magpie group set`
answers `unknown field`. Set them in **`magpie tui` → Routing → Edit** (or the app):

- **Rate limited → Goes to the back** (`sink`): a 429'd member drops behind everyone not rate limited
  since, so load circulates instead of hitting member 1 every time.
- **Next after N without a first token** (`firstToken`, 30/60/120 s): skip a slow member instead of
  holding the turn.
- **Patience** (`patience`): how long a request waits when every member is busy.

## 7 · Keep agents, profiles and groups in agreement

A role id must be the **same string** in the agent profile, the pi agent file (`~/.pi/agent/agents/`)
and the routing group. Two checks, both cheap:

```sh
bash scripts/drift-check.sh      # agent-file thinking vs group levels
bash skills/multi-agent-orchestration/scripts/audit-pins.sh   # from the collection's root
```

- `update_agent` accepts **live** agents only (`idle`/`running`); a `closed` one answers
  `Unknown agent '<id>'`. Fix drift while the agent is alive.
- A profile is launch configuration: copy `model` and `thinkingOptionId` verbatim, never round the
  level up.
- Renaming a group id (`group set <id> id=<new>`) breaks every agent file pointing at it. Order:
  new group → update the agent files → remove the old one.
- When a group is gone for good, decide once whether old agent records matter; if not, drop the
  compatibility groups and archive the records rather than carrying aliases forever.

## 8 · Cost per role

`magpie usage` records the agent as the binary (`pi`), so **per-role attribution comes from the
requested model**, not the agent:

```sh
bash scripts/role-cost.sh 7d          # tokens + cost per group/<role>, and per member actually served
magpie usage --csv 7d | grep 'group/se-coder'   # one role, request by request
```

The `served_model` column is the ground truth for "which member really answered" — a role whose
requests show another family than its group intends is an **ordering bug**, not a quality judgement.

## 9 · Parallel agents — cap the provider, not the agent

Several subagents of one role hit the same group and the same account pool. Nothing in the group
bounds that; the provider does. Size from measured traffic (`role-cost.sh` prints it):

```sh
magpie provider account-concurrency <id> <account-or-key> 2   # per account; no "all" form
magpie provider queue <id> 8 90                               # 8 may wait, each up to 90 s
magpie provider rpm <id> 20                                   # per account per minute
magpie provider account-cap <id> <account> 85                 # stop at 85 % of each window
magpie provider pool <id> --stop on --careful on              # 429 at the cap instead of spilling over
```

`account-concurrency` takes an account id or key, one at a time: for an account-based provider the
`accountId`/`email`, for a key-based one `sha256(key)[:10]` (the hash magpie prints beside the masked
key). Pick `concurrency ≈ observed p95 + 1`, `rpm ≈ 2× observed peak`, and let `queue` absorb bursts
so they wait instead of 429.

## 10 · Change safely

```sh
magpie save before-<change>                 # snapshot every agent's settings as a profile
magpie group copy <id> <id>-lab             # A/B a group with its rules intact
magpie group set <id>-lab models=…          # experiment there
magpie group rm <id>-lab                    # then throw it away
magpie use before-<change>                  # put the agents back
```

- `magpie group add` with a name already in use **replaces** that group — check `magpie groups` first.
- Never hand-edit `providers.json`, `library.json` or `settings.json`: the commands validate, lock and
  rewrite the agents' configs to match.
- After a change, verify with `magpie group <id>` and one real request through the group; `magpie ls`
  is the **pi default**, not necessarily what a launched agent actually runs.

## 11 · Symptom → cause

| Symptom | Likely cause | Check |
|---|---|---|
| `404 unknown model` | the group was renamed or removed | `magpie groups`, then fix the agent or the group |
| every call slow by one round-trip | dead **primary** member | `probe-groups.sh` |
| the profile's reasoning level is ignored | member `:effort` pin, or `effort=auto` | `magpie group <id>` |
| the same role reasons differently between runs | members with different level sets (`xhigh` → `high` on one, `max` on another) | `magpie model efforts <member>` |
| a member is never used | `order` + it sits behind a healthy primary (by design), or a pattern matches nothing | `magpie group <id>` |
| cost jumped | a `:max` pin, a higher `thinkingOptionId` at creation, or a paid member promoted | `role-cost.sh`, `magpie usage --csv` |
| the group ignores the model a rule names | that model has no account able to take the request | Routing tab trace / `usage --csv` |
| agents 429 each other in parallel | no provider cap | `magpie provider account-concurrency <id>` |

## 12 · Don't

- Don't use rule `agents=` to tell roles apart: every subagent of one harness reports the same agent
  name (`pi`), so it matches all of them. Split roles by **group id**.
- Don't pin `:max` on every member of a role: it overrides the profile's level and inflates output
  cost; pin only where the role needs a floor.
- Don't put an exhausted member first, and don't leave a dead login in a primary slot.
- Don't set `routing=manual` on a production role: there is no failover.
- Don't measure per-role cost by the `agent` column; it is the binary, not the role.

## 13 · Skill source drift gate

A library skill reaches an agent through one of five surfaces: repo source, symlink, local copy,
generated index, third-party package. Hashing whole files calls four of those "drift" by mistake, so
the gate compares only what each surface actually owns, as declared in
[`docs/skill-optimization-contract.json`](../../docs/skill-optimization-contract.json).

```bash
# query-only: reads the filesystem + manifest, never calls magpie, never writes
python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json
python3 skills/magpie-ops/scripts/skill-source-check.py --manifest docs/skill-optimization-contract.json --strict
```

- Exit `0` ok (notes are informational), `1` drift, `2` usage/manifest error, `3` `UNCLASSIFIED`
  only with `--strict`. A library skill missing from the manifest is a note, not a bug: someone
  installed it by hand.
- The manifest only covers skills that are **exposed to a harness**, never the full `skills/` directory.
  Its `indexCheck` object therefore turns on a second walk: every `skills/<name>/SKILL.md` owned by this
  repo must be linked from `README.md` and have a numbered row in `SKILLS.md`, or the gate fails with
  `index: …`. That is what catches a skill that ships but was never listed. The same walk rejects a
  frontmatter plain scalar with `: ` or ` #` inside (`yaml: …`): the in-house parser is lenient, but a strict
  YAML loader — pi, Claude, Cursor — refuses the whole block, so the skill would never load. Quote the
  description or use `description: >-`.
- Roots are configurable, so the same manifest validates a worktree or the live host with no edits:
  `SKILLS_REPO` (default `..` next to the manifest), `MAGPIE_LIBRARY` (default
  `~/.config/magpie/library/skills`), `AGENTS_SKILLS` (default `~/.agents/skills`), and
  `SKILLS_REPO_ALIASES` (`os.pathsep`-separated) for a second checkout that aliases may point at.
- Symlinks must resolve to the declared canonical path; a copy is compared only on the fields the
  manifest lists (usually `description`); generated content is compared on its actual description,
  never a file hash; third-party skills are only checked for presence. Model rosters are **never**
  compared — `library.json` owns them.
- Ownership rules and the field-sync contract live in the manifest itself
  ([`docs/skill-optimization-contract.json`](../../docs/skill-optimization-contract.json): `owner`, `source`,
  `exposure[].fields`, `syncState`). The historical drift table in
  [`archive/debate/references/source-sync.md`](../../archive/debate/references/source-sync.md) is a record
  of one past sync, not the current source of truth.
- Change exposure only through `magpie library skill …` (`agents <name> <a,b…\|none>`,
  `off-here` / `on-here <name>`). Never hand-edit `library.json`; read it for the preimage only.
