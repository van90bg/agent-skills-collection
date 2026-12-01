---
name: deepseek-buff
description: DeepSeek optimization framework reverse-engineered from Freebuff (Codebuff) via Craft-Anything inspection. Eliminates 1-call-per-step latency, fixes JSON tool-call malformations, prevents budget-laziness hallucinations, handles wire-protocol merging, 15-min cache compaction, and reasoning tag streaming. Use when running coding agents, subagents, or coordinators on DeepSeek models (V3, V4, V4.1 Flash, V4 Pro).
license: MIT
metadata:
  author: van90bg
  version: "1.0"
  category: core
  triggers: ["deepseek", "freebuff", "codebuff", "batching", "deepseek-flash", "deepseek-v4", "tool repair", "think tag"]
---

# DeepSeek Buff — The Freebuff DeepSeek Optimization Framework

> Clean-room reverse-engineered from `freebuff.com` / `CodebuffAI/freebuff` using the `storytold/craft-anything` inspection methodology.
> Solves the six fundamental failure modes of DeepSeek models (V3, V4, V4.1 Flash, V4 Pro) in automated coding workflows.

---

## 1. When to Use

- **Always apply** when using DeepSeek models for code generation, multi-agent pipelines (`builder`, `base3`), or automated reviews.
- **Apply when encountering**:
  - Slow tasks where DeepSeek calls tools one by one (read file A, wait, read file B, wait).
  - Truncated or incomplete implementations where DeepSeek skips verification or does partial work.
  - JSON parse errors in tool calling (`SyntaxError: Unexpected token ...` in `str_replace` or file writes).
  - API errors: `400 Bad Request` regarding assistant message ordering or missing reasoning content on tool calls.
  - Raw `<think>` or `</think>` tags leaking into user chat or tool arguments.

---

## 2. The 6 Core Pillars

### Pillar 1: Dual-Layer Batching Prompt Architecture

DeepSeek V4.1 Flash defaults to serial execution (1 tool call per step). Each step repeats conversation history, exploding token cost and latency.

#### A. System Prompt Injection (`## Work in batches`)
Append this section to the system prompt (outside dynamic context):

```markdown
## Work in batches

Every response is a round trip: the whole conversation is sent again before the next reply begins, so a task done in fewer responses finishes sooner. Get as much done in each response as you can.

Batching is about fewer round trips, never about doing less: do every part of the request and verify it.

- **Make every call you already can.** Tool calls that do not depend on each other's results belong in one response, not in a sequence of responses.
- **Search in one batch.** When you need to find something, send every code_search and glob you can think of together (the names, strings and paths it could be under), rather than one search per response.
- **Read in one batch.** Read every file that looks relevant in one read_files call, often 5 to 15 of them, including the ones you expect to need next, rather than one file at a time. Go back for more only when what you read points to something specific.
- **Explore with the dedicated tools.** Dedicated search and read tools take many patterns or paths per call; single terminal calls do not.
- **Edit in one batch.** Make all the edits you already know in one response.
- **Check in one batch.** Run the checks in the same response as your last edits, as one terminal command that runs every check the change needs (for example each touched package's typecheck and the tests that cover the change), each with its exit status echoed and not piped into head or tail.
- **Stop when it is done.** Once every part of the request is done and its checks pass, or the question is answered, give the final message.
```

> ⚠️ **CRITICAL ANTI-LAZINESS GUARD**:
> Never use phrases like *"costs less"*, *"save budget"*, or *"minimal changes"*. Freebuff production traces proved that DeepSeek reasons: *"My budget is limited, so I should do a partial fix."*
> You **MUST** use the exact invariant:
> `Batching is about fewer round trips, never about doing less: do every part of the request and verify it.`

#### B. Per-Turn Dynamic Step Reminder (`stepPrompt`)
DeepSeek Flash drifts back to 1-call-per-step after 2–3 turns unless reminded. Inject this exact prompt at the end of each user step (strip it from history before archiving):

```text
Work in batches: put every tool call you can already make into this response (all the searches you can think of, every file worth reading, all the edits you know with their checks in one command). Once every part of the request is done and checked, give the final message instead.
```

---

### Pillar 2: Tool Call JSON & Name Repair Engine

DeepSeek V4 Flash frequently breaks JSON when emitting code strings. Intercept JSON parse failures using the bundled engine (`scripts/repair-tool-json.js`):

1. **Unescaped Quotes (`unescaped-quote`)**:
   DeepSeek leaves quotes unescaped in JSX/HTML (`<div className="card">`). The engine tracks parsing containers and selectively escapes interior `"` characters.
2. **Raw Control Characters (`raw-control-character`)**:
   Replaces literal raw newlines inside string literals with `\n`.
3. **Unclosed Arrays (`unclosed-array`)**:
   DeepSeek often closes an array with an object closer (`}` instead of `]}`). The engine injects `]` before the brace.
4. **Invalid Escape Backslashes (`invalid-escape`)**:
   Doubles lone backslashes in Windows file paths (`dir\file.ext`) and code regexes (`\s`, `\d`, `\w`).
5. **Tool Name Aliasing**:
   Maps hallucinated tool names to harness tools:
   - `run_command`, `run_default`, `run_exec_command`, `bash`, `terminal_command` ➔ `run_terminal_command` / `bash`
   - `run_code_search`, `grep` ➔ `code_search`
   - `run_files` ➔ `read_files`

---

### Pillar 3: Wire Protocol & Assistant Message Merging

DeepSeek API enforces strict wire protocol invariants:
1. **Merge Assistant Messages**:
   Thinking models validating tool-call replay require the turn's `reasoning_content` to sit **directly on the message carrying `tool_calls`**.
   - ❌ WRONG: Message 1 (`{role: 'assistant', reasoning_content: '...'}`), Message 2 (`{role: 'assistant', tool_calls: [...]}`).
   - ✅ CORRECT: One merged message:
     ```json
     {
       "role": "assistant",
       "content": "",
       "reasoning_content": "...",
       "tool_calls": [...]
     }
     ```
2. **Streaming `<think>` Tag Sanitization**:
   When routing through OpenAI-compatible proxies that lack native `reasoning_content` deltas, the stream arrives with `<think>...</think>`.
   Use a streaming state machine to intercept text between `<think>` and `</think>` and reroute it to the thinking container. Never leave dangling `</think>` in visible output.

---

### Pillar 4: Cache-Aware Compaction & Context Policy

DeepSeek providers employ aggressive prefix caching with a **~15-minute TTL**:
- **Cache Expiry Idle Trigger (`cacheExpiryMs`)**: Set to **15 minutes** (`900,000 ms`). If idle > 15m, cache is cold.
- **Compaction Floor (`cacheExpiryMinTokens`)**: Set to **40,000 tokens** (instead of 140k). Because a cold prefill costs ~40x a cached read, compacting history after an idle gap saves significant cost.
- **Context Ceiling**: Set target context budget to **312,500 tokens** (threshold at 80% = 250,000 tokens).

---

### Pillar 5: Reasoning Effort Ladder

- Supported tiers: `low`, `high`, `max` (default `high`).
- **Compatibility Mapping**:
  If a harness or UI requests `medium`, **always map `medium` ➔ `high`**.
  *Never clamp `medium` down to `low`*, as this silently degrades reasoning on complex coding tasks.

---

### Pillar 6: Dedicated Adversarial Reviewer ("Nit Pick Nick")

When orchestrating subagents, run a specialized DeepSeek code reviewer:
- **Role**: Read-only, 0 tool calls permitted.
- **Thinking Discipline**: Must think through changes inside `<think></think>` tags before drafting feedback.
- **Prompt Specification**:
  ```text
  You are a subagent that reviews code changes and gives helpful critical feedback. Do not use any tools.

  Task: Provide helpful critical feedback on the last file changes made. Find ways to improve the code.
  Be brief: If you don't have much critical feedback, simply say it looks good in one sentence. No need to include a section on the good parts or "strengths" -- we just want critical feedback.
  DO NOT CALL ANY TOOLS! You can only suggest changes.
  Before providing your review, use <think></think> tags to think through the changes.

  Guidelines:
  - Advocate for the user: ensure every requirement in the user prompt is addressed.
  - Keep changes minimal and focused.
  - Simplify logic; reuse existing functions.
  - No new dead code, no missing imports, no unintended deletions.
  - Remove unnecessary try/catch blocks.
  - Be extremely concise.
  ```

---

## 3. Quick Integration Checklist

| Step | Action | Freebuff Reference |
| :--- | :--- | :--- |
| **1. System Prompt** | Add `## Work in batches` + invariant rule | `agents/base3.ts` |
| **2. Turn Hook** | Inject `stepPrompt` reminder on each turn | `common/.../base3-step-prompt.ts` |
| **3. Tool Parsing** | Wrap JSON parse with `repair-tool-json.js` | `common/.../repair-tool-json.ts` |
| **4. Wire Messages** | Merge `reasoning_content` with `tool_calls` | `packages/.../convert-to-openai-...` |
| **5. Context Limits** | Set 15m idle TTL, 40k floor, 312.5k ceiling | `common/.../compaction-policy.ts` |
| **6. Reasoning Effort**| Force `medium` ➔ `high` | `common/.../freebuff-models.ts` |

## 4. Bản đã cài trên máy này (đã kiểm chứng sống)

| Lớp | Đường dẫn | Trạng thái |
| :--- | :--- | :--- |
| Core (6 pillar, 32 test) | `$PI_CODING_AGENT_DIR/skills/deepseek-buff/src/` (default `~/.pi/agent/skills/…`) | `npm test` → 32/32 |
| Extension pi | `~/.pi/agent/extensions/deepseek-buff.ts` | mặc định **BẬT**; `PI_DEEPSEEK_BUFF=0` tắt, `=dry` chỉ báo |
| Plugin magpie | `github:van90bg/magpie-deepseek-buff` | gateway middleware, quyết định **mỗi try** qua `ctx.provider.model` |
| Adapter CLI | `src/magpie-adapter.js` | `node src/magpie-adapter.js <group>` → có nên buff group đó không |
| Nhật ký đo | `~/.pi/agent/deepseek-buff-events.jsonl` | mỗi quyết định + mỗi lần sửa thật (`PI_DEEPSEEK_BUFF_LOG=0` tắt) |

**Đã sửa 01/12/2026** (đo trên 461 session, 10.768 lượt assistant):

- Gate của extension so `/deepseek/i` với **id group** (`group/lead-coordinator`…) nên chỉ phủ 212 lượt (1,97%). Nay `decideBuff()` phân giải `magpie group <id>` (cache 5 phút, fail-open) → phủ **565 lượt (5,25%)**.
- Alias `grep → code_search` đổi **314** call hợp lệ sang tên tool không tồn tại; đã xoá họ `code_search`, thêm `canonicalToolName(..., { knownTools })` để không bao giờ đổi tên tool có thật.
- `readGroup` giả định `magpie` trên PATH → `spawn magpie ENOENT`; nay `resolveMagpieBin()` tự tìm `~/.local/bin/magpie`.
- Ca ĐỎ của gate extension không import được (`.bak-stepfix-…` sai đuôi) → nay dùng fixture `test/fixtures/extension-pristine-stepfix.ts`; chạy thật và đỏ như kỳ vọng.
- Gate: core `npm test` 34/34 · extension 13/13 · plugin 25/25.

Bằng chứng qua gateway thật (`127.0.0.1:3425`): `auto/deepseek-v4-flash` trả lời
`YES` cho "system prompt có heading Work in batches?", `kilo/kilo-auto/free`
trả lời `NO`.
