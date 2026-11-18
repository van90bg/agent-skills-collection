#!/usr/bin/env bash
# role-cost.sh — what each role (routing group) really spends, and who served it.
#
#   bash role-cost.sh [today|7d|30d|all]      default 7d
#
# magpie's usage rows name the agent as the binary (`pi`), so per-role attribution
# comes from requested_model = group/<role>. Also prints, per provider, the traffic
# shape you need to size `magpie provider account-concurrency / queue / rpm`.

set -uo pipefail
WINDOW="${1:-7d}"
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

magpie usage --csv "$WINDOW" 2>/dev/null > "$TMP" || { echo "magpie usage failed"; exit 2; }
[ -s "$TMP" ] || { echo "no usage rows for $WINDOW"; exit 0; }

python3 - "$TMP" "$WINDOW" <<'PY'
import sys, csv, datetime
from collections import defaultdict

path, window = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(path, encoding="utf-8")))
if not rows:
    print("no usage rows for this window"); raise SystemExit(0)

def num(v):
    try: return float(v or 0)
    except ValueError: return 0.0

def k(n):
    n = float(n)
    if n >= 1e6: return f"{n/1e6:.2f}M"
    if n >= 1e3: return f"{n/1e3:.1f}k"
    return f"{int(n)}"

roles = defaultdict(lambda: {"req": 0, "in": 0, "out": 0, "cache": 0, "cost": 0.0, "served": defaultdict(int)})
prov  = defaultdict(lambda: {"req": 0, "per_min": defaultdict(int), "iv": []})
fails = defaultdict(lambda: defaultdict(int))

for r in rows:
    req_model = r.get("requested_model") or ""
    p = r.get("provider") or "?"
    served = f"{p}/{(r.get('model') or '?')}"
    if req_model.startswith("group/"):
        g = roles[req_model]
        g["req"] += 1
        g["in"] += num(r.get("input_tokens"))
        g["out"] += num(r.get("output_tokens"))
        g["cache"] += num(r.get("cache_read_tokens"))
        g["cost"] += num(r.get("cost_usd"))
        g["served"][served] += 1
    prov[p]["req"] += 1
    try:
        ts = datetime.datetime.strptime(r["time"], "%Y-%m-%dT%H:%M:%SZ")
        prov[p]["per_min"][ts.replace(second=0)] += 1
        prov[p]["iv"].append((ts.timestamp(), ts.timestamp() + max(num(r.get("duration_ms")) / 1000.0, 0.5)))
    except Exception:
        pass
    st = r.get("status") or ""
    if st and st != "200":
        fails[req_model or served][st] += 1

print(f"== per role · {window} · {len(roles)} roles, {sum(v['req'] for v in roles.values())} requests")
print(f"{'role':26s} {'req':>6s} {'in':>8s} {'out':>8s} {'cache':>8s} {'cost $':>9s}  served by")
for name, g in sorted(roles.items(), key=lambda kv: -kv[1]["cost"]):
    top = ", ".join(f"{m} x{c}" for m, c in sorted(g["served"].items(), key=lambda kv: -kv[1])[:3])
    print(f"{name:26s} {g['req']:6d} {k(g['in']):>8s} {k(g['out']):>8s} {k(g['cache']):>8s} {g['cost']:9.3f}  {top}")

def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0

print("\n== traffic shape per provider (size the caps from this)")
print(f"{'provider':16s} {'req':>6s} {'rpm50':>6s} {'rpm95':>6s} {'rpmmax':>7s} {'conc95':>7s} {'concmax':>8s}")
for p, d in sorted(prov.items(), key=lambda kv: -kv[1]["req"]):
    counts = list(d["per_min"].values())
    ev = []
    for s, e in d["iv"]:
        ev.append((s, 1)); ev.append((e, -1))
    ev.sort(); cur = mx = 0; samples = []
    for _, delta in ev:
        cur += delta; samples.append(cur); mx = max(mx, cur)
    print(f"{p:16s} {d['req']:6d} {pct(counts,.5):6d} {pct(counts,.95):6d} {(max(counts) if counts else 0):7d} {pct(samples,.95):7d} {mx:8d}")

if fails:
    print("\n== non-200 (404 = the group or member is gone, 429 = exhausted/limited)")
    for what, codes in sorted(fails.items(), key=lambda kv: -sum(kv[1].values()))[:12]:
        print(f"  {what:44s} " + ", ".join(f"{c} x{n}" for c, n in sorted(codes.items(), key=lambda kv: -kv[1])))
PY
