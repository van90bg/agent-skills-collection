#!/usr/bin/env bash
# drift-check.sh — the three surfaces must agree about one role.
#
#   bash drift-check.sh
#
# Checks, for every role id:
#   1. the Paseo profile's model is group/<role-id> and that group exists;
#   2. the profile's thinkingOptionId is offered by the group's `levels`
#      (a level outside it is silently sent as the nearest one);
#   3. the group's primary member supports that level at all
#      (a group that offers xhigh over a member with only low/high downgrades silently);
#   4. every LIVE agent (idle/running) that uses a group carries its profile's level.
#
# Exit 1 on any hard failure. Run after any model, provider or profile change.

set -uo pipefail
PASEO_CONFIG="${PASEO_CONFIG:-$HOME/.paseo/config.json}"
MAGPIE_CONFIG="${MAGPIE_CONFIG:-$HOME/.config/magpie/providers.json}"

python3 - "$PASEO_CONFIG" "$MAGPIE_CONFIG" <<'PY'
import json, os, shutil, subprocess, sys

paseo_path, magpie_path = sys.argv[1], sys.argv[2]
fail, warn = [], []

def load(p):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception as exc:
        print(f"cannot read {p}: {exc}"); sys.exit(2)

groups = {g["id"]: g for g in (load(magpie_path).get("groups") or []) if isinstance(g, dict) and g.get("id")}
profiles = (load(paseo_path).get("daemon") or {}).get("agentProfiles") or []
if not profiles:
    print("no daemon.agentProfiles in the Paseo config"); sys.exit(2)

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

print(f"{'role':24s} {'profile':7s} {'levels':22s} primary")
for p in profiles:
    pid = p.get("id", "?")
    model = p.get("model") or ""
    think = p.get("thinkingOptionId")
    expect = f"magpie/group/{pid}"
    if model != expect:
        fail.append(f"{pid}: profile model is {model!r}, should be {expect!r}")
        continue
    g = groups.get(pid)
    if not g:
        fail.append(f"{pid}: no routing group group/{pid}")
        continue
    levels = g.get("levels") or []
    if levels and think and think not in levels:
        fail.append(f"{pid}: profile thinking={think} but the group offers only {','.join(levels)}")
    primary = next((m for m in (g.get("members") or []) if isinstance(m, str) and not m.startswith("group/") and "*" not in m), None)
    note = ""
    if primary and think:
        base = primary.split(":")[0] if ":free" not in primary else primary
        pinned = None
        tail = primary.rsplit(":", 1)[-1]
        if tail in ("none","minimal","low","medium","high","xhigh","max"): pinned = tail
        lv = levels_of(base)
        if pinned:
            note = f"{primary} (pinned {pinned})"
            if pinned != think:
                warn.append(f"{pid}: primary pinned :{pinned} overrides profile thinking={think}")
        elif lv and think not in lv:
            near = lv[-1] if lv else "?"
            warn.append(f"{pid}: primary {base} has {','.join(lv)}; thinking={think} is sent as {near}")
            note = f"{base} ({','.join(lv)}) -> {think} becomes {near}"
        else:
            note = f"{base}" + (f" ({','.join(lv)})" if lv else "")
    print(f"{pid:24s} {str(think):7s} {','.join(levels) or '(every)':22s} {note}")

# 4. live agents
agents = []
if shutil.which("paseo"):
    try:
        out = subprocess.run(["paseo", "ls", "--json"], capture_output=True, text=True, timeout=60).stdout
        agents = json.loads(out or "[]")
    except Exception as exc:
        warn.append(f"could not read paseo agents: {exc}")

by_id = {p["id"]: p for p in profiles}
live = 0
for a in agents:
    model = (a.get("provider") or "").partition("/")[2]
    if not model.startswith("magpie/group/"):
        continue
    gid = model.split("/")[-1]
    prof = by_id.get(gid)
    if not prof:
        warn.append(f"agent {a.get('shortId')} uses group/{gid}, which has no profile")
        continue
    live += 1
    if a.get("thinking") and a["thinking"] != prof.get("thinkingOptionId"):
        fail.append(f"agent {a.get('shortId')} ({a.get('status')}) runs {gid} at {a['thinking']}, "
                    f"profile says {prof.get('thinkingOptionId')}")

for w in warn: print(f"WARN  {w}")
for f in fail: print(f"FAIL  {f}")
print(f"\n{len(profiles)} profiles, {len(groups)} groups, {live} live agents through a group"
      + (f" — {len(fail)} failure(s), {len(warn)} warning(s)" if fail or warn else " — all agree"))
sys.exit(1 if fail else 0)
PY
