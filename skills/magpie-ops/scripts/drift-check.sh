#!/usr/bin/env bash
# drift-check.sh — the agent pin must agree with the routing group it names.
#
#   bash drift-check.sh
#
# Checks, for every agent file in $PI_CODING_AGENT_DIR/agents:
#   1. the pinned model is magpie/group/<role-id> and that group exists;
#   2. the file's `thinking:` is offered by the group's `levels`
#      (a level outside it is silently sent as the nearest one);
#   3. the group's primary member supports that level at all
#      (a group that offers xhigh over a member with only low/high downgrades silently).
#
# An empty agents directory is a failure, not a pass: a run that checked no pin proves nothing.
# Exit 1 on any hard failure, including an unreadable config or an unparseable JSON file.
# Run after any model, provider or agent-file change.

set -uo pipefail
PI_DIR="${PI_CODING_AGENT_DIR:-$HOME/.pi/agent}"
MAGPIE_CONFIG="${MAGPIE_CONFIG:-$HOME/.config/magpie/providers.json}"

python3 - "$PI_DIR" "$MAGPIE_CONFIG" <<'PY'
import glob, json, os, re, subprocess, sys

pi_dir, magpie_path = sys.argv[1], sys.argv[2]
agents_dir = os.path.join(pi_dir, "agents")
fail, warn = [], []

def load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except FileNotFoundError:
        print(f"FAIL  missing file: {p}"); sys.exit(1)
    except Exception as exc:
        print(f"FAIL  cannot parse {p}: {exc}"); sys.exit(1)

agents = sorted(glob.glob(os.path.join(agents_dir, "*.md")))
if not agents:
    print(f"FAIL  no agent files under {agents_dir}")
    sys.exit(1)

groups = {g["id"]: g for g in (load(magpie_path).get("groups") or []) if isinstance(g, dict) and g.get("id")}

# member -> levels, straight from the CLI (cached per member)
level_cache = {}
def levels_of(member):
    if member in level_cache: return level_cache[member]
    lv = None
    try:
        out = subprocess.run(["magpie", "model", "efforts", member], capture_output=True, text=True, timeout=30).stdout
        first = out.strip().splitlines()[0] if out.strip() else ""
        if " · " in first:
            lv = [x.strip() for x in first.split(" · ")[0].split() if x.strip()]
    except Exception:
        pass
    level_cache[member] = lv
    return lv

def pin(text, key):
    m = re.search(rf"^{key}:\s*(\S+)\s*$", text, re.M)
    return m.group(1) if m else None

print(f"{'role':24s} {'thinking':8s} {'levels':22s} primary")
checked = 0
for path in agents:
    text = open(path, encoding="utf-8").read()
    gid = pin(text, "name") or os.path.basename(path)[:-3]
    model = pin(text, "model") or ""
    think = pin(text, "thinking")
    expect = f"magpie/group/{gid}"
    if model != expect:
        fail.append(f"{gid}: agent model is {model!r}, should be {expect!r}")
        continue
    g = groups.get(gid)
    if not g:
        fail.append(f"{gid}: no routing group group/{gid}")
        continue
    levels = [str(x) for x in (g.get("levels") or [])]
    if levels and think and think not in levels:
        fail.append(f"{gid}: agent thinking={think} but the group offers only {','.join(levels)}")
    primary = next((m for m in (g.get("members") or []) if isinstance(m, str) and not m.startswith("group/") and "*" not in m), None)
    note = ""
    if primary and think:
        base = primary
        pinned = None
        tail = primary.rsplit(":", 1)[-1]
        if tail in ("none","minimal","low","medium","high","xhigh","max"): pinned = tail
        lv = levels_of(base)
        if pinned:
            note = f"{primary} (pinned {pinned})"
            if pinned != think:
                warn.append(f"{gid}: primary pinned :{pinned} overrides agent thinking={think}")
        elif lv and think not in lv:
            near = lv[-1] if lv else "?"
            warn.append(f"{gid}: primary {base} has {','.join(lv)}; thinking={think} is sent as {near}")
            note = f"{base} ({','.join(lv)}) -> {think} becomes {near}"
        else:
            note = f"{base}" + (f" ({','.join(lv)})" if lv else "")
    print(f"{gid:24s} {str(think):8s} {','.join(levels) or '(every)':22s} {note}")
    checked += 1

for w in warn: print(f"WARN  {w}")
for f in fail: print(f"FAIL  {f}")
if not checked:
    print("\nFAIL  no agent pin could be checked — the gate is red, not green")
    sys.exit(1)
print(f"\n{checked} agents, {len(groups)} groups"
      + (f" — {len(fail)} failure(s), {len(warn)} warning(s)" if fail or warn else " — all agree"))
sys.exit(1 if fail else 0)
PY
