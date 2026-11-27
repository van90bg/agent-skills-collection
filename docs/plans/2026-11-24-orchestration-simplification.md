Tôi đã thử chạy validator chỉ-đọc lên artifact cũ để báo gate thực tế; **readonly-guard chặn** (`[readonly-guard] node /root/.pi/agent/scripts/check-plan.js ... không phải lệnh đọc`), và `git -C ... status` cũng bị chặn (`git -c không thuộc allowlist đọc`). Vì phiên này không có tool ghi, tôi trả bản kế hoạch đã sửa trong phản hồi để runtime lưu vào path `.ce253223.md`. Dưới đây là nội dung artifact (MACHINE schema, bản rút gọn).

---

# Plan — đơn giản hóa điều phối: 3 tier, tách policy-text khỏi gate (bản rút gọn)

Hợp đồng: **MACHINE schema** (cwd rỗng, không `package.json`/`scripts/check-plan.js`). OUTLINE-CHECK đã dùng 1 lần ở lượt trước; lượt này không hỏi lại (đã có REDIRECT + follow-up của Lead).

## Yêu cầu gốc

> 1) Thống nhất đúng 3 tier theo yêu cầu đã đồng ý: read-only → Lead trực tiếp; standard (kể cả docs thay đổi thường) → một worker đúng chuyên môn + self-test + Lead nghiệm thu; critical → full pipeline. Số bước/số file chỉ là tín hiệu bổ sung, không tự kích full pipeline. Read-only cần nhiều lệnh vẫn là read-only.
> 2) Bỏ yêu cầu mới 'đúng một lệnh test', 'chỉ một lời gọi worker tuyệt đối', và 'Lead bắt buộc chạy lại mọi test'. Yêu cầu là scope + AC + các lệnh kiểm chứng phù hợp; một worker mặc định (có thể tiếp tục cùng worker để sửa); Lead đọc bằng chứng và chạy lại kiểm tra khi rủi ro/độ tin cậy đòi hỏi.
> 3) Không thêm PLAN_GATE_FORCE như đường khuyến nghị để vượt cổng. D3/options.tier hiện là đề xuất thay đổi cưỡng chế CHƯA được duyệt: phải chứng minh contract của tool/runtime thực sự chuyển field tới gate, liệt kê các caller liên quan và migration tương thích, chốt rõ fallback khi có plan hợp lệ nhưng thiếu tier.
> 4) Bỏ dọn/archive lessons khỏi scope; không động các bài học không liên quan để có chỗ ghi thêm.
> 5) Backup/rollback phải phủ TẤT CẢ file dự kiến đổi và nội dung SSOT/generated cần khôi phục bằng cơ chế chính thức. Phân biệt git worktree bẩn có sẵn và thay đổi của task. Không cần commit khi chưa có thẩm quyền.
> 6) Sửa AC hiện kiểm grep văn bản thành kiểm tra phù hợp: chuỗi trong nguồn chỉ chứng minh câu chữ, không chứng minh dispatch/test/user-approval thật. Mục Gate chỉ được ghi NOT RUN khi chưa chạy.
> 7) F7 planner/reviewer cùng family là blocker đã biết; không tự tìm fallback, không đổi routing/model.

## Findings & Scope

| Sự thật đo được | Neo (đọc/grep trong phiên) |
|---|---|
| Luật cũ buộc full pipeline theo số bước | `/root/.pi/agent/extensions/lead-contract.ts:38` |
| Nhánh A còn trần “2 lệnh read-only” và “vượt 5 tool call chưa chốt ⇒ coi là B” | `lead-contract.ts:41` |
| Hook KHÔNG cưỡng chế thứ tự vai; chỉ chặn `write|edit|record_lesson` + shell mutation | `lead-contract.ts:227-283` (khối gate), L-G-39 |
| Gate đọc **raw tool input** ⇒ `options` là record tự do phía extension, không chứng minh schema tool nhận `tier` | `lead-contract.ts:242` · `/root/.pi/agent/extensions/plan-gate-core.mjs:49` |
| Gate chỉ chặn `se-coder`; không resolve được `issue_ref` thì cho qua + cảnh báo stderr | `plan-gate-core.mjs:15` · `:127` · `:129` |
| Skill còn nhiều nhánh tier cũ: sơ đồ `:78-83`, heading `:84` (“computed by host script” — quyền chốt tier đang giao cho script), bảng `:88-90`, reviewer-context `:114`, plan-gate `:120`, invariants `:145`/`:151`; bắt Phase 1.5 cho Tier 1 & 2 | `/home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:78-83` · `:84` · `:88-90` · `:114` · `:120` · `:145` · `:151` · `references/phase-0-design.md:11`/`:14`/`:33` · `references/phase-execution.md:53-54` |
| Test sở hữu hook/core | `soc-portal-gas/tests/plan-gate.test.js:17` · `lead-orchestration-policy.test.js:18` · `readonly-guard.test.js:9` · `/root/.pi/agent/extensions/delegation-core.test.mjs:54,60` |
| AGENTS.md máy là bản generated; SSOT ở library | `/root/.pi/agent/AGENTS.md:1` · L-G-44 |
| **F7:** config mặc định planner và plan-reviewer cùng `group/auto-deepseek-v4x` (DeepSeek); `se-reviewer` resolve Hy4 — ngoại lệ user chọn cho PHIÊN NÀY, không phải đã sửa config mặc định | `magpie group show se-planner` · `magpie group show se-plan-reviewer` · `magpie group show se-reviewer` |

**Bằng chứng giữ ngoài Dossier** (output lệnh, không có dạng file:line nên không đặt trong Dossier):
- `magpie group show se-planner` → `models 1 group/auto-deepseek-v4x routing group deepseek · levels low, high`
- `magpie group show se-plan-reviewer` → `models 1 group/auto-deepseek-v4x routing group deepseek · smart · freepi/deepseek-v4.1-flash-1017-ultrafast, ...` · `levels low, high, max`
- `magpie group show se-reviewer` → `models 1 cent-ai/hy4-flash:free ... 6 opencode-zen/hy4-flash-free` · `patterns *hy4* 6 models` · `levels high, xhigh, max` (family Hy4/Tencent — khác DeepSeek của planner)
- `ls -la .../plans` (artifact bản trước đã tồn tại) → `644 orchestration-simplification-plan.md 36.2K`

**Kết luận phạm vi, tách 2 phần:**

- **Phần A — policy text (bắt buộc, không cần đổi mã cưỡng chế):** sửa 4 tầng nguồn để chỉ còn **3 tier** và bỏ nghi lễ mới.
- **Phần B — thay đổi gate cưỡng chế (`options.tier`, plan-gate-core): CHƯA duyệt, CHƯA chứng minh được ⇒ blocker, không nằm trong phạm vi thi hành.** Bằng chứng còn thiếu: khai báo tham số của tool `subagent` nằm ở runtime/package (không thấy trong `/root/.pi/agent/extensions`), nên không chứng minh được `options.tier` tới được `decidePlanGate`; cũng chưa liệt kê được caller. `plan-gate-core.mjs:49` chỉ cho thấy gate **đọc** `input.options.issue_ref`, không cho thấy tool **chấp nhận** key mới. `PLAN_GATE_FORCE` (đã có sẵn trong core) chỉ được ghi là “giữ nguyên, ngoài luồng nghiệm thu”, **không** dùng làm đường khuyến nghị.

**Quyết định (D1–D5, rút gọn):**

- **D1 — Đúng 3 tier, tiêu chí hậu quả × phạm vi; read-only không phụ thuộc số lệnh; số bước/số file chỉ là tín hiệu bổ sung.** Phương án bị loại: giữ Tier 0/Tier 1/Tier 2 như bảng hiện tại (docs và CSS cùng “standard” nhưng lại khác tier) vì gây nhập nhằng đúng như Lead nêu.
- **D2 — Standard = scope + AC + các lệnh kiểm chứng phù hợp + worker TỰ CHẠY self-test trước bàn giao; một worker mặc định và có thể tiếp tục cùng worker; Lead đọc bằng chứng, tự chạy lại khi rủi ro/độ tin cậy đòi hỏi.** Worker gửi command + exit code + output bằng chứng cần thiết (redact secrets); chỉ liệt kê lệnh chưa chạy không phải self-test; chưa chạy/bị chặn ghi NOT RUN/lý do/blocker, không khai PASS. Phương án bị loại: “đúng một lệnh test / đúng một lời gọi / Lead chạy lại mọi test” — cứng nhắc hình thức, không tương xứng hậu quả.
- **D3 — Đề xuất `options.tier`: hoãn, ghi blocker.** Phương án bị loại: đưa vào phạm vi thi hành khi chưa chứng minh contract tool ⇒ sẽ mở rộng cưỡng chế ngoài mục tiêu.
- **D4 — Chỉ sửa nguồn, không sửa bản generated; AGENTS.md máy qua `magpie library instructions set -`.** Phương án bị loại: sửa tay `/root/.pi/agent/AGENTS.md` (magpie ghi đè, `audit:memory` báo lệch SSOT).
- **D5 — Bỏ archive-lessons khỏi scope; không cleanup ngoài yêu cầu.** Phương án bị loại: dọn trần lessons để có chỗ ghi thêm vì nó động vào bài học không liên quan.

**Out of Scope:** đổi model/group/routing; sửa `readonly-guard`; đổi `plan-gate-core`/`lead-contract` enforcement (Phần B chờ chứng minh + duyệt); cài dependency; commit/push; archive/dọn lessons; đọc telemetry hoặc task của phiên khác; tuyên bố tiết kiệm token (chưa đo).

## Spec Contract

### REQ1: Policy MUST có đúng 3 tier (read-only · standard · critical), và read-only MUST không bị giới hạn số lệnh đọc
Delta: modified
Before: `SKILL.md:78-83` (sơ đồ), `:84` (heading “computed by host script, never self-reported”), `:88-90` (bảng), `:114`, `:120`, `:145`, `:151` dùng Tier 0/Tier 1/Tier 2; `references/phase-0-design.md:11`/`:14`/`:33` và `references/phase-execution.md:53-54` còn ngữ nghĩa tier cũ; `lead-contract.ts:41` đặt trần “2 lệnh read-only” và “vượt 5 tool call chưa chốt ⇒ coi là B”.
Verified by: [AC1], [AC2]

### REQ2: Standard tier MUST yêu cầu scope + AC + các lệnh kiểm chứng phù hợp, worker MUST tự chạy self-test các lệnh đó trước bàn giao kèm bằng chứng command/exit/output (redact secrets; chỉ liệt kê lệnh chưa chạy không tính, chưa chạy ⇒ NOT RUN/lý do/blocker), một worker mặc định, và Lead nghiệm thu bằng bằng chứng
Delta: modified
Before: `lead-contract.ts:38` buộc chuỗi `se-planner` → `se-plan-reviewer` → USER DUYỆT → `se-coder` → `se-tester` → `se-reviewer` theo số bước; `SKILL.md:120` và `:145` buộc Phase 1.5 cho Tier 1 & 2.
Verified by: [AC2], [AC3]

### REQ3: Policy MUST NOT thêm nghi lễ đếm (trần số call/bước, “đúng một lệnh test”, bắt Lead chạy lại mọi test)
Delta: modified
Before: bản plan trước (artifact 36.2K) đề xuất “đúng một lệnh test” và “Lead chạy lại chính lệnh đó” như điều kiện nghiệm thu.
Verified by: [AC3]

### REQ4: Critical tier MUST giữ nguyên chuỗi plan → audit độc lập → user duyệt → implement → test → review, trong đó audit độc lập MUST do reviewer KHÁC family với planner và điều kiện đó MUST được xác minh lúc launch; nếu group mặc định cùng family thì chỉ được dùng reviewer khác family mà user/task đã cho phép cho phiên đó, MUST NOT đổi routing/group mặc định và MUST NOT tự fallback chưa được phép; không có lựa chọn hợp lệ đã được phép ⇒ MUST ghi blocker chứ không hạ chuẩn độc lập; đồng thời MUST không nới bất biến nào
Delta: modified
Before: chuỗi này đang áp cho mọi thay đổi trạng thái (`lead-contract.ts:38`), không phân biệt tier và không ghi điều kiện khác family.
Verified by: [AC4]

### REQ5: Mọi đề xuất đổi cưỡng chế gate MUST chứng minh được contract tool/runtime trước khi vào scope; nếu chưa MUST chỉ ghi blocker
Delta: added
Verified by: [AC5], [AC6]

### REQ6: Khi chưa rõ rủi ro/tier, policy MUST yêu cầu hỏi/làm rõ hoặc nâng mức TRƯỚC mutation; caller tự gắn tier hoặc thiếu `issue_ref` MUST NOT bị coi là bằng chứng standard; read-only MUST vẫn được tiếp tục đọc để làm rõ và chỉ mutation mới phải chờ quyết định
Delta: added
Verified by: [AC7]

#### AC1: Policy chỉ còn đúng 3 tier
GIVEN bản policy sau khi sửa
WHEN một reviewer độc lập đọc diff của 4 tầng nguồn
THEN chỉ còn 3 nhãn tier (read-only, standard, critical) do Lead chốt theo hậu quả × phạm vi; docs thay đổi thường nằm ở standard; host script/`blast-radius` chỉ là tín hiệu bổ sung, caller tự gắn nhãn không chứng minh standard; không còn nhánh nào tự kích full pipeline theo số bước/số file hay để script tự quyết tier thay Lead
Example: kiểm tay trên diff — reviewer ghi xác nhận vào báo cáo audit độc lập, neo live source gồm `SKILL.md:78-83`/`:84`/`:88-90`/`:114`/`:120`/`:145`/`:151` và 2 reference; số lần xuất hiện chữ “tier” không phải số tier, không dùng grep đếm làm bằng chứng

#### AC2: Standard đòi scope + AC + lệnh kiểm chứng
GIVEN một thay đổi standard
WHEN task được giao cho worker
THEN policy đòi scope + AC + các lệnh kiểm chứng phù hợp VÀ worker tự chạy self-test trước bàn giao, gửi command + exit code + output bằng chứng (redact secrets); chỉ liệt kê lệnh chưa chạy không phải self-test; chưa chạy/bị chặn ghi NOT RUN/lý do/blocker, không khai PASS; cho phép nhiều lời gọi và tiếp tục cùng worker; không đặt trần số lệnh đọc cho tier read-only
Example: probe fixture là test đọc text CONTRACT trong `/root/.pi/agent/extensions/delegation-core.test.mjs` để khẳng định có câu self-test và không còn chuỗi trần đếm; phần “giao đúng một worker” và “worker đã chạy” là kiểm tay trên task text/bằng chứng bàn giao

#### AC3: Lead nghiệm thu bằng bằng chứng
GIVEN kết quả của worker
WHEN Lead nghiệm thu
THEN Lead đọc bằng chứng worker đưa (gồm self-test: command + exit code + output, hoặc NOT RUN/lý do khi chưa chạy) và tự chạy lại kiểm tra khi thay đổi chạm rủi ro hoặc độ tin cậy thấp, không bắt buộc chạy lại mọi test
Example: checklist kiểm tay trong task text (mục “bằng chứng cần” + “self-test đã chạy hay NOT RUN” + “Lead chạy lại khi”), kiểm bởi reviewer độc lập khi review độc lập được gọi

#### AC4: Critical giữ chuỗi, audit khác family và bất biến
GIVEN một thay đổi critical
WHEN Lead chuẩn bị launch `se-coder`
THEN cổng hiện tại (không đổi trong plan này) vẫn deny khi plan khớp `issue_ref` chưa có verdict OK; audit độc lập trong chuỗi critical do reviewer KHÁC family với planner và điều kiện đó được xác minh lúc launch (group mặc định cùng family ⇒ chỉ dùng reviewer khác family đã được user/task cho phép cho phiên đó, ví dụ `group/se-reviewer` Hy4 của phiên này; không đổi routing/group mặc định, không fallback chưa phép; không có lựa chọn hợp lệ ⇒ blocker, không hạ chuẩn); các bất biến (evidence 4 phần, secrets, tuần tự, một writer) còn nguyên
Example: fixture test hiện có trong `/home/dietpi/soc-portal-gas/tests/plan-gate.test.js` phải giữ xanh; phần “reviewer khác family” là kiểm tay trên task text + `magpie group show <id>` do Lead chạy lúc launch — grep nguồn chỉ chứng minh câu chữ, không chứng minh dispatch

#### AC5: Đề xuất đổi gate phải chứng minh contract
GIVEN đề xuất `options.tier`
WHEN chưa chứng minh được khai báo tham số của tool `subagent` chuyển field đó tới `decidePlanGate`
THEN plan ghi blocker và không đưa đề xuất vào phạm vi thi hành
Example: blocker này — đã đọc `plan-gate-core.mjs:49` (gate đọc `input.options.issue_ref`) và `lead-contract.ts:242` (extension coi `options` là record), chưa đọc được khai báo tool của runtime

#### AC6: Rollback phủ mọi file dự kiến đổi
GIVEN danh sách file dự kiến đổi
WHEN lập kế hoạch rollback
THEN mỗi file có đường dẫn bản khôi phục, nội dung generated/SSOT khôi phục bằng cơ chế chính thức, và phân biệt rõ thay đổi bẩn có sẵn trong worktree so với thay đổi của task
Example: bảng “File dự kiến đổi → bản khôi phục” trong mục Plan bên dưới; xác nhận worktree bằng `git status --short` do executor chạy (se-planner bị chặn lệnh này)

#### AC7: Chưa rõ rủi ro thì fail-conservative trước mutation
GIVEN một yêu cầu mà hậu quả/phạm vi chưa đủ rõ để chốt tier
WHEN Lead/scaller chuẩn bị mutation
THEN policy bắt hỏi/làm rõ hoặc nâng mức tier TRƯỚC mutation; caller tự gắn tier hay thiếu `issue_ref` KHÔNG là bằng chứng standard; read-only vẫn được tiếp tục đọc để làm rõ, chỉ mutation phải chờ quyết định
Example: reviewer trích đúng câu trong CONTRACT strict (`lead-contract.ts`), REPO_CONTRACT và đoạn §3 của SSOT `instructions.md`; fixture/assert đọc text nguồn trong `delegation-core.test.mjs` chỉ chứng minh câu chữ tồn tại, không chứng minh dispatch/runtime

## Assumptions

- **A1** MACHINE schema (cwd rỗng); nếu Lead muốn bản thi hành theo REPO schema thì đó là re-layout nội dung đã audit, không thêm quyết định.
- **A2** Nguồn đang hoạt động: `extensions/lead-contract.ts`; `SKILL.md` + `references/`; `/root/.pi/agent/agents/*.md`; `/root/.pi/agent/AGENTS.md` (nguồn = library SSOT). `/root/.agents/rules` rỗng.
- **A3** Skill: nguồn thật là git repo `/home/dietpi/agent-skills-collection`; `/root/.agents/skills/multi-agent-orchestration` là symlink. Chưa quét bản sao thứ hai (bước 1 là lệnh phát hiện).
- **A4** Không đổi model/group (F7 chỉ báo cáo).
- **A5** Trần byte: CONTRACT ≤ 2900 byte (`delegation-core.test.mjs:60`); SSOT library ≤ 4096 byte (`audit:memory`).
- **A6** `record_lesson` chỉ ghi bài học liên quan trực tiếp; nếu cổng lessons chặn vì trần mục thì ghi blocker + giải pháp tối thiểu theo công cụ hiện có, không archive bài học không liên quan.
- **A7** Chưa triển khai; mọi thay đổi chờ audit + user duyệt.

## Plan

1. **Phần A/C1 — `SKILL.md`:** quy về đúng 3 tier (read-only · standard · critical; docs thay đổi thường = standard) do Lead chốt theo hậu quả × phạm vi ở MỌI nhánh tier còn sót: sơ đồ `:78-83`, heading `:84` (“Risk Tiers (computed by host script, never self-reported by coder)” — chuyển quyền chốt tier về Lead; `blast-radius`/host sizing chỉ là tín hiệu bổ sung, caller tự gắn nhãn không chứng minh standard), bảng `:88-90`, reviewer-context `:114` (`Diff-only (Tier 1) or Deep (Tier 2)`), plan-gate `:120` và invariants `:145`/`:151` (Phase 1.5 chỉ bắt buộc cho critical; trigger Phase 0 map Tier 2→critical, Tier 0/1→read-only/standard theo hậu quả × phạm vi). `:73` giữ `scripts/blast-radius.sh` như **tín hiệu bổ sung**, không phải tiêu chí tier và không đổi logic script. Tiêu chí là ngữ nghĩa nhất quán trên diff, không phải số lần xuất hiện chữ “tier”. Ngoại lệ thu hẹp rõ: chỉ các câu tier nêu trên trong §2, không đụng §1/§3/§4/§5.
`grep -n "Phase 1.5 is mandatory" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md`

2. **Phần A/C2 — `lead-contract.ts:36-50` (CONTRACT strict):** nhánh A/read-only bỏ trần “2 lệnh” và bỏ luật “vượt 5 tool call chưa chốt ⇒ coi là B”; nhánh B = standard (scope + AC + các lệnh kiểm chứng phù hợp; worker TỰ CHẠY self-test trước bàn giao và trả command + exit code + output bằng chứng, redact secrets — chỉ liệt kê lệnh chưa chạy không phải self-test, chưa chạy/bị chặn ghi NOT RUN/lý do/blocker không khai PASS; một worker mặc định, được tiếp tục cùng worker; Lead đọc bằng chứng và chạy lại khi cần; review độc lập có điều kiện theo logic/tác động); nhánh critical ghi rõ audit độc lập bởi reviewer KHÁC family với planner + xác minh điều kiện lúc launch + quy tắc ngoại lệ phiên (không đổi routing/group mặc định, không fallback chưa phép, không có lựa chọn ⇒ blocker); thêm câu fail-conservative cho mọi nhánh: chưa rõ rủi ro ⇒ hỏi/làm rõ hoặc nâng tier TRƯỚC mutation, caller tự gắn tier hay thiếu `issue_ref` KHÔNG là bằng chứng standard, read-only vẫn đọc làm rõ; giữ điều cấm ritual, cấm `write|edit|record_lesson`, evidence 4 phần, secrets, tuần tự. Không thêm trần đếm mới. Trần 2900 byte.
`node --test /root/.pi/agent/extensions/delegation-core.test.mjs`

3. **Phần A/C3 — `lead-contract.ts:52-63` (REPO_CONTRACT):** thêm các câu tier gồm cả fail-conservative — chốt tier theo hậu quả × phạm vi do Lead; chưa rõ rủi ro ⇒ hỏi/làm rõ hoặc nâng mức TRƯỚC mutation (read-only vẫn đọc làm rõ); caller tự gắn tier/thiếu `issue_ref` không phải bằng chứng standard; số bước/số file chỉ là tín hiệu. Không đổi điều 1/4/5/6 hiện có.
`grep -n "REPO_CONTRACT" /root/.pi/agent/extensions/lead-contract.ts`

4. **Phần A/C4 — `/root/.pi/agent/agents/*.md`:** thêm mục “Được gọi khi” cho 6 file (`se-planner`, `se-plan-reviewer`, `se-tester`, `se-documenter`, `se-reviewer`, `se-devops`) theo 3 tier; riêng `se-plan-reviewer`/`se-reviewer` ghi điều kiện “khác family planner” và chỉnh cụm “Tier 2” cũ (vd `se-reviewer.md:20`) sang “critical” cho nhất quán ngữ nghĩa; giữ nguyên thân file NGOẠI TRỪ đúng cụm tier đã chỉ định (như `se-reviewer.md:20`) và mục “Được gọi khi” mới — không sửa các đoạn khác, không mở rộng phạm vi. Không thêm bước bắt buộc mới.
`grep -n "Được gọi khi" /root/.pi/agent/agents/se-planner.md`

5. **Phần A/C5 — `references/phase-execution.md` + `references/phase-0-design.md`:** map mọi ngữ nghĩa tier cũ sang 3 tier mới — `phase-0-design.md:11`/`:14` (trigger Phase 0: critical↔Tier 2, còn lại theo hậu quả × phạm vi), `:33` (sizing “Tier 0/1 lean, Tier 2 strict” → read-only/standard lean, critical strict), `phase-execution.md:9` + `:53-54` (reviewer context Tier 1/Tier 2 → standard diff-only có điều kiện / critical deep adversarial). Phase 1/1.5 chỉ bắt buộc cho critical; standard = task có scope/AC/lệnh kiểm chứng + nghiệm thu của Lead. Giữ nguyên invariant của reference.
`grep -n "Tier" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md`

6. **Phần A/C6 — `/root/.pi/agent/AGENTS.md` qua SSOT:** chèn đoạn ngắn vào §3 (3 tier do Lead chốt theo hậu quả × phạm vi; chưa rõ rủi ro ⇒ hỏi/làm rõ hoặc nâng mức TRƯỚC mutation, tự gắn tier/thiếu `issue_ref` không là bằng chứng standard; không tự duyệt phá huỷ/deploy). Ghi bằng `magpie library instructions set -`; **không sửa tay bản generated**. Trần 4096 byte.
`wc -c /root/.config/magpie/library/instructions.md`

7. **Phần A/C7 — test sở hữu (chỉ khi Phần A chạm core/hook code):** cập nhật assert trong `/root/.pi/agent/extensions/delegation-core.test.mjs` (`:43` bảng nhánh, `:54` `se-plan-reviewer`, `:60` trần 2900) để khớp nhánh mới và khẳng định không còn chuỗi trần đếm; nếu phải sửa `tests/plan-gate.test.js` của `soc-portal-gas` thì đó là **thay đổi hành vi cưỡng chế ⇒ cần duyệt riêng** (Phần B).
`cd /home/dietpi/soc-portal-gas && node --test tests/lead-orchestration-policy.test.js tests/plan-gate.test.js`

8. **Phần B — KHÔNG thi hành.** Ghi blocker: (a) khai báo tham số tool `subagent` chưa đọc được ⇒ không chứng minh `options.tier` tới gate; (b) chưa liệt kê được caller/migration; (c) fallback khi có plan hợp lệ nhưng thiếu tier **chưa chốt** — bản trước tự mâu thuẫn giữa AC và bước này nên bị bỏ; AC7 của round2 là fail-conservative (REQ6), không phải fallback. Điều kiện mở lại: đọc khai báo tool + liệt kê caller + một fixture test trước/sau.
`grep -rn "options" /root/.pi/agent/AGENTS.md`

9. **Backup/rollback — phủ TẤT CẢ file dự kiến đổi** (lưu `cp -a` trước khi sửa; tên có hậu tố ngày thi hành):

| File dự kiến đổi | Bản khôi phục |
|---|---|
| `/root/.pi/agent/extensions/lead-contract.ts` | `lead-contract.ts.bak-orch2` |
| `/root/.pi/agent/extensions/delegation-core.test.mjs` | `delegation-core.test.mjs.bak-orch2` |
| `/home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md` | `SKILL.md.bak-orch2` |
| `.../references/phase-execution.md`, `.../references/phase-0-design.md` | `.bak-orch2` từng file |
| `/root/.pi/agent/agents/{se-planner,se-plan-reviewer,se-tester,se-documenter,se-reviewer,se-devops}.md` | `.bak-orch2` từng file |
| `/root/.pi/agent/AGENTS.md` + SSOT `/root/.config/magpie/library/instructions.md` | giữ nguyên văn bản SSOT trước đổi; khôi phục bằng `magpie library instructions set -` |
| Nếu Phần B được duyệt: `/root/.pi/agent/extensions/plan-gate-core.mjs` + `soc-portal-gas/tests/plan-gate.test.js` | `.bak-orch2` từng file |

Phân biệt worktree bẩn: executor chạy `git status --short` **trước** khi sửa ở cả hai repo và ghi lại phần bẩn có sẵn; không commit/push khi chưa có thẩm quyền.
`ls -la /root/.pi/agent/extensions/lead-contract.ts.bak-orch2`

10. **Cổng cuối (do Lead/coder chạy, không phải se-planner):** file được xin duyệt là `/tmp/opencode/orchestration-simplification-2026-11-24/plan.round3.md`; artifact lịch sử `.ce253223.md` (bản planner gốc), `plan.md` (round1) và `plan.round2.md` (round2) chỉ để so sánh, không phải bản hiện hành. Chạy machine validator trên CHÍNH path round3, chỉ khi exit 0 + stdout có dòng bắt buộc mới giữ declaration trong Gate.
`node /root/.pi/agent/scripts/check-plan.js /tmp/opencode/orchestration-simplification-2026-11-24/plan.round3.md`

## Risks

| # | Rủi ro | Phát hiện bằng | Xử lý |
|---|---|---|---|
| 1 | Sửa chữ mà luồng thật vẫn cũ (hook không cưỡng chế thứ tự vai, nên text là ràng buộc mềm) | kiểm tay: đọc task thật của 3 lượt kế tiếp | ghi nhận là giới hạn; không mở rộng enforcement khi chưa có bằng chứng (Phần B) |
| 2 | Đề xuất `options.tier` bị coi là “đã xong” dù chưa chứng minh | review độc lập đọc mục Phần B | giữ nguyên trạng blocker trong mọi bản sau |
| 3 | Đổi bảng tier làm mất một số câu bất biến khi rút gọn | kiểm tay trên diff + assert test ở bước 7 | mọi bất biến phải còn ít nhất một dòng trong nguồn |
| 4 | 2900/4096 byte bị vượt | `node --test delegation-core.test.mjs` · `npm run audit:memory` | cắt văn xuôi, không nới assert |
| 5 | Worktree bẩn có sẵn bị lẫn với thay đổi task | `git status --short` trước khi sửa (executor) | ghi lại trạng thái đầu; rollback từng file theo bảng bước 9 |
| 6 | **F7:** config mặc định planner/reviewer cùng DeepSeek ⇒ audit độc lập suy yếu; phiên này user đã chọn `group/se-reviewer` (Hy4) — ngoại lệ phiên, KHÔNG phải đã sửa config mặc định | `magpie group show se-planner` · `magpie group show se-plan-reviewer` · `magpie group show se-reviewer` | critical chain ghi điều kiện khác-family + xác minh lúc launch (REQ4/AC4); không đổi routing/group mặc định, không fallback chưa phép |
| 7 | Không tự kiểm chứng được vì `node`/`git -C` bị readonly-guard chặn | thông điệp guard ghi trong mục Gate | mọi lệnh kiểm chứng do Lead/coder chạy; plan không tự nhận đã đo |

## Dossier

Anchor là đường dẫn root-relative tính từ `/`; đường dẫn tuyệt đối chính xác được giữ nguyên trong cột command.

- root/.pi/agent/extensions/lead-contract.ts:38 | grep -n "B. THAY ĐỔI TRẠNG THÁI" /root/.pi/agent/extensions/lead-contract.ts | B. THAY ĐỔI TRẠNG THÁI / ≥3 BƯỚC ⇒ delegate NGAY: ... se-planner → se-plan-reviewer → USER DUYỆT → se-coder → se-tester → se-reviewer
- root/.pi/agent/extensions/lead-contract.ts:41 | grep -n "Nhánh A: tối đa" /root/.pi/agent/extensions/lead-contract.ts | 2. Nhánh A: tối đa 2 lệnh read-only, 0 mutation; vượt 5 tool call chưa chốt ⇒ coi là B.
- root/.pi/agent/extensions/lead-contract.ts:56 | grep -n "Delegate CHỈ KHI" /root/.pi/agent/extensions/lead-contract.ts | 2. Delegate CHỈ KHI một trong bốn lý do: (i) cần review độc lập cho thay đổi rủi ro dữ liệu/quyền/hợp đồng;
- root/.pi/agent/extensions/lead-contract.ts:59 | grep -n "Plan do BẠN tự viết" /root/.pi/agent/extensions/lead-contract.ts | 3. Plan do BẠN tự viết khi thay đổi rủi ro dữ liệu/quyền/hợp đồng hoặc đổi API/UI/flow/số liệu
- root/.pi/agent/extensions/lead-contract.ts:242 | grep -n "task_slug" /root/.pi/agent/extensions/lead-contract.ts | const task = slugTask(options.task_slug ?? gate.issueRef ?? options.issue_ref);
- root/.pi/agent/extensions/lead-contract.ts:271 | grep -n "PLAN GATE: launch se-coder" /root/.pi/agent/extensions/lead-contract.ts | return deny(`PLAN GATE: launch se-coder bị chặn — ${gate.reason}. ... Truyền options.issue_ref đúng tên plan trong docs/plans/.`);
- root/.pi/agent/extensions/plan-gate-core.mjs:49 | read /root/.pi/agent/extensions/plan-gate-core.mjs | const optionRef = input?.options?.issue_ref;
- root/.pi/agent/extensions/plan-gate-core.mjs:15 | grep -n "export const GATED_AGENT" /root/.pi/agent/extensions/plan-gate-core.mjs | export const GATED_AGENT = "se-coder";
- root/.pi/agent/extensions/plan-gate-core.mjs:129 | grep -n "untracked" /root/.pi/agent/extensions/plan-gate-core.mjs | reason: "không xác định được issue_ref ... cho qua kèm cảnh báo, hãy truyền issue_ref lần sau"
- root/.pi/agent/extensions/delegation-core.test.mjs:60 | grep -n "2900" /root/.pi/agent/extensions/delegation-core.test.mjs | test("P1: CONTRACT render ≤ 2900 byte UTF-8", () => {
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:89 | grep -n "Tier 1: Standard" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | Tier 1: Standard · UI views, CSS, localized bugfix · Lean 5-phase: Planner → Plan-Reviewer (1 round) → Coder → Host Test → Reviewer
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:145 | grep -n "Phase 1.5 is mandatory" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | 1. No code change before the user approves the plan. Phase 1.5 is mandatory for Tier 1 and 2.
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:78 | sed -n '78,83p' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | [Tier 0: Docs & Metrics] [Tier 1: Standard Source] [Tier 2: Critical & Core]
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:84 | sed -n '84p' /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | ### Risk Tiers (computed by host script, never self-reported by coder)
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:114 | grep -n "Diff-only (Tier 1)" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | Phase 4: Independent Review (se-reviewer, read-only) ← Diff-only (Tier 1) or Deep (Tier 2)
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md:151 | grep -n "For a Tier 2 change" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/SKILL.md | 6. Requirement clarification happens before Phase 1 and the Lead owns it. For a Tier 2 change, a new
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-0-design.md:33 | grep -n "Sizing reuses" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-0-design.md | contract. Sizing reuses the existing tiers — Tier 0/1 lean, Tier 2 strict — never a new scale.
- home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md:53 | grep -n "For Tier 1" /home/dietpi/agent-skills-collection/skills/multi-agent-orchestration/references/phase-execution.md | - For Tier 1: Focus on diff correctness, `REQ`/`Delta`/`AC` fidelity, edge cases, and test assertions.
- root/.pi/agent/agents/se-reviewer.md:20 | grep -n "Tier 2" /root/.pi/agent/agents/se-reviewer.md | 5. Check the blast radius: does anything outside the stated scope change? Nếu diff chạm vào vùng Core/Auth/Config/Workflows (Tier 2), mở rộng phạm vi đọc sâu
- home/dietpi/soc-portal-gas/tests/plan-gate.test.js:17 | grep -n "PLAN_GATE_CORE" /home/dietpi/soc-portal-gas/tests/plan-gate.test.js | const CORE = process.env.PLAN_GATE_CORE ?? "/root/.pi/agent/extensions/plan-gate-core.mjs";
- root/.pi/agent/AGENTS.md:1 | head -1 /root/.pi/agent/AGENTS.md | <!-- magpie:begin · written by magpie from its Library |

## Gate

PLAN-CHECK: OK (0 errors)

Bản được xin duyệt: `/tmp/opencode/orchestration-simplification-2026-11-24/plan.round3.md` (round3, sau audit ROUND: 2 — `PLAN-AUDIT: FAIL`, 2 blocker PA0-1/PA0-5). Artifact lịch sử: `.ce253223.md` (bản planner gốc), `plan.md` (round1), `plan.round2.md` (round2) — chỉ để so sánh, không phải bản hiện hành. Dòng trên là declaration tự khai của bản candidate theo machine contract. se-documenter chạy validator thật trên chính path round3 (`node /root/.pi/agent/scripts/check-plan.js /tmp/opencode/orchestration-simplification-2026-11-24/plan.round3.md`) và chỉ công bố sẵn sàng khi exit 0 + stdout chứa đúng dòng đó; raw command/exit/stdout/sha256 được ghi trong báo cáo round3 riêng, không lặp lại tại đây. Nếu lần chạy thật FAIL thì bản candidate giữ trạng thái chưa đạt — không sửa checker, không bịa stdout/exit.

## Không kiểm

- Cổng `check-plan.js` trên artifact gốc `.ce253223.md` **chưa chạy trong phiên planner** (bị guard chặn, thông điệp guard ghi trong lịch sử phiên); các bản `plan.md` (round1), `plan.round2.md` (round2) và `plan.round3.md` (round3 — file được xin duyệt) do se-documenter tạo — validator thật chạy trên `plan.round3.md`, raw command/exit/stdout/sha256 ở báo cáo round3 riêng. Mọi lệnh test trong Plan là kỳ vọng, không phải kết quả đã đo.
- Chưa chạy `delegation-core.test.mjs`, 2 suite `soc-portal-gas`, `audit:memory`, `check-lessons.mjs`.
- Chưa đọc khai báo tham số tool `subagent` của runtime ⇒ **không chứng minh** được `options.tier` tới gate (blocker Phần B); chưa liệt kê caller/migration.
- Chưa xác minh trạng thái worktree bẩn của `/home/dietpi/soc-portal-gas` và `/home/dietpi/agent-skills-collection` (`git -C` bị chặn) ⇒ executor phải tự chạy `git status --short` và ghi lại trước khi sửa; đây là điểm **chưa chứng minh**, không phải “sạch”.
- Chưa quét `/root/.pi/agent/skills/` xem có bản sao thứ hai của skill orchestration.
- Không đọc telemetry hay task của phiên khác (theo yêu cầu); các AC dùng fixture/test hoặc kiểm tay, không dùng log phiên.
- F7 đã kiểm 3 vai bằng `magpie group show`: `se-planner` + `se-plan-reviewer` cùng DeepSeek (config mặc định, chưa đổi), `se-reviewer` = Hy4 (ngoại lệ user chọn cho phiên này); chưa kiểm `se-coder`/`se-tester`.
- Chưa đo chi phí/thời gian ⇒ plan **không** cam kết tiết kiệm.
## Thẩm định plan

PLAN-AUDIT: OK — 0 PA0 · 0 PA1 · ROUND: 3

> **Attribution (do Lead chuyển giao, se-documenter không tự audit):** reviewer `magpie/group/se-reviewer` (family Hy4 — khác DeepSeek của planner se-planner/se-plan-reviewer) đã audit độc lập bản `plan.round3.md`, thinking high; reviewer emit `PLAN-AUDIT: PASS` + `ROUND: 3` và tự nói tương đương `OK — 0 PA0 · 0 PA1`, PA0-1/PA0-5 CLOSED, không regression/blocker PA0/PA1 mới. Dòng verdict trên là serialization máy đọc của gate (`PLAN-AUDIT: OK|FAIL … 0 PA0 … ROUND: <n>`); "PASS" của reviewer map sang "OK" theo chính lời tương đương của reviewer. Nguồn verdict: child task `thread:delegated-task:command%3Amcp%3Ad5a6ce80-89ec-474b-b547-566b4164f4f6%3Adelegate-task%3Abb6f73d8-28ea-4807-bfd3-bdd0f7b664a9`, Lead đọc bằng `t3_thread_read`.
>
> **User approval:** `Duyệt` (2026-11-24) sau khi Lead trình phạm vi `plan.round3.md` — CHỈ Phần A. Part B / `options.tier` enforcement, config/routing/model/default/registry, commit/push, install/upgrade, lessons cleanup CHƯA được phép.
>
> **Audit anchor:** bản được audit là `plan.round3.md` sha256 `25b85d4661eb2315f7c3de440963a375444235183663ba62c5eb0f86c7e487c7`; structural validator `node /root/.pi/agent/scripts/check-plan.js` exit 0, stdout `PLAN-CHECK: OK (0 errors)` trên đúng hash đó (report round3). Bản này (`plan.approved.md`) là bản bàn giao hậu audit — KHÔNG chạy lại check-plan (C8 yêu cầu thân mục này rỗng ở giai đoạn structural trước audit; verdict ghi sau audit là việc khác).
