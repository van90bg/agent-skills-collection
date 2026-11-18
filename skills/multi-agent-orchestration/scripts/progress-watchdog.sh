#!/usr/bin/env bash
# progress-watchdog.sh — Watchdog tiến triển cho một async subagent run của pi-subagents.
#
# Nguyên tắc: watchdog bám TIẾN TRIỂN THẬT (status.json + events.jsonl), KHÔNG bám đồng hồ,
# và CẤM dùng CPU/IO của chính process `pi` làm tín hiệu. Script CHỈ quan sát và khuyến nghị:
# KHÔNG kill run, KHÔNG sửa status.json.
#
# Tín hiệu tiến triển hợp lệ = event do CHÍNH AGENT sinh (`tool_execution_*`, `message_start`,
# `turn_start`, `agent_start`, `compaction_*`; mang `observedAt`) hoặc `lastActivityAt` của run.
# Bị LOẠI: lifecycle event do harness ghi (`subagent.*`, mang `ts`) VÀ event settlement
# (`agent_end`, `agent_settled`, `message_end`, `turn_end` — có `observedAt` nhưng nằm trong burst
# ~230 ms do harness ghi lúc run dừng). Cả burst đó là HẬU QUẢ của việc dừng, không phải tiến triển.
# Xem SKILL.md §6.1 "Bằng chứng KHÔNG dùng được".
#
# Phán quyết (thứ tự ưu tiên, dừng ở nhánh đầu tiên khớp):
#   1. state == complete  VÀ đã delivered deadline-checkpoint -> HANDOFF / handoff-and-resume
#   2. timedOut == true                                       -> TIMEOUT / resume-before-relaunch
#   3. state ∈ {failed, killed, cancelled}                    -> TIMEOUT / resume-before-relaunch
#   4. state == complete                                     -> DONE    / none
#   5. đã delivered deadline-checkpoint                       -> HANDOFF / handoff-and-resume
#   6. elapsedMs >= --total-ms                                -> TIMEOUT / resume-before-relaunch
#   7. im lặng >= --stall-ms VÀ process đã chết               -> STALLED / steer-or-resume
#   8. còn lại                                                -> ACTIVE  / none
#
# `elapsedMs` chặn ở `endedAt`: run đã kết thúc thì thời gian chạy là `endedAt - startedAt`, không
# phải `now - startedAt` (sẽ phóng đại gấp nhiều lần).
#
# `--once` đọc một lần nhưng vẫn phán quyết đầy đủ: `idleMs` là khoảng im lặng TUYỆT ĐỐI đọc từ
# artefact đã lưu bền trong `status.json`, nên một lần đọc là đủ để kết luận STALLED.
#
# Khuyến nghị (recommendation):
#   none | steer-or-resume | resume-before-relaunch | handoff-and-resume

set -euo pipefail

DEFAULT_DIR="/tmp/pi-subagents-uid-0/async-subagent-runs"

RUN_ID=""
RUN_DIR_BASE="$DEFAULT_DIR"
STALL_MS=300000
TOTAL_MS=3600000
POLL_MS=60000
ONCE=0
RECEIPT=""

usage() {
  cat <<'HELP'
progress-watchdog.sh — theo dõi tiến triển của một async subagent run (pi-subagents)

CÁCH DÙNG
  progress-watchdog.sh --run <runId> [tùy chọn]

TÙY CHỌN
  --run <runId>       BẮT BUỘC. Id của async run cần theo dõi (thư mục con trong --dir).
                      Không được chứa '/' hoặc '..' (chống thoát khỏi --dir).
  --dir <path>        Thư mục gốc chứa các run. Mặc định: /tmp/pi-subagents-uid-0/async-subagent-runs
  --stall-ms <ms>     Ngưỡng "mất tiến triển" trước khi kết luận STALLED. Mặc định: 300000 (5 phút)
  --total-ms <ms>     Trần an toàn tính từ startedAt của run (chặn ở endedAt nếu run đã kết thúc);
                      vượt mốc này là TIMEOUT. Mặc định: 3600000 (60 phút)
  --poll-ms <ms>      Chu kỳ đọc status.json/events.jsonl. Mặc định: 60000 (60 giây)
  --once              Đọc đúng MỘT lần rồi thoát, nhưng vẫn phán quyết đầy đủ. STALLED/TIMEOUT/HANDOFF
                      được suy từ idleMs/elapsedMs tuyệt đối đọc trong artefact, nên một lần đọc là đủ.
                      Đây là chế độ kiểm tra một lần, KHÔNG thay thế vòng poll 30–60s.
  --receipt <path>    Ghi phase receipt JSON ra path chỉ định. Không truyền thì ghi mặc định vào
                      <run dir>/phase-receipt.json. Receipt chỉ được ghi khi verdict khác ACTIVE.
                      LƯU Ý: đây là đường dẫn ghi tuỳ ý, script ghi đúng nơi được chỉ định.
  --help              In trợ giúp tiếng Việt này.

ĐẦU RA
  Mỗi lần poll in đúng MỘT dòng JSON ra stdout với các khóa:
    ts, runId, state, lastActivityAt, idleMs, turnCount, totalTokens, steeringDelivered,
    processAlive, pid, timedOut, progressMark, lastEventTs, lastEventType, progressed,
    verdict, recommendation, reads, elapsedMs
  Khi verdict khác ACTIVE, script ghi thêm phase receipt JSON gồm:
    runId, state, verdict, usage, revivedFrom, endedAt, sha256 (sha256sum của output-0.log,
    null kèm lý do nếu file không tồn tại), artefact.

MÃ THOÁT
  0  Chạy xong (một lần đọc, hoặc đã có phán quyết không còn ACTIVE)
  2  Thiếu tham số bắt buộc / tham số không hợp lệ / --run không hợp lệ
  3  Không tìm thấy status.json của run
  4  status.json hỏng (không parse được) — stdout là một dòng JSON lỗi có cấu trúc
  5  Không ghi được phase receipt (đường dẫn không tồn tại / không ghi được) — stdout là một dòng
     JSON lỗi có cấu trúc, không traceback; dòng verdict vẫn đã được in trước đó

GHI CHÚ
  Script không kill run và không sửa status.json. Nó không đọc CPU/IO của process `pi`:
  chỉ đọc hai artefact do pi-subagents tự ghi, cộng kiểm tra sự tồn tại của PID qua /proc.
HELP
}

die_usage() {
  printf 'progress-watchdog.sh: %s\n' "$1" >&2
  printf 'Chạy "progress-watchdog.sh --help" để xem cách dùng.\n' >&2
  exit 2
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --run)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --run cần một giá trị"
      RUN_ID="$2"
      shift 2
      ;;
    --dir)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --dir cần một giá trị"
      RUN_DIR_BASE="$2"
      shift 2
      ;;
    --stall-ms)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --stall-ms cần một giá trị"
      STALL_MS="$2"
      shift 2
      ;;
    --total-ms)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --total-ms cần một giá trị"
      TOTAL_MS="$2"
      shift 2
      ;;
    --poll-ms)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --poll-ms cần một giá trị"
      POLL_MS="$2"
      shift 2
      ;;
    --receipt)
      [ "$#" -ge 2 ] || die_usage "tùy chọn --receipt cần một giá trị"
      RECEIPT="$2"
      shift 2
      ;;
    --once)
      ONCE=1
      shift
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      die_usage "tham số không nhận ra: $1"
      ;;
  esac
done

[ -n "$RUN_ID" ] || die_usage "thiếu tham số bắt buộc --run <runId>"

case "$RUN_ID" in
  .|*/*|*..*)
    die_usage "--run không được là '.', chứa '/' hoặc chứa '..' (nhận: '$RUN_ID')"
    ;;
esac

for pair in "stall-ms:$STALL_MS" "total-ms:$TOTAL_MS" "poll-ms:$POLL_MS"; do
  name="${pair%%:*}"
  value="${pair#*:}"
  case "$value" in
    ''|*[!0-9]*) die_usage "--$name phải là số nguyên dương (nhận: '$value')" ;;
  esac
  [ "$value" -gt 0 ] || die_usage "--$name phải lớn hơn 0 (nhận: '$value')"
done

RUN_DIR="${RUN_DIR_BASE%/}/$RUN_ID"
STATUS_FILE="$RUN_DIR/status.json"
EVENTS_FILE="$RUN_DIR/events.jsonl"
OUTPUT_LOG="$RUN_DIR/output-0.log"

if [ ! -f "$STATUS_FILE" ]; then
  printf 'progress-watchdog.sh: không tìm thấy status.json của run "%s" tại %s\n' "$RUN_ID" "$STATUS_FILE" >&2
  exit 3
fi

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/progress-watchdog.XXXXXX")"
cleanup() {
  rm -rf "$WORKDIR"
}
trap cleanup EXIT

cat >"$WORKDIR/poll.py" <<'PY'
import argparse
import json
import os
import sys
import time

TERMINAL_STATES = ("complete", "failed", "cancelled", "killed")


def now_ms():
    return int(time.time() * 1000)


LIFECYCLE_PREFIX = "subagent."
PROGRESS_PREFIXES = ("message_", "tool_execution_", "turn_", "agent_", "compaction_")
# Các event này có observedAt nhưng nằm trong burst settlement do harness ghi lúc run dừng
# (kill hoặc kết thúc), không phải công việc của agent. Đo trên 12 run timed-out: `turn_end` cũng
# nằm trong burst, cách deadline -28..+549 ms. Xem SKILL.md §6.1 "Bằng chứng KHÔNG dùng được".
SETTLEMENT_EVENTS = ("agent_end", "agent_settled", "message_end", "turn_end")
TAIL_START = 65536
TAIL_LIMIT = 8 * 1024 * 1024


class StatusError(Exception):
    """status.json không đọc/parse được."""


def load_status(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (ValueError, OSError) as exc:
        raise StatusError(str(exc))
    if not isinstance(data, dict):
        raise StatusError("status.json không phải JSON object")
    return data


def event_ts(event):
    """`observedAt` (agent event) hoặc `ts` (lifecycle event) — cùng đơn vị ms."""
    for key in ("observedAt", "ts"):
        value = event.get(key)
        if isinstance(value, int):
            return value
    return None


def is_progress_event(event):
    """True chỉ với event do agent sinh; lifecycle event do harness ghi bị loại."""
    etype = event.get("type")
    if not isinstance(etype, str) or etype.startswith(LIFECYCLE_PREFIX):
        return False
    if etype in SETTLEMENT_EVENTS:
        return False
    if not isinstance(event.get("observedAt"), int):
        return False
    return etype.startswith(PROGRESS_PREFIXES)


def read_last_event(path):
    """Trả (ts, type) của event DO AGENT sinh cuối cùng trong events.jsonl.

    Đọc lùi theo ranh giới newline với cửa sổ lớn dần tới TAIL_LIMIT: một dòng thật của
    events.jsonl đã đo được 1.737.265 bytes, nên cửa sổ cố định 64KB cắt giữa JSON và làm watchdog
    tưởng run im lặng trong khi nó vừa ghi event.
    """
    try:
        handle = open(path, "rb")
    except OSError:
        return None, None

    with handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        if size == 0:
            return None, None
        window = min(size, TAIL_START)
        while True:
            handle.seek(size - window)
            data = handle.read().decode("utf-8", "replace")
            lines = data.splitlines()
            if window < size:
                # Dòng đầu có thể bị cắt giữa chừng — bỏ nó, chỉ xét các dòng trọn vẹn.
                lines = lines[1:]
            for line in reversed([raw for raw in lines if raw.strip()]):
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict) or not is_progress_event(event):
                    continue
                ts = event_ts(event)
                if ts is None:
                    continue
                return ts, event.get("type")
            if window >= size or window >= TAIL_LIMIT:
                return None, None
            window = min(size, window * 4, TAIL_LIMIT)


def checkpoint_delivered(steering):
    """True khi có steering source=deadline-checkpoint đã delivered tới ít nhất một target."""
    recent = steering.get("recent")
    if not isinstance(recent, list):
        return False
    for entry in recent:
        if not isinstance(entry, dict):
            continue
        if entry.get("source") != "deadline-checkpoint":
            continue
        targets = entry.get("targets")
        if isinstance(targets, list) and targets:
            for target in targets:
                if isinstance(target, dict) and target.get("state") == "delivered":
                    return True
        elif entry.get("deliveredAt"):
            return True
    return False


def read_previous(path):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (FileNotFoundError, ValueError):
        return {"reads": 0, "prev": None}
    if not isinstance(data, dict):
        return {"reads": 0, "prev": None}
    return {"reads": int(data.get("reads") or 0), "prev": data.get("prev")}


def current_boot_id():
    try:
        with open("/proc/sys/kernel/random/boot_id", "r", encoding="utf-8") as handle:
            return handle.read().strip()
    except OSError:
        return None


def process_alive(pid, recorded_boot_id):
    """None = không xác định được, True/False = process còn sống / đã chết.

    Guard `bootId`: PID ghi trong status.json chỉ có nghĩa trong cùng một lần boot. Boot khác ⇒ PID
    có thể đã bị tái dùng bởi process khác, nên trả None thay vì khẳng định "còn sống".
    """
    if not isinstance(pid, int) or pid <= 0:
        return None
    live_boot = current_boot_id()
    if recorded_boot_id and live_boot and recorded_boot_id != live_boot:
        return None
    if not os.path.isdir("/proc"):
        return None
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return os.path.isdir("/proc/%d" % pid)
    except OSError:
        return os.path.isdir("/proc/%d" % pid)
    return True


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--status", required=True)
    parser.add_argument("--events", required=True)
    parser.add_argument("--state", required=True)
    args = parser.parse_args()

    try:
        status = load_status(args.status)
    except StatusError as exc:
        json.dump({"error": "invalid status.json", "detail": str(exc), "path": args.status},
                  sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")
        sys.stdout.flush()
        sys.exit(4)
    events_path = args.events

    run_id = status.get("runId")
    if not isinstance(run_id, str) or not run_id:
        run_id = os.path.basename(os.path.dirname(os.path.abspath(args.status)))

    state = status.get("state")
    started_at = status.get("startedAt")
    if not isinstance(started_at, int):
        started_at = None

    last_activity = status.get("lastActivityAt")
    if not isinstance(last_activity, int):
        last_activity = status.get("lastUpdate") if isinstance(status.get("lastUpdate"), int) else None

    turn_count = status.get("turnCount")
    if not isinstance(turn_count, int):
        turn_count = 0

    tokens = status.get("totalTokens")
    total_tokens = None
    if isinstance(tokens, dict):
        value = tokens.get("total")
        if isinstance(value, (int, float)):
            total_tokens = value

    steering = status.get("steering")
    if not isinstance(steering, dict):
        steering = {}
    delivered = steering.get("delivered")
    steering_delivered = delivered if isinstance(delivered, int) else 0

    pid = status.get("pid")
    if not isinstance(pid, int) or pid <= 0:
        pid = None
    recorded_boot = status.get("bootId")
    if not isinstance(recorded_boot, str):
        recorded_boot = None
    alive = process_alive(pid, recorded_boot)

    ended_at = status.get("endedAt")
    if not isinstance(ended_at, int):
        ended_at = None
    timed_out = status.get("timedOut") is True
    process_terminal = status.get("processTerminal")
    if not isinstance(process_terminal, dict):
        process_terminal = None

    agent_event_ts, agent_event_type = read_last_event(events_path)

    candidates = [ts for ts in (last_activity, agent_event_ts) if isinstance(ts, int)]
    if candidates:
        progress_mark = max(candidates)
    elif isinstance(started_at, int):
        progress_mark = started_at
    else:
        progress_mark = None

    snapshot = {
        "state": state,
        "lastActivityAt": last_activity,
        "turnCount": turn_count,
        "totalTokens": total_tokens,
        "eventTs": agent_event_ts,
    }

    previous = read_previous(args.state)
    reads = previous["reads"] + 1
    baseline = reads == 1
    progressed = False
    if previous["prev"] is not None and not baseline:
        prev = previous["prev"]
        if snapshot["state"] != prev.get("state"):
            progressed = True
        for key in ("lastActivityAt", "turnCount", "totalTokens", "eventTs"):
            new_value = snapshot[key]
            old_value = prev.get(key)
            if isinstance(new_value, (int, float)) and isinstance(old_value, (int, float)):
                if new_value > old_value:
                    progressed = True
            elif new_value is not None and old_value is None:
                progressed = True
        # state đã terminal thì không tính là tiến triển mới, chỉ là kết thúc.
        if state in TERMINAL_STATES:
            progressed = False

    with open(args.state, "w", encoding="utf-8") as handle:
        json.dump({"reads": reads, "prev": snapshot}, handle, ensure_ascii=False)

    payload = {
        "reads": reads,
        "baseline": baseline,
        "progressed": progressed,
        "runId": run_id,
        "state": state,
        "lastActivityAt": last_activity,
        "turnCount": turn_count,
        "totalTokens": total_tokens,
        "steeringDelivered": steering_delivered,
        "checkpointDelivered": checkpoint_delivered(steering),
        "startedAt": started_at,
        "endedAt": ended_at,
        "timedOut": timed_out,
        "error": status.get("error"),
        "processTerminal": process_terminal,
        "pid": pid,
        "bootId": recorded_boot,
        "processAlive": alive,
        "lastEventTs": agent_event_ts,
        "lastEventType": agent_event_type,
        "progressMark": progress_mark,
        "now": now_ms(),
    }
    json.dump(payload, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


main()
PY

cat >"$WORKDIR/receipt.py" <<'PY'
import argparse
import json
import os
import sys
import time

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--status", required=True)
parser.add_argument("--verdict", required=True)
parser.add_argument("--receipt", required=True)
parser.add_argument("--sha", default="")
parser.add_argument("--sha-reason", default="")
parser.add_argument("--artefact", default="")
args = parser.parse_args()

with open(args.status, "r", encoding="utf-8") as handle:
    status = json.load(handle)

run_id = status.get("runId") or os.path.basename(os.path.dirname(os.path.abspath(args.status)))
tokens = status.get("totalTokens")
usage = tokens if isinstance(tokens, dict) else None

receipt = {
    "runId": run_id,
    "state": status.get("state"),
    "verdict": args.verdict,
    "usage": usage,
    "revivedFrom": status.get("revivedFrom"),
    "endedAt": status.get("endedAt"),
    "sha256": args.sha if args.sha else None,
    "sha256Of": os.path.basename(args.artefact) if args.artefact else None,
    "sha256Reason": None if args.sha else (args.sha_reason or "không xác định được nguồn hash"),
    "artefact": args.artefact if args.artefact else None,
    "receiptAt": int(time.time() * 1000),
}

tmp_path = args.receipt + ".tmp"


def fail(err):
    """Lỗi ghi receipt: một dòng JSON có cấu trúc, exit 5, KHÔNG traceback."""
    try:
        os.unlink(tmp_path)
    except OSError:
        pass
    sys.stdout.write(json.dumps({
        "error": "cannot write phase receipt",
        "detail": "%s: %s" % (type(err).__name__, err),
        "path": args.receipt,
        "verdict": args.verdict,
    }, ensure_ascii=False) + "\n")
    sys.exit(5)


try:
    receipt_dir = os.path.dirname(os.path.abspath(args.receipt))
    if receipt_dir:
        os.makedirs(receipt_dir, exist_ok=True)
    with open(tmp_path, "w", encoding="utf-8") as handle:
        json.dump(receipt, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(tmp_path, args.receipt)
except OSError as exc:
    fail(exc)
PY

POLL_MS_ARG="$POLL_MS"
STALL_MS_ARG="$STALL_MS"
TOTAL_MS_ARG="$TOTAL_MS"

poll_once() {
  python3 "$WORKDIR/poll.py" \
    --status "$STATUS_FILE" \
    --events "$EVENTS_FILE" \
    --state "$WORKDIR/state.json"
}

emit_line() {
  # $1 = JSON payload từ poll.py; in ra một dòng JSON đúng hợp đồng đầu ra.
  python3 - "$1" "$STALL_MS_ARG" "$TOTAL_MS_ARG" "$WORKDIR/verdict" <<'PY'
import json
import sys

payload = json.loads(sys.argv[1])
stall_ms = int(sys.argv[2])
total_ms = int(sys.argv[3])
verdict_path = sys.argv[4]

state = payload.get("state")
now = payload.get("now")
progress_mark = payload.get("progressMark")
reads = int(payload.get("reads") or 0)
checkpoint = bool(payload.get("checkpointDelivered"))
timed_out = payload.get("timedOut") is True
alive = payload.get("processAlive")

idle_ms = 0
if isinstance(progress_mark, int) and isinstance(now, int):
    idle_ms = max(0, now - progress_mark)

started_at = payload.get("startedAt")
ended_at = payload.get("endedAt")
elapsed_ms = None
if isinstance(started_at, int) and isinstance(now, int):
    stop = now
    if isinstance(ended_at, int) and ended_at >= started_at:
        stop = min(now, ended_at)
    elapsed_ms = max(0, stop - started_at)

# Thứ tự ưu tiên DUY NHẤT — xem đầu file. `timedOut` thắng cả `state=complete` (một run vừa
# complete vừa bị đóng dấu timed-out vẫn cần resume, không được coi là xong). `failed` KHÔNG
# bao giờ ra DONE. `deadline-checkpoint` đã delivered thắng `complete` vì child còn Handoff chưa nạp.
if state == "complete" and checkpoint:
    verdict = "HANDOFF"
elif timed_out:
    verdict = "TIMEOUT"
elif state in ("failed", "killed", "cancelled"):
    verdict = "TIMEOUT"
elif state == "complete":
    verdict = "DONE"
elif checkpoint:
    verdict = "HANDOFF"
elif elapsed_ms is not None and elapsed_ms >= total_ms:
    verdict = "TIMEOUT"
elif idle_ms >= stall_ms and alive is not True:
    # Im lặng quá stallMs VÀ không còn process sống. Một lần đọc là đủ (idleMs là khoảng tuyệt đối).
    verdict = "STALLED"
else:
    verdict = "ACTIVE"

recommendation = {
    "DONE": "none",
    "TIMEOUT": "resume-before-relaunch",
    "HANDOFF": "handoff-and-resume",
    "STALLED": "steer-or-resume",
    "ACTIVE": "none",
}[verdict]

line = {
    "ts": now,
    "runId": payload.get("runId"),
    "state": state,
    "lastActivityAt": payload.get("lastActivityAt"),
    "idleMs": idle_ms,
    "turnCount": payload.get("turnCount"),
    "totalTokens": payload.get("totalTokens"),
    "steeringDelivered": payload.get("steeringDelivered"),
    "checkpointDelivered": checkpoint,
    "processAlive": alive,
    "pid": payload.get("pid"),
    "timedOut": timed_out,
    "lastEventTs": payload.get("lastEventTs"),
    "lastEventType": payload.get("lastEventType"),
    "progressMark": progress_mark,
    "progressed": bool(payload.get("progressed")),
    "verdict": verdict,
    "recommendation": recommendation,
}
if reads <= 1:
    # Chỉ có nghĩa "lần đọc đầu tiên của process watchdog này"; KHÔNG dùng để ém STALLED.
    line["baseline"] = True
line["reads"] = reads
line["elapsedMs"] = elapsed_ms

with open(verdict_path, "w", encoding="utf-8") as handle:
    handle.write(verdict)

sys.stdout.write(json.dumps(line, ensure_ascii=False) + "\n")
PY
}

VERDICT="ACTIVE"
while true; do
  if PAYLOAD="$(poll_once)"; then
    POLL_RC=0
  else
    POLL_RC=$?
  fi
  if [ "$POLL_RC" -ne 0 ]; then
    # poll.py đã in một dòng JSON lỗi có cấu trúc ra stdout; chuyển tiếp nguyên văn, không traceback.
    printf '%s\n' "$PAYLOAD"
    exit "$POLL_RC"
  fi
  emit_line "$PAYLOAD"
  VERDICT="$(cat "$WORKDIR/verdict")"
  if [ "$ONCE" -eq 1 ]; then
    break
  fi
  case "$VERDICT" in
    ACTIVE) sleep "$(awk -v ms="$POLL_MS_ARG" 'BEGIN { printf "%.3f", ms / 1000 }')" ;;
    *) break ;;
  esac
done

# Receipt chỉ là bằng chứng khi đã có phán quyết; receipt ACTIVE không có nghĩa gì.
if [ "$VERDICT" != "ACTIVE" ]; then
  if [ -n "$RECEIPT" ]; then
    RECEIPT_PATH="$RECEIPT"
  else
    RECEIPT_PATH="$RUN_DIR/phase-receipt.json"
  fi

  SHA=""
  SHA_REASON=""
  if [ -f "$OUTPUT_LOG" ]; then
    SHA="$(sha256sum "$OUTPUT_LOG" | awk '{print $1}')"
  else
    SHA_REASON="output-0.log không tồn tại trong run dir"
  fi

  RECEIPT_RC=0
  RECEIPT_OUT="$(python3 "$WORKDIR/receipt.py" \
    --status "$STATUS_FILE" \
    --verdict "$VERDICT" \
    --receipt "$RECEIPT_PATH" \
    --sha "$SHA" \
    --sha-reason "$SHA_REASON" \
    --artefact "$OUTPUT_LOG")" || RECEIPT_RC=$?
  if [ "$RECEIPT_RC" -ne 0 ]; then
    [ -n "$RECEIPT_OUT" ] && printf '%s\n' "$RECEIPT_OUT"
    exit "$RECEIPT_RC"
  fi

  printf 'progress-watchdog: đã ghi phase receipt tại %s\n' "$RECEIPT_PATH" >&2
fi
