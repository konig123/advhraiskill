# Advanced HR AI Skills

Cursor skills for the **workplace generative AI / CV screening** track, plus a locked calculation script for a cleaned sheet or a header-only file.

## What this repo installs

| Skill | What it does |
|---|---|
| `cv-screening-foundation` | Builds the student **empty frame** (`student-cv-screening/index.html`): five sidebar screens, placeholder actions only — no AI, no server. Copy from the skill’s `assets/index.html` verbatim before vibe-coding features |
| `local-model-cv-screening` | **Ollama install only:** learner pastes an Ollama library link or `ollama pull …` command; the agent guides install, pull, localhost safety (port 11434), then **success tests** — `ollama list`, `ollama run`, optional API `curl`. Does **not** wire the model into the CV screening app |
| `locked-calculation-script` | Asks for the columns, cutoff, inclusion, grouping, and formula, then fills a fixed calculation script. Call it with `/locked-calculation-script`. Use when the sheet is already cleaned, or only the header row is available |

**Optional instructor handout:** [`docs/local-model-cv-screening-teaching-guide.md`](docs/local-model-cv-screening-teaching-guide.md) (short; the agent follows `SKILL.md`).

## Install in Cursor (students)

Do **one** of the two options. Option A is enough for class.

### Option A — Open this folder (recommended)

1. On GitHub, click the green **Code** button → **Download ZIP** (or clone).
2. Unzip or clone so you have a folder named `advhraiskill`.
3. Open Cursor → **File → Open Folder…** → choose `advhraiskill`.
4. Check **Customize** → **Skills**. You should see `cv-screening-foundation`, `local-model-cv-screening`, and `locked-calculation-script`.
5. Examples for **Agent** chat:

```text
Build the CV screening foundation frame in my workspace
```

```text
I want to install this model: ollama pull qwen2.5:7b
```

Or paste an Ollama library URL and ask for help installing and testing it.

For a calculation on a cleaned sheet or a header-only file, call the skill by name:

```text
/locked-calculation-script
```

### Option B — Install for every project (global)

```bash
npx skills add konig123/advhraiskill --agent cursor --global
```

Or copy each folder under `.cursor/skills/` into `~/.cursor/skills/` (Mac) or `%USERPROFILE%\.cursor\skills\` (Windows). Restart Cursor.

## Typical class order

1. **`cv-screening-foundation`** — empty UI shell (separate lesson).
2. **`local-model-cv-screening`** — install and verify one Ollama model on the student machine (no platform integration in this skill).

`locked-calculation-script` sits outside that class order. Call `/locked-calculation-script` when a calculation script is needed.

## For instructors

Public repo: skill markdown, short handout, and `check_machine.py` only. No API keys or `.env`.

Update skills under `.cursor/skills/` and open a pull request.