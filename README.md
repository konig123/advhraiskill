# Advanced HR AI Skills

Cursor skills for the **workplace generative AI / CV screening** track: build the student UI shell, then host a local instruct model and connect it to the screening platform without a cloud API key.

## What this repo installs

| Skill | What it does |
|---|---|
| `cv-screening-foundation` | Builds the student **empty frame** (`student-cv-screening/index.html`): five sidebar screens, placeholder actions only — no AI, no server. Copy from the skill’s `assets/index.html` verbatim before vibe-coding features |
| `local-model-cv-screening` | **Teaching assistant** for one learner: runs `scripts/check_machine.py`, picks **instruct** models from RAM/OS (Apple Silicon MLX, Ollama, or LM Studio), walks the course guide section by section, and completes **Local Model** screening on localhost without sending practice CVs to the cloud |

**Course guide (not inside the skill):** step-by-step commands and bug lists → [`docs/local-model-cv-screening-teaching-guide.md`](docs/local-model-cv-screening-teaching-guide.md)

## Install in Cursor (students)

Do **one** of the two options. Option A is enough for class.

### Option A — Open this folder (recommended)

1. On GitHub, click the green **Code** button → **Download ZIP** (or clone).
2. Unzip or clone so you have a folder named `advhraiskill`.
3. Open Cursor → **File → Open Folder…** → choose `advhraiskill`.
4. Check **Customize** in the sidebar → **Skills**. You should see `cv-screening-foundation` and `local-model-cv-screening`.
5. Start the foundation lesson in Agent chat, for example:

```text
Build the CV screening foundation frame in my workspace
```

For the local model lesson, attach the skill and say:

```text
Help me host a local model and connect it to the CV screening platform
```

Keep the **course teaching guide** open: `docs/local-model-cv-screening-teaching-guide.md`.

### Option B — Install for every project (global)

**Terminal (Cursor → Terminal → New Terminal):**

```bash
npx skills add konig123/advhraiskill --agent cursor --global
```

**Or copy by hand:** copy each folder under `.cursor/skills/` from this repo into:

- Mac: `~/.cursor/skills/`
- Windows: `%USERPROFILE%\.cursor\skills\`

Restart Cursor and confirm both skills appear under **Customize → Skills**.

## Typical class order

1. **`cv-screening-foundation`** — empty shell in `student-cv-screening/`.
2. **`local-model-cv-screening`** — local **instruct** model + platform `start-local.sh` + Settings → **Local Model** + one practice CV end-to-end.

Use **Qwen2.5 instruct** (Ollama `qwen2.5:7b` / `qwen2.5:14b`, or MLX `Qwen2.5-*-Instruct-4bit`). Do **not** use DeepSeek **R1** as the screening default — reasoning output often breaks JSON parsing in the platform API.

## For instructors

This repository is public on purpose. It contains skill markdown, the teaching guide, and `check_machine.py` (no API keys, no `.env`).

After editing a skill locally, copy the changed folder back into `.cursor/skills/` here and open a pull request.