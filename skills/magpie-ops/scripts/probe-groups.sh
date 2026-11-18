#!/usr/bin/env bash
# probe-groups.sh — ask every routing-group member what it really answers.
#
#   bash probe-groups.sh            first 2 plain members of every group
#   bash probe-groups.sh --all      every member
#   bash probe-groups.sh --group se-coder
#
# A dead PRIMARY costs a wasted round-trip on every call; a dead last member costs
# nothing. Exit 1 when a primary cannot answer, 0 otherwise.
#
# Reads ~/.config/magpie/providers.json (read-only) and the gateway on
# 127.0.0.1:3425 (or the magpie baseUrl in ~/.pi/agent/models.json).

set -uo pipefail

MAGPIE_CONFIG="${MAGPIE_CONFIG:-$HOME/.config/magpie/providers.json}"
PI_MODELS="${PI_MODELS:-$HOME/.pi/agent/models.json}"
ONLY_ALL=0
ONLY_GROUP=""
while [ $# -gt 0 ]; do
  case "$1" in
    --all) ONLY_ALL=1 ;;
    --group) ONLY_GROUP="${2:-}"; shift ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
  shift
done

exec python3 - "$ONLY_ALL" "$ONLY_GROUP" "$MAGPIE_CONFIG" "$PI_MODELS" <<'PY'
import json, sys, urllib.request

probe_all, only_group, cfg_path, models_path = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
probe_all = probe_all == "1"

def load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception as exc:
        print(f"cannot read {p}: {exc}")
        sys.exit(2)

base = "http://127.0.0.1:3425"
try:
    m = load(models_path).get("providers", {}).get("magpie", {})
    base = (m.get("baseUrl") or base).rstrip("/")
except Exception:
    pass

groups = [g for g in (load(cfg_path).get("groups") or []) if isinstance(g, dict)]
if only_group:
    groups = [g for g in groups if g.get("id") == only_group]
    if not groups:
        print(f"no group {only_group!r}")
        sys.exit(2)

def ask(model, timeout=60):
    body = json.dumps({"model": model, "max_tokens": 6,
                       "messages": [{"role": "user", "content": "ok"}]}).encode()
    req = urllib.request.Request(f"{base}/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = json.load(r)
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode("utf-8", "replace"))
        except Exception:
            return None, f"HTTP {exc.code}"
    except Exception as exc:
        return None, type(exc).__name__ + (": timeout" if "timed out" in str(exc) else "")
    if payload.get("error"):
        err = payload["error"]
        msg = err.get("message") if isinstance(err, dict) else str(err)
        code = err.get("code") if isinstance(err, dict) else None
        return None, (f"{code}: " if code else "") + str(msg)[:90]
    return payload.get("model"), None

dead_primary = []
print(f"gateway {base}")
for g in groups:
    gid = g.get("id", "?")
    members = [m for m in (g.get("members") or [])
               if isinstance(m, str) and not m.startswith("group/") and "*" not in m]
    if not members:
        continue
    limit = len(members) if probe_all else min(2, len(members))
    print(f"\n{gid}  (routing={g.get('routing') or 'smart'}, {len(members)} plain members)")
    for i, member in enumerate(members[:limit]):
        served, err = ask(member)
        slot = "primary" if i == 0 else f"#{i+1}"
        if err:
            print(f"  {slot:8s} {member:52s} DEAD   {err}")
            if i == 0:
                dead_primary.append(gid)
        else:
            same = served == member or (served or "").split("/")[-1] in member
            note = "" if same else f"  (id lies: served {served})"
            print(f"  {slot:8s} {member:52s} ok{note}")

if dead_primary:
    print(f"\n{len(dead_primary)} dead primary: {', '.join(dead_primary)}")
    print("move them last, or fix the login: magpie plugin login <provider>")
    sys.exit(1)
print("\nall probed primaries answer")
PY
