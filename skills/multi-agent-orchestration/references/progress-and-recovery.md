# Progress, Checkpoint & Recovery

> Reference for [`../SKILL.md`](../SKILL.md) §6. The core holds the invariant contract; this file holds the
> measured history, the verdict table, the receipt shape and the optional inspection tool.

## 1. The wait path on the installed runtime

`pi-subagents` is async by default and wakes the parent session with a completion notification. For an
ordinary child the Lead therefore:

- launches once, then continues independent work or yields — it does not sleep, poll, or `bg_wait`;
- uses `subagent({ action: "status", id })` when it genuinely needs a snapshot (options: `view: "fleet"`
  or `view: "transcript"`);
- uses `subagent({ action: "steer", id, message })` for a live child and
  `subagent({ action: "resume", id, message })` for a completed or paused one;
- reads the installed package's watchdog section (`watchdog/when-it-runs`,
  `watchdog/choosing-a-model`) before configuring runtime watchdogs, because that contract is the package's,
  not this repo's.

`bg_wait` remains valid **only** for provider or detached work that has no native notification and whose
result the current turn needs. It is a per-call parameter, never a key in any config file.

## 2. Legacy measurements (kept as evidence, not as a configuration to apply)

These numbers were measured on the **pre-`pi-subagents` extension setup** whose timeout behaviour this
policy used to describe. They are kept because they are the evidence for the rule "resume before relaunch"
and for the ban on short call-level timeouts — not because the configuration is still recommended. Where a
setting is named below, it belongs to that legacy extension; the installed package owns its own knobs.

### 6.1 Số liệu thật của chế độ cũ (đã đo, không phải suy đoán)

Lệnh tạo ra các số dưới đây:

```bash
python3 - <<'PY'
import glob, json
rs = [json.load(open(p)) for p in glob.glob('/tmp/pi-subagents-uid-0/async-subagent-runs/*/status.json')]
t = [r for r in rs if r.get('timedOut')]
print('timedOut=%d at30m=%d at7m=%d tokens=%d cost=%.4f' % (
    len(t),
    sum(1 for r in t if r.get('timeoutMs') == 1800000),
    sum(1 for r in t if r.get('timeoutMs') == 420000),
    sum((r.get('totalTokens') or {}).get('total', 0) for r in t),
    sum((r.get('totalCost') or {}).get('costUsd', 0) for r in t)))
PY
# -> timedOut=12 at30m=10 at7m=2 tokens=5334733 cost=3.4385
```

| Số đo | Giá trị | Ý nghĩa |
|---|---|---|
| Run bị `timedOut` | **12** | Toàn bộ là vai read-only của pipeline plan (không phải run lỗi thật) |
| Run nhiều tool call nhất | `066868bc` — 129 turn / 213 tool call / 911.017 token | Khảo sát không giới hạn, chưa ghi được plan nào |
| Run đốt nhiều token nhất | `d8ee5e8d` — 1.062.883 token / 73 turn | Cùng bị `timedOut` ở trần 30 phút |
| Chết ở mốc 30 phút (`timeoutMs=1800000`) | **10** | 10 run chạm trần mặc định `DEFAULT_ASYNC_TIMEOUT_MS`; đây là **số đếm sự kiện kill**, không phải phán đoán về chất lượng công việc |
| Chết ở mốc 7 phút (`timeoutMs=420000`) | **2** | Call-level override ngắn do Lead tự đặt — `ad0285ec`, `b085ce41` |
| Token bị bỏ trắng | **5.334.733** | Công việc đã tiêu nhưng không mang về artefact nào |
| Chi phí bị bỏ trắng | **$3,4385** | Cùng 12 run trên |
| Việc đã làm trước khi chết | **10–129 turn** (`turnCount`) | Công việc thật đã xảy ra, không phải run chết yểu |
| Run thành công dài nhất | **25,5 phút** (`0336c04e`) | Trần 30 phút cắt ngay trên đỉnh phân bố thời gian thật |
| Số run từng `resume` rồi chết lại | **1** (`b085ce41`) | Resume mà chưa nâng trần thì chỉ mua thêm 7 phút |
| Vai bị giết | vai audit plan 7 · vai khảo sát/lập plan 4 · vai review 1 | Vai khảo sát nhiều, không phải vai ghi file |

Nguồn: `/tmp/opencode/timeout-audit.json` (dòng `rows` liệt kê từng run id, thời lượng, tool call, token).
Lệnh đo phần event (events.jsonl nằm trong run dir, không phải `artifactsDir` — thư mục đó dùng chung):

```bash
cd /tmp/pi-subagents-uid-0/async-subagent-runs && python3 - <<'PY'
import glob, json, os
SETTLE = {'agent_end', 'agent_settled', 'message_end', 'turn_end'}
for p in glob.glob('*/status.json'):
    r = json.load(open(p))
    if not r.get('timedOut'):
        continue
    dl = r['deadlineAt']
    ev = os.path.join(os.path.dirname(p), 'events.jsonl')
    burst = []
    for line in open(ev, errors='replace'):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        t = e.get('ts') if isinstance(e.get('ts'), int) else e.get('observedAt')
        if isinstance(t, int) and abs(t - dl) < 1000:
            burst.append(e.get('type', '?'))
    print(r['runId'][:8], 'burst=%d' % len(burst),
          'terminal=%s' % ('subagent.run.process_terminal' in burst),
          'settlement=%s' % bool(SETTLE & set(burst)))
PY
# -> 12/12 run có CẢ subagent.run.process_terminal LẪN settlement event trong ±1s quanh deadline
```

**Điều bị mất, đo được:** cả 12 run kết thúc bằng `error = "Subagent timed out after <N>ms."`, sau khi
đã thực hiện `10–129` turn và tiêu `5.334.733` token / `$3,4385` — và **không run nào để lại `## Handoff`
hay phase receipt**. Kill câm vứt bỏ toàn bộ transcript đã trả tiền, không chỉ vài giây cuối.

**Bằng chứng KHÔNG dùng được (sửa lại một kết luận sai của vòng trước):** **đuôi event** trong khoảng
±1 giây quanh deadline của **12/12** run timed-out là một **burst settlement do harness ghi khi dừng
run**: `subagent.run.timed_out` → `message_end` → `turn_end` → `agent_end` → `agent_settled` →
`subagent.step.failed` → `subagent.run.completed` → `subagent.run.process_terminal` (riêng `066868bc`
trọn vẹn trong **230 ms**). Đo lại kể cả event tưởng như "làm việc thật": `turn_end` cuối cùng cũng nằm
trong burst, cách deadline `-28..+549` ms; `agent_settled` cách `-539..+81` ms; `process_terminal` cách
`-363..+446` ms. Ở **3/12** run (`59d0e92e`, `01de3f55`, `2adc22b7`) cửa sổ này còn vài event
`message_start` / `turn_start` / `tool_execution_*` của chính tool call **đang bị ngắt** — chúng cũng không
phải công việc hoàn tất sau kill. **Không event nào trong cửa sổ đó chứng minh agent còn đang làm việc** —
toàn bộ là hậu quả của kill. Vì vậy cấm lập luận "event sát deadline ⇒ agent đang chạy bị giết": một
watchdog đọc burst đó sẽ tự lừa mình rằng run vẫn sống. Tín hiệu duy nhất còn dùng được cho khối lượng công việc là
`turnCount` / `totalTokens` / `lastActivityAt` **tích luỹ trước burst**, cộng `state` và process liveness.

> **Phân biệt hai loại event** (bắt buộc khi viết watchdog):
> - **Event tiến triển** — `tool_execution_*`, `message_start`, `turn_start`, `agent_start`,
>   `compaction_*`; mang `observedAt`. Đây mới là công việc do agent sinh.
> - **Bị LOẠI** — lifecycle `subagent.run.*`, `subagent.step.*`, `subagent.control` (mang `ts`) **VÀ**
>   settlement `agent_end`, `agent_settled`, `message_end`, `turn_end` (mang `observedAt` nhưng thuộc
>   burst do harness ghi lúc run dừng). Loại `*_end` là cố ý thiên về an toàn: với run còn `processAlive=true`
>   thì vẫn `ACTIVE`, nên không gây kill nhầm; với run đã chết thì không cho phép burst reset `idleMs`.
>
> `progress-watchdog.sh` cài đúng phân loại này qua `LIFECYCLE_PREFIX` và `SETTLEMENT_EVENTS`
> (`agent_end`, `agent_settled`, `message_end`, `turn_end`).

**Kết luận rút ra:** đồng hồ không phải thước đo đúng cho một phase khảo sát. `066868bc` tích luỹ
129 turn / 213 tool call / 911.017 token trước khi chạm trần 30 phút — con số đó là **khối lượng công
việc đã trả tiền**, dù không thể dùng event đuôi để khẳng định nó còn đang xử lý ở giây cuối. Vì chế độ
cũ **không có Handoff và không có receipt**, tăng trần đơn thuần chỉ dời ngày giờ mất mát, không cứu
được gì khi trần mới cũng bị chạm. Vì vậy giải pháp gồm hai phần, không phải một:
1. **Bắt buộc đóng gói `## Handoff` + phase receipt trước khi dừng** (§6.5, §6.7) — để mọi lần dừng, dù ở
   đâu, vẫn mang về công việc đã làm.
2. **Trần an toàn 60 phút** (§6.2) — chỉ là chốt chặn cuối, không phải mục tiêu.

Cộng thêm việc đổi **tín hiệu dừng** từ "đồng hồ" sang "mất tiến triển": dừng khi process đã chết **và**
im lặng quá `stallMs`, hoặc khi chạm ngân sách token/tool-call đã khai báo.

## 3. Settings: verify, do not remember

Deadline, checkpoint-before-deadline and watchdog thresholds are runtime configuration. Two rules:

1. **Read the effective value from the run**, not from a table: the run's `status.json` records the
   `timeoutMs` the runner actually used, and the presence of a checkpoint steering event
   (`subagent.steer.requested` with `source == "deadline-checkpoint"`, `steering.delivered >= 1`) is the
   only proof a checkpoint fired. A remembered default is not evidence.
2. **This policy never edits a runtime config.** If a deadline must change, that is a
   runtime/ops decision with its own owner, backup and reload step — not a side effect of an orchestration
   task.

## 4. Verdicts and the resume-before-relaunch flow

The optional inspection script (`scripts/progress-watchdog.sh`) reads one run's persisted artifacts and
prints one JSON verdict line; `--once` is a single read that still yields a full verdict. It is
**observe-only**: it never kills a run and never edits `status.json`. Use it when you need evidence about a
run that has no native notification, or when a phase receipt is required — not as a polling loop that
replaces the runtime's own wake-up.

A progress signal is defined, not inferred:

- **alive** = the run's process still exists (`processAlive: true`, checked via `/proc/<pid>` with a
  `bootId` guard) **or** an event the *agent* emitted;
- progress events: `tool_execution_*`, `message_start`, `turn_start`, `agent_start`, `compaction_*`;
- excluded: lifecycle `subagent.run.*` / `subagent.step.*` / `subagent.control` and settlement
  `agent_end` / `agent_settled` / `message_end` / `turn_end` (the harness writes that burst when it stops);
- **`STALLED` only when silence exceeds the threshold AND `processAlive` is not true**; never use the `pi`
  process's CPU/IO as a signal, because silence is normal while the model generates.

| verdict | recommendation | Lead action |
|---|---|---|
| `ACTIVE` | `none` | keep waiting for the native notification; take a fresh `status` snapshot only if you need one |
| `STALLED` | `steer-or-resume` | silent past the threshold and the process is gone: `steer` to ask for state, or `resume` if the child lost context |
| `HANDOFF` | `handoff-and-resume` | the child packaged a `## Handoff` — even when `state=complete`, load it and `resume` |
| `TIMEOUT` | `resume-before-relaunch` | includes `failed`/`killed`/`cancelled`; `timedOut=true` beats `state=complete`. Resume first, relaunch only if resume fails. Never DONE |
| `DONE` | `none` | only when `state=complete` and there is no checkpoint: read the artefact, write the receipt, advance |

Hard rules:

- `resume` keeps the child's agent/model/tools/session/transcript, so it does not re-pay the prefix.
- The provider cache window is finite (DeepSeek's prefix cache is roughly 15 minutes). Inside it, resume
  keeps the cache; past it, use a condensed `## Handoff` as context instead of a blind resume.
- At most **two** resumes per phase; the third escalates to the user. An unbounded resume loop is how one
  run burned a full extra phase of tokens and died again.
- Always resume the **latest** returned run id — every resume returns a new one.

## 5. Phase receipt — chống pipeline restart đốt lại agent đã chạy

Phase receipt ghi tại chỗ, gồm `runId + state + verdict + usage + sha256 của artefact + revivedFrom`:

```bash
# Mặc định: ghi vào <run dir>/phase-receipt.json
skills/multi-agent-orchestration/scripts/progress-watchdog.sh --run <runId> --once

# Hoặc chỉ định đường dẫn
skills/multi-agent-orchestration/scripts/progress-watchdog.sh \
  --run <runId> --once --receipt docs/phase-receipts/phase-1.json
```

Hai điều luật của receipt:

- **Receipt chỉ được ghi khi `verdict` khác `ACTIVE`.** Một receipt `state=running` / `verdict=ACTIVE`
  **không phải** bằng chứng phase đã xong — nó chỉ nói "vừa đọc lúc này". Đừng dùng nó để bỏ qua phase.
- **Skip chỉ khi `state=complete` VÀ `verdict=DONE`** (kèm `sha256` khớp artefact). Receipt có
  `verdict=HANDOFF` dù `state=complete` **vẫn không được skip**: child đã đóng gói Handoff nhưng công việc
  còn dang dở, phải nạp `## Handoff` rồi `resume`.
- **Ghi receipt lỗi ⇒ exit `5`**, stdout thêm một dòng JSON `{"error":"cannot write phase receipt",...}`,
  không traceback. Dòng verdict đã được in trước đó vẫn hợp lệ; Lead **phải coi phase là chưa có receipt**,
  sửa `--receipt` rồi chạy lại — không được tự suy ra `DONE`. Mã thoát đầy đủ: `0/2/3/4/5` (`--help`).

Không có receipt thì không có bằng chứng phase đã xong, và lần restart sẽ đốt lại đúng số token vừa đốt.

## 6. Ranh giới ngân sách: read-only vs mutation-capable

| Loại vai | `toolBudget` / `usageBudget` | Lý do |
|---|---|---|
| Read-only (`brainstormer`, `tester`, `reviewer-1..3`) | **Được phép** hard cap | `tools:` không có `edit`/`write` ⇒ cap chỉ cắt khảo sát, không cắt việc |
| Mutation-capable (`builder` — vai ghi duy nhất) | **CẤM** hard cap | Cap cứng làm worker dừng giữa diff chưa hoàn chỉnh ⇒ cây git đỏ, tệ hơn là không làm |

**Phân loại theo `tools:` thật, không theo tên vai.** `tester` và `reviewer-1..3` khai
`tools: read, grep, find, ls, bash` — **không** có `edit`/`write`. `tester` vì vậy nằm ở hàng read-only
(readonly-guard không cho nó chạy `node --test`: nó chấm bằng chứng thô `builder` nộp, không sửa test).
`builder` là **mutation-capable duy nhất** — nó sửa cả product source lẫn máy — nên vẫn **cấm hard cap**
(một cap cứng giữa lúc sửa máy để lại máy ở trạng thái nửa vời).

**Đặc biệt: KHÔNG hard cap cho `builder`.** `toolTimeoutMs` chỉ để chống wedge (một tool call treo vô
hạn), **không phải ranh giới an toàn cho mutation** — nó không được dùng như ngân sách nỗ lực.

## 7. Ví dụ đã chứng minh bằng run thật

Run `71300a66-ca9a-4d28-8d4f-d9057a483eff`, gọi với `options: {timeoutMs: 150000,
checkpointBeforeDeadlineMs: 90000}`:

| Quan sát | Giá trị |
|---|---|
| `steering.requested` / `steering.delivered` | **1 / 1** |
| `state` | **`complete`** (không phải `killed`) |
| `error` | `null` |
| Thời điểm dừng | **64.655ms** (deadline 150.000ms) |
| Steering message | `Deadline checkpoint from the runner: this run is killed in about 90 seconds…` |
| `progress-watchdog.sh --run 71300a66… --once` | **`verdict=HANDOFF` / `handoff-and-resume`** |
| Child trả về | Handoff đủ 4 mục: changed files / build-test state / remaining work / commit-PR state |

Dòng `verdict=HANDOFF` là quan trọng: run này **`state=complete` NHƯNG đã nhận checkpoint**, nên nếu
watchdog xếp nó vào `DONE` thì Lead sẽ bỏ qua `## Handoff` và mất đúng phần việc child vừa đóng gói.
Thứ tự ưu tiên trong script vì thế đặt `complete + checkpointDelivered` **trước** `complete` (§6.4).

Nguồn: `/tmp/opencode/verify/checkpoint-proof.json`. Cơ chế runner: `src/runs/background/subagent-runner.js:3253`
(đặt `checkpointDelayMs = remainingMs - checkpointBeforeDeadlineMs`) và `:3273` (`deliverSteerRequest({source:
"deadline-checkpoint"})`). Bằng chứng lifecycle nằm trong `status.json` của run, mục `steering.recent[].source`.
