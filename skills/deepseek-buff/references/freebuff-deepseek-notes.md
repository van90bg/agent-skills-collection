# DeepSeek Optimization Architecture in Freebuff (Reverse-Engineered via Craft-Anything Methodology)

## 1. Executive Summary & Evidence

From inspecting `freebuff.com`, the npm binary distribution `freebuff@0.2.36`, and the underlying engine repository `CodebuffAI/freebuff`, Freebuff's exceptional performance and cost-efficiency on DeepSeek models (specifically DeepSeek V4.1 Flash, V4.1 Flash Fast, and V4 Pro) stem from 6 battle-tested systemic tweaks rather than a simple prompt overlay.

Without these tweaks, DeepSeek models in automated coding benchmarks suffer from:
1. **Chatty 1-call-per-step serialization**, leading to cache misses and high roundtrip latency.
2. **"Budget limitation" hallucinations**, where the model cuts corners or avoids testing when prompted naively about efficiency.
3. **Tool call JSON syntax failures** (unescaped quotes in JSX, unclosed array brackets, lone backslashes).
4. **Tool name hallucinations** (`run_command`, `bash`, `grep`).
5. **Wire protocol failures** (separate adjacent assistant messages causing API 400s; reasoning tag leakage in proxy lanes).

---

## 2. Core Tweaks Discovered

### A. The Dual-Layer Batching Protocol (Base3 Engine)

- **Root Cause**: DeepSeek V4.1 Flash has an innate bias to emit 1 tool call per step. In long tasks, this multiplies API round trips and causes the prefix cache (15-min TTL) to expire.
- **System Prompt Section (`## Work in batches`)**:
  Instructs the model to make all independent tool calls in a single turn.
  **Critical Guardrail Phrasing**:
  > *"Batching is about fewer round trips, never about doing less: do every part of the request and verify it."*
  (In Freebuff's internal traces, prompts that said "costs less" or "budget is limited" caused DeepSeek Flash to skip required files or omit verification commands).
- **Per-Step Dynamic Reminder (`stepPrompt`)**:
  Appended at the end of each user turn, and pruned from history on subsequent turns:
  > *"Work in batches: put every tool call you can already make into this response (all the searches you can think of, every file worth reading, all the edits you know with their checks in one command). Once every part of the request is done and checked, give the final message instead."*

### B. Tool JSON & Name Recovery Engine (`repair-tool-json.ts`)

- **Unescaped Quotes**: Fixes code snippets where `"` is not escaped inside JSON strings (e.g., JSX attributes `className="card"` or string templates).
- **Control Characters**: Escapes raw unescaped newlines in string arguments.
- **Unclosed Arrays**: Rewrites misplaced object closers (`}` closing an array before closing the object) to `]}`.
- **Invalid Backslashes**: Automatically escapes lone backslashes in Windows file paths or regex patterns (`\s`, `\d`, `\w`).
- **Tool Aliasing**: Transparently translates hallucinated names (`run_command`, `bash`, `run_code`, `grep`, `run_files`) to standard harness tools (`run_terminal_command`, `code_search`, `read_files`).

### C. Wire Protocol & Reasoning Stream Guard (`convert-to-openai-compatible-chat-messages.ts` & `think-tag-stream.ts`)

- **Single Wire Assistant Message**: DeepSeek V4 requires `reasoning_content` to sit directly ON the same assistant message that carries `tool_calls`. Emitting separate adjacent assistant messages results in API error 400. Freebuff explicitly merges consecutive assistant messages into one before sending.
- **Reasoning Stream Extraction**: In proxy lanes that return reasoning inside `content` wrapped in `<think>...</think>`, Freebuff's `ThinkTagStream` dynamically strips these tags and routes reasoning to the reasoning channel, preventing raw `<think>` leak into text or tool arguments.

### D. Context Cache & Compaction Policy (`compaction-policy.ts`)

- **Cache Expiry TTL**: DeepSeek provider caches last ~15 minutes.
- **Idle Compaction Threshold**: `cacheExpiryMs = 15 * 60 * 1000` (15 minutes).
- **Minimum Token Floor for Compaction**: `cacheExpiryMinTokens = 40,000` tokens (halves the cold prefill cost after an idle pause, saving ~40x vs cold tokens).
- **Context Ceiling**: `DEEPSEEK_FLASH_CONTEXT_BUDGET = 312,500` tokens.
- **Compaction Trigger**: Compaction fires at 80% of max context length.

### E. Reasoning Effort Ladder (`reasoning-effort.ts`)

- DeepSeek V4 / V4.1 supports `low`, `high`, `max` (default `high`).
- **Compatibility Trap**: Freebuff found that if a client or UI selects `medium`, it must be mapped to `high` (`medium -> high`). Standard clamping down to `low` causes a silent reasoning downgrade.

### F. Adversarial Code Reviewer ("Nit Pick Nick")

- Read-only subagent with 0 tool calls.
- Mandatory `<think></think>` reasoning before drafting review.
- Strictly concise: zero praise / congratulations; focuses exclusively on missing user requirements, logic simplification, dead code elimination, and style consistency.
