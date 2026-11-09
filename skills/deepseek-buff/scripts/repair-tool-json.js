#!/usr/bin/env node
/**
 * Standalone Tool JSON Repair Engine reverse-engineered from Freebuff / Codebuff.
 * Fixes common tool-call JSON malformations and hallucinated tool names from DeepSeek models.
 */

const TOOL_NAME_ALIASES = {
  run_command: 'run_terminal_command',
  run_default: 'run_terminal_command',
  run_exec_command: 'run_terminal_command',
  run_terminal_code: 'run_terminal_command',
  exec_command: 'run_terminal_command',
  run_code: 'run_terminal_command',
  terminal_command: 'run_terminal_command',
  bash: 'run_terminal_command',
  run_terminal_code_search: 'code_search',
  run_code_search: 'code_search',
  grep: 'code_search',
  run_files: 'read_files',
}

function scan(text, visit) {
  let out = ''
  let inString = false
  for (let i = 0; i < text.length; i++) {
    const ch = text[i]
    if (inString && ch === '\\') {
      out += ch + (text[i + 1] ?? '')
      i++
      continue
    }
    out += visit(ch, inString)
    if (ch === '"') inString = !inString
  }
  return out === text ? undefined : out
}

function escapeControlCharacters(text) {
  return scan(text, (ch, inString) =>
    inString && ch < ' ' ? JSON.stringify(ch).slice(1, -1) : ch
  )
}

function closeArraysBeforeBraces(text) {
  const containers = []
  return scan(text, (ch, inString) => {
    if (inString) return ch
    if (ch === '{' || ch === '[') containers.push(ch)
    if (ch !== '}' && ch !== ']') return ch
    let closers = ''
    while (ch === '}' && containers[containers.length - 1] === '[') {
      containers.pop()
      closers += ']'
    }
    containers.pop()
    return closers + ch
  })
}

function escapeLoneBackslashes(text) {
  let out = ''
  let inString = false
  for (let i = 0; i < text.length; i++) {
    const ch = text[i]
    if (inString && ch === '\\') {
      const next = text[i + 1] ?? ''
      if (/["\\/bfnrt]/.test(next) || /^u[0-9a-fA-F]{4}/.test(text.slice(i + 1, i + 6))) {
        out += ch + next
        i++
      } else {
        out += '\\\\'
      }
      continue
    }
    if (ch === '"') inString = !inString
    out += ch
  }
  return out === text ? undefined : out
}

const AFTER_KEY = /\s*:/y
const AFTER_OBJECT_VALUE = /\s*(?:\}\s*(?:[,\]}]|$)|,\s*"(?:[^"\\]|\\.)*"\s*:)/y
const AFTER_ARRAY_VALUE = /\s*(?:\]\s*(?:[,\]}]|$)|,\s*["{[\-\dtfn])/y
const AFTER_TOP_LEVEL = /\s*$/y

function escapeStrayQuotes(text) {
  const containers = []
  let out = ''
  let inString = false
  let isKey = false
  let expectKey = false
  for (let i = 0; i < text.length; i++) {
    const ch = text[i]
    if (inString) {
      if (ch === '\\') {
        out += ch + (text[i + 1] ?? '')
        i++
        continue
      }
      if (ch !== '"') {
        out += ch
        continue
      }
      const container = containers[containers.length - 1]
      const follow = isKey
        ? AFTER_KEY
        : container === '{'
          ? AFTER_OBJECT_VALUE
          : container === '['
            ? AFTER_ARRAY_VALUE
            : AFTER_TOP_LEVEL
      follow.lastIndex = i + 1
      if (follow.test(text)) {
        out += ch
        inString = false
      } else {
        out += '\\"'
      }
      continue
    }
    out += ch
    if (ch === '"') {
      inString = true
      isKey = expectKey
    } else if (ch === '{' || ch === '[') {
      containers.push(ch)
      expectKey = ch === '{'
    } else if (ch === '}' || ch === ']') {
      containers.pop()
    } else if (ch === ',') {
      expectKey = containers[containers.length - 1] === '{'
    } else if (ch === ':') {
      expectKey = false
    }
  }
  return out === text ? undefined : out
}

const TOOL_JSON_REPAIRS = [
  { name: 'unescaped-quote', repair: escapeStrayQuotes },
  { name: 'raw-control-character', repair: escapeControlCharacters },
  { name: 'unclosed-array', repair: closeArraysBeforeBraces },
  { name: 'invalid-escape', repair: escapeLoneBackslashes },
]

function parseToolJson(text) {
  try {
    return { value: JSON.parse(text) }
  } catch {}
  const applied = []
  let currentText = text
  for (const { name, repair } of TOOL_JSON_REPAIRS) {
    const repaired = repair(currentText)
    if (repaired === undefined) continue
    currentText = repaired
    applied.push(name)
    try {
      return { value: JSON.parse(currentText), repair: applied.join('+'), repairedText: currentText }
    } catch {}
  }
  return undefined
}

function resolveToolName(name) {
  return TOOL_NAME_ALIASES[name] || name
}

module.exports = {
  parseToolJson,
  resolveToolName,
  escapeStrayQuotes,
  escapeLoneBackslashes,
  closeArraysBeforeBraces,
  escapeControlCharacters,
  TOOL_NAME_ALIASES,
}

if (require.main === module) {
  const sampleBrokenJson = '{"path": "test\\file.js", "content": "<div className="card">hello</div>"}'
  console.log('Testing repair on broken JSON:', sampleBrokenJson)
  const result = parseToolJson(sampleBrokenJson)
  console.log('Repaired result:', result)
}
