# Install a local Ollama model (instructor handout)

Use with the **local-model-cv-screening** Cursor skill. The skill file is the source of truth for the agent; this page is optional for trainers.

**Scope:** install Ollama, pull the model the student chose, verify it works. **Not in scope:** CV screening platform, `vercel dev`, or API keys.

## Student provides

- Ollama library URL, or  
- `ollama pull <tag>` / `ollama run <tag>`

## Lesson order

| Section | Goal |
|---------|------|
| A | Ollama installed (`ollama --version`) |
| B | `ollama pull <tag>` completes |
| C | Port 11434 on `127.0.0.1` only |
| D | `ollama list` + `ollama run` + optional `curl` API test |
| E | Metal/GPU errors only if D fails |

## Success tests (Section D)

1. `ollama list` — tag appears with size  
2. `ollama run <tag> "Reply with exactly: OK"` — coherent reply  
3. `curl` to `http://127.0.0.1:11434/api/generate` — JSON with `response` field  

Student should be able to say: the model is local and they tested it with `ollama run`.

## RAM

Trainer or agent runs `python3 scripts/check_machine.py` from the skill folder before a large pull.