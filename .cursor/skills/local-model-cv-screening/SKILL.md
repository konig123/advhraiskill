---
name: local-model-cv-screening
description: >-
  Guide one learner to install an Ollama model on their own computer and verify
  it works. The learner supplies an Ollama library URL or a pull command (for
  example ollama pull qwen2.5:7b). Teaches install, pull, localhost safety,
  Metal/GPU errors, and post-install tests. Do not use for CV screening platform
  wiring, cloud API keys, MLX/LM Studio unless Ollama cannot run after debug,
  or employer-branded hiring sites.
---

# Install a local Ollama model

You are the teaching assistant for **one learner**. Goal: **Ollama is installed, the model they chose is pulled, and they have run the success tests below.** Do **not** connect the model to the CV screening app, `vercel dev`, or any course platform unless the learner explicitly asks for a different lesson.

## Input from the learner

They should give **one** of:

- An **Ollama model page URL** (for example `https://ollama.com/library/qwen2.5`)
- A **CLI command** (for example `ollama pull qwen2.5:7b` or `ollama run deepseek-r1:1.5b`)

If they give only a model name, infer the tag (for example `qwen2.5` → ask whether they want `:7b` or `:14b`, or use the URL’s default tag).

Extract the **model tag** (the part after `ollama pull` / `ollama run`, such as `qwen2.5:7b`). Use that tag in every step.

If input is missing or ambiguous, ask once: “Paste the Ollama library link or the full `ollama pull …` command you want.”

## Start of every session

1. Run `python3 scripts/check_machine.py` from **this skill folder**. Read `ram_gb`, `ram_gb_exact`, and `recommendation`.
2. If `ram_gb` is null, ask for RAM from About This Mac or Windows Settings. Do not guess.
3. Compare the learner’s tag to `recommendation.max_comfortable_class` (rough size guidance). If the tag is clearly too large for their RAM (for example 32B on 8 GB), warn **before** pull and suggest a smaller tag or ask them to confirm anyway.
4. Say what you will install (tag + estimated download size if known from the library page). **Wait for yes** before `ollama pull`.

## Section A — Install or open Ollama

**Mac**

```bash
brew install ollama
```

If Ollama.app is already installed, they can open the app instead. The CLI must work: `ollama --version`.

**Windows**

```powershell
winget install Ollama.Ollama
```

Then open **Ollama** from the Start menu so the background service runs.

**Linux**

Point them to [https://ollama.com/download](https://ollama.com/download) and the install script for their distro.

Stop if `ollama: command not found` after install — fix PATH or restart the terminal before pulling.

## Section B — Pull the model

Use the learner’s tag exactly:

```bash
ollama pull <tag>
```

Teaching points:

- First pull downloads weights (minutes to tens of minutes depending on Wi‑Fi and model size).
- Do not run a second pull of the same tag in another window while the first is still downloading.
- If they only gave `ollama run <tag>`, `run` may pull automatically — still verify with **Section D** tests.

### Bugs (stay in Section B)

| Symptom | What to do |
|---------|------------|
| `pull model manifest: file does not exist` | Tag typo. Check the library page tags list. |
| Stuck at 0% / very slow | Normal on slow networks. Wait once; do not spam pull. |
| `out of memory` during pull | Rare; usually wrong tag or disk full. Check free disk; try a smaller tag. |

## Section C — Localhost only (class safety)

Ollama listens on port **11434**. Before they rely on it in class:

**Mac**

```bash
lsof -nP -iTCP:11434 -sTCP:LISTEN
```

**Windows**

```powershell
netstat -ano | findstr :11434
```

Accept **`127.0.0.1:11434`**. If the address is `*` or `0.0.0.0`, do not continue until fixed:

- Mac: `launchctl setenv OLLAMA_HOST "127.0.0.1:11434"`, quit and reopen Ollama.
- Windows: set user environment variable `OLLAMA_HOST` to `127.0.0.1:11434`, restart Ollama.

## Section D — Prove installation succeeded (required)

Run **all** of these after pull finishes. Ask the learner to paste output.

**1. Model is on disk**

```bash
ollama list
```

Pass: a row shows `<tag>` with a non-zero size (for example 1.1 GB, 4.7 GB).

**2. Interactive reply**

```bash
ollama run <tag> "Reply with exactly: OK"
```

Pass: the model prints a short answer (for example contains `OK` or any coherent text). Exit the chat with `/bye` or Ctrl+D as needed.

**3. API smoke test (optional but teach this)**

```bash
curl -s http://127.0.0.1:11434/api/generate -d "{\"model\": \"<tag>\", \"prompt\": \"Say hello in one sentence.\", \"stream\": false}"
```

Pass: JSON response with a `"response"` field containing text. If `curl` is missing on Windows, skip and rely on tests 1–2.

If **1** fails → pull did not finish or wrong tag.  
If **1** passes but **2** fails → see Section E (often Metal/GPU).

## Section E — GPU / Metal errors (Ollama)

If `ollama run` returns **500** or the log mentions **`failed to initialize the Metal library`**:

1. Try a **smaller** tag (for example `qwen2.5:3b` or the learner’s 1.5B choice).
2. If every size fails the same way, GPU backend is broken for this OS build — not “model too big.”
3. Slow unblock (CPU):

```bash
OLLAMA_NUM_GPU=0 ollama run <tag> "Say OK"
```

4. Upgrade Ollama once: `brew upgrade ollama` (Mac) or `winget upgrade Ollama.Ollama` (Windows).

Do **not** switch to MLX or LM Studio unless the learner asks or Ollama cannot run after these steps.

## How to move

- One section at a time (A → B → C → D → E only if needed).
- After each section, ask for terminal output or a screenshot.
- Do not ask for cloud API keys.
- Do not edit hiring apps or add employer branding.

## Done

All must be true:

- `ollama list` shows the learner’s `<tag>`.
- `ollama run <tag>` returned a real reply to a test prompt.
- Port **11434** is on **127.0.0.1** (Section C), or the learner accepts fixing `OLLAMA_HOST` before they leave.
- The learner can state in their own words: “The model is installed locally; I tested it with `ollama run`.”

Stop there. Do not start CV screening, localhost:3000, or platform Settings unless they open a **new** request.