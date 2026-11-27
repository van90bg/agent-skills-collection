## Yêu cầu gốc
> **SUPERSEDED (2026-11-27):** panel 3 head + skill `debate` đã bị bỏ; luật hiện hành là `skills/multi-agent-orchestration/SKILL.md` v2.6 §4 (Lead chọn roster `reviewer-1..3` + `se-reviewer`, không trần vòng). Tài liệu này giữ làm lịch sử, không dùng làm cổng thực thi.

> "Mô hình điều phối hiện tại mới chỉ có reviewer, có thể chưa đủ, trong khi đó đã có nhóm debate, tôi muốn bổ sung thêm số lượng reviewer từ nhóm h1, h2, h3 hiện tại để tăng thêm các góc nhìn, tính khách quan và chính xác hơn, và bổ sung khả năng tự điều phối tranh biện, red-team cho lead"

Phạm vi đã chốt với Lead, không mở rộng: (1) Phase 4 là panel nhiều góc nhìn dựng trên `se-reviewer` + `debate-h1-systems` + `debate-h2-adversarial` + `debate-h3-pragmatism`, theo tier, có luật tổng hợp/leo thang; (2) Lead có khả năng tự điều phối tranh biện/red-team ngay trong Pi. Tier = **critical** do Lead chốt; planner không tự chốt.

## Findings & Scope

| Sự thật đo được | Neo (lệnh đã chạy) |
|---|---|
| Repo đích là git repo, không có `package.json` ⇒ machine schema; worktree có 17 file bẩn + `docs/plans/` chưa track | `ls /home/dietpi/agent-skills-collection` · `git -C /home/dietpi/agent-skills-collection status --short` |
| Machine checker yêu cầu REQ/AC liên tục, mỗi AC có GIVEN/WHEN/THEN/Example, 4 heading bắt buộc, Dossier 1–60 dòng; C7 bắt mỗi bước Plan có probe parse được | `sed` chỉ dùng để đọc checker; probe trong bản này dùng `grep`/`git diff --stat` |
| §1 exception A (read-only, 2 head, miễn đo) tại `SKILL.md:51`; exception B (RAM >= 4 GB, tool-wall <= 35%, không CI) tại `SKILL.md:53` — 4 core là ràng buộc cứng | `grep -n 'Parallel exception' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` |
| Bảng 3 tier do Lead chốt, cột "Reviewer Context" | `grep -n 'Risk Tiers' .../SKILL.md` → dòng 90 |
| Pipeline tree Phase 4 = một `se-reviewer` | `grep -n 'Phase 4:' .../SKILL.md` → dòng 120 |
| §4 Two-Head Technical Debate chỉ 2 head | `grep -n 'Two-Head Technical Debate' .../SKILL.md` → dòng 188 |
| Self-Acceptance Checklist có 23 mục, mục 4 = "measured read-only exception in §1", **không** có mục panel/receipt | `SKILL.md:279` + đọc dòng 279–303 |
| Phase 4 execution diff-first, output F1..Fn | `phase-execution.md:52` |
| Role table h3 ghi "(tie-break only)" | `grep -n 'tie-break only' .../runtime-adapters.md` → dòng 85 |
| `description:` 3 agent vẫn quảng cáo một verdict packet, **không** có "Review mode" | `grep -n '^description:' /root/.pi/agent/agents/debate-h*.md` |
| "Review mode" **vắng mặt** ở SSOT, generated AGENTS.md và cả 3 agent (exit 1, count 0) ⇒ AC5/AC11 cũ false-green | `grep -c 'Review mode' /root/.config/magpie/library/instructions.md /root/.pi/agent/AGENTS.md /root/.pi/agent/agents/debate-h*.md` |
| `skill-selection.md` đã có cả `Task` lẫn `subagent` ⇒ AC6 cũ false-green | `grep -n 'subagent\|Task\|Three heads' .../skill-selection.md` → dòng 18/19/30/34 |
| `debate-h2-adversarial` = `order · stays off`, `debate-h3-pragmatism` = `group/se-reviewer` (cùng nhóm `se-reviewer`) ⇒ panel có thể co lại / tie-break giả | `magpie groups` (gói bằng chứng Lead) |
| `se-reviewer` chain GPT→Hy4→Hy4; fallback có thể rơi vào family Hy4 trùng `se-planner` | `magpie groups` + `magpie usage` (served_model) |
| Pathspec `/root/.pi/...` nằm **ngoài** repo ⇒ `git -C <repo> diff -- <path>` luôn rỗng/exit 0 | cấu trúc pathspec; lệnh bị cấm làm bằng chứng |
| Audit round 1: FAIL · 0 PA0 · 11 PA1 · 4 PA2 | `PLAN-AUDIT: FAIL · 0 PA0 · 11 PA1 · 4 PA2 · ROUND: 1` |
| File plan thực tế nằm ở tên mới; `wc -l` = 345 | `wc -l docs/plans/2026-11-27-orchestration-review-panel.md` |

Mục tiêu: biến Phase 4 thành panel có luật tổng hợp, preflight và hạch toán model thực; cấp Lead cơ chế tranh biện/red-team chạy bằng `subagent`. Không đổi model/group/routing/hook/gate.

## Quyết định

**D1 — Tái dùng 3 agent `debate-h*` với chế độ thứ hai "Review mode".** Giữ role-id, `model:`, `tools:`, `thinking:`; thêm chế độ nhận diff + AC matrix, xuất F1..Fn (severity, `file:line`, disposition, "Không kiểm", trần 25 tool call). · Vì sao: role-id khớp 2 surface; thêm role mới gây churn (`audit-pins.sh`). · Đánh đổi: prompt dài hơn, kiểm tay drift. · Phương án bị loại: tạo `se-review-*`. **Sửa round 2 (PA1-8):** cả dòng `description:` frontmatter lẫn thân prompt của 3 file phải chứa literal `Review mode`, nếu không picker không route vào panel.

**D2 — Tier: read-only không panel; standard 1 reviewer + h2 khi đáng; critical `se-reviewer` + h1 + h2, h3 chỉ tie-break.** Trần 3 head/phase, 25 tool call/head. **Sửa round 2 (PA1-6/PA1-10):** concurrency của panel thuộc **exception B**, không phải mở rộng exception A — phải đo RAM >= 4 GB, tool-wall <= 35%, không CI runner, ghi vào receipt; 4 core là ràng buộc cứng, thiếu một phép đo thì chạy tuần tự. Thêm luật: head nằm cùng chain với một bên của split thì **không được adjudicate** split đó (đặc biệt h3 = `group/se-reviewer` không được chấm split có `se-reviewer` là một bên). · Vì sao: exception A không có điều kiện đo, mâu thuẫn checklist mục 4 "measured". · Đánh đổi: phải đo 3 phép đo. · Phương án bị loại: panel 3 head mọi tier; tự `magpie group auto on`.

**D3 — Lead tự điều phối 3 mode `consensus`/`red-team`/`audit` bằng `subagent` (Pi), copy luật Mode A/R/C từ `skills/debate/SKILL.md:86`/`:101`/`:117`.** Packet verbatim giống hệt mọi head, ≤3 vòng, dừng vòng phẳng, red-team ≤2 vòng/phase. **Sửa round 2 (PA1-6/PA1-7/PA1-9):** preflight `magpie group show` trước khi tuyên bố panel; receipt ghi **model thực tế đã phục vụ** mỗi head (từ `magpie usage`/run status), không ghi family theo chain; nếu model thực cùng family `se-planner` ⇒ **escalate user**, không chạy tiếp; mỗi verdict head có disposition `adopt`/`reject`/`escalate`, mỗi finding bị bác có dòng `rejected:`. · Vì sao: parity chỉ kiểm lúc launch không bắt fallback giữa run. · Đánh đổi: receipt dài hơn. · Phương án bị loại: gọi OpenCode `Task`; tự sửa routing để "đa family".

**D4 — Chống lạm dụng:** red-team không thay plan gate/user approval; không dìm finding khi thiếu phản ví dụ có `file:line`; không áp read-only; trần 2 vòng/phase; Lead không tự duyệt plan mình. **Sửa round 2 (PA1-9):** mọi lần bác bỏ phải hiện dòng `rejected: <F-id> | lý do | file:line phản ví dụ` trong receipt để tái dựng được ở vòng sau. · Vì sao: bên bị ràng buộc không được là bên duy nhất phán. · Đánh đổi: thêm 1 dòng/finding. · Phương án bị loại: cho red-team mọi tier.

**D5 — Chỉ sửa policy text + prompt agent; không mở `lead-contract.ts`/hook.** Không có field mang chế độ debate tới gate ⇒ luật mới là policy, không phải lệnh máy; ghi blocker theo REQ5 của plan `2026-11-24` nếu bị ép cưỡng chế. · Vì sao: sửa hook không có đường truyền field là đoán. · Đánh đổi: verify bằng hash, không bằng diff git. · Phương án bị loại: thêm `options.mode`.

**D6 — Đồng bộ luật máy qua SSOT.** **Sửa round 2 (PA1-5):** lệnh đúng là `magpie library instructions set /root/.config/magpie/library/instructions.md` (không dùng `set -` trần, không để stdin treo), rồi đọc lại bằng `magpie library instructions` (không tham số), so `wc -l` trước/sau và `magpie library instructions agents` để chứng minh tập agent nhận luật không đổi; không edit tay `AGENTS.md`. Giữ nguyên mọi luật máy khác. · Vì sao: `set -` đọc stdin; `AGENTS.md` generated. · Đánh đổi: thêm 3 probe đọc lại. · Phương án bị loại: `magpie library instructions set -`; edit `AGENTS.md`.

## Spec Contract

### REQ1: Phase 4 MUST become a tiered read-only panel with F1..Fn output
Delta: modified
Before: `skills/multi-agent-orchestration/SKILL.md:120` ghi một `se-reviewer`; `references/phase-execution.md:52` mô tả đơn reviewer.
Verified by: [AC1], [AC2]

#### AC1: Panel roster is declared in the core policy
GIVEN repo `agent-skills-collection` sau khi sửa.
WHEN executor chạy lệnh đọc block Phase 4 trong `SKILL.md`.
THEN block đó liệt kê 4 role read-only (`se-reviewer`, `debate-h1-systems`, `debate-h2-adversarial`, `debate-h3-pragmatism`) và ghi role tie-break của h3; không có role-id mới; mỗi head ở chế độ Review mode nhận diff + AC matrix.
Example:
```bash
grep -n 'Panel Review\|debate-h1-systems\|debate-h2-adversarial\|debate-h3-pragmatism\|Review mode' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```
Kiểm tay: đọc toàn bộ block Phase 4 để xác nhận 4 role và input diff + AC matrix.

#### AC2: Phase execution detail defines Review mode input and output
GIVEN `references/phase-execution.md` sau khi sửa.
WHEN executor chạy probe literal mới thay cho lệnh in dòng cố định.
THEN tồn tại literal `Review mode`, input gồm diff + AC matrix + evidence packet, output F1..Fn gồm severity, `file:line`, disposition, "Không kiểm", trần 25 tool call; `git diff --stat` cho file đó > 0 dòng.
Example:
```bash
grep -n 'Review mode\|AC matrix\|evidence packet\|F1..Fn\|Không kiểm\|25 tool' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md
```
Kiểm tay: đối chiếu trường output với `root/.pi/agent/agents/se-reviewer.md:35`. Lệnh `sed -n 'a,bp'` bị readonly-guard từ chối trên máy này nên không dùng.

### REQ2: Lead MUST have tier-to-panel mapping and a synthesis/escalation rule
Delta: added
Verified by: [AC3], [AC4]

#### AC3: Tier table states panel size per tier
GIVEN bảng tier trong `SKILL.md`.
WHEN executor chạy probe literal mới thay cho lệnh in dòng cố định.
THEN ba hàng read-only, standard, critical ghi none, 1+điều kiện, 2+tie-break; cột "Reviewer Context" hiện diện; `git diff --stat` > 0 dòng; tier do Lead chốt.
Example:
```bash
grep -n 'Reviewer Context\|Panel\|tie-break\|critical\|standard\|read-only' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

#### AC4: Contradiction escalation is explicit
GIVEN §4 sau sửa.
WHEN executor đọc luật tổng hợp.
THEN có bốn nhánh: đồng thuận adopt, chia rẽ mở 2-head debate, P0 chia rẽ là BLOCKER, phản đối không có phản ví dụ không được dùng để dìm finding; kèm trần tự nhiên "3 head/phase" và "2 head song song tối đa" (không dùng định danh treo); adjudication chỉ bằng lệnh/exit/excerpt/`file:line`.
Example:
```bash
grep -n 'BLOCKER\|counterexample\|two-head\|3 head\|2 head song song' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ3: Debate heads MUST support a second Review mode without new role ids
Delta: modified
Before: `root/.pi/agent/agents/debate-h1-systems.md:19` chỉ có một verdict cho raw evidence packet; `debate-h*-systems.md:3` mô tả một packet.
Verified by: [AC5]

#### AC5: All three agent files carry Review mode in description and body
GIVEN ba agent file `debate-h*`.
WHEN executor grep đồng thời cả ba file.
THEN **cả** dòng `description:` lẫn thân prompt của mỗi file chứa literal `Review mode`; mỗi file có chế độ hai nhận diff + AC matrix, xuất F1..Fn, severity, `file:line`, disposition, "Không kiểm", trần 25 tool call; dòng `model:` vẫn trỏ `group/debate-h*` cũ; `tools` không đổi.
Example:
```bash
grep -n 'Review mode' /root/.pi/agent/agents/debate-h1-systems.md /root/.pi/agent/agents/debate-h2-adversarial.md /root/.pi/agent/agents/debate-h3-pragmatism.md
grep -n '^description:\|^model:\|^tools:' /root/.pi/agent/agents/debate-h1-systems.md /root/.pi/agent/agents/debate-h2-adversarial.md /root/.pi/agent/agents/debate-h3-pragmatism.md
```
Kiểm tay: grep hiện tại cho count 0 (RED); sau sửa count > 0 cả 3 file ở cả 2 nhóm dòng.

### REQ4: Lead MUST self-orchestrate consensus, red-team and audit inside Pi
Delta: added
Verified by: [AC6], [AC7]

#### AC6: Pi routing is stated as subagent only, Task is rejected
GIVEN `references/skill-selection.md` và `SKILL.md`.
WHEN executor khẳng định có literal mới **và** chứng minh file đổi.
THEN tồn tại dòng phân vai "Pi: `subagent` là cơ chế duy nhất — cấm gọi `Task`"; ba mode ánh xạ sang `subagent`; nhận xét "Three heads là thuộc tính của debate" vẫn giữ; `git diff --numstat -- references/skill-selection.md` có số dòng thêm/xoá > 0.
Example:
```bash
grep -n 'subagent.*duy nhất\|cấm gọi.*Task\|Three heads' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md
git diff --numstat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md
```
Kiểm tay: grep từ khoá cũ (`subagent\|Task`) đã xanh từ trước ⇒ không được dùng làm bằng chứng; phải đọc dòng khẳng định mới.

#### AC7: Mode inputs, caps and family rule are written
GIVEN §4 mở rộng.
WHEN executor đọc mục điều phối mới.
THEN có consensus/red-team/audit, trigger hợp lệ, packet verbatim giống hệt, ≤3 vòng, dừng vòng phẳng, ≤2 vòng red-team/phase, family verify bằng `magpie groups`, rule "chỉ 1 family thì disclose"; adjudication không biến ý kiến head thành bằng chứng.
Example:
```bash
grep -n 'consensus\|red-team\|audit\|magpie groups\|flat\|verbatim' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ5: The new policy MUST include anti-abuse limits
Delta: added
Verified by: [AC8]

#### AC8: Four prohibitions are present
GIVEN §4 mở rộng.
WHEN executor đọc mục chống lạm dụng.
THEN có bốn cấm: không thay plan gate/user approval, không dìm finding thiếu phản ví dụ, không áp read-only, trần 2 vòng red-team/phase; không câu nào cho phép Lead tự duyệt plan.
Example:
```bash
grep -n 'plan gate\|user approval\|read-only\|2 vòng\|rejected:' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ6: Each debate MUST emit a Tranh biện receipt
Delta: added
Verified by: [AC9]

#### AC9: Receipt shape is defined with a writable owner
GIVEN policy sau sửa.
WHEN executor đọc mục receipt.
THEN receipt `## Tranh biện` có mode, roster, family, số vòng, verdict, split còn lại, model thực tế mỗi head, dòng `rejected:`, disposition từng head, 3 phép đo concurrency; do Lead phát trong phase receipt, `se-documenter` chép vào progress log; không có lệnh ghi file cho Lead.
Example:
```bash
grep -n 'Tranh biện\|phase receipt\|se-documenter\|rejected:\|served' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```
Kiểm tay: đối chiếu `root/.pi/agent/extensions/lead-contract.ts:44`.

### REQ7: Enforcement surfaces MUST remain unchanged
Delta: added
Verified by: [AC10]

#### AC10: Hook and gate files have no task diff, proven by hash
GIVEN baseline sha256 của 2 file cưỡng chế đã chụp ở Giai đoạn (i) bước 5.
WHEN executor so hash hiện tại với baseline sau khi sửa policy.
THEN hai hash giống hệt, exit 0; `GATED_AGENT` vẫn `se-coder`, không có field debate mode. **Cấm** dùng `git -C <repo> diff -- <path ngoài repo>` làm bằng chứng: pathspec nằm ngoài repo nên output luôn rỗng/exit 0 dù file có đổi.
Example:
```bash
bash -c 'sha256sum /root/.pi/agent/extensions/lead-contract.ts /root/.pi/agent/extensions/plan-gate-core.mjs > /tmp/enforcement-after.sha256'
diff /tmp/enforcement-baseline.sha256 /tmp/enforcement-after.sha256
```
Kiểm tay: hash khác baseline ⇒ dừng, ghi blocker theo REQ5 plan cũ.

### REQ8: Machine law MUST be synced through the SSOT without changing routing
Delta: modified
Before: `root/.config/magpie/library/instructions.md:23` chỉ liệt kê vai chỉ-đọc, chưa nói panel Review mode; sync cũ ghi `set -`.
Verified by: [AC11], [AC12]

#### AC11: SSOT carries the read-only panel rule, proven by new literal and read-back
GIVEN library SSOT sau sửa.
WHEN executor grep literal mới ở **cả hai** file, so số dòng/hash trước-sau và đọc lại bằng lệnh `magpie`.
THEN `Review mode` xuất hiện ở `/root/.config/magpie/library/instructions.md` **và** `/root/.pi/agent/AGENTS.md`; `wc -l` hai file sau đồng bộ bằng hoặc lớn hơn baseline; đọc lại bằng `magpie library instructions` (không tham số) cho thấy phần luật cũ còn nguyên; `magpie library instructions agents` cho thấy tập agent không đổi; `magpie groups` không đổi id/group. Lệnh đồng bộ phải là `magpie library instructions set /root/.config/magpie/library/instructions.md`, không phải `set -`.
Example:
```bash
grep -n 'Review mode' /root/.config/magpie/library/instructions.md /root/.pi/agent/AGENTS.md
bash -c 'wc -l /root/.config/magpie/library/instructions.md /root/.pi/agent/AGENTS.md'
magpie library instructions
magpie library instructions agents
```

#### AC12: Plan file passes the machine gate at the renamed path
GIVEN plan được writer ghi ra `docs/plans/2026-11-27-orchestration-review-panel.md`.
WHEN executor chạy checker máy thật trên file đó.
THEN stdout chứa đúng `PLAN-CHECK: OK (0 errors)`, `echo EXIT=0`; `sha256sum` file được lưu; `ls -l` file tồn tại trước bước cổng. Mọi chỗ (heading, Gate, Plan, receipt, bảng rollback) dùng cùng tên file.
Example:
```bash
ls -l /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md
node /root/.pi/agent/scripts/check-plan.js /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md; echo EXIT=$?
bash -c 'sha256sum /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'
```

### REQ9: Panel launch MUST preflight group state, bar same-chain adjudication and record served model
Delta: added
Verified by: [AC13], [AC14]

#### AC13: Preflight blocks off groups and same-chain adjudication
GIVEN policy sau sửa và trạng thái group lúc launch.
WHEN executor chạy `magpie group show` cho h2 và h3 trước khi tuyên bố panel.
THEN nếu output chứa `stays off` ⇒ BLOCKER (không tự `magpie group auto on`, không đổi routing) **hoặc** hạ số head tuyên bố trong receipt + disclose; có luật head cùng chain với một bên split không được adjudicate split đó (h3 = `group/se-reviewer` không chấm split có `se-reviewer`).
Example:
```bash
magpie group show debate-h2-adversarial
magpie group show debate-h3-pragmatism
grep -n 'stays off\|same chain\|cùng chain\|BLOCKER' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

#### AC14: Receipt records served model per head, escalates on planner family match
GIVEN receipt `## Tranh biện` sau sửa.
WHEN executor đối chiếu receipt với `magpie usage`/run status.
THEN receipt có field model **thực tế đã phục vụ** cho từng head; nếu model thực cùng family với `se-planner` ⇒ escalate user, không im lặng chạy tiếp; cấm ghi family theo chain cấu hình.
Example:
```bash
grep -n 'served\|model thực\|escalate\|family' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
magpie usage --csv 7d
```

### REQ10: Receipt MUST persist rejection rationale and per-head disposition
Delta: added
Verified by: [AC15]

#### AC15: Rejected findings and dispositions are traceable
GIVEN receipt mẫu trong policy sau sửa.
WHEN executor đọc receipt sau panel.
THEN có dòng `rejected: <F-id> | lý do | file:line phản ví dụ` cho mọi finding bị bác và disposition `adopt`/`reject`/`escalate` cho **từng** verdict head; không finding nào bị dìm không dấu vết.
Example:
```bash
grep -n 'rejected:\|adopt\|escalate\|disposition' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ11: Discovery surfaces and checklist MUST advertise Review mode
Delta: added
Verified by: [AC16]

#### AC16: Role table label and two checklist items are updated
GIVEN `runtime-adapters.md` và Self-Acceptance Checklist sau sửa.
WHEN executor grep nhãn mới và 2 mục checklist mới.
THEN nhãn h3 đổi từ `tie-break only` sang `Review mode + tie-break`; checklist bổ sung mục "panel roster đúng tier" và "receipt `## Tranh biện` có verdict + model thực tế"; tổng mục >= 25.
Example:
```bash
grep -n 'tie-break only\|Review mode + tie-break' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/runtime-adapters.md
grep -n 'panel roster\|Tranh biện' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ12: Panel concurrency MUST follow measured exception B
Delta: added
Verified by: [AC17]

#### AC17: Three measurements gate concurrency and checklist item 4 matches
GIVEN §1 exception B và checklist mục 4 sau sửa.
WHEN executor đọc luật concurrency và receipt.
THEN panel concurrency thuộc exception B với 3 phép đo ghi trong receipt: RAM >= 4 GB, tool-wall <= 35%, không CI runner; 4 core là ràng buộc cứng; checklist mục 4 không còn nói "exception A" mà nói exception B đã đo; thiếu một phép đo ⇒ tuần tự.
Example:
```bash
grep -n 'exception B\|4 GB\|35%\|CI runner\|tool-wall' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```

### REQ13: Phase receipt MUST prove gate execution and artifact integrity
Delta: added
Verified by: [AC18]

#### AC18: Receipt includes real gate command, exit code and hash
GIVEN phase receipt của Giai đoạn (i).
WHEN executor đọc receipt trước khi sang Giai đoạn (ii).
THEN receipt chứa `node /root/.pi/agent/scripts/check-plan.js <file>; echo EXIT=$?` với EXIT=0, `sha256sum <file>`, dòng verdict Phase 1.5 và dòng USER DUYỆT có thời điểm; không phải dòng tự khai.
Example:
```bash
bash -c 'grep -n "echo EXIT\|sha256sum\|PLAN-AUDIT\|USER DUYỆT" /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'
```

## Assumptions

- A1: Lead đã chốt tier critical và D1–D6 như phần Quyết định (các sửa round 2 là do finding buộc); planner không tự chốt tier.
- A2: `docs/plans/` chưa track; 17 file bẩn có sẵn không bị đụng; rollback bằng backup pre-edit, không `git checkout --`.
- A3: Agent file/library nằm ngoài repo nhưng là nguồn hoạt động; executor được backup/sửa theo D1/D6.
- A4: Không đổi model/group/routing mặc định; family chỉ báo cáo/escalate, không "sửa bằng routing".
- A5: Chưa đo chi phí inference của panel ⇒ plan không cam kết tiết kiệm token.
- A6: Receipt `## Tranh biện` là văn bản trong phase receipt; repo cần artifact bền thì `se-documenter` chép ở Phase 5.
- A7: 3 phép đo exception B chưa có số measurement trong phiên planner; executor phải đo lúc THI CÔNG và ghi receipt.
- A8: `sed -n 'a,bp'` bị readonly-guard từ chối trên máy này ⇒ mọi probe trong bản này dùng `grep -n` + `git diff --stat`.

## Plan

### Giai đoạn (i) — TIỀN ĐIỀU KIỆN (chỉ tạo/duyệt artifact; CHƯA sửa code, policy, agent, SSOT)

1. Writer ghi bản plan đã sửa vào đường dẫn tên mới; xác nhận artifact tồn tại trước khi gọi cổng.
```bash
ls -l /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md
```
2. Chạy cổng máy thật, lưu stdout + exit + hash vào phase receipt; dừng nếu exit != 0 hoặc stdout thiếu `PLAN-CHECK: OK (0 errors)`.
```bash
node /root/.pi/agent/scripts/check-plan.js /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md; echo EXIT=$?
bash -c 'sha256sum /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'
```
3. Phase 1.5: `se-plan-reviewer` khác family planner (`magpie group show se-plan-reviewer` vs `se-planner`) ghi verdict vào `## Thẩm định plan`; đọc dòng verdict cuối, require `PLAN-AUDIT: OK` và 0 PA0/PA1; nếu FAIL quay bước 1.
```bash
grep -n 'PLAN-AUDIT:' /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md
```
4. USER DUYỆT — MANDATORY STOP. Ghi thời điểm duyệt vào receipt. **Không bước mutation nào (5–16) được chạy trước bước này.**
```bash
bash -c 'grep -n "USER DUYỆT" /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'
```

### Giai đoạn (ii) — THI CÔNG (chỉ bắt đầu sau Giai đoạn (i) hoàn tất và có USER DUYỆT)

5. Chốt baseline: lưu `git status`, sha256 hai file cưỡng chế vào `/tmp/enforcement-baseline.sha256`, copy từng file sẽ sửa vào `/tmp/opencode/` (kể cả 3 agent file và SSOT ngoài repo), rồi chứng minh backup tồn tại bằng `ls -l` + `sha256sum` cặp nguồn/bản sao cho từng file. `/tmp` là đường rollback duy nhất của các file ngoài repo.
```bash
git -C /home/dietpi/agent-skills-collection status --short
bash -c 'sha256sum /root/.pi/agent/extensions/lead-contract.ts /root/.pi/agent/extensions/plan-gate-core.mjs | tee /tmp/enforcement-baseline.sha256'
bash -c 'ls -l /tmp/opencode/'
bash -c 'sha256sum /root/.pi/agent/agents/debate-h1-systems.md /tmp/opencode/debate-h1-systems.md'
bash -c 'sha256sum /root/.pi/agent/agents/debate-h2-adversarial.md /tmp/opencode/debate-h2-adversarial.md'
bash -c 'sha256sum /root/.pi/agent/agents/debate-h3-pragmatism.md /tmp/opencode/debate-h3-pragmatism.md'
bash -c 'sha256sum /root/.config/magpie/library/instructions.md /tmp/opencode/instructions.md'
```
6. Preflight panel: `magpie group show` h2 và h3; `stays off` ⇒ BLOCKER hoặc hạ head tuyên bố + disclose, không tự `group auto on`, không đổi routing; ghi model thực tế từ `magpie usage`.
```bash
magpie group show debate-h2-adversarial
magpie group show debate-h3-pragmatism
magpie usage --csv 7d
```
7. Sửa `SKILL.md`: Phase 4 panel, bảng tier, §1 exception B, §4 tổng hợp/leo thang + 3 mode + chống lạm dụng + receipt + 2 mục checklist và mục 4; nhãn `tie-break only` sửa ở `runtime-adapters.md` (bước 9).
```bash
grep -n 'Panel Review\|BLOCKER\|Tranh biện\|exception B\|panel roster' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md
```
8. Sửa `references/phase-execution.md` đoạn Phase 4 với input/output Review mode; thay probe in-dòng bằng grep + diff-stat.
```bash
grep -n 'Review mode\|AC matrix\|evidence packet\|F1..Fn\|Không kiểm' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md
```
9. Sửa `references/runtime-adapters.md`: nhãn h3 thành `Review mode + tie-break`, giữ role-id/group; thay probe in-dòng.
```bash
grep -n 'Review mode + tie-break\|debate-h1-systems\|debate-h3-pragmatism' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/runtime-adapters.md
git diff --stat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/runtime-adapters.md
```
10. Sửa `references/skill-selection.md`: thêm dòng "Pi: `subagent` là cơ chế duy nhất — cấm gọi `Task`"; chứng minh bằng literal mới + numstat > 0.
```bash
grep -n 'subagent.*duy nhất\|cấm gọi.*Task' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md
git diff --numstat -- /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md
```
11. Sửa 3 agent `debate-h*` ở cả `description:` và thân prompt; giữ `model:`, `tools:`, `thinking:`, verdict cũ.
```bash
grep -n 'Review mode' /root/.pi/agent/agents/debate-h1-systems.md /root/.pi/agent/agents/debate-h2-adversarial.md /root/.pi/agent/agents/debate-h3-pragmatism.md
grep -n '^model:\|^tools:' /root/.pi/agent/agents/debate-h1-systems.md /root/.pi/agent/agents/debate-h2-adversarial.md /root/.pi/agent/agents/debate-h3-pragmatism.md
```
12. Sửa SSOT rồi đồng bộ bằng đường dẫn tường minh (không `set -`), đọc lại bằng lệnh không tham số, so số dòng trước/sau và kiểm tập agent.
```bash
magpie library instructions set /root/.config/magpie/library/instructions.md
magpie library instructions
magpie library instructions agents
bash -c 'wc -l /root/.config/magpie/library/instructions.md /root/.pi/agent/AGENTS.md'
```
13. Xác nhận SSOT/generated có literal mới và luật cũ còn nguyên; routing không đổi.
```bash
grep -n 'Review mode' /root/.config/magpie/library/instructions.md /root/.pi/agent/AGENTS.md
bash -c 'magpie groups'
```
14. Xác nhận không đụng hook/gate bằng hash so baseline (KHÔNG dùng `git diff -- <path ngoài repo>`); khác hash ⇒ dừng.
```bash
bash -c 'sha256sum /root/.pi/agent/extensions/lead-contract.ts /root/.pi/agent/extensions/plan-gate-core.mjs > /tmp/enforcement-after.sha256'
diff /tmp/enforcement-baseline.sha256 /tmp/enforcement-after.sha256
```
15. Verify family lúc launch và receipt: nếu model thực trùng family planner ⇒ escalate user, không chạy panel.
```bash
bash -c 'magpie group show se-planner'
grep -n 'escalate\|served' /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md
```
16. Chạy lại cổng máy trên plan sau sửa và chốt phase receipt (EXIT + hash), rồi mới tuyên bố panel xong.
```bash
node /root/.pi/agent/scripts/check-plan.js /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md; echo EXIT=$?
bash -c 'sha256sum /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'
```

## File dự kiến đổi → bản khôi phục

Không dùng `git checkout --` vì file đã bẩn có sẵn; rollback = chép lại byte đã backup trong `/tmp/opencode/`. Mọi tên file plan dùng `2026-11-27-orchestration-review-panel.md`.

| File | Thay đổi | Khôi phục |
|---|---|---|
| `skills/multi-agent-orchestration/SKILL.md` | Phase 4, tier, §1 exception B, §4, receipt, checklist | copy backup pre-edit |
| `skills/multi-agent-orchestration/references/phase-execution.md` | Review mode | copy backup pre-edit |
| `skills/multi-agent-orchestration/references/runtime-adapters.md` | nhãn `Review mode + tie-break` | copy backup pre-edit |
| `skills/multi-agent-orchestration/references/skill-selection.md` | Pi → `subagent` only | copy backup pre-edit |
| `/root/.pi/agent/agents/debate-h1-systems.md` | Review mode (description + thân) | copy backup pre-edit |
| `/root/.pi/agent/agents/debate-h2-adversarial.md` | Review mode (description + thân) | copy backup pre-edit |
| `/root/.pi/agent/agents/debate-h3-pragmatism.md` | Review mode (description + thân) | copy backup pre-edit |
| `/root/.config/magpie/library/instructions.md` | luật read-only panel | copy backup + `magpie library instructions set <path>` |
| `docs/plans/2026-11-27-orchestration-review-panel.md` | file mới | xoá file nếu huỷ task |

## Out of Scope

- Không đổi model, group, routing, `thinking:`; không tạo role `se-review-*` hay group mới; không tự `magpie group auto on`.
- Không sửa `lead-contract.ts`, `plan-gate-core.mjs`, extension, hook, runtime config.
- Không dọn 17 file bẩn, không archive lesson, không commit; không áp panel cho read-only; không tự chốt tier repo khác.
- Không đụng `skills/debate/SKILL.md`; không đổi checker; không hứa tiết kiệm token chưa đo.

## Việc cần user quyết

- Chấp nhận D2: critical dùng 2 head + tie-break, standard 1 head + h2 khi đáng, concurrency theo exception B (có đo), hay muốn panel đầy mọi tier.
- Chấp nhận D5: luật mới là policy/prompt, không cưỡng chế máy phase này.
- Xác nhận nơi lưu receipt `## Tranh biện` bền (`PROGRESS.md` host repo) và xử lý escalate khi model thực trùng family planner.

## Dossier

- `skills/multi-agent-orchestration/SKILL.md:51` | `grep -n 'Parallel exception A' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | exception A hai head miễn đo
- `skills/multi-agent-orchestration/SKILL.md:53` | `grep -n 'Parallel exception B' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | exception B đo 4 GB / 35% / no CI
- `skills/multi-agent-orchestration/SKILL.md:90` | `grep -n 'Risk Tiers' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | tier do Lead chốt
- `skills/multi-agent-orchestration/SKILL.md:120` | `grep -n 'Phase 4:' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | Phase 4 một se-reviewer
- `skills/multi-agent-orchestration/SKILL.md:188` | `grep -n 'Two-Head Technical Debate' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | §4 two-head
- `skills/multi-agent-orchestration/SKILL.md:279` | `grep -n 'Self-Acceptance Checklist' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | checklist 23 mục
- `skills/multi-agent-orchestration/SKILL.md:297` | `grep -n 'magpie usage' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | effort reached the wire
- `skills/multi-agent-orchestration/references/phase-execution.md:52` | `grep -n 'Phase 4' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md` | diff-first F1..Fn
- `skills/multi-agent-orchestration/references/runtime-adapters.md:83` | `grep -n 'debate head 1' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/runtime-adapters.md` | debate role ids
- `skills/multi-agent-orchestration/references/runtime-adapters.md:85` | `grep -n 'tie-break only' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/runtime-adapters.md` | nhãn h3 cần sửa
- `skills/multi-agent-orchestration/references/skill-selection.md:18` | `grep -n 'OpenCode' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md` | Task vs subagent
- `skills/multi-agent-orchestration/references/skill-selection.md:34` | `grep -n 'Three heads' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/skill-selection.md` | three heads debate property
- `skills/debate/SKILL.md:101` | `grep -n 'kill' /home/dietpi/agent-skills-collection/skills/debate/SKILL.md` | Mode R red-team
- `root/.pi/agent/agents/debate-h1-systems.md:3` | `grep -n '^description:' /root/.pi/agent/agents/debate-h1-systems.md` | description một packet, chưa Review mode
- `root/.pi/agent/agents/debate-h2-adversarial.md:3` | `grep -n '^description:' /root/.pi/agent/agents/debate-h2-adversarial.md` | description adversarial
- `root/.pi/agent/agents/debate-h3-pragmatism.md:3` | `grep -n '^description:' /root/.pi/agent/agents/debate-h3-pragmatism.md` | description optional third
- `root/.pi/agent/agents/se-reviewer.md:35` | `grep -n 'F1' /root/.pi/agent/agents/se-reviewer.md` | severity disposition
- `root/.pi/agent/extensions/plan-gate-core.mjs:15` | `grep -n 'GATED_AGENT' /root/.pi/agent/extensions/plan-gate-core.mjs` | gate se-coder
- `root/.pi/agent/extensions/lead-contract.ts:44` | `grep -n 'write' /root/.pi/agent/extensions/lead-contract.ts` | cấm write Lead
- `root/.pi/agent/AGENTS.md:8` | `grep -n 'generated' /root/.pi/agent/AGENTS.md` | generated từ library
- `root/.config/magpie/library/instructions.md:23` | `grep -n 'reviewer' /root/.config/magpie/library/instructions.md` | vai chỉ-đọc
- `docs/plans/2026-11-24-orchestration-simplification.md:17` | `grep -n 'family' /home/dietpi/agent-skills-collection/docs/plans/2026-11-24-orchestration-simplification.md` | F7 blocker cũ
- `docs/plans/2026-11-27-orchestration-review-panel.md:1` | `ls -l /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md` | artifact tên mới

## Gate

Chạy lúc 2026-11-27T10:44:29Z (UTC) bởi writer, exit code 0. Raw stdout:

```text
PASS C1 "## Yêu cầu gốc" present at line 1, 2 non-empty line(s)
PASS C2 REQ1..REQ13 (13) each carry Delta + Verified by [AC..]
PASS C3 AC1..AC18 (18) each carry GIVEN/WHEN/THEN/Example
PASS C4 18 REQ->AC link(s); every AC is referenced
PASS C5 no modified/removed REQ lacks a Before: baseline
PASS C6 no placeholders inside 18 AC block(s)
PASS C7 16 numbered step(s) each carry a probe command
PASS C8 "## Assumptions", "## Không kiểm", "## Thẩm định plan" (empty), "## Gate" (PLAN-CHECK: OK) all present
PASS C9 "## Dossier" holds 23 row(s) of shape file:line | command | excerpt, first at line 420
PLAN-CHECK: OK (0 errors)
EXIT=0
```

> sha256sum file plan sau khi ghi do writer chụp và báo cáo kèm (hash tự tham chiếu không thể nhúng trong chính file); lệnh tái lập: `bash -c 'sha256sum /home/dietpi/agent-skills-collection/docs/plans/2026-11-27-orchestration-review-panel.md'`. Writer chạy thật lệnh `node /root/.pi/agent/scripts/check-plan.js` trên file này sau khi ghi; planner round 2 (readonly) không chạy được cổng. Nếu FAIL thì sửa C1..C9, không sửa checker.

## Không kiểm

- Plan gate `check-plan.js` không chạy được trong phiên planner (readonly-guard); writer đã chạy thật, kết quả ở `## Gate`.
- Chưa chạy `magpie group show` / `magpie usage` / `magpie library instructions --help` trong phiên planner; dùng gói bằng chứng Lead + dossier round 1, executor verify lúc launch.
- Chưa đo 3 phép đo exception B (RAM >= 4 GB, tool-wall <= 35%, không CI runner) và chưa mở khai báo tool `subagent` ⇒ blocker D5, không tự implement.
- Chưa đo chi phí inference của panel ⇒ không cam kết tiết kiệm token.
- Mọi lệnh trong `## Plan` là kỳ vọng, chưa phải kết quả đo; dossier đã spot-check bằng grep thật trong phiên planner.

## Thẩm định plan

