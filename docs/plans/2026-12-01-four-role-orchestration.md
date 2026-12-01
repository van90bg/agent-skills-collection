## Yêu cầu gốc

> Nếu rút gọn mô hình điều phối thành:
> - brainstormer
> - builder
> - reviewer
> - tester
>
> reviewer-n vẫn có nhiều reviewer, vẫn có debate
>
> OK tiến hành, nhưng repo vừa có thay đổi.
> B
> xoá chúng
> tạo hoặc đổi tên group magpie
> Làm tất cả, sau đo dà soát kỹ lưỡng, tổng thể
> Approach 2

Ngữ cảnh do Lead chốt ở Phase 0 (không phải lời user, để đối chiếu): **B** = đổi id thật (thêm agent file + magpie group mới, cập nhật AGENTS.md máy, ghi nhận hủy REQ3 plan 11-27 trong plan mới); **xoá chúng** = 8 id cũ `se-planner, se-plan-reviewer, se-coder, se-devops, se-documenter, se-tester, se-reviewer, scout` trên cả ba bề mặt (agent file, group, dòng trong AGENTS.md máy); **làm tất cả** = 5 repo/agent-memory ngoài cũng trong scope; **sau đó** = rà soát tổng thể ở L4; **Approach 2** = theo lớp, xoá cũ ở lớp cuối.

> Round 3 (theo quyết định user sau 2 vòng audit): Lead áp thẳng 6 PA1 (PA1-9..14) + PA2-3 của verdict ROUND 2 vào plan; `se-plan-reviewer` re-check trọng hẹp đúng các mục đó trước khi trình duyệt.

## Findings & Scope

| Hiện trạng (neo) | Giá trị đo được | Lệnh sinh số |
|---|---|---|
| `git rev-parse HEAD` | `d04590a6d46b92b39d0d5da3cf4bea613c59bf6a` | `git rev-parse HEAD` |
| `git branch --show-current` | `master`; working tree sạch | `git branch --show-current` · `git status --short` |
| Hợp đồng cổng | repo này không có `package.json`/`scripts/check-plan.js` ⇒ machine schema; script máy exit 0/1/2 | `cat /home/dietpi/agent-skills-collection/package.json` · `read /root/.pi/agent/scripts/check-plan.js` |
| `magpie group set --help` (2026-12-01 03:0xZ) | cờ `id` tồn tại, nguyên văn: `id (what agents pick it as: id=gpt-6-astra drops auto-; the groups it is in follow; an agent set to the old id needs setting again)` | `/root/.local/bin/magpie group set --help` |
| `magpie group restore` | help: `bring back a group magpie found that you removed` ⇒ chỉ hồi group do magpie tự phát hiện, KHÔNG hồi group USER đã `rm` | `/root/.local/bin/magpie group --help` |
| `/root/.config/magpie/providers.json:4419` | `"id": "se-planner"` — group USER nằm trong file này; có tiền lệ `providers.json.bak-before-role-groups` | `grep -n '"se-planner"' /root/.config/magpie/providers.json` |
| `/root/.pi/agent/models.json:11,52,72,98` | 17 match; `modelOverrides` `"group/se-coder"` ở :11; `"id": "group/se-planner"` :52, `group/se-plan-reviewer` :72, `group/se-coder` :98 | `grep -nE '"group/se-coder"\|"id": "group/se-(planner\|plan-reviewer\|coder)"' /root/.pi/agent/models.json` |
| `/root/.pi/agent/extensions/readonly-guard-core.mjs:10` | `READONLY_MATCH = /se-planner\|se-plan-reviewer\|se-reviewer\|scout\|reviewer-\d\|debate-/i`; `roleOf` :43-47 map `reviewer-\d` → `se-reviewer`; :437 `if (role !== "se-plan-reviewer") return deny(...)` | `sed -n '10p;43,47p;437p' /root/.pi/agent/extensions/readonly-guard-core.mjs` |
| 7 file extension máy sống | `readonly-guard-core.mjs` · `readonly-guard.ts` · `plan-gate-core.mjs` · `lead-contract.ts` · `delegation-core.test.mjs` · `plan-gate-core.test.mjs` · `readonly-guard-core.test.mjs`; lệnh test lấy từ header: `node --test <file>` | `ls -la /root/.pi/agent/extensions/` · `grep -n 'node --test' /root/.pi/agent/extensions/*.test.mjs` |
| `skills/multi-agent-orchestration/scripts/audit-pins.sh:140-141` | đọc `~/.config/magpie/audit-pins.exceptions` RỒI file kho; file máy hiện chỉ 1 dòng `group/se-devops freepi/deepseek-v4-flash -> deepseek` (:11); mã thoát thật là **exit 1** (`:390 sys.exit(1)`), KHÔNG có exit 2 | `grep -n 'sys.exit(1)\|audit-pins.exceptions' skills/multi-agent-orchestration/scripts/audit-pins.sh` · `grep -n 'freepi/deepseek-v4-flash' /root/.config/magpie/audit-pins.exceptions` |
| `/home/dietpi/agent-memory/check-lessons.mjs:34,58-62,84,99` | kiểm 5 trường của mục `L-G-NN`, khối `Lệnh tái lập:`, đường dẫn `repo:<tên>` dưới `$HOME`, con trỏ `LESSONS-ARCHIVE.md#id`; **KHÔNG** kiểm neo tới `~/.pi/agent/agents/*.md`; exit 2 thiếu LESSONS.md · exit 1 có finding · exit 0 sạch | `grep -n 'process.exit\|MAX_ITEMS\|repo:' /home/dietpi/agent-memory/check-lessons.mjs` |
| `skills/multi-agent-orchestration/SKILL.md:106` | `Phase 1: Survey & Plan (se-planner)` — pipeline 5 pha còn mang id cũ | `grep -n "Phase 1: Survey" skills/multi-agent-orchestration/SKILL.md` |
| `skills/multi-agent-orchestration/scripts/audit-pins.exceptions:11` | `group/se-coder autoclaw/zai_auto -> deepseek` (pin cần đổi thành builder); `:12` `group/se-devops autoclaw/zai_auto -> deepseek` | `sed -n '11p;12p' skills/multi-agent-orchestration/scripts/audit-pins.exceptions` |
| `skills/magpie-ops/tests/test_pi_only_orchestration.py:84` | fixture `model="magpie/group/se-coder"` | `sed -n '84p' skills/magpie-ops/tests/test_pi_only_orchestration.py` |
| `docs/plans/2026-11-27-orchestration-review-panel.md:98` | `REQ3: Debate heads MUST support a second Review mode without new role ids` — bị thay thế bởi plan này | `sed -n '98p' docs/plans/2026-11-27-orchestration-review-panel.md` |
| `/root/.config/magpie/library/instructions.md:23` | dòng `Vai:` liệt kê scout/se-planner/se-plan-reviewer/se-reviewer/se-tester — nguồn của `~/.pi/agent/AGENTS.md` (khối `magpie:begin`) | `sed -n '23p' /root/.config/magpie/library/instructions.md` |
| `/root/.pi/agent/agents/se-coder.md:5` | `model: magpie/group/se-coder` | `sed -n '5p' /root/.pi/agent/agents/se-coder.md` |
| `/home/dietpi/soc-portal-gas/AGENTS.md:171` | §2.20 liệt kê `se-planner`, `se-plan-reviewer`, `se-reviewer`, `scout` là chỉ-đọc | `sed -n '171p' /home/dietpi/soc-portal-gas/AGENTS.md` |
| `/home/dietpi/soc-portal-gas/tests/readonly-guard.test.js:27` | `const PLANNER = "magpie/group/se-planner";` | `sed -n '27p' /home/dietpi/soc-portal-gas/tests/readonly-guard.test.js` |
| `/home/dietpi/soc-portal-gas/tests/plan-gate.test.js:26` | `const CODER = "se-coder";` | `sed -n '26p' /home/dietpi/soc-portal-gas/tests/plan-gate.test.js` |
| `/home/dietpi/soc-portal-gas/tests/pipeline-graph.test.js:52` | `role: "se-coder",` | `sed -n '52p' /home/dietpi/soc-portal-gas/tests/pipeline-graph.test.js` |
| `/home/dietpi/machine-setup/docs/enforcement-matrix.md:12` | T2 `deny` Lead đổi group `se-planner` | `sed -n '12p' /home/dietpi/machine-setup/docs/enforcement-matrix.md` |
| `/home/dietpi/machine-setup/docs/ai/context-compaction.md:52` | vòng lặp `for g in se-coder ... se-planner` | `sed -n '52p' /home/dietpi/machine-setup/docs/ai/context-compaction.md` |
| `/home/dietpi/agent-memory/LESSONS.md:146` | chỉ là tên kênh `<runId>-se-planner-0/replies`, không phải neo tới agent file | `grep -n "\.pi/agent/agents/" /home/dietpi/agent-memory/LESSONS.md` ⇒ 0 match |

Số đo role-id ngoài archive (Lead Phase 0, lệnh sinh `grep -rE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' skills/`): SKILL.md 24 · runtime-adapters.md 20 · phase-execution.md 10 · progress-and-recovery.md 7 · phase-0-design.md 2 · skill-selection.md 1 · audit-pins.sh 1 · audit-pins.exceptions 2 · test_pi_only_orchestration.py 4 · magpie-ops/SKILL.md 1 · probe-groups.sh 1 · deepseek-buff/SKILL.md 1; `brainstormer` 0, `builder` 1 (cần đọc ngữ cảnh trước khi sửa). Planner không đo lại các số này.

Máy: 4 core/15 GB (`nproc` · `free -h`), magpie chỉ có tại `/root/.local/bin/magpie` (KHÔNG có trong PATH — mọi lệnh magpie dùng đường dẫn đủ). Không có `magpie group rename` — đổi id = `magpie group set <id> id=<mới>` theo cờ đã chứng minh ở bảng trên. Trạng thái group lấy từ bảng Phase 0 (`magpie groups` 03:1xZ 2026-12-01), không đo lại.

Mục tiêu: 4 vai `brainstormer` (read-only) · `builder` (một writer/cwd, một issue/commit) · `reviewer-1..3` (read-only tuyệt đối + debate + nhận audit plan) · `tester` (chỉ bằng chứng thô). Giữ nguyên model/family, effort, routing, stays của mọi group được giữ; xoá **8 id** cũ (user viết "9 vai" nhưng chỉ liệt kê 8 tên; không có vai thứ 9 trong dữ liệu Phase 0) ở lớp cuối sau backup; cổng đóng từng lớp.

Out of Scope: `docs/plans/*` (kể cả plan 11-27, chỉ ghi nhận ở plan mới) · `archive/` · `actions-runner/_work/**` · `reports/pi-only-removal/**` · `*.bak-*` · `LESSONS-ARCHIVE.md` · model/family của `reviewer-1..3`, `lead-coordinator`, `free-pool`, `group/new`, `auto-deepseek-v4x` · alias/fallback cho id cũ · extensions repo `soc-portal-gas` (bản repo là fixture, bản máy là bản chạy thật — cả hai đều sửa nhưng không trộn).

### Quyết định D1–D9

- **D1** Chọn Approach B: đổi id thật (thêm agent file + magpie group mới, cập nhật AGENTS.md máy, hủy REQ3 plan 11-27). Vì sao: user chọn B. Phương án bị loại: giữ id cũ kèm alias vì vi phạm "xoá chúng".
- **D2** Approach 2: sửa theo lớp, xoá cũ ở lớp cuối. Vì sao: mỗi lớp có cổng riêng, dừng được trước khi phá hủy. Phương án bị loại: xoá cũ trước rồi tạo mới vì không rollback được giữa chừng.
- **D3** Mọi lệnh `magpie group set/rm/restore` và `magpie library …` cần user duyệt nguyên văn; Lead không tự đổi group `brainstormer/builder/tester`. Vì sao: tier critical strict. Phương án bị loại: Lead tự chạy rồi báo cáo sau vì mất khả năng đảo.
- **D4** `reviewer-1..3` được quyền ghi DUY NHẤT khối `## Thẩm định plan`. Vì sao: Phase 1.5 cần verdict sau khi xoá `se-plan-reviewer`. Phương án bị loại: giữ `se-plan-reviewer` làm reviewer chấm vì nằm trong danh sách xoá.
- **D5** Scope gồm 5 bề mặt: máy · `agent-skills-collection` · `soc-portal-gas` · `machine-setup` · `agent-memory`. Vì sao: user chọn "Làm tất cả". Phương án bị loại: chỉ sửa repo này vì id cũ còn sống ở 4 nơi.
- **D6** Reviewer mặc định vòng cuối là `reviewer-2` + `reviewer-3`. Vì sao: `reviewer-1` khai hy4 trùng `brainstormer`. Phương án bị loại: dùng `reviewer-1` ngay vì không chứng minh khác family.
- **D7** Giữ mọi `*.bak-*`; danh sách xoá chỉ 8 file id cũ + 5 group. Vì sao: backup là đường lui. Phương án bị loại: dọn cả backup vì mất rollback.
- **D8** Mở rộng scope tới `/root/.pi/agent/models.json` và 7 file extension máy. Vì sao: `models.json` là catalogue mà `audit-pins.sh` đọc; guard máy (`readonly-guard-core.mjs:10,43-47,437`) là tầng chặn tool_call thật — không sửa thì `tester` gọi `write` được phép và reviewer không ghi được verdict. Phương án bị loại: khai hai file này out-of-scope vì chứng minh được guard vẫn chặn sau đổi id là không có.
- **D9** Backup group = `providers.json` + snapshot `magpie group show` cho cả 8 group + sha256; rollback = `magpie group add` lại từ snapshot. Vì sao: `magpie group restore` chỉ hồi group "magpie found", không hồi group USER. Phương án bị loại: dùng `magpie group restore` làm rollback duy nhất vì help nói rõ giới hạn.

### REQ1: Lead MUST thiết lập roster 4 vai mà không đổi model/family của các group được giữ

Delta: added
Verified by: [AC1] [AC2] [AC16]

#### AC1: Roster mới đúng 4 vai, kế thừa cấu hình
GIVEN bảng Phase 0 là nguồn cấu hình được chốt: brainstormer ← se-planner (hy4, 5 model, routing order, stays auto) · builder ← se-coder (deepseek, 5 model, effort auto, classifier zen-free-all/jev-1.13-free) · reviewer-1 mistral-large-4/hy4, reviewer-2 grok-4.7, reviewer-3 ernie-5.5 · tester ← se-tester (deepseek fast, stays session, member group/auto-deepseek-v4x + group/new).
WHEN Lead chạy `/root/.local/bin/magpie groups` và `/root/.local/bin/magpie group show` cho từng id mới sau L1.
THEN output liệt kê `brainstormer`, `builder`, `tester`, `reviewer-1`, `reviewer-2`, `reviewer-3` với members/levels/routing/effort/stays giữ nguyên như baseline; không có group nào bị đổi model.
Example: `/root/.local/bin/magpie group show reviewer-2` in member `grok-4.7` như trước khi đổi id.

#### AC2: Anti-goal — model/family của group bảo vệ không đổi
GIVEN 5 group `reviewer-1..3`, `lead-coordinator`, `free-pool`, `group/new`, `auto-deepseek-v4x` nằm ngoài phạm vi đổi model.
WHEN Lead so sánh output `/root/.local/bin/magpie group show <id>` chụp trước L1 và sau L4.
THEN khác biệt bằng 0 dòng ở các trường `models`, `routing`, `effort`, `stays`, `levels`; không có lệnh `/root/.local/bin/magpie group set` nào nhắm vào 5 group đó trong plan.
Example: `bash -c "diff /tmp/opencode/groups-before.txt /tmp/opencode/groups-after.txt"` chỉ khác ở 3 dòng id rename.

### REQ2: Lead MUST đổi id thật 3 group magpie và cập nhật pin audit trước khi xoá cũ

Delta: modified
Before: `se-planner` (hy4, 5 model, routing order, stays auto) · `se-coder` (deepseek, 5 model, effort auto, classifier zen-free-all/jev-1.13-free) · `se-tester` (deepseek fast, stays session, member group/auto-deepseek-v4x + group/new tại `magpie groups` 03:1xZ 2026-12-01).
Verified by: [AC3] [AC4] [AC5]

#### AC3: Rename bằng `group set`, có user duyệt và rollback
GIVEN `/root/.local/bin/magpie group set --help` chứng minh cờ `id` tồn tại, nguyên văn: `id (what agents pick it as: id=gpt-6-astra drops auto-; the groups it is in follow; an agent set to the old id needs setting again)`; agent đang set tới old id phải được set lại.
WHEN user duyệt nguyên văn 3 lệnh `/root/.local/bin/magpie group set se-planner id=brainstormer`, `/root/.local/bin/magpie group set se-coder id=builder`, `/root/.local/bin/magpie group set se-tester id=tester` rồi Lead chạy từng lệnh.
THEN 3 group mới tồn tại với cấu hình cũ; rollback tương ứng là `/root/.local/bin/magpie group set brainstormer id=se-planner`, `/root/.local/bin/magpie group set builder id=se-coder`, `/root/.local/bin/magpie group set tester id=se-tester` và được ghi ngay cạnh lệnh; probe `/root/.local/bin/magpie group show <id>` chạy trước và sau rename.
Example: `/root/.local/bin/magpie group show builder` in `effort auto` và classifier `jev-1.13-free`.

#### AC4: Pin của audit-pins theo id mới, đúng file đích
GIVEN file kho `skills/multi-agent-orchestration/scripts/audit-pins.exceptions:11` chứa `group/se-coder autoclaw/zai_auto -> deepseek`; file máy `/root/.config/magpie/audit-pins.exceptions:11` chỉ có `group/se-devops freepi/deepseek-v4-flash -> deepseek`; `audit-pins.sh:140-141` đọc file máy trước, file kho sau.
WHEN backup file máy, thêm dòng `group/builder autoclaw/zai_auto -> deepseek` vào file máy, sửa dòng 11 file kho thành `group/builder autoclaw/zai_auto -> deepseek`, giữ nguyên ý nghĩa pin cho member `autoclaw/zai_auto`, rồi chạy probe.
THEN `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe` exit 0; ca ĐỎ với dòng `group/se-coder` còn sót exit **1** (mã thoát thật đọc từ `:390 sys.exit(1)`, không có exit 2); dòng `se-devops` bị xoá khỏi cả hai file ở C4 khi group `se-devops` bị rm.
Example: `sed -n '11p' /root/.config/magpie/audit-pins.exceptions` in `group/builder autoclaw/zai_auto -> deepseek`.

#### AC5: Id cũ biến mất khỏi magpie sau L4
GIVEN 5 group cũ bị `/root/.local/bin/magpie group rm` ở L4: `se-plan-reviewer`, `se-devops`, `se-documenter`, `se-reviewer`, `scout`.
WHEN chạy `/root/.local/bin/magpie groups` và `/root/.local/bin/magpie visible` sau L4.
THEN 8 id cũ đều không còn dưới dạng group, alias hay fallback; `lead-coordinator`, `free-pool`, `group/new`, `auto-deepseek-v4x`, `reviewer-1..3` còn nguyên.
Example: `bash -c "/root/.local/bin/magpie groups | grep -E 'se-planner|se-coder|se-tester|scout'"` không in dòng nào.

### REQ3: builder MUST là writer duy nhất, brainstormer/tester read-only, reviewer-1..3 giữ debate và nhận audit plan

Delta: added
Verified by: [AC6] [AC7] [AC8] [AC22] [AC23]

#### AC6: Agent file mới đúng frontmatter và quyền ghi
GIVEN `~/.pi/agent/agents/` hiện có `se-planner.md`, `se-coder.md`, `se-devops.md`, `se-documenter.md`, `se-tester.md`, `se-plan-reviewer.md`, `reviewer-1.md`, `reviewer-2.md`, `reviewer-3.md` (ls 2026-12-01).
WHEN tạo `brainstormer.md` (từ `se-planner.md`), `builder.md` (gộp coder+devops+documenter), `tester.md` (từ `se-tester.md`) với frontmatter `name/description/advertise:true/tools/model: magpie/group/<id>/thinking`.
THEN brainstormer/tester/reviewer-1..3 có `tools: read, grep, find, ls, bash` (không có `edit`/`write`); builder có `edit, write`; `model` trỏ đúng id mới; thinker giữ nguyên giá trị cũ (brainstormer high, builder high, tester low, reviewer high).
Example: `grep -n '^model: magpie/group/' /root/.pi/agent/agents/brainstormer.md /root/.pi/agent/agents/builder.md /root/.pi/agent/agents/tester.md` in 3 dòng đúng id.

#### AC7: Quyền ghi duy nhất của reviewer là khối verdict plan
GIVEN reviewer-1..3 là read-only tuyệt đối; `se-plan-reviewer` cũ có ngoại lệ ghi khối `## Thẩm định plan` (AGENTS.md máy §3, `/root/.config/magpie/library/instructions.md:23`).
WHEN người viết thêm vào mỗi `reviewer-1.md`/`reviewer-2.md`/`reviewer-3.md` mục "Phase 1.5 plan audit" chép nội dung quy tắc từ `se-plan-reviewer.md`, kèm quyền ghi DUY NHẤT khối `## Thẩm định plan` của đúng file plan đang chấm.
THEN cả 3 file vẫn khai `tools: read, grep, find, ls, bash`; không có lệnh sửa file khác; rule debate §4 của SKILL.md giữ nguyên (nhiều reviewer, cùng packet, verdict một dòng); quyền này phải được thực thi ở tầng guard máy (AC23), không chỉ trong frontmatter.
Example: `grep -n 'Thẩm định plan\|^tools:' /root/.pi/agent/agents/reviewer-1.md` in cả quy tắc lẫn dòng tools không có write.

#### AC8: Tester không suy đoán gốc
GIVEN `se-tester.md` hiện có rule "không diagnose root causes, không propose fixes" và yêu cầu ma trận `AC1..ACn` với `probeStatus`.
WHEN đổi `name`/`model` thành `tester`/`magpie/group/tester`, giữ nguyên các rule trên.
THEN file tester mới vẫn chứa cụm `probeStatus: passed | failed | not-run` và cấm đoán gốc; không có từ `builder` trong vai trò chẩn đoán.
Example: `grep -c 'probeStatus' /root/.pi/agent/agents/tester.md` in số lớn hơn 0.

### REQ4: Lead MUST cập nhật policy repo này và AGENTS.md máy qua magpie library, có backup và read-back

Delta: modified
Before: `skills/multi-agent-orchestration/SKILL.md` phiên bản 2.6 (description, §1 exception B, §2 tier table + pipeline, §3, §4 roster, §4.9, §5 ownership, checklist #16-17, references) · 5 file `references/*.md` · `scripts/audit-pins.sh`, `audit-pins.exceptions`, `blast-radius.sh`, `progress-watchdog.sh` · `skills/magpie-ops/SKILL.md:169`, `scripts/probe-groups.sh:6`, `tests/test_pi_only_orchestration.py:84-86,229` · `skills/deepseek-buff/SKILL.md` (1 match) · `/root/.config/magpie/library/instructions.md:23` (36 dòng).
Verified by: [AC9] [AC10] [AC11] [AC25]

#### AC9: Policy 3.0 phảnánh đúng 4 vai
GIVEN count id cũ ngoài archive là 24+20+10+7+2+1+1+2+4+1+1+1 = 74 match trên 12 file (số đo Phase 0 với lệnh `grep -rE ... skills/`).
WHEN sửa các file đã liệt kê ở Before: description, §1 exception B, §2 tier table/pipeline, §3, §4 roster, §4.9, §5 ownership, checklist #16-17, references, 5 file references, 4 script, magpie-ops, deepseek-buff, README/SKILLS nếu có mô tả vai.
THEN `grep -rE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' skills/ README.md SKILLS.md` không in dòng nào trừ fixtures chưa đổi (phải đổi cùng commit); số match mới của `brainstormer`/`builder`/`tester` khớp danh sách mục đích.
Example: `grep -n 'Phase 1:' skills/multi-agent-orchestration/SKILL.md` in `Phase 1: Survey & Plan (brainstormer)`.

#### AC10: Test magpie-ops xanh và có ca ĐỎ thật
GIVEN fixture `test_pi_only_orchestration.py:84-86` dùng `magpie/group/se-coder`, `ids=("group/se-coder",)`, `group_id="se-coder"` và `:229` mong `FAIL pi agent 'se-coder': no routing group group/ghost`.
WHEN đổi fixture thành `magpie/group/builder`, `ids=("group/builder",)`, `group_id="builder"`, expectation thành `FAIL pi agent 'builder': no routing group group/ghost`, rồi chạy unittest.
THEN `python3 -m unittest discover -s skills/magpie-ops/tests -v` exit 0; ca ĐỎ chạy riêng với fixture cũ (`group_id="se-coder"`) phải exit 1 — nếu không có ca ĐỎ thì gate chưa được kiểm.
Example: `python3 -m unittest skills.magpie-ops.tests.test_pi_only_orchestration.TestPiOnlyOrchestration.test_missing_routing_group` trên fixture cũ in `AssertionError` (exit 1).

#### AC11: AGENTS.md máy đi qua library, có backup và read-back
GIVEN `/root/.pi/agent/AGENTS.md` mang khối `magpie:begin/end` do library ghi; nguồn là `/root/.config/magpie/library/instructions.md` 36 dòng; mọi lệnh library CẦN USER DUYỆT nguyên văn.
WHEN backup `cp /root/.config/magpie/library/instructions.md /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z`, ghi `sha256sum`, soạn file `/tmp/opencode/instructions-4role.md` trước, rồi chạy `/root/.local/bin/magpie library instructions set /tmp/opencode/instructions-4role.md` và `/root/.local/bin/magpie library sync`.
THEN read-back `/root/.local/bin/magpie library instructions` và `sed -n '23p' /root/.pi/agent/AGENTS.md` đều in roster 4 vai; file backup tồn tại; không sửa tay khối `magpie:begin/end`; `grep -cE '<regex id cũ>' /root/.pi/agent/AGENTS.md` bằng 0.
Example: `bash -c "/root/.local/bin/magpie library instructions | grep -n 'brainstormer\|builder\|tester'"` in ít nhất 3 dòng.

### REQ5: Lead MUST cập nhật 3 repo L3 bằng cổng riêng của từng repo

Delta: modified
Before: `soc-portal-gas`: `AGENTS.md:121,171-173`, `PROGRESS.md`, `docs/VERIFICATION.md`, `docs/AGENT-EVAL.md`, `.flowly/project.json`, `tests/readonly-guard.test.js:27-33`, `tests/plan-gate.test.js:26`, `tests/pipeline-graph.test.js:52`, `tests/lead-orchestration-policy.test.js`; 54 file `docs/plans` + `docs/audit/*` + `docs/hooks/*.patch` là lịch sử. `machine-setup` (không có `AGENTS.md` — `ls /home/dietpi/machine-setup`): `README.md:64`, `docs/organization.md:49,51,68,74`, `docs/enforcement-matrix.md:12`, `docs/pending-approval.md:138`, `docs/ai/context-compaction.md:52,65,103,106,109,151-153`; 2 file docs/plans lịch sử. `agent-memory`: `AGENTS.global.md` living, `LESSONS.md:146`.
Verified by: [AC12] [AC13] [AC14]

#### AC12: soc-portal-gas xanh sau khi đổi id trong hook test
GIVEN `tests/readonly-guard.test.js` khai `PLANNER/REVIEWER/CODE_REVIEWER/SCOUT/TESTER/CODER` bằng group id cũ, `tests/plan-gate.test.js:26` `CODER = "se-coder"`, `tests/pipeline-graph.test.js:52` `role: "se-coder"`.
WHEN đổi constant thành `magpie/group/brainstormer`, `magpie/group/reviewer-1..3`, `magpie/group/tester`, `magpie/group/builder` và `CODER = "builder"`, `role: "builder"`, giữ nguyên 4 bộ test SKIP trung thực khi thiếu core ngoài git; chạy `npm test`, `npm run verify` và `npm run stats` từ thư mục repo.
THEN ba lệnh exit 0; `npm run stats` sau đổi khớp baseline chụp ở C0 (`diff` bằng 0); `git diff --check` sạch CRLF/no-BOM; fixture ĐỎ với id cũ vẫn chứng minh guard chặn write của brainstormer.
Example: `cd /home/dietpi/soc-portal-gas && npm test` exit 0.

#### AC13: machine-setup và agent-memory không còn id cũ trên tài liệu sống
GIVEN repo machine-setup có `scripts/edge-backup.sh` duy nhất, không có package.json/AGENTS.md/test suite ⇒ cổng của repo là probe `= 0` + `git diff --check` + đối chiếu từng dòng đã sửa; `agent-memory` có `node /home/dietpi/agent-memory/check-lessons.mjs`. Nguồn script này kiểm 5 trường của mục `L-G-NN`, khối `Lệnh tái lập:`, đường dẫn `repo:<tên>` tồn tại dưới `$HOME` và con trỏ `LESSONS-ARCHIVE.md#id`; exit 2 khi thiếu file, exit 1 khi có finding, exit 0 khi sạch.
WHEN sửa 5 file sống của machine-setup (đổi ví dụ lệnh, bảng T2, vòng lặp group, defaultModel) và rà `AGENTS.global.md` của agent-memory; chạy check-lessons trước và sau.
THEN 6 probe `= 0` (PA0-4) đều exit 0; `check-lessons.mjs` exit 0 trước và sau — đây chỉ chứng minh cấu trúc sổ bài học còn hợp lệ, script KHÔNG kiểm neo tới `~/.pi/agent/agents/*.md`; bài học cũ được giữ, neo `repo:<tên>` (nếu hỏng) được cập nhật sang đường dẫn có thật mà không xoá bài.
Example: `cd /home/dietpi/machine-setup && git diff --check` exit 0.

#### AC14: Không đụng lịch sử, CI checkout, ảnh bằng chứng
GIVEN anti-goal cấm sửa `docs/plans/*`, `archive/`, `actions-runner/_work/**`, `reports/pi-only-removal/**`, `*.bak-*`, `LESSONS-ARCHIVE.md`.
WHEN sau L3 chạy `git status --short` trong 3 repo và so với baseline HEAD.
THEN diff chỉ chứa các file sống đã liệt kê; 0 file nằm trong danh sách cấm; `*.bak-*` vẫn còn nguyên trên đĩa.
Example: `cd /home/dietpi/soc-portal-gas && git status --short docs/plans archive actions-runner/_work reports` không in dòng nào.

### REQ6: Lead MUST xoá 8 id cũ ở L4 sau backup, có khôi phục

Delta: removed
Before: 8 agent file `se-planner.md`, `se-plan-reviewer.md`, `se-coder.md`, `se-devops.md`, `se-documenter.md`, `se-tester.md`, `se-reviewer.md`, `scout.md` cộng 5 group (`se-plan-reviewer` GLM/6 model, `se-devops`, `se-documenter`, `se-reviewer`, `scout`); trên đĩa còn các `*.bak-*` không được xoá (`ls ~/.pi/agent/agents`).
Verified by: [AC5] [AC15] [AC26]

#### AC15: Backup + filter + restore trước khi xoá
GIVEN lệnh phá hủy phải nêu tiêu chí lọc, bản sao lưu và cách khôi phục ngay trong bước; mọi lệnh CẦN USER DUYỆT; `/root/.local/bin/magpie group --help` nói `restore` chỉ "bring back a group magpie found that you removed".
WHEN sao chép đúng 8 agent file id cũ vào `/home/dietpi/agent-memory/backups/agents-pre-4role-20261201T031800Z/`, ghi `sha256sum`, chạy `/root/.local/bin/magpie group rm se-plan-reviewer se-devops se-documenter se-reviewer scout`, rồi `rm` đúng 8 file (không đụng `*.bak-*`).
THEN `/root/.local/bin/magpie groups` không còn 5 group; `ls /root/.pi/agent/agents` không còn 8 file; restore = `/root/.local/bin/magpie group add <id>` dựng lại từ snapshot cộng `group set` các trường, rồi copy ngược 8 file từ backup đối chiếu sha256 (xem AC26); `magpie group restore` KHÔNG được dùng làm rollback duy nhất; không có file backup nào bị xoá.
Example: `bash -c "test -f /home/dietpi/agent-memory/backups/agents-pre-4role-20261201T031800Z/se-coder.md"` exit 0.

### REQ7: tester MUST chạy lại toàn bộ cổng và reviewer roster MUST rà 5 chiều đồng nhất

Delta: added
Verified by: [AC16] [AC17] [AC18]

#### AC16: Roster review ≥2 reviewer khác family với writer/planner
GIVEN builder=deepseek, brainstormer=hy4; reviewer-1 khai mistral-large-4/hy4, reviewer-2 grok-4.7, reviewer-3 ernie-5.5 (Phase 0).
WHEN Lead cho phép user/sở hữu reviewer gọi 3 lệnh `magpie group set` cho brainstormer/builder/tester theo A1/D3; Lead chọn mặc định reviewer-2 + reviewer-3 cho vòng rà soát cuối; reviewer-1 chỉ dùng sau khi `/root/.local/bin/magpie group show reviewer-1` xác nhận served model khác family trong phiên chạy.
THEN ít nhất 2 reviewer được giao task, cùng một packet verbatim, ít nhất một khác family với deepseek và một khác family với hy4; debate §4 giữ nguyên; AC-fidelity duty được gán rõ cho một reviewer.
Example: `/root/.local/bin/magpie group show reviewer-3` in `ernie-5.5`.

#### AC17: Mười cổng L1-L3 xanh, grep id cũ = 0 trên 6 bề mặt
GIVEN bảng Verify liệt kê từng cổng với expectation exit 0 và 6 probe `= 0` với danh sách file sống tường minh, loại trừ tường minh `docs/plans`, `archive/`, `actions-runner/_work`, `reports/`, `*.bak-*`, `LESSONS-ARCHIVE.md`.
WHEN tester chạy lại từng lệnh một, không skip, không suy luận; chạy 6 probe `test "$(grep -rlE '<regex>' <danh sách file sống> | wc -l)" = 0` cho repo này · `soc-portal-gas` · `machine-setup` · `agent-memory` · AGENTS.md máy + library instructions · `models.json` + 7 file extension.
THEN mọi lệnh exit 0; mỗi probe trả 0 match; findings có đủ 4 phần (lệnh · exit · stdout nguyên văn · file:line).
Example: `bash -c "test \"\$(grep -rlE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' skills/ README.md SKILLS.md | wc -l)\" = 0"` exit 0.

#### AC18: Rà nhất quán 5 chiều
GIVEN 5 bề mặt: policy text ↔ agent file ↔ magpie group ↔ AGENTS.md machines ↔ repo L3, cộng chiều thứ 6 là catalogue `models.json` + guard máy.
WHEN reviewer đối chiếu từng cặp sau L4.
THEN không có cặp nào lệch id; mọi id mới xuất hiện đúng ở cả 6 chiều; mọi id cũ vắng ở cả 6 chiều; verdict ghi vào `## Thẩm định plan` của plan này bởi `reviewer-[123]` được phép ghi theo AC23.
Example: `grep -c '^model: magpie/group/builder' /root/.pi/agent/agents/builder.md` in `1`.

### REQ8: Lead MUST ghi nhận REQ3 của plan 11-27 bị thay thế mà không sửa file cũ

Delta: added
Verified by: [AC19]

#### AC19: Supersession được ghi trong plan mới
GIVEN `docs/plans/2026-11-27-orchestration-review-panel.md:98` là REQ3 "without new role ids".
WHEN ghi vào plan này một dòng nêu REQ3 bị thay thế bởi plan 2026-12-01-four-role-orchestration (đổi id thật).
THEN file plan 11-27 giữ nguyên byte; `git status --short docs/plans/2026-11-27-orchestration-review-panel.md` không in dòng nào; plan mới chứa cụm `REQ3 bị thay thế`.
Example: `grep -n 'REQ3 bị thay thế' docs/plans/2026-12-01-four-role-orchestration.md` in ít nhất 1 dòng.

### REQ9: Lead MUST xin user duyệt nguyên văn mọi lệnh magpie group/library trước khi chạy

Delta: added
Verified by: [AC20]

#### AC20: Mọi bước mutating magpie có nhãn duyệt và rollback
GIVEN tier critical strict: Phase 1 → Phase 1.5 audit khác family → user duyệt → mới được mutation; `skip`/`PLAN_GATE_FORCE=1` không miễn trừ.
WHEN người thực thi đối chiếu từng bước `/root/.local/bin/magpie group set/rm/add` và `/root/.local/bin/magpie library …` trong `## Plan`.
THEN 100% lệnh đó mang nhãn `CẦN USER DUYỆT` kèm lệnh rollback tương ứng; không lệnh nào được chạy trước khi có cụm duyệt nguyên văn của user; Lead chỉ chạy đúng 3 lệnh `group set … id=` ở C1a sau khi có cụm duyệt đó, và ngoài 3 lệnh đó cùng `reviewer-1..3` (§4.9) Lead không đổi group nào khác (A1/D3 — PA1-14).
Example: `grep -c 'CẦN USER DUYỆT' docs/plans/2026-12-01-four-role-orchestration.md` in số bằng số lệnh magpie mutating.

### REQ10: Lead MUST cập nhật catalogue models.json và guard máy, kèm ca ĐỎ, để id mới có model và quyền đúng

Delta: added
Verified by: [AC21] [AC22] [AC23] [AC24] [AC25]

#### AC21: models.json là catalogue hợp lệ, không còn id cũ
GIVEN `/root/.pi/agent/models.json` có 17 match id cũ, trong đó `modelOverrides` `"group/se-coder"` ở :11 và entries `"id": "group/se-planner"` :52, `group/se-plan-reviewer` :72, `group/se-coder` :98; `audit-pins.sh` đọc file này để quyết định "model is listed in models.json".
WHEN backup file (kèm sha256), đổi mọi id cũ sang id mới giữ nguyên cấu trúc JSON và giá trị model/family, rồi parse lại bằng Node.
THEN `node -e "JSON.parse(require('fs').readFileSync('/root/.pi/agent/models.json','utf8')); console.log('OK')"` in `OK` exit 0; grep id cũ trong file bằng 0; `audit-pins.sh --probe` không còn FAIL "not listed in models.json".
Example: `grep -c 'group/se-coder' /root/.pi/agent/models.json` in `0`.

#### AC22: Guard máy nhận brainstormer/tester là vai chỉ-đọc, có ca ĐỎ
GIVEN `/root/.pi/agent/extensions/readonly-guard-core.mjs:10` `READONLY_MATCH = /se-planner|se-plan-reviewer|se-reviewer|scout|reviewer-\d|debate-/i` và `roleOf` :43-47 không nhận `brainstormer`/`tester`; nhánh :425 trả "không xác định được vai chỉ-đọc ⇒ allow".
WHEN backup 7 file extension + sha256, sửa `READONLY_MATCH` thành có `brainstormer|tester|reviewer-[123]`, cập nhật `roleOf` :43-47 map id mới, cập nhật fixture 3 file test sang id mới, thêm ca ĐỎ `tester` gọi tool `write` phải deny; đổi `plan-gate-core.mjs:17` `GATED_AGENT` sang `builder`, đổi tên vai ở `lead-contract.ts:39,45,64,226,271,299,327`, thêm ca ĐỎ `plan-gate-core.test.mjs` `agent: "builder"` + plan chưa duyệt ⇒ deny (PA1-11).
THEN `node --test /root/.pi/agent/extensions/readonly-guard-core.test.mjs` · `node --test /root/.pi/agent/extensions/plan-gate-core.test.mjs` · `node --test /root/.pi/agent/extensions/delegation-core.test.mjs` đều exit 0; ca ĐỎ chạy riêng exit 1; không đụng `*.bak-*`.
Example: `node --test /root/.pi/agent/extensions/readonly-guard-core.test.mjs` exit 0.

#### AC23: reviewer-[123] ghi đúng khối `## Thẩm định plan`, mọi ghi khác vẫn deny
GIVEN `/root/.pi/agent/extensions/readonly-guard-core.mjs:437` `if (role !== "se-plan-reviewer") return deny(...)`; `reviewer-1..3` bị `roleOf` map sang `se-reviewer` nên `edit`/`write` bị chặn ở tầng tool_call, không sửa được bằng frontmatter.
WHEN sửa :437 để cho phép role `reviewer-[123]` (kể cả khi map sang `se-reviewer`) ghi đúng khối `## Thẩm định plan` của file plan đang chấm, vẫn chặn mọi path/file khác và vẫn chặn `edit` đè nội dung cũ.
THEN reviewer-1/2/3 nối được verdict; `tester` và `brainstormer` gọi `write` vẫn deny; ca ĐỎ "reviewer-1 ghi file ngoài khối" exit 1; không mở quyền cho id cũ đã xoá.
Example: `grep -n 'reviewer-\[123\]' /root/.pi/agent/extensions/readonly-guard-core.mjs` in ít nhất 1 dòng.

#### AC24: 3 file test extension chạy bằng lệnh thật từ header
GIVEN header `readonly-guard-core.test.mjs:2`, `plan-gate-core.test.mjs:2`, `delegation-core.test.mjs:2` đều ghi `// Chạy: node --test <đường dẫn tuyệt đối>`; `soc-portal-gas` có bản guard riêng nên test của repo đó KHÔNG thay thế được bản máy.
WHEN chạy lần lượt 3 lệnh `node --test` trên bản máy sau khi sửa guard và fixture.
THEN cả 3 exit 0, số test không giảm so với baseline chụp ở C0; mỗi bộ có ít nhất một ca ĐỎ được chạy riêng exit 1.
Example: `node --test /root/.pi/agent/extensions/plan-gate-core.test.mjs` exit 0.

#### AC25: File exceptions đích là file máy, đồng bộ file kho, exit code đúng
GIVEN `audit-pins.sh:140-141` đọc `~/.config/magpie/audit-pins.exceptions` trước rồi `audit-pins.exceptions` trong kho; file máy chỉ có `group/se-devops freepi/deepseek-v4-flash -> deepseek`; `:390` là `sys.exit(1)`.
WHEN backup file máy, ghi pin `group/builder autoclaw/zai_auto -> deepseek` vào file máy và bản kho, xoá dòng `se-devops` ở C4, rồi chạy `--probe` trước (ĐỎ) và sau (XANH).
THEN ca ĐỎ exit 1, ca XANH exit 0; plan KHÔNG ghi "exit 2" ở bất kỳ chỗ nào.
Example: `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe` exit 0.

### REQ6b: Lead MUST backup cấu hình group trước khi rm vì restore không hồi group USER

Delta: added
Verified by: [AC26]

#### AC26: Snapshot 8 group + providers.json + sha256, rollback bằng group add
GIVEN `/root/.local/bin/magpie group --help` chỉ hồi "a group magpie found that you removed"; group USER nằm trong `/root/.config/magpie/providers.json:4419` (`"id": "se-planner"`) và có tiền lệ `providers.json.bak-before-role-groups`.
WHEN ở C0 chụp `/root/.local/bin/magpie group show <id>` cho cả 8 group vào `/tmp/opencode/groups-before.txt`, copy sang `/home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt`, `providers.json` `cp -p` tại chỗ thành `/root/.config/magpie/providers.json.bak-4role-20261201T031800Z` (600 root, không vào `agent-memory/` — PA1-9), ghi `sha256sum` cho cả snapshot và providers.json; ở C4 backup lại ngay trước `rm`.
THEN `bash -c "test -s /home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt"` exit 0; rollback = `/root/.local/bin/magpie group add <id>` từng group dựng members/levels/routing/effort/stays/models theo snapshot, rồi `magpie group set` nếu trường chưa khớp; trường hợp cần khôi phục nguyên trạng providers.json thì `cp -p /root/.config/magpie/providers.json.bak-4role-20261201T031800Z /root/.config/magpie/providers.json` sau khi user duyệt; probe `bash -c "test -s /root/.config/magpie/providers.json.bak-4role-20261201T031800Z"` exit 0.
Example: `bash -c "test -s /tmp/opencode/groups-before.txt"` exit 0.

## Assumptions

- A1: Lead KHÔNG tự đổi group `brainstormer/builder/tester`; 3 lệnh `magpie group set` cho các id đó chỉ chạy sau khi user duyệt nguyên văn (D3). Mọi lệnh `magpie group set/rm/add` và `magpie library …` đều cần duyệt. Nếu Lead muốn tự thi hành, phải xin đổi assumption này trước.
- A2: reviewer-1..3 được phép ghi DUY NHẤT khối `## Thẩm định plan` của file plan đang chấm, và quyền đó phải có trong guard máy `:437` (D4/AC23); mọi ghi khác vẫn bị chặn. Đây là mở rộng duy nhất của quyền read-only.
- A3: `machine-setup` không có `AGENTS.md` và không có test suite (đã `ls`; `scripts/edge-backup.sh` là script duy nhất); cổng của repo là 6 probe `= 0` + `git diff --check` + đối chiếu từng dòng, không có `npm test`.
- A4: "5 repo/agent-memory ngoài cũng trong scope" được hiểu là 5 bề mặt: magpie/máy · `agent-skills-collection` · `soc-portal-gas` · `machine-setup` · `agent-memory`.
- A5: Reviewer mặc định cho vòng cuối là reviewer-2 + reviewer-3; reviewer-1 chỉ tham gia sau khi kiểm served family tại phiên chạy (vì khai có hy4 trùng brainstormer).
- A6: `*.bak-*` hiện có trong `~/.pi/agent/agents/` và `~/.pi/agent/extensions/` được giữ lại; danh sách xoá chỉ gồm 8 file id cũ và 5 group.
- A7: Khối `## Gate` dưới đây mang dòng bắt buộc của schema; người ghi file phải chạy cổng thật một lần và thay toàn bộ khối bằng stdout nguyên văn trước khi trình reviewer.
- A8: Planner không hỏi user trong lúc lập plan (Phase 0 đã chốt); mọi điểm còn mở nằm ở đây và ở `## Không kiểm`.
- A9: User viết "9 vai cũ" nhưng liệt kê đúng 8 tên và Phase 0 chỉ có 8 id; plan dùng **8**. Nếu user muốn xoá một vai thứ 9, đó là thay đổi scope cần Phase 0 mới.
- A10: Mọi lệnh `magpie` dùng `/root/.local/bin/magpie` vì binary không có trong PATH; mọi thao tác mutating có nhãn `CẦN USER DUYỆT` kèm rollback.

## Plan

1. C0 — Khoá baseline, chụp cấu hình, xác nhận cú pháp magpie và supersession. Không mutation. Chụp `/tmp/opencode/groups-before.txt` (8 group) và copy sang `/home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt` (không chứa khoá); `providers.json` (mode 600 root, có 10 match `apiKey/token`) KHÔNG copy vào `agent-memory/` mà `cp -p /root/.config/magpie/providers.json /root/.config/magpie/providers.json.bak-4role-20261201T031800Z` (tiền lệ `providers.json.bak-before-role-groups`), `sha256sum` cả snapshot và bản backup; chụp `npm run stats` của `soc-portal-gas` vào `/tmp/opencode/stats-before.txt` (bản after do C3a sinh). Đọc help `group set` và `group --help` ghi nguyên văn vào plan. Probe:
- `git rev-parse HEAD`
- `/root/.local/bin/magpie group set --help`
- `/root/.local/bin/magpie groups`
- `cd /home/dietpi/soc-portal-gas && npm run stats`
2. C0b — Chạy cổng plan máy TRƯỚC C1a, copy stdout nguyên văn vào `## Gate`; reviewer ghi verdict vào `## Thẩm định plan` để trống lúc nộp; kiểm supersession không sửa file cũ. Probe:
- `node /root/.pi/agent/scripts/check-plan.js docs/plans/2026-12-01-four-role-orchestration.md`
- `git status --short docs/plans/2026-11-27-orchestration-review-panel.md`
3. C1a — Rename 3 group magpie. **CẦN USER DUYỆT**. Lệnh: `/root/.local/bin/magpie group set se-planner id=brainstormer` · `/root/.local/bin/magpie group set se-coder id=builder` · `/root/.local/bin/magpie group set se-tester id=tester`. Rollback: `/root/.local/bin/magpie group set brainstormer id=se-planner` · `/root/.local/bin/magpie group set builder id=se-coder` · `/root/.local/bin/magpie group set tester id=se-tester`. Probe `magpie group show <id>` trước/sau:
- `/root/.local/bin/magpie group show brainstormer`
- `/root/.local/bin/magpie group show builder`
- `/root/.local/bin/magpie group show tester`
4. C1b — Tạo 3 agent file mới trong `~/.pi/agent/agents/`: `brainstormer.md` (chép `se-planner.md`, đổi name/model), `builder.md` (gộp rule của `se-coder.md` + `se-devops.md` + `se-documenter.md`, tools `edit, write`, model `magpie/group/builder`, thinking high), `tester.md` (chép `se-tester.md`, đổi name/model, thinking low). Ghi UTF-8/LF. Probe:
- `grep -n "^model: magpie/group/" /root/.pi/agent/agents/brainstormer.md /root/.pi/agent/agents/builder.md /root/.pi/agent/agents/tester.md`
5. C1c — Sửa `reviewer-1.md`, `reviewer-2.md`, `reviewer-3.md`: thêm mục Phase 1.5 plan audit (từ `se-plan-reviewer.md`), quyền ghi duy nhất `## Thẩm định plan`; giữ debate §4 và `tools` read-only. Probe:
- `grep -n "Thẩm định plan" /root/.pi/agent/agents/reviewer-1.md /root/.pi/agent/agents/reviewer-2.md /root/.pi/agent/agents/reviewer-3.md`
6. C1d — Pin audit: backup `/root/.config/magpie/audit-pins.exceptions` + sha256, thêm `group/builder autoclaw/zai_auto -> deepseek` vào file máy, sửa `:11` file kho, chạy `--probe` (ĐỎ trước với dòng `se-coder` exit 1, XANH sau exit 0). Dòng `se-devops` xoá ở C11. **CẦN USER DUYỆT** (file cấu hình máy). Probe:
- `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe`
7. C1e — `models.json`: backup + sha256, đổi 17 match id cũ sang id mới giữ cấu trúc (kể cả `modelOverrides` `"group/se-coder"` :11), kiểm JSON parse. Probe:
- `node -e "JSON.parse(require('fs').readFileSync('/root/.pi/agent/models.json','utf8')); console.log('OK')"`
8. C1f — Guard máy: backup 7 file extension + sha256 (không đụng `*.bak-*`), sửa `readonly-guard-core.mjs:10` `READONLY_MATCH` + `roleOf` :43-47 nhận `brainstormer|tester|reviewer-[123]`, `:437` cho phép `reviewer-[123]` ghi đúng khối `## Thẩm định plan`; **`plan-gate-core.mjs:17` `GATED_AGENT = "se-coder"` → `"builder"`**; **`lead-contract.ts:39,45,64,226,271,299,327`** đổi tên vai (`se-coder`→`builder`, `se-tester`→`tester`, `se-devops`/`se-documenter`→`builder`, `se-planner`→`brainstormer`, `se-plan-reviewer`→`reviewer-N`) giữ nguyên verdict `lead-only` cho `reviewer-N` qua `classifyMagpie` (kỳ vọng test `:176-179` không đổi); cập nhật fixture 3 file test sang id mới + ca ĐỎ (a) `tester` gọi `write` ⇒ deny, (b) `plan-gate-core.test.mjs`: `agent: "builder"` + plan chưa duyệt ⇒ deny; `agent: "se-coder"` không còn là gated agent. Probe:
- `node --test /root/.pi/agent/extensions/readonly-guard-core.test.mjs`
- `node --test /root/.pi/agent/extensions/plan-gate-core.test.mjs`
- `node --test /root/.pi/agent/extensions/delegation-core.test.mjs`
9. C2a — Policy repo này 2.6 → 3.0: `skills/multi-agent-orchestration/SKILL.md` (description · §1 exception B · §2 tier table/pipeline · §3 · §4 roster · §4.9 · §5 ownership · checklist #16-17 · references); 5 file `references/*.md`; `scripts/audit-pins.sh`, `audit-pins.exceptions`, `blast-radius.sh`, `progress-watchdog.sh`; `skills/magpie-ops/SKILL.md:169`, `scripts/probe-groups.sh:6`, `tests/test_pi_only_orchestration.py:84-86,229` kèm fixture ĐỎ; `skills/deepseek-buff/SKILL.md`; `README.md`/`SKILLS.md` nếu có mô tả vai. Probe:
- `python3 -m unittest discover -s skills/magpie-ops/tests -v`
10. C2b-prep — Soạn bản mới `/tmp/opencode/instructions-4role.md` (§3 Vai/Routing dùng 4 vai; reviewer ghi verdict; 36 dòng gốc làm khuôn). Probe:
- `grep -c "brainstormer" /tmp/opencode/instructions-4role.md`
11. C2b — AGENTS.md máy. **CẦN USER DUYỆT**. Lệnh thật: `/root/.local/bin/magpie library instructions set /tmp/opencode/instructions-4role.md` rồi `/root/.local/bin/magpie library sync`. Backup giữ từ C2b-prep; rollback = `/root/.local/bin/magpie library instructions set /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z` rồi sync lại. Không sửa tay `~/.pi/agent/AGENTS.md`. Probe:
- `/root/.local/bin/magpie library instructions`
- `bash -c "test \"\$(grep -cE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' /root/.pi/agent/AGENTS.md)\" = 0"`
12. C3a — `soc-portal-gas`: đổi id trong `AGENTS.md:121,171-173`, `PROGRESS.md`, `docs/VERIFICATION.md`, `docs/AGENT-EVAL.md`, `.flowly/project.json`, 4 bộ test hook (`readonly-guard`, `plan-gate`, `pipeline-graph`, `lead-orchestration-policy`) kèm fixture ĐỎ; KHÔNG sửa `docs/plans`, `docs/audit`, `docs/hooks`. Probe:
- `cd /home/dietpi/soc-portal-gas && npm test`
- `cd /home/dietpi/soc-portal-gas && npm run verify`
- `cd /home/dietpi/soc-portal-gas && npm run stats > /tmp/opencode/stats-after.txt`
- `cd /home/dietpi/soc-portal-gas && git diff --check`
13. C3b — `machine-setup`: đổi id trong `README.md:64`, `docs/organization.md:49,51,68,74`, `docs/enforcement-matrix.md:12`, `docs/pending-approval.md:138`, `docs/ai/context-compaction.md:52,65,103,106,109,151-153` (gồm `defaultModel: group/se-coder` → `group/builder`); giữ 2 file docs/plans lịch sử. Không có test suite — cổng là probe `= 0` + `git diff --check` + đối chiếu từng dòng. Probe:
- `cd /home/dietpi/machine-setup && git diff --check`
- `bash -c "test \"\$(grep -rlE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' README.md docs/organization.md docs/enforcement-matrix.md docs/pending-approval.md docs/ai/context-compaction.md | wc -l)\" = 0"`
14. C3c — `agent-memory`: chạy `node check-lessons.mjs` TRƯỚC; rà `AGENTS.global.md` (§3 Vai/Routing) và `LESSONS.md`. LESSONS.md có 5 dòng id cũ, xử lý TỪNG DÒNG (PA1-13): `:32` (mục lục trỏ `LESSONS-ARCHIVE.md#L-G-16`) **giữ**; `:146` (Lệnh tái lập của một bài học, tên kênh `se-planner-0`) **giữ**, thêm ghi chú `(id trước 4-role)`; `:175`, `:270` (Triệu chứng đo lịch sử, trích nguyên văn) **giữ**; `:177` (Trường **Luật** hiện hành "giao subagent se-coder/se-tester/se-devops") **sửa** sang `builder`/`tester`. Luật: chỉ sửa dòng Luật/dòng hiện hành; không sửa Triệu chứng hay Lệnh tái lập; không xoá bài. Nếu neo `repo:<tên>` hỏng thì cập nhật đường dẫn có thật; chạy `check-lessons.mjs` lại SAU. Probe:
- `node /home/dietpi/agent-memory/check-lessons.mjs`
- `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md' /home/dietpi/agent-memory/AGENTS.global.md | wc -l)\" = 0"`
- `bash -c "test \"\$(grep -nE 'giao subagent se-coder/se-tester/se-devops' /home/dietpi/agent-memory/LESSONS.md | wc -l)\" = 0"`
15. C4 — Xoá cũ. **CẦN USER DUYỆT**. Tiêu chí lọc: đúng 8 file `se-planner.md`, `se-plan-reviewer.md`, `se-coder.md`, `se-devops.md`, `se-documenter.md`, `se-tester.md`, `se-reviewer.md`, `scout.md` trong `~/.pi/agent/agents/` và đúng 5 group `se-plan-reviewer se-devops se-documenter se-reviewer scout`; KHÔNG đụng `*.bak-*`. Backup 8 file + snapshot 8 group + providers.json + sha256 (từ C0, chụp lại ngay trước rm). Lệnh: `/root/.local/bin/magpie group rm se-plan-reviewer se-devops se-documenter se-reviewer scout`; `rm` 8 file; xoá dòng `se-devops` khỏi 2 file exceptions. Restore: `/root/.local/bin/magpie group add <id>` từ snapshot + copy ngược 8 file, đối sha256. Probe:
- `/root/.local/bin/magpie groups`
- `/root/.local/bin/magpie visible`
- `bash -c "test -s /home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt"`
- `ls /root/.pi/agent/agents`
16. C5 — Rà soát tổng thể: tester chạy lại TOÀN BỘ cổng (mục Verify); reviewer-2 + reviewer-3 (≥2 khác family) rà 6 chiều; 6 probe `= 0` đều xanh; reviewer ghi verdict vào `## Thẩm định plan`. Probe:
- `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe`
- `bash -c "test \"\$(grep -rlE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' skills/ README.md SKILLS.md | wc -l)\" = 0"`
- `for r in 1 2 3; do /root/.local/bin/magpie group show reviewer-$r; done`
- `node /root/.pi/agent/scripts/check-plan.js docs/plans/2026-12-01-four-role-orchestration.md`

## Verify

| # | Lệnh | Kỳ vọng |
|---|---|---|
| V1 | `node /root/.pi/agent/scripts/check-plan.js docs/plans/2026-12-01-four-role-orchestration.md` | exit 0, dòng cuối `PLAN-CHECK: OK (0 errors)` — chạy TRƯỚC C1a |
| V2 | `git rev-parse HEAD` | `d04590a6d46b92b39d0d5da3cf4bea613c59bf6a` trước mutation |
| V3 | `/root/.local/bin/magpie group show brainstormer` · `builder` · `tester` | 3 dòng id mới, members/models/effort/stays giữ baseline |
| V4 | `/root/.local/bin/magpie group show reviewer-1` · `reviewer-2` · `reviewer-3` | output giữ nguyên mistral-large-4/hy4 · grok-4.7 · ernie-5.5 |
| V5 | `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe` | exit 0; ca ĐỎ với `group/se-coder` exit **1** (không phải 2) |
| V6 | `python3 -m unittest discover -s skills/magpie-ops/tests -v` | exit 0; fixture ĐỎ id cũ exit 1 |
| V7 | `cd /home/dietpi/soc-portal-gas && npm test` | exit 0, 0 fail, 4 bộ hook SKIP trung thực nếu thiếu core ngoài git |
| V8 | `cd /home/dietpi/soc-portal-gas && npm run verify` · `cd /home/dietpi/soc-portal-gas && npm run stats` | exit 0; `diff /tmp/opencode/stats-before.txt /tmp/opencode/stats-after.txt` bằng 0 (`stats-after.txt` do C3a sinh — PA1-10) |
| V9 | `cd /home/dietpi/machine-setup && git diff --check` | exit 0 (repo không có test suite) |
| V10 | `node /home/dietpi/agent-memory/check-lessons.mjs` | exit 0 trước và sau; chỉ chứng minh cấu trúc sổ, không kiểm neo agent file |
| V11 | `/root/.local/bin/magpie groups` · `/root/.local/bin/magpie visible` · `ls /root/.pi/agent/agents` | 0 id cũ ở cả 3 nguồn, 0 file cũ; 0 `*.bak-*` bị xoá |
| V12 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b' skills/ README.md SKILLS.md \| wc -l)\" = 0"` | exit 0 — bề mặt repo này; loại trừ `docs/plans`, `*.bak-*` |
| V13 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b' /home/dietpi/soc-portal-gas/AGENTS.md /home/dietpi/soc-portal-gas/PROGRESS.md /home/dietpi/soc-portal-gas/docs/VERIFICATION.md /home/dietpi/soc-portal-gas/docs/AGENT-EVAL.md /home/dietpi/soc-portal-gas/tests/readonly-guard.test.js /home/dietpi/soc-portal-gas/tests/plan-gate.test.js /home/dietpi/soc-portal-gas/tests/pipeline-graph.test.js /home/dietpi/soc-portal-gas/tests/lead-orchestration-policy.test.js \| wc -l)\" = 0"` | exit 0 — bề mặt soc-portal-gas; loại trừ `docs/plans`, `docs/audit`, `docs/hooks`, `actions-runner/_work`, `reports/` |
| V14 | `git status --short docs/plans/2026-11-27-orchestration-review-panel.md` | không in dòng nào; `git diff --stat` của file đó bằng 0 |
| V15 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b' /home/dietpi/machine-setup/README.md /home/dietpi/machine-setup/docs/organization.md /home/dietpi/machine-setup/docs/enforcement-matrix.md /home/dietpi/machine-setup/docs/pending-approval.md /home/dietpi/machine-setup/docs/ai/context-compaction.md \| wc -l)\" = 0"` | exit 0 — bề mặt machine-setup; loại trừ `docs/plans` |
| V16 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md' /home/dietpi/agent-memory/AGENTS.global.md | wc -l)\" = 0"` · `bash -c "test \"\$(grep -nE 'giao subagent se-coder/se-tester/se-devops' /home/dietpi/agent-memory/LESSONS.md | wc -l)\" = 0"` | exit 0 — bề mặt agent-memory: `AGENTS.global.md` = 0; `LESSONS.md` chỉ dòng Luật `:177` được sửa, 4 dòng lịch sử (`:32,:146,:175,:270`) giữ nguyên (PA1-13); loại trừ `LESSONS-ARCHIVE.md`, `*.bak-*` |
| V17 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b' /root/.pi/agent/AGENTS.md /root/.config/magpie/library/instructions.md \| wc -l)\" = 0"` | exit 0 — bề mặt AGENTS.md máy + library instructions |
| V18 | `bash -c "test \"\$(grep -rlE 'se-planner\|se-plan-reviewer\|se-coder\|se-devops\|se-documenter\|se-tester\|se-reviewer\|group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b' /root/.pi/agent/models.json /root/.pi/agent/extensions/readonly-guard-core.mjs /root/.pi/agent/extensions/readonly-guard.ts /root/.pi/agent/extensions/plan-gate-core.mjs /root/.pi/agent/extensions/lead-contract.ts /root/.pi/agent/extensions/delegation-core.test.mjs /root/.pi/agent/extensions/plan-gate-core.test.mjs /root/.pi/agent/extensions/readonly-guard-core.test.mjs \| wc -l)\" = 0"` | exit 0 — bề mặt models.json + 7 file extension; loại trừ `*.bak-*` |
| V19 | `node --test /root/.pi/agent/extensions/readonly-guard-core.test.mjs` · `node --test /root/.pi/agent/extensions/plan-gate-core.test.mjs` · `node --test /root/.pi/agent/extensions/delegation-core.test.mjs` | cả 3 exit 0; ca ĐỎ `tester` gọi `write` exit 1; `plan-gate-core.test.mjs` có case `agent: "builder"` + plan chưa duyệt ⇒ deny |
| V20 | `node -e "JSON.parse(require('fs').readFileSync('/root/.pi/agent/models.json','utf8')); console.log('OK')"` | in `OK`, exit 0 |
| V21 | `bash -c "test -s /home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt"` · `bash -c "test -s /tmp/opencode/groups-before.txt"` | exit 0; sha256 snapshot khớp bản gốc |
| V22 | `cd /home/dietpi/soc-portal-gas && git status --short docs/plans archive actions-runner/_work reports` | không in dòng nào; tương tự cho `machine-setup` |

## Risks

| # | Rủi ro | Phát hiện bằng | Xử lý |
|---|---|---|---|
| R1 | `magpie group set ... id=` set nhầm group hoặc mất member | V3 + diff groups-before/after | Rollback 3 lệnh `group set` ghi ngay cạnh lệnh; dừng trước C1b nếu diff không đúng |
| R2 | Reviewer-1 chia family hy4 với brainstormer | `/root/.local/bin/magpie group show reviewer-1` + served model trong phiên | Dùng mặc định reviewer-2 + reviewer-3; reviewer-1 chỉ vào sau kiểm family |
| R3 | Library sync ghi đè khối `magpie:begin/end` hoặc làm đỏ `audit:memory` | V17 + `/root/.local/bin/magpie library instructions` read-back | Backup + sha256 + `magpie library instructions set <backup>` rồi sync lại; không sửa tay |
| R4 | Xoá nhầm file `*.bak-*` hoặc group bảo vệ | V11 + `sha256sum` backup | Lọc đúng 8 file/5 group; restore = `group add` từ snapshot + copy ngược; `magpie group restore` không đủ |
| R5 | Gate repo con đỏ do fixture cũ còn sót | V6–V10 | Sửa fixture trong cùng commit; không skip gate để xanh |
| R6 | Bài học agent-memory có neo `repo:<tên>` trỏ đường dẫn không còn | `node check-lessons.mjs` trước/sau | Cập nhật đường dẫn có thật, giữ nội dung bài học; script KHÔNG kiểm neo agent file nên cần `kiểm tay: đọc 146 dòng LESSONS.md tìm tên file cũ` |
| R7 | Sửa nhầm plan lịch sử 11-27 | V14 | Chỉ ghi supersession trong plan mới |
| R8 | Guard máy vẫn cho `tester` write hoặc chặn reviewer verdict dù fixture repo xanh | V18/V19 + `kiểm tay: gọi tool write với model magpie/group/tester trong phiên thật` | Sửa `readonly-guard-core.mjs:10,43-47,437` + ca ĐỎ; không tin fixture `soc-portal-gas` |
| R9 | `audit-pins.sh` đòi mạng khi `MAGPIE_CATALOGUE` rỗng | V5 | Chạy offline với `MAGPIE_CATALOGUE` trỏ payload `/models` đã lưu; ghi rõ exit 1 là ĐỎ, exit 0 là XANH |
| R10 | Nội dung khó kiểm bằng máy (ý định policy, quyền ghi duy nhất, family served thực tế, sha256 khớp) | `kiểm tay: đọc 3 agent file + 2 verdict reviewer + magpie group show tại phiên chạy + đối chiếu sha256` | Ghi rõ trong báo cáo reviewer, không khai PASS nếu chưa kiểm |
| R11 | Planner không ghi được file/gate chưa chạy thật | `node /root/.pi/agent/scripts/check-plan.js <plan>` | Người ghi file chạy cổng một lần, thay khối Gate bằng stdout; nếu FAIL sửa đến 0 lỗi trước khi trình reviewer |

**Không kiểm (planner):** không ghi file plan (vai chỉ-đọc; không có công cụ write/edit; redirect bị readonly-guard chặn) ⇒ không chạy cổng thật trên artifact đã persist, khối Gate là dòng bắt buộc của schema · không chạy lại `magpie groups`/`magpie group show`/`magpie visible`/`magpie library instructions` (dùng số đo Phase 0 và bằng chứng Lead) · không chạy `npm test`, `npm run verify*`, `audit-pins.sh --probe`, `check-lessons.mjs`, `node --test` · không tính sha256 thật (bị chặn) · không đọc hết 54 file `docs/plans` của `soc-portal-gas` và 5 file `references/*.md` · không xác minh served model family thực tế của reviewer trong phiên chạy · không kiểm nội dung dòng 3 của `/root/.pi/agent/AGENTS.md` sau sync (chưa sync) · không đọc phần xử lý exceptions của `audit-pins.sh` ngoài đoạn `load_exceptions` và lời gọi exit.

## Dossier

- skills/multi-agent-orchestration/SKILL.md:106 | grep -n "Phase 1: Survey" skills/multi-agent-orchestration/SKILL.md | Phase 1: Survey & Plan (se-planner)
- skills/multi-agent-orchestration/scripts/audit-pins.exceptions:11 | sed -n '11p' skills/multi-agent-orchestration/scripts/audit-pins.exceptions | group/se-coder autoclaw/zai_auto -> deepseek
- skills/multi-agent-orchestration/scripts/audit-pins.exceptions:12 | sed -n '12p' skills/multi-agent-orchestration/scripts/audit-pins.exceptions | group/se-devops autoclaw/zai_auto -> deepseek
- skills/multi-agent-orchestration/scripts/audit-pins.sh:140 | sed -n '140p' skills/multi-agent-orchestration/scripts/audit-pins.sh | os.path.expanduser("~/.config/magpie/audit-pins.exceptions")
- skills/multi-agent-orchestration/scripts/audit-pins.sh:141 | sed -n '141p' skills/multi-agent-orchestration/scripts/audit-pins.sh | os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit-pins.exceptions")
- skills/multi-agent-orchestration/scripts/audit-pins.sh:390 | sed -n '390p' skills/multi-agent-orchestration/scripts/audit-pins.sh | sys.exit(1)
- skills/multi-agent-orchestration/references/runtime-adapters.md:77 | sed -n '77p' skills/multi-agent-orchestration/references/runtime-adapters.md | 1 planner (read-only) group/se-planner
- skills/magpie-ops/tests/test_pi_only_orchestration.py:84 | sed -n '84p' skills/magpie-ops/tests/test_pi_only_orchestration.py | model="magpie/group/se-coder"
- skills/magpie-ops/scripts/probe-groups.sh:6 | sed -n '6p' skills/magpie-ops/scripts/probe-groups.sh | probe-groups.sh --group se-coder
- docs/plans/2026-11-27-orchestration-review-panel.md:98 | sed -n '98p' docs/plans/2026-11-27-orchestration-review-panel.md | REQ3 Debate heads MUST support a second Review mode without new role ids
- ../../../root/.config/magpie/library/instructions.md:23 | sed -n '23p' /root/.config/magpie/library/instructions.md | Vai chỉ-đọc scout se-planner reviewer-1..3 se-reviewer
- ../../../root/.config/magpie/audit-pins.exceptions:11 | sed -n '11p' /root/.config/magpie/audit-pins.exceptions | group/se-devops freepi/deepseek-v4-flash -> deepseek
- ../../../root/.config/magpie/providers.json:4419 | sed -n '4419p' /root/.config/magpie/providers.json | "id": "se-planner",
- ../../../root/.pi/agent/models.json:11 | sed -n '11p' /root/.pi/agent/models.json | "group/se-coder": {
- ../../../root/.pi/agent/models.json:52 | sed -n '52p' /root/.pi/agent/models.json | "id": "group/se-planner",
- ../../../root/.pi/agent/models.json:72 | sed -n '72p' /root/.pi/agent/models.json | "id": "group/se-plan-reviewer",
- ../../../root/.pi/agent/models.json:98 | sed -n '98p' /root/.pi/agent/models.json | "id": "group/se-coder",
- ../../../root/.pi/agent/extensions/readonly-guard-core.mjs:10 | sed -n '10p' /root/.pi/agent/extensions/readonly-guard-core.mjs | export const READONLY_MATCH = /se-planner|se-plan-reviewer|se-reviewer|scout|reviewer-\d|debate-/i
- ../../../root/.pi/agent/extensions/readonly-guard-core.mjs:43 | sed -n '43p' /root/.pi/agent/extensions/readonly-guard-core.mjs | export function roleOf(modelId) {
- ../../../root/.pi/agent/extensions/readonly-guard-core.mjs:437 | sed -n '437p' /root/.pi/agent/extensions/readonly-guard-core.mjs | if (role !== "se-plan-reviewer") return deny(`vai ${role} không được ${name}`, role, model)
- ../../../root/.pi/agent/extensions/readonly-guard-core.test.mjs:2 | sed -n '2p' /root/.pi/agent/extensions/readonly-guard-core.test.mjs | // Chạy: node --test /root/.pi/agent/extensions/readonly-guard-core.test.mjs
- ../../../root/.pi/agent/extensions/plan-gate-core.test.mjs:2 | sed -n '2p' /root/.pi/agent/extensions/plan-gate-core.test.mjs | // Chạy: node --test /root/.pi/agent/extensions/plan-gate-core.test.mjs
- ../../../root/.pi/agent/extensions/delegation-core.test.mjs:2 | sed -n '2p' /root/.pi/agent/extensions/delegation-core.test.mjs | // Chạy: node --test /root/.pi/agent/extensions/delegation-core.test.mjs
- ../../../root/.pi/agent/agents/se-coder.md:5 | sed -n '5p' /root/.pi/agent/agents/se-coder.md | model: magpie/group/se-coder
- ../soc-portal-gas/AGENTS.md:171 | sed -n '171p' /home/dietpi/soc-portal-gas/AGENTS.md | vai chỉ-đọc se-planner se-plan-reviewer se-reviewer scout
- ../soc-portal-gas/tests/readonly-guard.test.js:27 | sed -n '27p' /home/dietpi/soc-portal-gas/tests/readonly-guard.test.js | const PLANNER = "magpie/group/se-planner";
- ../soc-portal-gas/tests/plan-gate.test.js:26 | sed -n '26p' /home/dietpi/soc-portal-gas/tests/plan-gate.test.js | const CODER = "se-coder";
- ../soc-portal-gas/tests/pipeline-graph.test.js:52 | sed -n '52p' /home/dietpi/soc-portal-gas/tests/pipeline-graph.test.js | role: "se-coder",
- ../machine-setup/docs/enforcement-matrix.md:12 | sed -n '12p' /home/dietpi/machine-setup/docs/enforcement-matrix.md | T2 Lead đổi group se-planner deny
- ../machine-setup/docs/ai/context-compaction.md:52 | sed -n '52p' /home/dietpi/machine-setup/docs/ai/context-compaction.md | for g in se-coder se-reviewer se-tester se-documenter
- ../agent-memory/LESSONS.md:146 | sed -n '146p' /home/dietpi/agent-memory/LESSONS.md | supervisor-channels runId se-planner replies
- ../agent-memory/check-lessons.mjs:34 | sed -n '34p' /home/dietpi/agent-memory/check-lessons.mjs | process.exit(2);
- ../agent-memory/check-lessons.mjs:62 | sed -n '62p' /home/dietpi/agent-memory/check-lessons.mjs | if (!fs.existsSync(guess)) fail(`${h.id}: repo:${ref[1]} không tồn tại dưới ${home}`);
- ../agent-memory/check-lessons.mjs:84 | sed -n '84p' /home/dietpi/agent-memory/check-lessons.mjs | const MAX_ITEMS = 24;
- ../../../root/.pi/agent/agents/reviewer-1.md:5 | sed -n '5p' /root/.pi/agent/agents/reviewer-1.md | model: magpie/group/reviewer-1

## Gate

Chạy lúc 2026-12-01T10:28:35.364Z bởi Lead trên bản r3 (section trống), sau khi áp 6 PA1 + PA2-3 của verdict ROUND 2. Raw stdout:

```text
PASS C1 "## Yêu cầu gốc" present at line 1, 16 non-empty line(s)
PASS C2 REQ1..REQ10 (10) each carry Delta + Verified by [AC..]
PASS C3 AC1..AC26 (26) each carry GIVEN/WHEN/THEN/Example
PASS C4 31 REQ->AC link(s); every AC is referenced
PASS C5 no modified/removed REQ lacks a Before: baseline
PASS C6 no placeholders inside 26 AC block(s)
PASS C7 16 numbered step(s) each carry a probe command
PASS C8 "## Assumptions", "## Không kiểm", "## Thẩm định plan" (empty), "## Gate" (PLAN-CHECK: OK) all present
PASS C9 "## Dossier" holds 35 row(s) of shape file:line | command | excerpt, first at line 402
PLAN-CHECK: OK (0 errors)
EXIT=0
```

> Lệnh tái lập: `node /root/.pi/agent/scripts/check-plan.js docs/plans/2026-12-01-four-role-orchestration.md` (chỉ xanh khi `## Thẩm định plan` còn trống — có verdict thì C8 FAIL theo thiết kế).

## Không kiểm

- Không ghi file plan (vai chỉ-đọc; không có công cụ write/edit; mọi redirect bị readonly-guard chặn) ⇒ không chạy cổng thật trên artifact đã persist; khối Gate ở trên là dòng bắt buộc của schema, phải thay bằng stdout thật.
- Không chạy lại `magpie group set --help`, `magpie group --help`, `magpie groups`, `magpie group show`, `magpie visible`; dùng nguyên văn help và số đo Phase 0 do Lead cung cấp làm fact.
- Không chạy `npm test`, `npm run verify*`, `python3 -m unittest`, `audit-pins.sh --probe`, `node --test`, `check-lessons.mjs` (chỉ đọc nguồn để đặt lệnh và exit code).
- Không tính sha256 thật (bị chặn); không mở 54 file `docs/plans` của `soc-portal-gas`, không đọc toàn bộ 5 file `references/*.md`.
- Không xác minh served model family thực tế của reviewer trong phiên chạy (chỉ dựa vào khai group).
- Không kiểm nội dung dòng 3 của `/root/.pi/agent/AGENTS.md` sau sync (chưa sync).
- Không kiểm outline checkpoint (task không mang `OUTLINE-CHECK: on`).

## Thẩm định plan


## Thẩm định plan

PLAN-AUDIT: FAIL
ROUND: 1

Chế độ: machine mode (`check-plan.js`, Lead chạy 2026-12-01T03:23:36Z ⇒ `PLAN-CHECK: OK (0 errors)`); tier critical strict. Đo trên HEAD `d04590a6`, trước mọi mutation.

| # | Sev | Finding | Vị trí | Ca cụ thể (điều gì xảy ra) | Đề xuất |
|---|---|---|---|---|---|
| PA0-1 | PA0 | Giả định cờ hiệu `magpie group set <id> id=<mới>` là "rename" chưa được chứng minh, lại đặt ở bước mutation đầu tiên của cả kế hoạch | plan:28 (bảng Findings) · plan:64-68 (AC3) · plan:230 (C1a) · plan:285 (C6) | Không có lệnh nào trong plan đọc help/source của `magpie group set` để xác nhận cờ `id=` tồn tại và đổi được khóa group. Kịch bản: cờ `id=` không tồn tại ⇒ magpie báo lỗi hoặc, tệ hơn, tạo field `id` trong khi khóa group vẫn `se-planner` ⇒ `magpie group show builder` (probe duy nhất của C1a) không in gì, Lead dừng ở L1. C3a (cổng `soc-portal-gas`) và C3b đã sửa fixture sang id mới trước đó. Kịch bản thứ hai: lệnh đổi khóa nhưng không mang theo `members`/`levels` ⇒ V3 đỏ nhưng sau khi `soc-portal-gas` đã bị sửa. | Đưa việc đọc `magpie group set --help` (hoặc nguồn) vào C0, ghi nguyên văn cú pháp vào AC3; nếu cờ `id=` không tồn tại thì đổi sang tạo group mới + sao chép members/levels/routing rồi xoá group cũ ở C4. |
| PA0-2 | PA0 | Bề mặt sống có id cũ chưa được bước nào phủ: `~/.pi/agent/models.json` (17 match), `~/.pi/agent/extensions/` 6 file (readonly-guard-core.mjs:10 `READONLY_MATCH`, :43-47; plan-gate-core.mjs; lead-contract.ts; 3 file test) | `/root/.pi/agent/models.json:11,32,52,72,98,124,150,170,190,236` · `/root/.pi/agent/extensions/readonly-guard-core.mjs:10,43-47` | `models.json` là nguồn catalogue cho `audit-pins.sh` ("the id is listed in <PI_CODING_AGENT_DIR>/models.json") và là danh sách model mà Pi được phép chọn. Không sửa ⇒ `audit-pins.sh` FAIL "not listed in models.json" cho `brainstormer/builder/tester` (V5, AC4 đỏ) và agent mới không có model để chạy. `readonly-guard-core.mjs:10` chỉ khớp `se-planner\|se-plan-reviewer\|se-reviewer\|scout\|reviewer-\d\|debate-`; `id.includes(...)` ở :43-47 ⇒ `magpie/group/brainstormer` và `magpie/group/tester` rơi vào nhánh "không xác định được vai chỉ-đọc ⇒ allow" (:425). Kịch bản: sau L4, `tester` gọi `write` ⇒ guard cho qua ⇒ REQ3 (tester chỉ bằng chứng thô, read-only) bị phá, trong khi AC12 fixture "brainstormer bị chặn write" chạy trên bản `readonly-guard-core.mjs` của `soc-portal-gas` chứ không phải bản máy đang chạy. Mọi ca test ở :206-272 dùng fixture `group/se-coder`. | Thêm một bước L2 sửa `models.json` (id + `modelOverrides.group/se-coder`) và `readonly-guard-core.mjs` (`READONLY_MATCH` + hàm role :43-47) kèm test; hoặc ghi rõ hai file này là out-of-scope và chứng minh guard vẫn chặn `brainstormer`/`tester` sau đổi id. Thêm chúng vào grep `= 0`. |
| PA0-3 | PA0 | Giải vô địch cho `reviewer-1..3` "nhận audit plan" (REQ3, AC7, C1c) không tồn tại trên máy: guard chỉ cho `se-plan-reviewer` ghi `## Thẩm định plan` | plan:93-98 (AC7) · plan:213 (A2) · plan:240 (C1c) · `/root/.pi/agent/extensions/readonly-guard-core.mjs:437` | `readonly-guard-core.mjs:437`: `if (role !== "se-plan-reviewer") return deny(...)` — `reviewer-1..3` bị map sang `se-reviewer` (:46) nên `edit`/`write` bị chặn. Sửa `tools:` trong file agent không đủ vì guard chặn ở tầng tool_call. Kịch bản: sau L4 xoá `se-plan-reviewer.md`, reviewer-1..3 đọc plan rồi không ghi được verdict ⇒ Phase 1.5 chết, và đúng lỗi này đang xảy ra ở phiên audit hiện tại (lệnh ghi bị chặn). AC20 THEN còn thêm "Lead không đổi brainstormer/builder/tester", mâu thuẫn với A1 và với AC3 (Lead chạy 3 lệnh `group set` đó). | Thêm bước sửa `readonly-guard-core.mjs` cho phép `reviewer-[123]` ghi khối `## Thẩm định plan` (kèm test), hoặc khai rõ exception do Lead bật qua `READONLY_PLAN_PATH`; sửa câu cuối AC20 cho khớp A1. |
| PA0-4 | PA0 | AC "grep id cũ = 0" chỉ phủ repo này; 4 trong 5 bề mặt sống không có lệnh `= 0` | plan:176-180 (AC17) · plan:280-288 (C5) · plan:307 (V12) | V12 chỉ grep `skills/ README.md SKILLS.md`. Probe thứ hai của C3b (plan:266) grep `machine-setup` nhưng **không có `| wc -l) = 0`** ⇒ in ra bao nhiêu match vẫn exit 0 ⇒ không thể đỏ. `soc-portal-gas` không có lệnh grep nào; `AGENTS.global.md` của agent-memory không có probe `= 0` (chỉ `grep -n "brainstormer"`); máy không có probe `= 0`. Kịch bản: `machine-setup/docs/pending-approval.md:138` còn `se-planner`, cổng vẫn xanh. Ngược lại, probe C3b nếu thêm `= 0` sẽ đỏ vô hạn vì `docs/plans` lịch sử của `machine-setup` nằm ngoài phạm vi sửa. | Viết 5 probe, mỗi probe một bề mặt, đều dạng `test "$(grep -rlE '<regex>' <danh sách file sống tường minh> \| wc -l)" = 0`, loại trừ tường minh `docs/plans`, `archive/`, `actions-runner/_work`, `reports/`, `*.bak-*`; đưa cả 5 vào Verify. |
| PA1-1 | PA1 | Dòng 11 của `audit-pins.exceptions` trong kho không khớp file thật trên máy; `audit-pins.sh` đọc file máy chứ không đọc file kho | plan:70-74 (AC4) · plan:244 (C1d) · `skills/multi-agent-orchestration/scripts/audit-pins.exceptions:11-12` · `/root/.config/magpie/audit-pins.exceptions:11` | Kho có `group/se-coder autoclaw/zai_auto -> deepseek` (:11) và `group/se-devops autoclaw/zai_auto -> deepseek` (:12). File máy chỉ có một dòng: `group/se-devops freepi/deepseek-v4-flash -> deepseek`. Sửa file kho không đổi gì trên máy. Kịch bản: C1d sửa xong, chạy `--probe` ⇒ `group/se-devops` không còn group ⇒ FAIL với exit 1, không phải exit 2; ca ĐỎ "vẫn để `group/se-coder` thì exit 2" không bao giờ xảy ra. V5 và C1d không thể xanh như kỳ vọng. | C1d phải ghi rõ file đích là `~/.config/magpie/audit-pins.exceptions` (và cập nhật bản kho cho khớp), sửa dòng `se-devops` thành `builder` nếu builder giữ member đó; xác nhận mã thoát thật từ nguồn `audit-pins.sh` rồi mới ghi exit 2 vào V5. |
| PA1-2 | PA1 | Lệnh rollback `magpie group restore <id>` được nêu mà không chứng minh tồn tại; `magpie group rm` có thể là xoá vĩnh viễn | plan:76-81 (AC5) · plan:159-162 (AC15) · plan:274 (C4) · plan:316 (R4) | Plan tự ghi "không có `magpie group rename`" (plan:28) nhưng không đọc help để xác nhận `group rm` tự backup và `group restore` tồn tại. Kịch bản: `magpie group rm` xoá vĩnh viễn ⇒ 5 group `se-plan-reviewer/se-devops/se-documenter/se-reviewer/scout` (members, levels, routing) mất, backup trong C4 chỉ gồm 8 agent file, không có cấu hình group ⇒ rollback không đảo được lệnh thuận. | Ở C0, chạy `magpie group --help` và `magpie group rm --help`; chụp `magpie group show <id>` cho cả 8 group vào `/tmp/opencode/groups-before.txt` (C0 đã ghi "8 group" nhưng không có probe nào kiểm file này). Nếu không có `restore`, thêm bước xuất cấu hình 5 group trước khi `rm`. |
| PA1-3 | PA1 | C2b dùng placeholder `magpie library instructions set <file>`; AC11 yêu cầu duyệt "nguyên văn" một lệnh chưa xác định | plan:123-128 (AC11) · plan:253 (C2b) | `<file>` chưa có đường dẫn; bản mới instructions.md chưa tồn tại và chưa có bước nào soạn nó. Kịch bản: Lead tự điền `<file>`, user duyệt cụm chung chứ không duyệt lệnh thật, trái AC20 THEN. Probe `magpie library instructions` in nội dung nhưng không có kiểm `= 0`/`diff` nào cho AGENTS.md máy; chỉ có `grep -n "brainstormer"`. | Tách bước "soạn `/tmp/opencode/instructions-4role.md`" trước C2b, ghi đường dẫn tường minh vào lệnh set; thêm probe `grep -cE '<regex id cũ>' /root/.pi/agent/AGENTS.md` `= 0`. |
| PA1-4 | PA1 | `magpie visible` ở AC5 không có probe; `magpie library sync` không có trong probe nào | plan:78-80 (AC5) · plan:253-256 (C2b) | AC5 THEN dựa trên `magpie groups` và `magpie visible`, nhưng probe chỉ có `magpie groups` (plan:278). V11 cũng chỉ có `magpie groups`. Kịch bản: alias/fallback id cũ còn trong `magpie visible` ⇒ không phát hiện. | Thêm `magpie visible` vào probe C4 và V11. |
| PA1-5 | PA1 | V8 kỳ vọng "`npm run stats` khớp số cùng commit" nhưng `stats` không nằm trong lệnh V8, không có số baseline, không có lệnh sinh số | plan:138 (AC12) · plan:301 (V8) | Không có bước nào chụp `npm run stats` trước khi sửa. "Khớp số" không có số để khớp. | Chụp `npm run stats` ở C0 vào `/tmp/opencode/`, thêm `npm run stats` vào lệnh V8 và yêu cầu `diff` bằng 0, hoặc bỏ mệnh đề này. |
| PA1-6 | PA1 | C6 và V1 đặt việc chạy cổng plan sau khi ghi file nhưng cùng chung cụm với C4; C0 nói "ghi dòng REQ3 bị thay thế vào plan mới" ở bước không mutation | plan:223 (C0) · plan:285 (C6) · plan:293 (V1) · plan:308 (V14) | Gate chỉ đạt khi file đã có `## Gate` và `## Thẩm định plan` (trống). C6 là bước 13, chạy sau C4 (xoá group/file) ⇒ nếu gate đỏ thì việc xoá đã xảy ra. V14 grep `REQ3 bị thay thế` trong chính file plan: chuỗi đó đã có sẵn trong AC19, luôn đúng dù có ghi nhận hay không. | Dời gate ra trước C1a (C6 thành C0b); V14 nên là `git status --short docs/plans/2026-11-27-orchestration-review-panel.md` không in dòng nào + `git diff --stat` bằng 0. |
| PA1-7 | PA1 | AC13/V10: `check-lessons.mjs` chưa được chứng minh exit khác 0 khi neo hỏng | plan:141-146 (AC13) · plan:269-272 (C3c) · plan:305 (V10) | Kỳ vọng "exit 0 trước và sau" chỉ chứng minh script chạy, không chứng minh nó bắt được neo tới agent file cũ. Bảng Findings đã ghi `LESSONS.md:146` chỉ là tên kênh, không phải neo ⇒ nhiều khả năng không có neo nào cần sửa, nhưng không có ca ĐỎ. | Thêm một dòng kiểm chứng (đọc nguồn `check-lessons.mjs`: nó kiểm neo file không, mã thoát khi thiếu file) hoặc bỏ "trước và sau". |
| PA1-8 | PA1 | C3b (L3) chưa có cổng xanh, chỉ có `git diff --check` | plan:264-267 (C3b) · plan:303 (V9) | `git diff --check` chỉ bắt whitespace/CRLF; không có gì xác nhận các file `machine-setup` vẫn đúng sau khi đổi (ví dụ vòng lặp `for g in se-coder ...` đổi nửa vời). V9 cùng lệnh. Đây không phải cổng "xanh" theo nghĩa của item (5). | Ghi rõ `machine-setup` không có test suite (kèm lệnh xác nhận), và thay cổng bằng probe `= 0` của PA0-4 + đối chiếu từng dòng được sửa. |
| PA2-1 | PA2 | Lỗi chữ trong tiêu đề REQ2: `pin审计` (ký tự Trung Quốc) | plan:58 | — | Sửa thành `pin audit`. |
| PA2-2 | PA2 | Mục tiêu nói "xoá 9 id cũ", REQ6 nói "9 id cũ", nhưng chỉ liệt kê 8 id/8 file | plan:36 · plan:153 · plan:79 · plan:161 | User nói "9 vai cũ" nhưng liệt kê 8 tên; plan không giải thích số 9. | Ghi rõ "8 id (user ghi 9, liệt kê 8)" và hỏi user xem có vai thứ 9 không. |
| PA2-3 | PA2 | AC16/V4 không có trong probe của bước nào | plan:170-174 (AC16) · plan:298 (V4) | Chỉ V3 có probe ở C1a. | Thêm `magpie group show reviewer-1/2/3` vào probe C5. |
| PA2-4 | PA2 | AC4 nói "dòng 12 bị xoá cùng L4" nhưng C4 không có thao tác nào trên file exceptions | plan:72 · plan:274 | — | Đưa việc sửa file exceptions máy vào C4 hoặc bỏ câu này. |

**Không kiểm:** chạy lại `check-plan.js` (bị readonly-guard chặn, dùng số của Lead) · sha256 (bị chặn) · không chạy `magpie group --help`, `magpie groups`, `audit-pins.sh --probe`, `npm test`, `npm run verify`, `check-lessons.mjs` · không đọc nguồn `audit-pins.sh` phần xử lý exceptions (chỉ đọc đầu file) · không đọc `plan-gate-core.mjs`, `lead-contract.ts` (chỉ biết có match) · không đọc `se-planner.md`/`se-tester.md`/`reviewer-1.md` để đối chiếu "thinking giữ nguyên" · không đọc 54 file `docs/plans` của `soc-portal-gas` · không đo family model thực tế của reviewer.

**Kết luận: FAIL (PA0=4, PA1=8, PA2=4).** Hai finding nặng nhất: PA0-2/PA0-3 — sau L4 guard máy vẫn không biết `brainstormer`/`tester` là chỉ-đọc, và không ai ghi được verdict plan; PA0-1/PA1-2 — cờ `id=` và `group restore` chưa được chứng minh mà đã đặt ở bước phá hủy đầu tiên.


> Verdict ROUND 1 trên được Lead persist nguyên văn từ `se-plan-reviewer` run `79e1bf56` (guard chặn reviewer tự ghi — ca PA0-3). Nó áp cho plan vòng 1 (sha256 `25491a60…`); plan vòng 2 ở trên đã sửa theo PA0-1..PA2-4. Cổng chạy TRƯỚC khi gắn verdict: `PLAN-CHECK: OK (0 errors)`.


---

## Thẩm định plan

PLAN-AUDIT: FAIL
ROUND: 2

Chế độ: machine mode (repo không có `package.json` ⇒ `check-plan.js`; Lead chạy `2026-12-01T03:47:03Z` ⇒ `PLAN-CHECK: OK (0 errors)` trên bản gated sha256 `e6f82d4d…`, trước khi gắn verdict). Tôi **không chạy lại được cổng**: readonly-guard chặn `node …` (`không phải lệnh đọc`), `sed`, `git -c` ⇒ tin số của Lead. Đo trên HEAD `d04590a6`, plan untracked, chưa mutation.

**Đối chiếu yêu cầu gốc:** 4 vai `brainstormer/builder/reviewer-n/tester` (REQ1, REQ3) · "reviewer-n vẫn có nhiều reviewer, vẫn có debate" (AC7, C1c) · B = đổi id thật (C1a) · "xoá chúng" 8 id (C4, V11) · "làm tất cả" 5 bề mặt (C2a–C3c, C1e/f, V12–V18) · "rà soát kỹ lưỡng tổng thể" (C5, AC18) · Approach 2 = sửa theo lớp, xoá cũ ở lớp cuối (C4 là bước 15/16). Không thấy việc user không yêu cầu.

### Bảng 1 — Trạng thái 16 finding vòng 1

| # | Trạng thái | Neo vòng 2 | Còn thiếu |
|---|---|---|---|
| PA0-1 | **ĐÃ SỬA** | plan:26 (help `group set`: cờ `id` tồn tại, kèm lệnh sinh) · AC3 plan:92-96 · C1a plan:307 · C0 plan:299 · R1 plan:380 | Không |
| PA0-2 | **ĐÃ SỬA** | D8 plan:64 · REQ10 plan:238 · AC21–24 plan:243-265 · C1e plan:317 · C1f plan:319 · V18/V20 plan:372-374 | Không. Còn khe hổng mới tại `plan-gate-core.mjs:17` (PA1-11) |
| PA0-3 | **ĐÃ SỬA** | D4 plan:60 · AC7 plan:121 · AC23 plan:255 · C1f plan:319 (`:437` cho `reviewer-[123]`) · V19 plan:373 | Không. Nhưng guard máy chưa sửa ⇒ reviewer vẫn không tự ghi được; Lead persist (đúng như ROUND 1) |
| PA0-4 | **ĐÃ SỬA** | AC17 plan:204 · C3b plan:335-337 · C3c plan:339 · V12–V18 plan:366-372 | Không. Nhưng regex `scout` quét cả từ tiếng Anh ⇒ V12/V13/V15 không bao giờ xanh (PA1-12) |
| PA1-1 | **ĐÃ SỬA** | Bảng plan:27 · AC25 plan:267 · C1d plan:315 · V5 plan:359 (exit 1) | Dòng `se-devops` giờ ở C4 (plan:341); `C11` còn sót là PA2-5 |
| PA1-2 | **ĐÃ SỬA** | D9 plan:66 · REQ6b plan:273 · AC26 plan:278 · C0 plan:299 · C4 plan:341 · R4 plan:385 | Không |
| PA1-3 | **ĐÃ SỬA** | C2b-prep plan:325 · C2b plan:327 (đường dẫn thật) · V17 plan:371 | Nhưng rollback trỏ file không tồn tại (PA1-8) |
| PA1-4 | **ĐÃ SỬA** | C4 plan:343 · V11 plan:365 | Không |
| PA1-5 | **ĐÃ SỬA** | C0 plan:299 (`stats-before.txt`) · V8 plan:362 | Nhưng `stats-after.txt` không bước nào sinh (PA1-10) |
| PA1-6 | **ĐÃ SỬA** | C0b plan:304 · V1 plan:355 · V14 plan:368 | Không |
| PA1-7 | **ĐÃ SỬA** | Bảng plan:29 · V10 plan:364 · R6 plan:384 | Nhưng V16 bắt `LESSONS.md = 0` mâu thuẫn với chính "kiểm tay" của R6 (PA1-13) |
| PA1-8 | **ĐÃ SỬA** | C3b plan:335 · V9 plan:363 · V15 plan:369 | Không |
| PA2-1 | **ĐÃ SỬA** | plan:86 | — |
| PA2-2 | **ĐÃ SỬA** | plan:53 · A9 plan:294 | — |
| PA2-3 | **SỬA MỘT PHẦN** | V4 plan:358 có lệnh | C5 plan:346-349 vẫn không có probe `magpie group show reviewer-1/2/3`; V4 không thuộc bước nào |
| PA2-4 | **ĐÃ SỬA** | C4 plan:341 ("xoá dòng `se-devops` khỏi 2 file exceptions") | — |

Tổng: 15 ĐÃ SỬA · 1 SỬA MỘT PHẦN (PA2-3, không chặn).

### Bảng 2 — Finding mới vòng 2

| # | Sev | Finding | Vị trí | Ca cụ thể (điều gì xảy ra) | Đề xuất |
|---|---|---|---|---|---|
| PA1-9 | PA1 | C0: copy `providers.json` vào `/home/dietpi/agent-memory/backups/` — file mode 600 chứa 10 match `apiKey/token`, đích thuộc user `dietpi` | plan:299 · `/root/.config/magpie/providers.json` (`stat`: `600 root`) · `/home/dietpi/agent-memory/.gitignore:1` (`backups/`) | Thư mục `backups/` hiện chỉ có file `*.md`/`.bak-*` của user dietpi. Copy file root 600 vào đó làm lộ cấu hình provider sang user thường; nếu copy bằng `dietpi` thì root không đọc được để rollback. `backups/` bị gitignore nên không vào git (không phải PA0). | Giữ backup cùng chủ/root 600: `/root/.pi/agent/backups/` hoặc `/root/.config/magpie/providers.json.bak-4role-<ts>` (tiền lệ `.bak-before-role-groups`); không ghi V21 là `agent-memory/backups` |
| PA1-10 | PA1 | V8 so `stats-before.txt` với `stats-after.txt` nhưng không bước nào tạo file after | plan:299 (C0) · plan:330-334 (C3a) · plan:362 (V8) | C0 chụp before. C3a và C5 không có lệnh `npm run stats > /tmp/opencode/stats-after.txt`. Tester ở C5 chạy `diff` ⇒ `diff: /tmp/opencode/stats-after.txt: No such file or directory`, exit 2 ⇒ V8 không chạy được như đã viết. | Thêm `cd /home/dietpi/soc-portal-gas && npm run stats` chụp vào `stats-after.txt` ở cuối C3a; ghi "stats sẽ đổi nếu số test đổi" hoặc bỏ mệnh đề diff |
| PA1-11 | PA1 | C1f chỉ nêu `readonly-guard-core.mjs` + 3 file test; `plan-gate-core.mjs:17 GATED_AGENT = "se-coder"` và `lead-contract.ts:39,45,64,226,271,299` không có thao tác | plan:319 · `/root/.pi/agent/extensions/plan-gate-core.mjs:17` · `lead-contract.ts:271` | "cập nhật fixture 3 file test" không phủ 2 file nguồn. Thi hành đúng chữ C1f ⇒ `GATED_AGENT` vẫn `se-coder`. Sau C4 không còn agent `se-coder` ⇒ cổng plan theo `issue_ref` **không còn chặn ai**: launch `builder` với plan chưa duyệt ⇒ `skip`. Đây là hạ tầng Phase 1.5 của chính plan này. V18 bắt được (grep `= 0`) nhưng sau khi C1f khai xanh; nếu C1f "xanh" theo nghĩa tester chỉ chạy 3 lệnh `node --test` thì không phát hiện. Thêm: `lead-contract.ts:334-343` đang dựa `classifyMagpie` cho `reviewer-N` ⇒ sửa core phải giữ nguyên verdict `lead-only` (test `:176-179`). | C1f liệt kê tường minh: đổi `GATED_AGENT` thành `builder` + ca ĐỎ (`agent: "builder"`, plan FAIL ⇒ deny; `agent: "se-coder"` ⇒ skip); đổi chuỗi prompt/`deny` ở `lead-contract.ts:39,45,64,226,271,299` (`se-coder`→`builder`, `se-tester`→`tester`, `se-devops`/`se-documenter`→`builder`); probe `node --test plan-gate-core.test.mjs` phải có case gate chặn `builder` |
| PA1-12 | PA1 | Regex `…\|scout` quét 4 file `soc-portal-gas` đang sống; từ `scout` thường gặp trong tài liệu (không đo được được nội dung các dòng) | plan:367 (V13) · plan:330 (C3a) · plan:273 (AC14 "KHÔNG sửa `docs/audit`") | 4 match hiện có của V13 là `.flowly/project.json`, `docs/AGENT-EVAL.md`, `docs/VERIFICATION.md`, `PROGRESS.md`. Nếu một dòng chỉ chứa `scout` (từ thường) thì C3a phải sửa dòng đó về `= 0` mới qua V13. Tôi không đọc được các dòng đó (guard chặn `sed`) ⇒ ghi là **rủi ro chưa đo**, không khẳng định đỏ. | C0 đếm `grep -rnoE '\bscout\b'` trên 4 file; nếu là từ thường thì đổi regex các probe thành `group/scout\|scout\.md\|\bscout\b` có chú thích, hoặc loại từ đó khỏi danh sách file; ghi rõ vào AC14 |
| PA1-13 | PA1 | V16 bắt `LESSONS.md` không còn id cũ, nhưng `LESSONS.md` là lịch sử có neo `repo:` và R6 chính plan bảo "giữ nội dung bài học" | plan:370 (V16) · plan:338-339 (C3c) · plan:384 (R6) · `/home/dietpi/agent-memory/LESSONS.md:32,146,175,177,270` | 5 dòng có id cũ, đều là bài học/tên kênh. Muốn V16 xanh phải sửa cả 5 dòng trong sổ bài học, trong đó `:146` là **lệnh tái lập** của một bài học (`…/<runId>-se-planner-0/replies`), `:177` trích nguyên văn thông báo guard. Đổi `se-planner` thành `brainstormer` trong `:146` ⇒ `check-lessons.mjs` không kiểm neo này nhưng "lệnh tái lập" trở nên sai với kênh cũ. Mâu thuẫn với "nếu neo hỏng thì cập nhật đường dẫn có thật … không xoá bài". | Chọn một: (a) V16 chỉ grep `AGENTS.global.md` + các dòng không phải bài học; hoặc (b) khai rõ 5 dòng được sửa/không sửa từng dòng, `:146` giữ nguyên tên kênh cũ, và `:177` sửa theo guard mới |
| PA1-14 | PA1 | AC20 THEN bảo Lead "không tự ý đổi `brainstormer/builder/tester`", nhưng C1a (plan:307) lại để Lead chạy 3 lệnh `group set … id=` đó | plan:232-236 (AC20) · plan:307 (C1a) · D3 plan:58 | Câu THEN vẫn còn (ROUND 1 đã nêu trong PA0-3). Kịch bản: user duyệt, Lead chạy C1a xong ⇒ AC20 sai theo đúng chữ ("Lead không tự ý đổi … — 3 lệnh đó chỉ được thi hành sau khi user duyệt") ⇒ phải đọc lại cả câu mới đúng. | Viết: "Lead chỉ chạy 3 lệnh `group set` ở C1a sau khi có cụm duyệt; ngoài 3 lệnh đó Lead không đổi group nào khác ngoài `reviewer-1..3`" |

**Không kiểm:** chạy `check-plan.js`, `sha256sum`, `git -C …` (guard chặn) · `magpie` (không gọi) · không đọc được nội dung dòng có `scout` ở 4 file `soc-portal-gas`, `machine-setup`, `lead-contract.ts` đầy đủ, `se-planner.md`/`se-plan-reviewer.md` (để đối chiếu "chép + đổi name/model") · không chạy `node --test`, `npm test`, `audit-pins.sh --probe` · không kiểm `magpie library sync` có giữ phần ngoài khối `magpie:begin/end` không · không kiểm 2 anchor bằng `git show` (guard chặn `sed`); đã đọc lại trực tiếp: `readonly-guard-core.mjs:10,43,437` ✓, `plan-gate-core.mjs:17`, `providers.json:4419` ✓, `audit-pins.sh:140-141,390` ✓, `models.json:11,52,72,98` ✓, `LESSONS.md:146` ✓, `AGENTS.md:171` (soc-portal-gas) — không đọc lại, tin dossier · `backups/` có trong `.gitignore` ⇒ không vào git.

**Kết luận: FAIL (PA0=0, PA1=6, PA2=1).** Vòng 1: 15/16 đã sửa. Chặn: PA1-11 (gate plan theo `issue_ref` mất tác dụng sau khi `se-coder` bị xoá), PA1-12/13 (hai probe `= 0` không xanh được như đã viết, PA1-12 chưa đo), PA1-10 (V8 chạy không được), PA1-9 (backup lộ), PA1-14 (AC20 tự mâu thuẫn). Sửa PA1-11..14 là sửa chữ trong plan; PA1-12 cần một lệnh đếm ở C0.

> Verdict ROUND 2 persist nguyên văn từ `se-plan-reviewer` run `19bf6898`. Theo luật 2 vòng: Lead escalate lên user, không tự mở vòng 3.


---

## Thẩm định plan

PLAN-AUDIT: PASS
ROUND: 3

Re-check trọng hẹp theo quyết định user sau 2 vòng: chỉ xác nhận 6 PA1 (PA1-9..14) + PA2-3 của verdict ROUND 2 đã được Lead áp đúng vào plan; không audit lại toàn bộ, không săn finding mới. Gate: `PLAN-CHECK: OK (0 errors)` do Lead chạy trên bản gated sha256 `9b40af9e…` (khối `## Thẩm định plan` trống lúc chạy) — tin số này, không chạy lại. Hai phép đo của Lead ở PA1-12 đã được tôi đọc lại độc lập và khớp (chi tiết dưới).

| # | Trạng thái | Bằng chứng (file:line) | Ghi nhận |
|---|---|---|---|
| PA1-9 | **ĐÃ SỬA ĐỦ** | C0 plan:299 · AC26 plan:278-284 · C4 plan:341 · V21 plan:379 | C0: `cp -p /root/.config/magpie/providers.json /root/.config/magpie/providers.json.bak-4role-20261201T031800Z` (tiền lệ `.bak-before-role-groups`), tường minh "KHÔNG copy vào `agent-memory/`". AC26 THEN có probe `test -s /root/.config/magpie/providers.json.bak-4role-20261201T031800Z` exit 0 và rollback `cp -p` ngược "sau khi user duyệt". C4 backup lại ngay trước `rm`. Đích mới đúng như user quyết. |
| PA1-10 | **ĐÃ SỬA ĐỦ** | C0 plan:299 · C3a plan:330-334 · V8 plan:366 | C0 sinh `stats-before.txt` (ghi rõ "bản after do C3a sinh"); probe cuối C3a: `npm run stats > /tmp/opencode/stats-after.txt`; V8 diff before/after bằng 0 kèm chú thích PA1-10. Chuỗi sinh→so khớp khép kín. |
| PA1-11 | **ĐÃ SỬA ĐỦ** | C1f plan:319 · AC22 plan:253 · V19 plan:377 · V18 plan:376 | C1f và AC22 nêu tường minh `plan-gate-core.mjs:17 GATED_AGENT "se-coder"→"builder"`, `lead-contract.ts:39,45,64,226,271,299,327` (đúng 7 dòng, gồm cả `:327` mà ROUND 2 đề xuất thiếu), ca ĐỎ `agent: "builder"` + plan chưa duyệt ⇒ deny, `agent: "se-coder"` không còn gated, giữ verdict `lead-only` cho `reviewer-N` qua `classifyMagpie` (test `:176-179` không đổi). V19 bắt case ĐỎ; V18 grep `= 0` trên cả 2 file nguồn. |
| PA1-12 | **ĐÃ SỬA ĐỦ** | C2b plan:327 · C3b plan:335 · C5 plan:349 · V12 plan:366 · V13 plan:367 · V15 plan:369 · V17 plan:371 · V18 plan:376 | Regex mới có ngữ cảnh vai (`group/scout\|scout\.md\|"scout"\|'scout'\|`scout`\|\(scout\|/scout\b\|vai scout\b`) áp nhất quán trong các probe `= 0` nêu trên. Tôi đọc lại độc lập 2 dòng Lead đo: `soc-portal-gas/PROGRESS.md:247` ("…quay lại mỗi đợt scout.") — KHÔNG match regex mới (không `group/scout`, không `"scout"`, không `/scout`, không `vai scout`) ✓; `soc-portal-gas/tests/readonly-guard.test.js:172` (`assert.equal(core.roleOf(SCOUT), "scout");`) — VẪN match qua `"scout"` ✓, và dòng này thuộc fixture C3a sửa nên V13 xanh được. Hai phép đo của Lead khớp thực tế. |
| PA1-13 | **ĐÃ SỬA ĐỦ** | V16 plan:374 · C3c plan:339-341 · R6 plan:384 | V16 chỉ grep `AGENTS.global.md` (`= 0`) + một grep nhắm đúng dòng Luật (`giao subagent se-coder/se-tester/se-devops` `= 0`) — probe riêng cho `:177` như yêu cầu. C3c xử lý TỪNG DÒNG: `:32` giữ · `:146` giữ tên kênh cũ + ghi chú `(id trước 4-role)` · `:175`/`:270` giữ (Triệu chứng) · `:177` sửa sang `builder`/`tester`; luật "chỉ sửa dòng Luật, không sửa Triệu chứng/Lệnh tái lập, không xoá bài"; `check-lessons.mjs` trước/sau. Kỳ vọng V16 ghi rõ 4 dòng lịch sử giữ nguyên. Không còn mâu thuẫn với R6. |
| PA1-14 | **ĐÃ SỬA ĐỦ** | AC20 THEN plan:237 · C1a plan:307 · A1 plan:288 | THEN mới: "Lead chỉ chạy đúng 3 lệnh `group set … id=` ở C1a sau khi có cụm duyệt đó, và ngoài 3 lệnh đó cùng `reviewer-1..3` (§4.9) Lead không đổi group nào khác (A1/D3 — PA1-14)". Không còn mâu thuẫn với C1a; khớp A1 và D3. |
| PA2-3 | **ĐÃ SỬA ĐỦ** | C5 plan:349 | Probe `for r in 1 2 3; do /root/.local/bin/magpie group show reviewer-$r; done` có trong C5; V4 plan:358 giữ kỳ vọng model. |

**Ghi nhận phụ (không chặn, không phải finding mới):** (1) V21 chỉ probe `test -s` cho snapshot group, probe `providers.json.bak-…` nằm ở THEN của AC26 — đủ theo yêu cầu gốc của PA1-9 nhưng người thi hành ở C5 nên chạy cả probe AC26. (2) Regex ở probe C3c/V16 (agent-memory) là bản hẹp hơn (thiếu các biến thể `"scout"`/`(scout`…): vô hại hiện tại vì dòng `AGENTS.global.md:24` chứa `(scout, se-planner, …)` sẽ bị C3c viết lại (chứa id cũ `se-planner` nên probe vẫn bắt), nhưng nếu sau này AGENTS.global.md xuất hiện `scout` có ngữ cảnh mà không kèm id cũ thì probe hẹp này không thấy — ghi lại để Lead biết khi thi hành.

**Không kiểm:** không chạy lại `check-plan.js`/sha256 (tin số Lead) · không đọc `plan-gate-core.mjs`/`lead-contract.ts` trực tiếp (xác nhận qua chữ plan + ca ĐỎ, đúng phạm vi re-check trọng hẹp) · không chạy bất kỳ test/lệnh mutation nào.

**Kết luận: PASS — 7/7 mục ĐÃ SỬA ĐỦ (6 PA1 + PA2-3), 0 PA0, 0 PA1 mới trong phạm vi re-check.** Plan đủ điều kiện trình user duyệt.

> Verdict ROUND 3 (re-check trọng hẹp) persist nguyên văn từ `se-plan-reviewer` run `74444496`. User duyệt plan trong lúc re-check chạy ("duyệt", sau khi plan r3 được công bố); các lệnh magpie mutating được trình duyệt nguyên văn riêng theo AC20. C0 (baseline, không mutation) đã chạy: `groups-before.txt` sha256 `b5ee018e…` ×2 bản, `providers.json.bak-4role-20261201T031800Z` sha256 `e2cbeaed…` = gốc, `stats-before.txt` exit 0 (2437 tests · 2424 pass / 0 fail / 13 skipped), file plan 11-27 sạch.

## Receipt L1 (Lead ghi, builder persist)

- C1b/C1c — `se-coder` run `ffce128f` (complete, 25 tool calls): tạo `brainstormer.md` (13228 B), `builder.md` (5667 B), `tester.md` (3666 B); sửa `reviewer-1/2/3.md` (6736 B) thêm "Chế độ C — Phase 1.5 Plan audit". Lead kiểm lại: model line đúng 6/6, OLD-ID trong 6 file = 0, CR=0 BOM=0, backup `.bak-4role-20261201` ×6.
- C1a — 3 lệnh đã duyệt exit 0; `group set <id> id=` đổi id nhưng giữ `name` cũ ⇒ Lead thêm `group set <id_mới> name=<id_mới>` cho cùng 3 group. Probe: members/routing/stays/effort của `brainstormer/builder/tester` KHỚP snapshot `groups-before.txt`.
- C1d — `audit-pins.sh --probe` exit 1 với đúng 6 FAIL (3 agent file cũ × {no routing group, missing from models.json}) — dự kiến trước C1e/C4; không FAIL cho id mới ⇒ không thêm exception. Backup `audit-pins.exceptions.bak-4role-20261201T031800Z` sha256 = gốc.

## Receipt L2 (builder persist C1e/C1f, 2026-12-01)

- **C1f — A-thu hẹp (supervisor chốt; loại B và C):** `readonly-guard-core.mjs` `roleOf` fail-closed. Whitelist ghi tường minh `{group/builder, group/lead-coordinator, group/free-pool, group/new, group/auto-deepseek-v4x}`; mọi `magpie/group/<id>` khác ⇒ `reader-unknown` ⇒ DENY `write`/`edit`. Không nêu literal id cũ nào (V18 giữ nguyên regex), nên file agent cũ còn sót tới C4 — kể cả `scout.md` — tự động mất quyền ghi. Vai: `reviewer` (reviewer-N + plan-reviewer cũ) được ghi DUY NHẤT khối `## Thẩm định plan`; `reviewer-legacy` (id reviewer không phải reviewer-N) chỉ-đọc tuyệt đối; `brainstormer`/`tester`/`debate` chỉ-đọc.
- **Ca ĐỎ mới (readonly-guard-core.test.mjs):** `ALLOW (AC23): reviewer-1 nối verdict vào khối ## Thẩm định plan…` · `DENY (AC23, ca ĐỎ): reviewer-1 ghi ra ngoài khối ## Thẩm định plan ⇒ deny` · `DENY (AC22, ca ĐỎ): tester và brainstormer gọi write/edit đều bị chặn` · `DENY (A-thu hẹp): id group lạ (reader-unknown) gọi write ⇒ deny` · `ALLOW (A-thu hẹp): group trong whitelist writer giữ nguyên quyền ghi (free-pool)`. Ca "id group lạ" dùng `magpie/group/ghost-role` — không dùng được literal id cũ trong file test vì chính V18 cấm.
- **C1e models.json:** 11 match còn lại (2 match `group/se-planner`/`group/se-tester` đã tự biến mất ở C1a vì `models.json` do magpie sinh lại từ group). `modelOverrides` `group/se-coder`→`group/builder`; 5 entry của group bị C4 xoá (`se-plan-reviewer`, `se-reviewer`, `se-documenter`, `se-devops`, `scout`) bị XOÁ khỏi catalogue thay vì đổi tên — không tồn tại id mới 1:1, đổi tên sẽ tạo id trùng với entry sẵn có. `JSON.parse` OK, grep id cũ `= 0`, indent 2 spaces giữ nguyên.
- **C1f plan-gate/lead-contract:** `plan-gate-core.mjs:17` `GATED_AGENT` `"se-coder"`→`"builder"`; `lead-contract.ts` 8 dòng (7 dòng plan:319 + `:352` mà V18 bắt buộc). Ca ĐỎ mới: `6b. GATE builder (PA1-11, ca ĐỎ): builder + plan chưa duyệt ⇒ deny; vai ngoài gate ⇒ skip`. Ca "agent cũ không còn gated" biểu diễn bằng `tester`/`brainstormer` ⇒ `skip` (literal id cũ bị V18 cấm trong chính file test).
- **Bằng chứng ĐỎ:** chạy bộ test MỚI với core CŨ (`.bak-4role-20261201`) trong `/tmp/opencode/redcheck`: readonly-guard 12 fail/exit 1; plan-gate 15 fail/exit 1.
- **Giới hạn `tester` với máy guard (phát hiện L2, ngoài scope sửa):** `tester` (run `237652f2`) bị `readonly-guard` chặn `node --test`/`node -e`/`for`/redirect/`$(...)` — `readonly-guard-core.mjs:227-229` chỉ cho `node --version` với vai chỉ-đọc (hành vi cũ giữ nguyên, không phải regression). Tester chạy được: đếm `test(` = 33/18/25, CR=0/BOM absent trên 8 file, `git diff --no-index --numstat` từng file so với `.bak-4role-20261201` (317 dòng đổi), 5 ca ĐỎ mới. Tester KHÔNG chạy được 3 suite ⇒ bằng chứng V19/V20 lấy từ log builder `/tmp/opencode/l2-ext.log` (33/18/25 pass exit 0, JSON OK). Hệ quả cho C5/V19: **cổng chạy test do builder chạy, tester chỉ thẩm định bằng chứng tĩnh**; không mở rộng allowlist guard trong plan này.

## Receipt L2b (C2a) — builder, 2026-12-01

Policy repo `agent-skills-collection` 2.6 → 3.0 với đúng 4 vai. Không đụng `docs/plans/**` (ngoài receipt này), `archive/`, `reports/`, `actions-runner/`, `*.bak-*`; không chạy lệnh `magpie` nào; không đụng `/root/.pi/**` hay `/root/.config/**`.

### File đã sửa + số dòng đổi

| File | +/− (`git diff --numstat`) | Nội dung |
|---|---|---|
| `skills/multi-agent-orchestration/SKILL.md` | 45 / 43 | version `"2.6"`→`"3.0"`, description 4 vai, §1 exception A/B, §2 tier table + pipeline + 5 rule gate, §3 adjudication, §4 roster + §4.9 danh sách role bị cấm đổi group, §5 invariant "one writer", checklist #6/#16/#17/#19, references |
| `skills/multi-agent-orchestration/references/phase-execution.md` | 26 / 18 | Phase 1 `brainstormer`, thêm bullet Phase 1.5 (Chế độ C + `## Thẩm định plan`), Phase 2 `builder`, Phase 3 viết lại (builder chạy suite, tester chấm tĩnh), Phase 4 roster `reviewer-1..3`, AC-fidelity duty gán theo call, Phase 5 `builder` |
| `skills/multi-agent-orchestration/references/runtime-adapters.md` | 37 / 31 | bảng id vai (7 dòng cũ → 4 vai + roster), bỏ dòng `scout`, `group/builder` trong mọi ví dụ `magpie group set`/`grep`, Model 2 + Model 3 fallback đổi sang vai mới, bỏ `se-reviewer` khỏi roster |
| `skills/multi-agent-orchestration/references/progress-and-recovery.md` | 9 / 9 | bảng "Vai bị giết" giữ nguyên số đo (7/4/1) nhưng bỏ id cũ; bảng hard-cap: read-only = `brainstormer`/`tester`/`reviewer-1..3`, mutation-capable = `builder` (duy nhất); đoạn phân loại theo `tools:` viết lại cho `tester` (readonly-guard chặn `node --test`) và `builder` |
| `skills/multi-agent-orchestration/references/phase-0-design.md` | 2 / 2 | `se-planner` → `brainstormer` |
| `skills/multi-agent-orchestration/references/skill-selection.md` | 1 / 1 | roster bỏ `+ se-reviewer` |
| `skills/multi-agent-orchestration/scripts/audit-pins.sh` | 1 / 1 | **chỉ** literal trong comment usage (`group/builder`); logic 0 dòng đổi |
| `skills/multi-agent-orchestration/scripts/audit-pins.exceptions` | 1 / 2 | `:11` → `group/builder autoclaw/zai_auto -> deepseek`; **xoá** dòng `:12` `group/se-devops …` (phần máy thuộc C4) |
| `skills/magpie-ops/SKILL.md` | 1 / 1 | `:169` `grep 'group/builder'` |
| `skills/magpie-ops/scripts/probe-groups.sh` | 1 / 1 | `:6` usage `--group builder` |
| `skills/magpie-ops/tests/test_pi_only_orchestration.py` | 32 / 6 | fixture mặc định `magpie/group/builder` / `ids=("group/builder",)` / `group_id="builder"`; `:229` → `pi agent 'builder'`; thêm param `agent_id`; **ca ĐỎ mới** `test_red_legacy_role_id_is_rejected` |
| `skills/deepseek-buff/SKILL.md` | 1 / 1 | `:21` `(builder, base3)` |
| `SKILLS.md` | 2 / 2 | cột Source của `systematic-debugging`/`codebase-explorer`: `scout` → `brainstormer` |
| `README.md` | 0 | **không sửa** — `grep -nE 'reviewer|planner|coder|tester|devops|documenter|scout|builder|brainstormer' README.md` không in dòng nào (không mô tả vai) |
| `scripts/blast-radius.sh`, `scripts/progress-watchdog.sh` | 0 | **không sửa** — `grep -nE 'se-planner|…|scout' <2 file>` exit 1 (không chứa id vai) |
| `docs/plans/2026-12-01-four-role-orchestration.md` | receipt này | |

Backup `.bak-4role-20261201` cùng thư mục cho **13/13** file đã sửa (`cp -p`, chỉ tạo khi chưa có).

### Self-test nguyên văn

```
$ cat /tmp/opencode/l2b-c2a-grep.log
$ grep -rlE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' skills/ README.md SKILLS.md | grep -v '\.bak-' ; echo "exit=$?"
exit=1                       # không in dòng nào — 0 file khớp

$ python3 -m unittest discover -s skills/magpie-ops/tests -v > /tmp/opencode/l2b-c2a.log 2>&1; echo "exit=$?"
exit=0
$ grep -E '^Ran |^OK$|^FAILED' /tmp/opencode/l2b-c2a.log
Ran 61 tests in 4.230s
OK
# 61 test = 60 baseline + 1 ca ĐỎ mới (đếm `def test_`: test_pi_only_orchestration 16→17, test_skill_source_check 44; không test nào bị xoá)

$ bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe > /tmp/opencode/l2b-c2a-auditpins.log 2>&1; echo "exit=$?"
exit=1
$ grep '^FAIL' /tmp/opencode/l2b-c2a-auditpins.log
FAIL  pi agent 'se-coder': no routing group group/se-coder
FAIL  pi agent 'se-coder': model 'group/se-coder' is missing from /root/.pi/agent/models.json
FAIL  pi agent 'se-planner': no routing group group/se-planner
FAIL  pi agent 'se-planner': model 'group/se-planner' is missing from /root/.pi/agent/models.json
FAIL  pi agent 'se-tester': no routing group group/se-tester
FAIL  pi agent 'se-tester': model 'group/se-tester' is missing from /root/.pi/agent/models.json
6 problem(s) — delegation will fail or route to the wrong family.
# đúng 6 FAIL / 3 agent file cũ (C1e xoá entry khỏi models.json nên group cũng mất), như kỳ vọng trước C4;
# không FAIL nào cho id mới ⇒ exceptions không cần thêm dòng ngoài `group/builder`.

$ grep -n '^version:' skills/multi-agent-orchestration/SKILL.md   # (không khớp — version nằm dưới metadata)
$ grep -n '  version:' skills/multi-agent-orchestration/SKILL.md
7:  version: "3.0"

$ head -c3 skills/multi-agent-orchestration/SKILL.md | od -An -tx1
 2d 2d 2d                     # "---" ⇒ BOM absent

$ for f in $(git status --short | awk '{print $2}' | grep -v '\.bak-' | grep -v '/$'); do printf '%s CR=%s\n' "$f" "$(tr -cd '\r' < "$f" | wc -c)"; done
SKILLS.md CR=0
skills/deepseek-buff/SKILL.md CR=0
skills/magpie-ops/SKILL.md CR=0
skills/magpie-ops/scripts/probe-groups.sh CR=0
skills/magpie-ops/tests/test_pi_only_orchestration.py CR=0
skills/multi-agent-orchestration/SKILL.md CR=0
skills/multi-agent-orchestration/references/phase-0-design.md CR=0
skills/multi-agent-orchestration/references/phase-execution.md CR=0
skills/multi-agent-orchestration/references/progress-and-recovery.md CR=0
skills/multi-agent-orchestration/references/runtime-adapters.md CR=0
skills/multi-agent-orchestration/references/skill-selection.md CR=0
skills/multi-agent-orchestration/scripts/audit-pins.exceptions CR=0
skills/multi-agent-orchestration/scripts/audit-pins.sh CR=0
docs/plans/2026-12-01-four-role-orchestration.md CR=0

$ git status --short | grep -v '\.bak-'   # (13 M + plan untracked; không còn __pycache__)
```

Bằng chứng ca ĐỎ là ca thật (không vacuous) — cùng test, đổi `agent_id=LEGACY_ROLE_ID` → `agent_id=None` (fixture đã migrate xong):

```
$ cd skills/magpie-ops/tests && python3 -m unittest _red_probe_tmp.GuardTest.test_red_legacy_role_id_is_rejected -v ; echo exit=$?
exit=1
AssertionError: 0 != 1 : OK    1 pi agents, 1 router models — all pins resolve.
FAILED (failures=1)
```

(file `_red_probe_tmp.py` là bản sao tạm, đã xoá ngay sau khi chạy — log `/tmp/opencode/red-probe.log`.)

### Quyết định ngữ nghĩa

1. **`se-planner` → `brainstormer`** (Phase 1, read-only). Mọi chỗ "planner" trong prose giữ nguyên là từ chung.
2. **`se-plan-reviewer` → `reviewer-1..3` "Chế độ C"** (Phase 1.5, read-only). Verdict vẫn là **lần ghi duy nhất** của auditor: khối `## Thẩm định plan` (rule 5 + checklist #16 giữ nguyên nghĩa, chỉ thêm "Chế độ C, `reviewer-1..3`"). Không tạo vai thứ 5.
3. **`se-reviewer` → gộp vào roster `reviewer-1..3`.** Nhiệm vụ riêng của `se-reviewer` (giữ contract/AC view, merge finding và dispose) không bị mất: nó thành **AC-fidelity duty gán theo từng call** cho một `reviewer-N` (phase-execution.md:85-88), đúng luật "duties are assigned per call" của §4. Không phát minh vai mới.
4. **`se-coder` + `se-documenter` + `se-devops` → `builder`** (writer duy nhất/cwd). Hệ quả đã ghi rõ trong text: `builder` gánh cả product source lẫn máy (findings `environment`), nên đoạn "machine-mutating, product-read-only" của `se-devops` trong `progress-and-recovery.md` được viết lại (không còn đúng khi product và machine cùng một writer); `environment` findings route về `builder`.
5. **`se-tester` → `tester` (read-only, bằng chứng tĩnh).** Phase 3 viết lại theo đúng ràng buộc máy đã đo ở Receipt L2 (`readonly-guard-core.mjs` chỉ cho `node --version` với vai chỉ-đọc): `builder` chạy suite + gate chain và đính raw output; `tester` **không chạy lại** suite, nó chấm `probeStatus` tĩnh từ bằng chứng thô đó, và "claim không có raw output ⇒ `not-run`, never `passed`". Sửa luôn mâu thuẫn còn lại ở §1 rule 2 (heavy phase "the tester driving headless Chromium/CDP" → `builder`) và ở fallback Model 3 (`runtime-adapters.md:294-303`).
6. **`scout` → xoá mention, không đổi sang vai mới.** Quy tắc: nếu ngữ cảnh là "vai chỉ-đọc đi khảo sát" thì thay bằng `brainstormer` (đúng vai khảo sát read-only mới); nếu là hàng bảng role (runtime-adapters "recon (optional) | `scout.md` | `group/scout`") thì **xoá dòng** vì 4 vai không có recon. Exception B (parallel): cặp cũ "`scout` dossier ‖ `se-planner`" thành "`reviewer-N` dossier ‖ `brainstormer`", và ghi rõ `builder` không bao giờ nằm trong cặp song song. `SKILLS.md` cột Source (`scout` là provenance của 2 skill) → `brainstormer`.
7. **`progress-and-recovery.md:61`** là số đo lịch sử (7/4/1 run bị kill): **giữ nguyên số đo**, bỏ id cũ vì id cũ không còn tồn tại trên máy — thay bằng "vai audit plan 7 · vai khảo sát/lập plan 4 · vai review 1".
8. **Fixture ĐỎ chống dương tính giả với chính V12:** literal id cũ trong test file sẽ làm chính probe V12 đỏ, nên id được dựng bằng `LEGACY_ROLE_ID = "-".join(("se", "coder"))` (không dùng `+` vì CPython constant-fold thẳng vào `.pyc`, và `__pycache__` không nằm trong `.gitignore` ⇒ `grep -r` sẽ khớp file biên dịch). Đã kiểm: sau khi chạy suite, `strings skills/magpie-ops/tests/__pycache__/*.pyc | grep -c 'se-coder'` = `0`, V12 vẫn exit 1.
9. **`audit-pins.exceptions`:** chỉ 1 dòng `group/builder …` còn lại. Dòng `group/se-devops …` bị xoá theo đúng scope C2a (C4 lo phần máy); nếu sau C4 group `builder` không còn member `autoclaw/zai_auto` thì dòng này chỉ còn là khai báo thừa vô hại (script chỉ tra theo `(gid, member)` thực có).

### NOT RUN

- `npm run lint:skills` — repo này **không có** `package.json`/`Makefile` (README nhắc "if present"); không có cổng lint nào để chạy. Không tự tạo.
- Không chạy lệnh `magpie` nào (ràng buộc task) ⇒ `audit-pins.sh --probe` dùng catalogue/router read-only sẵn có, exit 1 với 6 FAIL như trên.
- Không chạy `magpie group show` cho 3 id mới ⇒ chưa xác nhận member/family của `brainstormer`/`builder`/`tester` tại thời điểm này (việc của C5/V4).

### Ghi nhận phụ (không chặn)

- `skills/magpie-ops/tests/__pycache__/` là artifact không được `.gitignore` — mỗi lần chạy suite lại sinh ra, làm dòng `for f in $(git status --short …)` của self-test in thêm 1 dòng lỗi `tr: Is a directory`. Đã xoá trước khi kết thúc; **không** thêm `.gitignore` vì ngoài phạm vi file của C2a.
- LSP báo `bash-language-server`/`basedpyright` chưa cài trong môi trường này — environment-only, không liên quan nội dung file đã sửa.

## Receipt L2c (C2b-prep) — builder, 2026-12-01

Soạn `/tmp/opencode/instructions-4role.md` từ `/root/.config/magpie/library/instructions.md`, **chỉ đổi đúng 2 dòng**. Không chạy lệnh `magpie` nào; không sửa `/root/.pi/agent/AGENTS.md`; không ghi vào `/root/.config/**` (chỉ đọc). Plan backup `.bak-4role-20261201` đã có sẵn (97860 B, 10:31) — không tạo thêm, không đè.

### Backup nguồn (dùng lại, không copy đè)

```
$ sha256sum /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z /root/.config/magpie/library/instructions.md
56d802ac1ac28382ddcf8f71b80bcb08ba2c5c1e3c17a7cfcb1cbb74ab2f53a8  /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z
56d802ac1ac28382ddcf8f71b80bcb08ba2c5c1e3c17a7cfcb1cbb74ab2f53a8  /root/.config/magpie/library/instructions.md
```
Backup = bản gốc (`56d802ac…`), **35 dòng** (`wc -l`). Rollback C2b dùng đúng đường dẫn này.

### Diff nguyên văn (2 dòng đổi, không dòng nào khác)

```
$ diff /root/.config/magpie/library/instructions.md /tmp/opencode/instructions-4role.md; echo "diff_exit=$?"
19c19
< - **Tier (Lead chốt, hậu quả × phạm vi; số bước/file chỉ là tín hiệu):** `read-only` ⇒ tự đọc, không trần lệnh; `standard` ⇒ 1 worker tự chạy self-test command+exit+output (redact secrets), chưa chạy ⇒ NOT RUN + lý do, cấm khai PASS, Lead chạy lại có điều kiện; `critical` ⇒ pipeline đủ, audit khác family (xác minh lúc launch) + user duyệt; thiếu lựa chọn ⇒ BLOCKER; chưa rõ ⇒ hỏi/nâng tier TRƯỚC mutation; tự gắn tier/thiếu `issue_ref` không là bằng chứng; cấm đổi routing/group mặc định, fallback chưa phép.
---
> - **Tier (Lead chốt, hậu quả × phạm vi; số bước/file chỉ là tín hiệu):** `read-only` ⇒ tự đọc, không trần lệnh; `standard` ⇒ 1 `builder` tự chạy self-test command+exit+output (redact secrets), chưa chạy ⇒ NOT RUN + lý do, cấm khai PASS, Lead chạy lại có điều kiện; `critical` ⇒ pipeline đủ, audit khác family (xác minh lúc launch) + user duyệt; thiếu lựa chọn ⇒ BLOCKER; chưa rõ ⇒ hỏi/nâng tier TRƯỚC mutation; tự gắn tier/thiếu `issue_ref` không là bằng chứng; cấm đổi routing/group mặc định, fallback chưa phép.
23c23
< - **Vai:** chỉ-đọc (scout, se-planner, reviewer-1..3, se-reviewer) cấm ghi file, trừ `## Thẩm định plan` của `se-plan-reviewer`; `se-tester` chỉ bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code.
---
> - **Vai:** đúng 4 vai — `brainstormer` (chỉ-đọc: survey + plan), `builder` (writer duy nhất/cwd: code, môi trường, docs, release), `reviewer-1..3` (read-only tuyệt đối, debate, Chế độ C — Phase 1.5 audit plan; quyền ghi duy nhất: khối `## Thẩm định plan` của plan đang chấm), `tester` (chỉ bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code; readonly-guard không cho chạy `node --test` ⇒ `builder` chạy suite, `tester` thẩm định bằng chứng tĩnh).
diff_exit=1                     # 1 là exit chuẩn của diff khi có khác biệt; CHỈ 2 dòng lệnh 19 và 23
```

Dòng 19 chỉ đổi cụm `1 worker` → `1 \`builder\``, phần còn lại của dòng giữ nguyên từng ký tự (đã kiểm bằng `diff` — không có khác biệt nào khác trên dòng đó).

### Self-test nguyên văn

```
$ wc -l /tmp/opencode/instructions-4role.md
35 /tmp/opencode/instructions-4role.md
exit=0
$ grep -c 'apiKey\|token' /tmp/opencode/instructions-4role.md
1
exit=0                        # dòng 26 = câu luật "Không lộ khoá: … API key, token, secret …", KHÔNG phải secret thật
$ grep -rEc 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md' /tmp/opencode/instructions-4role.md; echo "legacy_exit=$?"
0
legacy_exit=1                 # 0 match id cũ (grep -c in 0 + exit 1 vì không dòng nào khớp)
$ head -c3 /tmp/opencode/instructions-4role.md | od -An -tx1
 23 20 51                     # "# Q" — KHÔNG có BOM (không phải ef bb bf)
$ tr -cd '\r' < /tmp/opencode/instructions-4role.md | wc -c
0                             # LF thuần
$ grep -n 'brainstormer\|builder\|tester\|reviewer-1' /tmp/opencode/instructions-4role.md | cut -c1-140
19:- **Tier (Lead chốt, hậu quả × phạm vi; số bước/file chỉ là tín hiệu):** `read-only` ⇒ tự đọc, không trần l
23:- **Vai:** đúng 4 vai — `brainstormer` (chỉ-đọc: survey + plan), `builder` (writer duy nhất/cwd: code, môi trường, docs, r
$ grep -c "brainstormer" /tmp/opencode/instructions-4role.md   # probe C2b-prep (plan:328)
1
$ sha256sum /tmp/opencode/instructions-4role.md; wc -c /tmp/opencode/instructions-4role.md
c4cbc06620ec0242348d143dcc6bf4b35fe782e4215a9b89fec2b1f08a7be1cd  /tmp/opencode/instructions-4role.md
4367 /tmp/opencode/instructions-4role.md
```

### Ghi chú

- **Số dòng = 35**, không phải 36: `wc -l` của bản gốc cũng ra 35 (AC11 plan:155 và bước C2b-prep plan:327 ghi "36 dòng" là số đếm cũ, lệch 1 so với file thật). Receipt này dùng số đo thật `35`; **không sửa** text AC trong plan (frozen contract).
- `apiKey|token` = **1** chỉ vì dòng 26 là câu luật cấm lộ khoá; không có giá trị khoá/token thật nào trong file (không có chuỗi hex/base64 dài, không `Bearer`, không `sk-`).
- File đích chỉ nằm ở `/tmp/opencode/`; nguồn library và `~/.pi/agent/AGENTS.md` **chưa bị chạm** — việc `magpie library instructions set` + `sync` thuộc **C2b** và cần user duyệt nguyên văn (AC11/AC20).

## Receipt L2d (C2b, user duyệt 2026-12-01)

User duyệt **nguyên văn** đúng 2 lệnh (AC11/AC20). Đã chạy đúng 2 lệnh đó, không thêm lệnh `magpie` nào khác (không `group rm`, không `group set`).

### Điều kiện trước (kiểm trước khi mutation)

```
$ wc -l /tmp/opencode/instructions-4role.md
35 /tmp/opencode/instructions-4role.md
$ grep -rEc 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'"'"'scout'"'"'|`scout`|\(scout|/scout\b|vai scout\b' /tmp/opencode/instructions-4role.md; echo "legacy_exit=$?"
0
legacy_exit=1                 # 0 match id cũ
$ sha256sum /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z /root/.config/magpie/library/instructions.md
56d802ac1ac28382ddcf8f71b80bcb08ba2c5c1e3c17a7cfcb1cbb74ab2f53a8  /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z
56d802ac1ac28382ddcf8f71b80bcb08ba2c5c1e3c17a7cfcb1cbb74ab2f53a8  /root/.config/magpie/library/instructions.md
$ diff /root/.config/magpie/library/instructions.md /tmp/opencode/instructions-4role.md; echo "diff_exit=$?"
19c19
23c23
diff_exit=1                   # đúng 2 dòng 19/23 (như Receipt L2c)
```

### Backup AGENTS.md máy (trước `sync`)

```
$ cp -p /root/.pi/agent/AGENTS.md /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z; echo "cp_exit=$?"
cp_exit=0
$ sha256sum /root/.pi/agent/AGENTS.md /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z
522b46a333424f38c226feeb518aec0fdc19c6b3b74241bb57c5424593cb7b61  /root/.pi/agent/AGENTS.md
522b46a333424f38c226feeb518aec0fdc19c6b3b74241bb57c5424593cb7b61  /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z
```

### Lệnh 1 (user duyệt) — `library instructions set`

```
$ /root/.local/bin/magpie library instructions set /tmp/opencode/instructions-4role.md
SET_EXIT=0
✓ written into pi, omp
  what was there before is kept in /root/.config/magpie/backups/2026-12-01_11-42-25.729
```

Sau lệnh 1: `sha256sum /root/.config/magpie/library/instructions.md` = `c4cbc06620ec0242348d143dcc6bf4b35fe782e4215a9b89fec2b1f08a7be1cd`, 35 dòng — khớp sha của `/tmp/opencode/instructions-4role.md` (Receipt L2c).

### Lệnh 2 (user duyệt) — `library sync`

```
$ /root/.local/bin/magpie library sync
SYNC_EXIT=0
✓ written into opencode
  what was there before is kept in /root/.config/magpie/backups/2026-12-01_11-42-34.091
```

### Self-test nguyên văn

```
$ /root/.local/bin/magpie library instructions | tail -5; echo "show_exit=${PIPESTATUS[0]}"
- Bài học chỉ tồn tại khi có **cổng hoặc lệnh tái lập** chứng minh nó còn đúng.
- **Định tuyến:** lỗi **công cụ/harness/môi trường** ⇒ `/home/dietpi/agent-memory/LESSONS.md` (`node /home/dietpi/agent-memory/check-lessons.mjs`; đọc trước khi sửa vùng nóng); lỗi **code của repo** ⇒ `docs/LESSONS.md` của repo (`npm run audit:lessons`).
- Bản `fix` chạm mã nguồn phải kèm **test hồi quy** hoặc bài học có neo sống; lặp ≥ 2 lần cùng vùng ⇒ thêm **chiều cổng**, không chỉ test đơn lẻ.
- **Handoff cấp phiên:** 5 trường bắt buộc + cổng đóng phiên ở `CORE_RULES.md`.
- Ý tưởng dang dở chỉ trả lời trong chat — không lập plan/triển khai/ghi bền vững khi chưa yêu cầu.
show_exit=0
$ grep -c 'brainstormer' /root/.pi/agent/AGENTS.md
1
$ grep -rEc 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|"scout"|'"'"'scout'"'"'|`scout`|\(scout|/scout\b|vai scout\b' /root/.pi/agent/AGENTS.md /root/.config/magpie/library/instructions.md; echo "legacy_exit=$?"
/root/.pi/agent/AGENTS.md:0
/root/.config/magpie/library/instructions.md:0
legacy_exit=1                 # 0 match ở CẢ 2 file
$ grep -n 'đúng 4 vai' /root/.pi/agent/AGENTS.md | cut -c1-200
24:- **Vai:** đúng 4 vai — `brainstormer` (chỉ-đọc: survey + plan), `builder` (writer duy nhất/cwd: code, môi trường, docs, release), `reviewer-1..3` (read-only tuyệt đối, debate, 
$ grep -n 'magpie:begin\|magpie:end' /root/.pi/agent/AGENTS.md
1:<!-- magpie:begin · written by magpie from its Library -->
37:<!-- magpie:end -->
$ sha256sum /root/.pi/agent/AGENTS.md /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z
76322812f0ccab8ff7d4f16ac95e0dc988c1b577c9aef82b148c949bc781927e  /root/.pi/agent/AGENTS.md
522b46a333424f38c226feeb518aec0fdc19c6b3b74241bb57c5424593cb7b61  /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z
```

Read-back roster (không chỉ `tail -5`):

```
$ /root/.local/bin/magpie library instructions | grep -n 'đúng 4 vai' | cut -c1-160; echo "rb_exit=${PIPESTATUS[0]}"
23:- **Vai:** đúng 4 vai — `brainstormer` (chỉ-đọc: survey + plan), `builder` (writer duy nhất/cwd: code, môi trường, docs, release), `reviewer-1
rb_exit=0
```

### V17 (probe plan:375) — nguyên văn

```
$ bash -c "test \"\$(grep -rlE 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|\"scout\"|'scout'|`scout`|\(scout|/scout\b|vai scout\b' /root/.pi/agent/AGENTS.md /root/.config/magpie/library/instructions.md | wc -l)\" = 0"; echo "V17_EXIT=$?"
V17_EXIT=0
```

### Diff AGENTS.md trước/sau — chỉ 2 dòng trong khối, marker còn nguyên

```
$ diff /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z /root/.pi/agent/AGENTS.md
20c20
< - **Tier (Lead chốt, hậu quả × phạm vi; số bước/file chỉ là tín hiệu):** `read-only` ⇒ tự đọc, không trần lệnh; `standard` ⇒ 1 worker tự chạy self-test command+exit+output (redact secrets), chưa chạy ⇒ NOT RUN + lý do, cấm khai PASS, Lead chạy lại có điều kiện; `critical` ⇒ pipeline đủ, audit khác family (xác minh lúc launch) + user duyệt; thiếu lựa chọn ⇒ BLOCKER; chưa rõ ⇒ hỏi/nâng tier TRƯỚC mutation; tự gắn tier/thiếu `issue_ref` không là bằng chứng; cấm đổi routing/group mặc định, fallback chưa phép.
---
> - **Tier (Lead chốt, hậu quả × phạm vi; số bước/file chỉ là tín hiệu):** `read-only` ⇒ tự đọc, không trần lệnh; `standard` ⇒ 1 `builder` tự chạy self-test command+exit+output (redact secrets), chưa chạy ⇒ NOT RUN + lý do, cấm khai PASS, Lead chạy lại có điều kiện; `critical` ⇒ pipeline đủ, audit khác family (xác minh lúc launch) + user duyệt; thiếu lựa chọn ⇒ BLOCKER; chưa rõ ⇒ hỏi/nâng tier TRƯỚC mutation; tự gắn tier/thiếu `issue_ref` không là bằng chứng; cấm đổi routing/group mặc định, fallback chưa phép.
24c24
< - **Vai:** chỉ-đọc (scout, se-planner, reviewer-1..3, se-reviewer) cấm ghi file, trừ `## Thẩm định plan` của `se-plan-reviewer`; `se-tester` chỉ bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code.
---
> - **Vai:** đúng 4 vai — `brainstormer` (chỉ-đọc: survey + plan), `builder` (writer duy nhất/cwd: code, môi trường, docs, release), `reviewer-1..3` (read-only tuyệt đối, debate, Chế độ C — Phase 1.5 audit plan; quyền ghi duy nhất: khối `## Thẩm định plan` của plan đang chấm), `tester` (chỉ bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code; readonly-guard không cho chạy `node --test` ⇒ `builder` chạy suite, `tester` thẩm định bằng chứng tĩnh).
diff_exit=1
$ grep -c '^[<>]' /tmp/opencode/agents-diff.txt
4                             # 2 dòng đổi × (bản cũ + bản mới)
$ sed -n '38,$p' /root/.pi/agent/AGENTS.md | sha256sum
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  -
$ sed -n '38,$p' /home/dietpi/agent-memory/backups/AGENTS.md.bak-4role-20261201T031800Z | sha256sum
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  -
```

`e3b0c44…` = sha256 của chuỗi rỗng: file AGENTS.md máy **chỉ gồm** khối `magpie:begin` (dòng 1) … `magpie:end` (dòng 37), 37 dòng trước và sau như nhau — nội dung ngoài khối không tồn tại nên không thể bị đổi. Số dòng đổi (2) khớp đúng diff nguồn library (2 dòng), xác nhận **không sửa tay**, chỉ `set` + `sync` ghi.

### Tổng hợp

| Mục | Trước | Sau |
|---|---|---|
| `/root/.config/magpie/library/instructions.md` sha256 | `56d802ac…f53a8` | `c4cbc066…be1cd` |
| `/root/.pi/agent/AGENTS.md` sha256 | `522b46a3…cb7b61` | `76322812…81927e` |
| id cũ trong AGENTS.md + library instructions | 0 | 0 |
| `brainstormer` trong AGENTS.md | 0 | 1 |
| khối `magpie:begin`/`magpie:end` | dòng 1 / 37 | dòng 1 / 37 (còn nguyên) |

- Backup giữ nguyên: `instructions.md.bak-4role-20261201T031800Z` (`56d802ac…`), `AGENTS.md.bak-4role-20261201T031800Z` (`522b46a3…`). Ngoài ra magpie tự lưu bản trước ở `/root/.config/magpie/backups/2026-12-01_11-42-25.729` (trước `set`) và `…11-42-34.091` (trước `sync`).
- **Rollback (KHÔNG dùng):** `/root/.local/bin/magpie library instructions set /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z` rồi `/root/.local/bin/magpie library sync`.
- Backup plan `.bak-4role-20261201` đã có sẵn (97860 B, 10:31) nên **không tạo/không đè** bản mới; bản này không chứa Receipt L2c (ghi sau thời điểm backup) — Receipt L2d nối tiếp bằng append.

## Receipt L2e (fix ngân sách tầng 1, cổng audit-memory) — builder, 2026-12-01

### Số đo trước/sau (đo bằng `wc -c`, cùng lượt)

| File | Trước (C2b) | Sau | Ghi chú |
|---|---|---|---|
| `/tmp/opencode/instructions-4role.md` | 4367 B | **4090 B** (−277) | chỉ dòng 23 đổi; 34 dòng còn lại byte-identical |
| `/root/.config/magpie/library/instructions.md` | 4367 B | **4090 B** | `cmp` với bản nháp = exit 0 |
| `/home/dietpi/agent-memory/AGENTS.global.md` | 4413 B | **4345 B** | payload 4158 B → **4090 B** ≤ trần 4096 B |
| Dòng `- **Vai:**` (byte) | 557 B | **280 B** | bản trước C2b: 209 B (`instructions.md.bak-4role-20261201T031800Z`, 4070 B) |

Cổng thật trước khi sửa (đo lại để có bằng chứng gốc): `MEMORY-FAIL: A repo-bộ-nhớ — AGENTS.global.md payload khác library instructions (4158 B vs 4367 B)` · `library instructions payload 4367 B > ngân sách 4096 B` · `MEMORY-FAIL: D repo-sạch — 2 thay đổi chưa commit`.

### Dòng `Vai` cuối cùng (nguyên văn, 280 B)

```
- **Vai:** `brainstormer` chỉ-đọc·`builder` 1 writer/cwd·`reviewer-1..3` read-only, debate, Chế độ C, chỉ `## Thẩm định plan`·`tester` bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code; suite: `builder` chạy.
```

Giữ đủ nghĩa tối thiểu: 4 vai (`brainstormer` chỉ-đọc · `builder` 1 writer/cwd · `reviewer-1..3` read-only, debate, Chế độ C, chỉ ghi khối `## Thẩm định plan` · `tester` bằng chứng thô + loại product-bug/test-bug/environment/flaky, không đoán gốc/sửa code) và ghi rõ suite do `builder` chạy (cụm ``1 worker``→``1 `builder``` ở dòng `Tier` đã có từ C2b, lượt này không còn cụm nào để đổi). Cấm id cũ: giữ nguyên.

### Lệnh đã chạy + exit

```
$ python3  # ghi lại đúng dòng 23, split/join theo b'\n' (LF, không BOM, kết thúc bằng newline)
old Vai bytes 557 new Vai bytes 280
$ wc -c /tmp/opencode/instructions-4role.md
4090 /tmp/opencode/instructions-4role.md
$ grep -rEc 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md|scout' /tmp/opencode/instructions-4role.md
0                             # legacy_grep_exit=1 (0 match)

$ /root/.local/bin/magpie library instructions set /tmp/opencode/instructions-4role.md
✓ written into pi, omp
  what was there before is kept in /root/.config/magpie/backups/2026-12-01_11-59-02.923
set_exit=0
$ /root/.local/bin/magpie library sync
✓ every agent already has it
sync_exit=0
$ cmp /root/.config/magpie/library/instructions.md /tmp/opencode/instructions-4role.md; echo "cmp_exit=$?"
cmp_exit=0

$ cp -p AGENTS.global.md backups/AGENTS.global.md.bak-4role-20261201b     # backup_exit=0 (4413 B)
$ python3  # AGENTS.global.md = dòng comment HTML đầu (nguyên văn, không đổi "(36 dòng)") + '\n' + payload
old total 4413 new total 4345 payload 4090
$ tail -n +2 AGENTS.global.md | cmp - /tmp/opencode/instructions-4role.md; echo "cmp_tail_exit=$?"
cmp_tail_exit=0

$ git add -A AGENTS.global.md LESSONS.md && git -c user.name=dietpi -c user.email=dietpi@local commit -m "docs(memory): tier-1 theo 4 vai (brainstormer/builder/reviewer-1..3/tester) + Luật L-G-39"
[main de57d9a] docs(memory): tier-1 theo 4 vai (brainstormer/builder/reviewer-1..3/tester) + Luật L-G-39
 2 files changed, 4 insertions(+), 4 deletions(-)      # commit_exit=0
$ git rev-parse HEAD
de57d9a184289f45ab31b708116fe67ac003a1d7
$ git status --porcelain
                                                      # rỗng → cổng D xanh

$ cd /home/dietpi/soc-portal-gas && node scripts/audit-memory.js; echo "audit_memory_exit=$?"
A repo-bộ-nhớ: /home/dietpi/agent-memory — tài liệu 4345 B · payload 4090 B / trần 4096 B
B nối-opencode: /root — agent omp, pi (đã khớp: omp, pi) · SSOT /root/.config/magpie/library/instructions.md
C dung-lượng-store: /root/.local/share/opencode/opencode.db = 0.2 MB (trần 300 MB)
D repo-sạch: /home/dietpi/agent-memory (git status rỗng)
E nối-dsh: /home/dietpi/soc-portal-gas (overlay AGENTS.local.md + CLAUDE.local.md)
MEMORY: sạch — bộ nhớ 2 tầng trong ngân sách, không mẫu khoá, store phiên dưới trần
audit_memory_exit=0

$ node /home/dietpi/agent-memory/check-lessons.mjs; echo "lessons_exit=$?"
LESSONS-MACHINE-WARN: 24/24 mục — sắp chạm trần, archive-lessons sẽ tự dọn khi ghi bài tiếp theo
LESSONS-MACHINE: 24/24 mục · 35962 ký tự · 32 con trỏ archive · sạch
lessons_exit=0

$ wc -c /tmp/opencode/instructions-4role.md /root/.config/magpie/library/instructions.md /home/dietpi/agent-memory/AGENTS.global.md
 4090 /tmp/opencode/instructions-4role.md
 4090 /root/.config/magpie/library/instructions.md
 4345 /home/dietpi/agent-memory/AGENTS.global.md
$ grep -rEc 'se-planner|se-plan-reviewer|se-coder|se-devops|se-documenter|se-tester|se-reviewer|group/scout|scout\.md' <4 file>
0 (×4)                        # legacy_exit=1 (0 match ở cả 4, kể cả /root/.pi/agent/AGENTS.md)
```

sha256 sau khi sửa: `instructions-4role.md` = `library/instructions.md` = `80b26125…be5a27`; `AGENTS.global.md` = `73c36351…9d4cc1`; `LESSONS.md` = `a3e17597…1eaa648`. Rollback: `magpie library instructions set /home/dietpi/agent-memory/backups/instructions.md.bak-4role-20261201T031800Z` + `magpie library sync` (bản 4-role C2b vẫn ở `/root/.config/magpie/backups/2026-12-01_11-42-25.729`). Backup trước lượt này: `backups/AGENTS.global.md.bak-4role-20261201b` (4413 B) + `backups/LESSONS.md.bak-4role-20261201`.

### Chênh lệch so với mục tiêu mềm ≤ 4050 B (nêu để Lead chốt, cổng thật vẫn xanh)

34 dòng không đổi của tài liệu = 3809 B cố định; để đạt 4050 B thì dòng `Vai` chỉ được 240 B (kể cả newline). Nội dung tối thiểu **đủ** 4 vai + taxonomy `product-bug/test-bug/environment/flaky` + `không đoán gốc/sửa code` + `suite: builder chạy` đo được **275–280 B** — nên ≤ 4050 B là **không khả thi** nếu không sửa thêm một dòng khác (ngoài phạm vi được giao). Đã chốt ở trần cổng thật: **4090 B ≤ 4096 B**, margin còn **6 B**. Ba lựa chọn cho Lead: (a) chấp nhận margin 6 B (đang áp dụng, cổng `audit-memory` exit 0); (b) cho phép rút gọn thêm một dòng khác để lấy margin 46 B; (c) nâng `TIER1_MAX` trong `soc-portal-gas/scripts/audit-memory.js:67` (khác repo, cần user duyệt).

## Receipt L4 (xoá cũ, user duyệt 2026-12-01)

Scope đã chạy: đúng **8 file** `se-planner.md se-plan-reviewer.md se-coder.md se-devops.md se-documenter.md se-tester.md se-reviewer.md scout.md` trong `/root/.pi/agent/agents/`, đúng **5 group** `se-plan-reviewer se-devops se-documenter se-reviewer scout`, **1 dòng pin** `se-devops` trong `/root/.config/magpie/audit-pins.exceptions`. KHÔNG chạm `*.bak-*`, không chạm `brainstormer.md`/`builder.md`/`tester.md`/`reviewer-1..3.md`; file kho `skills/multi-agent-orchestration/scripts/audit-pins.exceptions` không sửa (đã sạch `se-devops` từ C2a — kiểm lại bằng `grep -c 'se-devops'` = `0`, exit 1).

### Backup chụp ngay trước khi xoá — TS=`20261201T123056Z`

| Artefact | Đường dẫn | sha256 | Ghi chú |
|---|---|---|---|
| Snapshot groups | `/home/dietpi/agent-memory/backups/groups-before-c4-20261201T123056Z.txt` | `0bebceea922e41fd36aa340f8cc26e3b667eb63f71f09baed71b03917bcd3cf0` | `magpie groups` + `group show` 5 group; 60 dòng, 5 khối `### `; `snapshot_exit=0` |
| providers.json | `/root/.config/magpie/providers.json.bak-c4-20261201T123056Z` | `b4421383c96ac42e523e6d75ddd95e77c7d3217c2d2d3d77ad2a58c03166ed3e` | `600 root`, 140822 B; chỉ nằm dưới `/root/.config/magpie/`, KHÔNG copy vào `agent-memory/` (PA1-9) |
| 8 file agent | `/home/dietpi/agent-memory/backups/agents-c4-20261201T123056Z/*.md` + `SHA256SUMS` | xem `SHA256SUMS` (`sha256sum -c` = **8/8 OK**, `verify_exit=0`) | `cp -p` giữ mtime gốc |
| file exceptions máy | `/root/.config/magpie/audit-pins.exceptions.bak-c4-20261201T123056Z` | `d05c80e9d3a9a0dbebe8422ffc3420637042067890b09adc1953b49820d61a41` | 11 dòng (10 comment + 1 pin) |
| Snapshot C0 (plan:282) | `/home/dietpi/agent-memory/backups/groups-before-4role-20261201T031800Z.txt` | — | còn nguyên, `test -s` = exit 0 |

Kiểm trước khi xoá (`ls … | grep -v '\.bak-'`): **14 file** = 8 id cũ + 6 file mới (`brainstormer.md builder.md reviewer-1.md reviewer-2.md reviewer-3.md tester.md`); `magpie groups | grep -cE 'se-plan-reviewer|se-devops|se-documenter|se-reviewer|scout'` = **5**. Khớp tiêu chí lọc ⇒ không BLOCKER. `grep -c 'freepi/deepseek-v4-flash'` file exceptions = **1**.

### Lệnh xoá (user duyệt) + output thô

```
$ /root/.local/bin/magpie group rm se-plan-reviewer se-devops se-documenter se-reviewer scout
2026/12/01 12:31:22 plugin: host starts with no proxy NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt NODE_USE_SYSTEM_CA=1
✓ removed se-plan-reviewer
✓ removed se-devops
✓ removed se-documenter
✓ removed se-reviewer
✓ removed scout
group_rm_exit=0

$ rm /root/.pi/agent/agents/se-planner.md /root/.pi/agent/agents/se-plan-reviewer.md /root/.pi/agent/agents/se-coder.md /root/.pi/agent/agents/se-devops.md /root/.pi/agent/agents/se-documenter.md /root/.pi/agent/agents/se-tester.md /root/.pi/agent/agents/se-reviewer.md /root/.pi/agent/agents/scout.md
rm_exit=0                      # không output

$ grep -cF 'group/se-devops freepi/deepseek-v4-flash -> deepseek' /root/.config/magpie/audit-pins.exceptions
1
$ grep -vF 'group/se-devops freepi/deepseek-v4-flash -> deepseek' "$f" > /tmp/opencode/exc-c4.new; echo "filter_exit=$?"
filter_exit=0
$ cp /tmp/opencode/exc-c4.new "$f"; echo "cp_exit=$?"
cp_exit=0
$ diff /root/.config/magpie/audit-pins.exceptions.bak-c4-20261201T123056Z /root/.config/magpie/audit-pins.exceptions; echo "diff_exit=$?"
11d10
< group/se-devops freepi/deepseek-v4-flash -> deepseek
diff_exit=1                    # đúng 1 dòng bị xoá
$ wc -l /root/.config/magpie/audit-pins.exceptions
10                             # 10 comment đầu giữ nguyên byte; mode 644 root giữ nguyên
```

### Verify (nguyên văn, cùng lượt)

| Probe | Output | Exit | Kỳ vọng |
|---|---|---|---|
| `magpie groups` | không còn 5 id cũ; còn `lead-coordinator brainstormer builder tester free-pool new auto-deepseek-v4x reviewer-1 reviewer-2 reviewer-3` | `groups_exit=0` | ✅ |
| `magpie visible` | `every agent is shown every model · magpie visible <agent> <family>,... narrows one` + `families: pool, role` | `visible_exit=0` | ✅ |
| `ls /root/.pi/agent/agents` | **26 entry** = **6 file active** (`brainstormer.md builder.md tester.md reviewer-1.md reviewer-2.md reviewer-3.md`) + **20 file `*.bak-*`** — không còn 8 file cũ (con số `14 file` là số active **trước** khi xoá: 8 cũ + 6 mới; sau xoá còn 6) | `ls_exit=0` | ✅ |
| `ls … \| grep -c '\.bak-'` | `20` (trước xoá: `20`) | `bak_count_exit=0` | ✅ 0 file bak bị xoá |
| `ls … \| grep -v '\.bak-' \| grep -cE '^(se-\|scout)'` | `0` | `old_active_exit=1` | ✅ (probe phân biệt, xem Ghi nhận 1) |
| `magpie groups \| grep -cE 'se-plan-reviewer\|se-devops\|se-documenter\|se-reviewer\|scout'` | `0` | `old_groups_exit=1` | ✅ |
| `magpie groups \| grep -cE` cả 8 id cũ (AC5) | `0` | `broad_groups_exit=1` | ✅ |
| `magpie group show se-devops` | `magpie: no group "se-devops" (groups: lead-coordinator, brainstormer, builder, tester, free-pool, new, auto-deepseek-v4x, reviewer-1, reviewer-2, reviewer-3)` | — | ✅ |
| `bash skills/multi-agent-orchestration/scripts/audit-pins.sh --probe` (V5) | `OK    6 pi agents, 37 router models, 7 warning(s) — all pins resolve.` | `audit_pins_exit=0` | ✅ |
| `grep -c 'se-devops' /root/.config/magpie/audit-pins.exceptions` | `0` | `devops_pin_exit=1` | ✅ |
| `test -s …/groups-before-4role-20261201T031800Z.txt` | — | `snapshot4role_exit=0` | ✅ |

### Ghi nhận (không chặn, nêu để minh bạch số đo)

1. **Số `.bak-*` thực đo là 20, không phải 13**: `ls /root/.pi/agent/agents | grep -c '\.bak-'` = **20 trước** và **20 sau** (bao gồm `*.bak-4role-20261201`, `*.bak-orch2`, `*.bak-speedup-20261115-1333`, `*.bak-outlinecheck-20261118`, `*.bak-phase0-20261118`, `*.bak-batchfix-20261115`). Bất biến "0 file `.bak-*` bị xoá" (V11) giữ nguyên; con số "13" trong prompt duyệt là số cũ.
2. **`ls | grep -cE '^(se-|scout)'` = `14` (exit 0)** vì 14 file `*.bak-*` có tên bắt đầu bằng `se-`/`scout` (`scout.md.bak-speedup-…`, `se-devops.md.bak-orch2`, …). Probe đó không phân biệt được file sống với file bak, nên ghi kèm probe phân biệt `ls | grep -v '\.bak-' | grep -cE '^(se-|scout)'` = **0** — đây mới là nghĩa của `old_files_exit=1`.
3. **`providers.json` còn id cũ ở trường `groupOrder`** (`se-plan-reviewer, se-reviewer, se-documenter, se-devops, scout` — cùng `debate-h1-systems/h2/h3` cũ có từ trước): ngoài phạm vi được duyệt của C4 (chỉ cho xoá 1 dòng pin), không sửa. Trường `former` của `brainstormer`/`builder`/`tester` (`se-planner`/`se-coder`/`se-tester`) là ghi nhận đổi tên do magpie tự sinh — giữ nguyên.
4. Không dùng rollback: tất cả probe xanh.

## Thẩm định plan — Vòng 4 (sau L1–L4, hai reviewer độc lập, khác family với writer)

_Bối cảnh: `reviewer-3` không chạy được (Kilo Gateway `401 INVALID_TOKEN`, environment); user chọn `reviewer-1` thay thế. Cả hai reviewer đều không có tool `edit`/`write` trong phiên của chúng ⇒ `builder` persist nguyên văn._

### reviewer-2 — rà nhất quán 6 chiều (AC18)

`PLAN-AUDIT: OK · ROUND: 4 · PA0: 0 · PA1: 0 · PA2: 0`

- a) Id mới `brainstormer`/`builder`/`tester`/`reviewer-1..3` xuất hiện đúng ở cả 6 chiều: policy (`skills/multi-agent-orchestration/SKILL.md` v3.0 + 5 references), agent file (6), magpie group (6, `group show` pass), AGENTS.md máy + `library/instructions.md`, `AGENTS.global.md` + repo L3, `models.json` + 7 file extension.
- b) Id cũ (`se-planner`, `se-plan-reviewer`, `se-coder`, `se-devops`, `se-documenter`, `se-tester`, `se-reviewer`, `scout`) VẮNG ở cả 6 chiều — `grep -rlE 'se-planner|…|scout'` = 0 (loại trừ `docs/plans`, `*.bak-*`, `archive/`, `reports/`, `actions-runner/`).
- c) Quyền ghi khớp 3 lớp (SKILL.md §3/§4 ↔ agent frontmatter `tools:` ↔ `readonly-guard-core.mjs:roleOf`): `tester`/`brainstormer` chỉ-đọc; `reviewer-1..3` chỉ ghi khối `## Thẩm định plan`; `builder` writer duy nhất; `magpie/group/<id lạ>` ⇒ `reader-unknown` fail-closed.
- d) `plan-gate-core.mjs GATED_AGENT = "builder"`; `plan-gate-core.test.mjs` có ca `builder` + plan chưa duyệt ⇒ deny.
- e) `models.json` không còn id cũ, `JSON.parse` OK, entry `group/builder` tồn tại.
- f) SKILL.md + 5 references không còn câu nói `tester` chạy suite, không còn "5 vai", không có quyền ghi khác AC23.
- Không kiểm: sha256 snapshot, `npm test`, `audit-pins.sh --probe` (do C5-A phụ trách — đã xanh 22/22).

### reviewer-1 — bằng chứng / đảo ngược / anti-goal / file cấm / encoding / supersession

`PLAN-AUDIT: OK · ROUND: 4 · PA0: 0 · PA1: 0 · PA2: 2`

| # | Sev | Loại | Lệnh | Exit | Output | file:line |
|---|---|---|---|---|---|---|
| PA2-1 | PA2 | test-bug | `ls /root/.pi/agent/agents \| wc -l` · `ls … \| grep -v '.bak-' \| wc -l` · `ls … \| grep -c '.bak-'` | 0/0/0 | `26` · `6` · `20` | plan:1038 |
| PA2-2 | PA2 | environment | `magpie groups \| grep auto-deepseek-v4x` (×2) + snapshot C4 | 0 | thứ tự **hiển thị** `workbuddy-ai` 5→2; tập model/family/routing/effort/stays nguyên | snapshot:15 · plan:79 |

- PA2-1: Receipt L4 ghi "14 file (6 active + 20 `*.bak-*`)" nhưng 6+20=26≠14; 14 là số active **trước** xoá, copy nhầm sang ô output sau xoá ⇒ lỗi nhãn số, không chặn (đã sửa ở Receipt L4).
- PA2-2: drift thứ tự hiển thị do magpie sắp theo trạng thái serving, **không vi phạm AC2**; tập model/`routing order`/`stays auto`/effort/levels giữ nguyên.
- 8 mục đã kiểm: (1) mọi Receipt có command+exit+output, 1 mâu thuẫn số (PA2-1); (2) 7 backup tồn tại, `sha256sum -c` NOT RUN (guard), secret chỉ ở `providers.json.bak` mode 600 ngoài `agent-memory/`; (3) anti-goal 7 group khớp snapshot; (4) file cấm: `docs/plans/2026-11-27-…` byte-nguyên, `*.bak-*` = 20; (5) encoding CR=0/BOM=0 trên 8 extension + `models.json` + `instructions.md` + `AGENTS.global.md` + 13 file repo; (6) plan gate `node check-plan.js` NOT RUN (guard) — tự kiểm cấu trúc bằng grep PASS; (7) supersession `REQ3 bị thay thế` = 4 dòng, file 11-27 không đổi; (8) `instructions.md` = 4090 B ≤ 4096, payload `AGENTS.global.md` khớp.
- Kết luận: OK — 0 PA0, 0 PA1, 2 PA2 (không chặn).
