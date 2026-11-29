# Host a local model and add it to the CV screening platform

Lesson for learners who will run a model on their own computer, then choose **Local Model** inside the CV screening platform instead of pasting a cloud API key.

The steps and bugs below were validated on Apple Silicon with 24 GB RAM: Ollama may hit a Metal GPU failure; MLX with **Qwen2.5 Instruct** connected to the platform at `http://localhost:8080` is the reliable path for **JSON screening**.

**Use instruct models for screening** (`qwen2.5:7b`, `qwen2.5:14b`, MLX `Qwen2.5-*-Instruct-4bit`). **Do not use DeepSeek R1** (or other reasoning-first models) as the class default — they often emit long chain-of-thought instead of JSON and the backend returns 502 even when the server is running.

Windows and Intel Macs follow the same section order; commands differ where noted. Match the **error text**, not the computer brand.

Do this one section at a time. Paste the terminal output before moving on.

---

## Section 0 — Find the two folders

### Teaching points

- **Cursor skill** (`local-model-cv-screening`) holds only `SKILL.md` and `scripts/check_machine.py` — run `check_machine.py` from that skill folder, not from here.
- **This file** is the course teaching guide in the **advhraiskill** repo (`docs/local-model-cv-screening-teaching-guide.md`). The teaching assistant follows it section by section when the skill is attached in Cursor.
- **The CV screening platform** is a separate project with `index.html`, `api/analyse-cv.js`, `.env`, and `start-local.sh`. Use the folder from the course handout — do not hard-code `/Users/.../Desktop/cv_screening`.
- If the platform files are missing, stop and get the course bundle. Do not substitute another repo mid-lesson.

### Steps

1. Open the platform folder in the editor.
2. Confirm `start-local.sh` and `api/analyse-cv.js` exist.
3. The teaching assistant runs `python3 scripts/check_machine.py` from **this skill folder** (not from the platform folder).

---

## Section 1 — Read the computer, then choose the model

### Teaching points

- The limit is memory, not how new the chip is. A newer chip runs the same model faster. It does not make a 70B model fit in 24 GB.
- Memory has to hold the model weights, the growing context (the CV plus the answer), and the operating system.
- `check_machine.py` uses **floored** GB (7.9 GB counts as 7) so learners are not pushed into a 7B install on an under-8 GB machine.
- For CV screening on **24 GB**, the default is **14B instruct at Q4**, with **7B instruct** as fast fallback.
- **Instruct** models follow “return JSON” prompts; **R1 / reasoning** models are fine for chat demos but break the platform parser.

| Memory | What to assign |
|---|---|
| Under 8 GB | Do not host 14B. Use the platform's cloud API option, or a 3B demo model only. |
| 8–15 GB | 7B or 8B **instruct**, Q4 or Q5. |
| 16–23 GB | 7B or 8B instruct as default. 14B instruct Q4 only with other large apps closed. |
| 24–31 GB | 14B instruct Q4 for screening. 7B instruct as fast mode. |
| 32–47 GB | 14B instruct is comfortable. 32B Q4 is possible but tight on long CVs. |
| 48 GB and above | 32B instruct Q4 can be the daily model. |

### Steps

1. On a Mac, open **System Settings → General → About**. Note chip, memory, macOS version. **Intel Mac → no MLX** (Section 4).
2. On Windows, open **Settings → System → About**. Note RAM and Windows version.
3. Run `scripts/check_machine.py` from the **local-model-cv-screening** skill folder. Read `ram_gb`, `apple_silicon`, and `recommendation.mlx_model` / `recommendation.ollama_model`.
4. Say the chosen **instruct** model out loud before installing. On a 24 GB Apple Silicon machine, typical choice is **Qwen2.5 14B Instruct, Q4**.

### Bugs and how to debug

**Bug: `check_machine.py`: No such file or directory.**  
The learner is in the wrong folder. `cd` to the skill folder, then run `python3 scripts/check_machine.py`.

**Bug: "My chip is new, so I can run the largest DeepSeek."**  
A new chip changes speed. The table still applies. On 24 GB, use 14B **instruct**, not 70B and not R1 for screening.

**Bug: The first crash is described as "out of memory" when the log never says that.**  
Ollama may die with `failed to initialize the Metal library` and `failed to allocate context`. A 7B model failing the same way means GPU backend broken, not RAM. See Section 3. Do not download a bigger model.

---

## Section 2 — Install the package manager and Python

Homebrew (`brew`) on a Mac, and winget on Windows, install programs from the terminal. Python is required for the MLX path on **Apple Silicon only**. Put Python packages in a virtual environment inside the **screening project** so they do not touch the system Python.

### Teaching points

- `brew install <name>` and `winget install <name>` download a tool and put it on the PATH.
- `pip` is the Python package installer. On a Mac it often appears as `pip3` until a virtual environment is active.
- A virtual environment (`.venv`) is a private Python folder for this project. Activate it in every new terminal before using `mlx_lm`.

### Steps

Mac (Apple Silicon — MLX path):

```bash
brew install python
python3 --version
pip3 --version
```

Inside the **CV screening project** folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install mlx-lm
```

Windows (PowerShell):

```powershell
winget install Ollama.Ollama
winget install Python.Python.3.12
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install mlx-lm
```

MLX runs on **Apple Silicon Macs**. Intel Mac, Windows, and Linux: if `pip install mlx-lm` fails or is not needed, stop retrying MLX and use Ollama or LM Studio (Section 4 / 6).

Each new Mac terminal needs `source .venv/bin/activate`. Each new Windows terminal needs `.\.venv\Scripts\Activate.ps1`. The prompt shows `(.venv)` when it worked.

Install Ollama when you reach Section 3 — not required in Section 2 on every path.

### Bugs and how to debug

**Bug: `pip: command not found`.**  
Python is not on the PATH. On a Mac, run `brew install python`, then `pip3`. On Windows, close the terminal, open a new one, and use `py -3 -m pip`.

**Bug: `externally-managed-environment` when running `pip install`.**  
Create the `.venv`, activate it, and run `pip install mlx-lm` again. Do not use global `pip` on the system Python.

**Bug: The next terminal "forgets" mlx.**  
The virtual environment is not active. Activate it again. The packages are still in `.venv`.

---

## Section 3 — Try Ollama, and recognise a GPU failure

### Teaching points

- Ollama serves a local model at `http://localhost:11434`. The API has no login.
- After it is running, check the listen address. `127.0.0.1:11434` means only this computer can connect. `*:11434` and `0.0.0.0:11434` mean other computers on the same network can use, pull, and delete models. Those two are not safe for class.
- `ollama pull` downloads the model. `ollama run` loads it.
- Class default tags: **`qwen2.5:7b`** (under 24 GB RAM) or **`qwen2.5:14b`** (24 GB and above). Use `check_machine.py` → `recommendation.ollama_model`.
- A warning in the log is not always the failure. Metal failures often show `MTLLibraryErrorDomain Code=3`, or `half` versus `bfloat` inside Metal Performance Primitives.

### Steps

Mac, two terminals. Leave the first one open:

```bash
brew install ollama
ollama serve
```

Second terminal (example — use the tag from `check_machine.py`):

```bash
ollama pull qwen2.5:7b
ollama run qwen2.5:7b
```

Windows:

```powershell
winget install Ollama.Ollama
ollama pull qwen2.5:7b
ollama run qwen2.5:7b
```

Test prompt:

```text
You are an HR assistant. Extract name, years of experience, skills, education, and a fit score from 0 to 100 from this CV text: ...
```

Check what is installed, then check the port:

```bash
ollama list
```

Mac:

```bash
lsof -nP -iTCP:11434 -sTCP:LISTEN
```

Windows:

```powershell
netstat -ano | findstr :11434
```

Stop here until the address is `127.0.0.1:11434`.

### Bugs and how to debug

**Bug: the listen address is `*:11434` or `0.0.0.0:11434`.**  
Quit Ollama. On a Mac run `launchctl setenv OLLAMA_HOST "127.0.0.1:11434"`, then open Ollama again. On Windows set user env `OLLAMA_HOST` to `127.0.0.1:11434` and start Ollama from the Start menu. Re-check the port.

**Bug: `Error: 500` with `failed to initialize the Metal library` and `ggml_backend_metal_device_init: error: failed to allocate context`.**  
Ollama's GPU backend did not start.

1. Quit Ollama, reboot once, then `brew update && brew upgrade ollama` (Mac) or `winget upgrade Ollama.Ollama` (Windows).
2. Try `ollama run qwen2.5:7b`.
3. If the small model fails the same way, Metal is incompatible with this OS — not a 14B memory problem. Go to Section 4 (MLX on Apple Silicon) or LM Studio / CPU fallback.
4. CPU-only unblock (slow):

```bash
OLLAMA_NUM_GPU=0 ollama run qwen2.5:7b
```

5. Do not spend the class forcing Metal on Ollama if every tag fails the same way.

**Bug: Only the 14B tag fails, and a 7B model runs.**  
Stay on 7B instruct for the rest of class or try another 14B **instruct** tag.

---

## Section 4 — Run the model on the GPU with MLX

This path works on **Apple Silicon** after Ollama Metal failures. MLX tracks macOS GPU changes more closely than the Metal build inside Ollama.

**Intel Mac, Windows, Linux:** skip MLX. Use LM Studio or Ollama. Set `LOCAL_MLX_URL` to the OpenAI-compatible base (Section 6).

### Teaching points

- Default MLX ids from `check_machine.py`, e.g. **`mlx-community/Qwen2.5-7B-Instruct-4bit`** or **`mlx-community/Qwen2.5-14B-Instruct-4bit`** on 24 GB.
- First run downloads weights (roughly 4–8 GB). Later runs use the cache on disk.
- Each `mlx_lm.generate` call is one shot. Multi-turn chat is `mlx_lm.chat`.

### Steps

From the screening project, with `.venv` active:

```bash
source .venv/bin/activate
mlx_lm.generate --model mlx-community/Qwen2.5-7B-Instruct-4bit \
  --max-tokens 256 \
  --prompt 'Return ONLY valid JSON: {"ok": true}'
```

If the model prints long reasoning instead of JSON, you are on the wrong model family — switch to Qwen2.5 **Instruct**, not R1.

For a back-and-forth:

```bash
mlx_lm.chat --model mlx-community/Qwen2.5-7B-Instruct-4bit
```

### Bugs and how to debug

**Bug: `pip` failed before this section.**  
Go back to Section 2.

**Bug: The learner types the next question at the normal shell prompt and nothing happens.**  
Run `mlx_lm.generate` again with a new `--prompt`, or use `mlx_lm.chat`.

**Bug: The first command sits for a long time with no answer.**  
It is downloading. Wait. Do not start a second pull of the same model.

**Bug: MLX will not install on Windows or Intel Mac.**  
Stop. Use Ollama or LM Studio. Platform steps in Section 6 still apply.

**Bug: Trying to prove DeepSeek R1 works in the terminal but screening fails.**  
R1 is optional for chat only. Screening must use instruct models (Section 5).

---

## Section 5 — Tokens, limits, and why local is the privacy choice

### Teaching points

- Lines like `Prompt: 11 tokens, 5.127 tokens/sec` are **speed**, not billing.
- **Context window** — how much text fits in one request.
- **`--max-tokens`** — cap on one answer. Platform backend uses 2048 for screening.
- **Memory** — longer CVs use more RAM for KV cache.
- Local processing keeps CV text on this machine (still protect files on disk; use practice CVs only in class).

### Steps

```bash
mlx_lm.generate --model mlx-community/Qwen2.5-7B-Instruct-4bit \
  --max-tokens 2048 \
  --prompt "Screen this CV and return ONLY valid JSON with fields name, skills, jdMatchScore: ..."
```

Use a short **practice** CV written in class.

### Bugs and how to debug

**Bug: "It printed tokens, so there is still a token limit I have to pay for."**  
Tokens per second is speed. `--max-tokens` is a length cap, not a balance.

**Bug: The answer stops after a short paragraph.**  
Raise `--max-tokens` to 2048 and run again.

**Bug: Screening in the browser fails with JSON / parse / 502 but the MLX server is up.**  
The model output is not parseable JSON. Common cause: **DeepSeek R1** or reasoning output before the JSON block. Fix: set `LOCAL_MLX_MODEL` to the **instruct** id from `check_machine.py`, restart `start-local.sh`, screen again. Do not send the CV to a cloud model to finish.

---

## Section 6 — Add Local Model as a platform option

The screening project has `index.html` and `api/analyse-cv.js`. Cloud providers stay. **Local** needs no API key.

### Teaching points

- Local server speaks OpenAI chat format at `/v1/chat/completions`.
- `callLocalMLX` posts to `LOCAL_MLX_URL` or `http://localhost:8080`, with `max_tokens: 2048`.
- `LOCAL_MLX_MODEL` must match the running server and should be an **instruct** Hugging Face id or Ollama tag.
- `provider: "local"` skips the API-key check.
- `start-local.sh` should: activate `.venv`, start MLX with **`"$VENV/bin/mlx_lm.server"`** (not bare `mlx_lm.server`), wait for `http://localhost:8080/v1/models`, then `vercel dev --yes`.
- First **model download** can take many minutes. If the script times out, wait for the download to finish, run `./start-local.sh` again — the second start is faster.

### Steps

1. Open the screening project. Confirm `api/analyse-cv.js` has a local branch and `index.html` has **Local Model**. If missing, add per course notes — do not copy employer branding from old sites.
2. Ensure `start-local.sh` uses:

```bash
"$VENV/bin/mlx_lm.server" --model "$MODEL" --port "$MLX_PORT" &
```

3. Set `MODEL` / `.env` to the instruct id, e.g.:

```bash
AI_PROVIDER=local
LOCAL_MLX_MODEL=mlx-community/Qwen2.5-14B-Instruct-4bit
```

4. From the project folder:

```bash
chmod +x start-local.sh
./start-local.sh
```

5. Open `http://localhost:3000` (or the port `vercel dev` prints).

**Windows / Ollama path (PowerShell before `./start-local.sh` or in `.env`):**

```powershell
$env:LOCAL_MLX_URL = "http://localhost:11434/v1"
$env:LOCAL_MLX_MODEL = "qwen2.5:7b"
```

**LM Studio (default port 1234):**

```powershell
$env:LOCAL_MLX_URL = "http://localhost:1234/v1"
```

Match the model name to what LM Studio or `ollama list` shows.

Mac / bash equivalent:

```bash
export LOCAL_MLX_URL=http://localhost:11434/v1
export LOCAL_MLX_MODEL=qwen2.5:7b
```

### Bugs and how to debug

**Bug: Screening still says an API key is required.**  
Set `AI_PROVIDER=local`, choose **Local Model** in Settings, save, retry.

**Bug: `vercel dev` stops and asks for a confirmation.**  
Use `vercel dev --yes`. First run may require Vercel login — linking to a cloud project is optional for local class.

**Bug: `mlx_lm.server: command not found`.**  
Use `"$VENV/bin/mlx_lm.server"` in `start-local.sh` (see above).

**Bug: `cd: no such file or directory` for an old Desktop path.**  
Run `./start-local.sh` from the folder that actually contains the script. The script resolves its own directory with `dirname`.

**Bug: `ERROR: MLX server did not start in time.`**  
Model still downloading, port 8080 busy, or wrong binary path. Free port 8080, fix the server line, wait for download, run again.

**Bug: The site says the local model backend is unavailable.**  
`start-local.sh` is not running or exited. Leave that terminal open. Ctrl+C stops both servers.

**Bug: Vercel uses port 3001.**  
Open the URL printed in the terminal, not only 3000.

---

## Section 7 — Settings: local or a cloud key

### Teaching points

- **Local Model** hides the API key field and shows the local model name.
- Cloud providers show the key field again.
- Click **Save AI settings** after changing provider.
- For this exercise, keep **Local Model** selected while screening **practice** CVs. Cloud keys are out of scope unless the course explicitly switches exercises.
- A successful local run shows a label such as **AI-Analysed by DeepSeek (Local)** or similar — it must reflect **local**, not Claude/GPT.

### Steps

1. Open Settings.
2. Choose **Local Model**. Confirm the API key box is hidden.
3. Save.
4. Screen one short practice CV.
5. Confirm scores/summary appear — not only a badge — and the label names the local path.

### Bugs and how to debug

**Bug: Local is selected but the key field is still on screen.**  
Reload after save. `onAiProviderChange()` must run on load and on change.

**Bug: The label still says a cloud vendor after a local run.**  
Provider was not stored on the candidate — local and cloud paths must both record `aiProvider`.

**Bug: Local screening never reaches the model.**  
The page must POST to `/api/analyse-cv` with `provider: "local"`, not call port 8080 from the browser.

---

## Section 8 — Done when this is true

- Model size matches the memory table and is an **instruct** model for screening.
- A local model has answered at least one prompt on this computer.
- `./start-local.sh` (or Ollama/LM Studio + `vercel dev`) is running; the site opens on localhost.
- Settings is **Local Model**, no API key.
- One **practice** CV finishes screening with visible results, and the label names the local model.

If any item is missing, go back to the section that owns it. Do not paste a real CV into a cloud model to “finish the exercise.”