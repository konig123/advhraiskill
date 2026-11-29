# Host a local model and add it to the CV screening platform

Lesson for learners who will run a model on their own computer, then choose **Local Model** inside the CV screening platform instead of pasting a cloud API key.

The steps and the bugs below come from a working session on a Mac with 24 GB of memory. That session first tried Ollama, hit a Metal GPU failure, then ran **DeepSeek R1 Distill Qwen 14B (4-bit)** with MLX and connected it to the platform at `http://localhost:8080`.

Windows learners follow the same lesson order. Where the command differs, the section says so. The recorded crashes were on macOS. Match the error text, not the brand of computer.

Do this one section at a time. Paste the terminal output before moving on.

---

## Section 1 — Read the computer, then choose the model

### Teaching points

- The limit is memory, not how new the chip is. A newer chip runs the same model faster. It does not make a 70B model fit in 24 GB.
- Memory has to hold the model weights, the growing context (the CV plus the answer), and the operating system.
- For CV screening plus a short chatbot on **24 GB**, the balance that worked in the session is a **14B instruct model at Q4**.
- Keep a **7B or 8B** model as the fast fallback. Do not use **32B** as the everyday model on 24 GB. **70B** is not a local fit at that size.
- Q4 means the weights are stored in lower precision. The file is smaller and uses less memory. Q5 is a bit heavier and is a good fit for a 7B or 8B model when there is spare memory.

| Memory | What to assign |
|---|---|
| Under 8 GB | Do not host 14B. Use the platform's cloud API option, or a 3B model only to demonstrate. |
| 8–15 GB | 7B or 8B, Q4 or Q5. |
| 16–23 GB | 7B or 8B as the default. 14B Q4 only with other large apps closed. |
| 24–31 GB | 14B Q4 for screening. 7B or 8B as fast mode. |
| 32–47 GB | 14B is comfortable. 32B Q4 is possible but tight on long CVs. |
| 48 GB and above | 32B Q4 can be the daily model. |

### Steps

1. On a Mac, open **System Settings → General → About**. Note the chip, the memory, and the macOS version.
2. On Windows, open **Settings → System → About**. Note RAM and the Windows version.
3. The teaching assistant runs `scripts/check_machine.py` from the facilitation skill and reads the JSON back. A learner following this page alone can skip that and use About This Mac or Windows Settings.

4. Say the chosen model out loud before installing anything. On the session machine the choice was **14B, Q4**.

### Bugs and how to debug

**Bug: "My chip is new, so I can run the largest DeepSeek."**  
A new chip changes speed. The table above still applies. If they have 24 GB, stay on 14B Q4.

**Bug: The first crash is described as "out of memory" when the log never says that.**  
In the session, Ollama died with `failed to initialize the Metal library` and `failed to allocate context`. That looked like low RAM. A 7B model then failed with the same Metal error, which showed the GPU backend was broken for every model. Read the first error line. If it names Metal, MPP, or `bfloat` versus `half`, go to Section 3. Do not download a bigger model.

---

## Section 2 — Install the package manager and Python

Homebrew (`brew`) on a Mac, and winget on Windows, install programs from the terminal. Python is required for the MLX path. Put Python packages in a virtual environment inside the screening project so they do not touch the system Python.

### Teaching points

- `brew install <name>` and `winget install <name>` download a tool and put it on the PATH.
- `pip` is the Python package installer. On a Mac it often appears as `pip3` until a virtual environment is active.
- A virtual environment (`.venv`) is a private Python folder for this project. Activate it in every new terminal before using `mlx_lm`.

### Steps

Mac:

```bash
brew install ollama
brew install python
python3 --version
pip3 --version
```

Inside the CV screening project folder:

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

MLX itself runs on Apple Silicon. Windows learners install it only if the command succeeds. If `pip install mlx-lm` fails on Windows, stop and use Ollama or LM Studio in Section 4. Do not keep retrying MLX on Windows.

Each new Mac terminal needs `source .venv/bin/activate`. Each new Windows terminal needs `.\.venv\Scripts\Activate.ps1`. The prompt shows `(.venv)` when it worked.

### Bugs and how to debug

**Bug: `pip: command not found`.**  
Python is not on the PATH. On a Mac, run `brew install python`, then `pip3`. On Windows, close the terminal, open a new one, and use `py -3 -m pip`.

**Bug: `externally-managed-environment` when running `pip install`.**  
The system Python is blocking a global install. Create the `.venv`, activate it, and run `pip install mlx-lm` again. Do not use `pip install` against the system Python.

**Bug: The next terminal "forgets" mlx.**  
The virtual environment is not active. Activate it again. The packages are still in `.venv`.

---

## Section 3 — Try Ollama, and recognise a GPU failure

### Teaching points

- Ollama serves a local model at `http://localhost:11434`. The API has no login.
- After it is running, check the listen address. `127.0.0.1:11434` means only this computer can connect. `*:11434` and `0.0.0.0:11434` mean other computers on the same network can use, pull, and delete models. Those two are not safe for class.
- `ollama pull` downloads the model. `ollama run` loads it.
- The session used the tag `deepseek-r1:14b`.
- A warning in the log is not always the failure. In this session the `theta_base` lines were warnings. The failure was Metal refusing to compile a GPU program (`MTLLibraryErrorDomain Code=3`, then `half` versus `bfloat` inside Metal Performance Primitives).

### Steps

Mac, two terminals. Leave the first one open:

```bash
brew install ollama
ollama serve
```

Second terminal:

```bash
ollama pull deepseek-r1:14b
ollama run deepseek-r1:14b
```

Windows:

```powershell
winget install Ollama.Ollama
ollama pull deepseek-r1:14b
ollama run deepseek-r1:14b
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
Other machines can reach the API with no password. Quit Ollama. On a Mac run `launchctl setenv OLLAMA_HOST "127.0.0.1:11434"`, then open Ollama again. On Windows set the user environment variable `OLLAMA_HOST` to `127.0.0.1:11434` and start Ollama from the Start menu. Run the port check again. Do not continue while it shows `*` or `0.0.0.0`.

**Bug: `Error: 500` with `failed to initialize the Metal library` and `ggml_backend_metal_device_init: error: failed to allocate context`.**  
Ollama's GPU backend did not start. The command itself is fine.

1. Quit Ollama, reboot once, then `brew update && brew upgrade ollama` (Mac) or `winget upgrade Ollama.Ollama` (Windows).
2. Try a small model: `ollama run qwen2.5:7b`.
3. If the small model fails the same way, the Metal backend is incompatible with this OS (the session was Ollama 0.18.2 on macOS Tahoe 26.2). It is not a 14B memory problem.
4. Unblock class with CPU only, which is slow but runs:

```bash
OLLAMA_NUM_GPU=0 ollama run qwen2.5:7b
```

5. If they still need GPU speed, leave Ollama and go to Section 4. Do not spend the class forcing Metal.

**Bug: Only the 14B tag fails, and a 7B model runs.**  
Try another 14B instruct tag, or drop to 7B/8B for the rest of class. The GPU stack is fine.

---

## Section 4 — Run the model on the GPU with MLX

This is the path that worked in the session after Ollama's Metal backend failed. MLX is Apple's own framework, so it tracks macOS GPU changes more closely than the copy of Metal inside Ollama.

Windows and Intel Macs: use LM Studio instead. Download it, load a DeepSeek 14B Q4 file, turn GPU layers on, and start the local server. For the screening platform, set that server's port to **8080** if you can. Ollama's OpenAI-compatible base is `http://localhost:11434/v1`. The platform reads that base from `LOCAL_MLX_URL` (see Section 6).

A third option on a Mac, if you want the newest Metal code and can spend the time, is to build llama.cpp from source with `-DGGML_METAL=ON`. Class does not need this if MLX already answers.

### Teaching points

- The model used in the session was `mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit`.
- The first run downloads the weights (about 8 GB). Later runs use the copy on disk.
- The session result was about **14.5 tokens per second** and a peak of about **8.4 GB** of memory. That fits a 24 GB machine.
- Each `mlx_lm.generate` call is one shot. The terminal does not stay inside the model. Multi-turn chat is `mlx_lm.chat`.

### Steps

From the screening project, with the virtual environment active:

```bash
source .venv/bin/activate
mlx_lm.generate --model mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit \
  --prompt "Hello, are you working?"
```

For a back-and-forth:

```bash
mlx_lm.chat --model mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit
```

### Bugs and how to debug

**Bug: `pip` failed before this section.**  
Go back to Section 2. Do not install MLX into the system Python.

**Bug: The learner types the next question at the normal shell prompt and nothing happens.**  
They are no longer inside the model. Run `mlx_lm.generate` again with a new `--prompt`, or use `mlx_lm.chat`.

**Bug: The first command sits for a long time with no answer.**  
It is downloading the model. Wait until the download finishes. Do not start a second download of the same model.

**Bug: MLX will not install on Windows.**  
Stop. Use LM Studio or Ollama. The rest of the platform steps still apply once a local server is up.

---

## Section 5 — Tokens, limits, and why local is the privacy choice

### Teaching points

- A line such as `Prompt: 11 tokens, 5.127 tokens/sec` and `Generation: 100 tokens, 14.535 tokens/sec` is speed. It is not a bill and not a quota.
- Running on this computer has no per-token charge.
- Three different limits get mixed up:
  - **Context window** — how much text the model can see at once. This 14B model is in the tens of thousands of tokens.
  - **`--max-tokens`** — the cap on one answer. The command-line default is often about 100 to 512, which cuts a screening short. Use 1024 or 2048.
  - **Memory** — a longer CV uses more RAM for the cache. At about 8 GB peak, a 24 GB machine still has room.
- A one-page or two-page CV is roughly 500 to 800 tokens. `--max-tokens 2048` is enough for a structured screening.
- Local means the CV text is processed on this machine. It is not sent to a cloud model vendor. The learner still has to protect files on disk, avoid logging raw CV text, and treat saved scores as personal data.

### Steps

```bash
mlx_lm.generate --model mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit \
  --max-tokens 2048 \
  --prompt "Screen this CV: ..."
```

Use a short practice CV written in class. Do not paste a real candidate's CV into a cloud tool while debugging.

### Bugs and how to debug

**Bug: "It printed tokens, so there is still a token limit I have to pay for."**  
Point at the two numbers: tokens per second is speed. Then show `--max-tokens`. Raise it if the answer stops mid-sentence. There is no account balance to top up.

**Bug: The answer stops after a short paragraph.**  
The generation cap was hit. Add `--max-tokens 2048` and run the same prompt again.

---

## Section 6 — Add Local Model as a platform option

The screening project already has a page (`index.html`) and a backend function (`api/analyse-cv.js`). Cloud providers stay. Local becomes another provider. No API key is required when the provider is `local`.

### Teaching points

- The local server speaks the same chat format as OpenAI, at `/v1/chat/completions`.
- The backend function `callLocalMLX` posts to `LOCAL_MLX_URL` or `http://localhost:8080`, with `max_tokens: 2048`.
- The model name comes from `LOCAL_MLX_MODEL`. The session default is `mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit`.
- If the request says `provider: "local"`, the backend must skip the API-key check. Cloud providers still require a key.
- `.env` in the project contains `AI_PROVIDER=local` so the server defaults to the local model.
- `start-local.sh` does four things: activate `.venv`, start the MLX server on port 8080, wait until `http://localhost:8080/v1/models` answers, then start `vercel dev` so the site is at `http://localhost:3000`.
- The browser cannot call port 8080 by itself in this setup. Screening goes to `/api/analyse-cv` on port 3000, and that function calls the model server.

### Steps

1. Open the screening project. Confirm `api/analyse-cv.js` has a local branch and `index.html` has a Local Model choice. If those are missing, add them as below and do not copy branding from any older hiring site.
2. Backend: when `provider` is `local`, call the local server and do not return `NO_AI_KEY`.
3. Create `.env`:

```bash
AI_PROVIDER=local
```

4. `start-local.sh` must call the MLX server by its path inside `.venv` (see the bug below). The Vercel line is `vercel dev --yes`.
5. From the project folder:

```bash
chmod +x start-local.sh
./start-local.sh
```

6. Open `http://localhost:3000`.

Windows learners who are on Ollama instead of MLX set the base URL before starting the backend:

```bash
LOCAL_MLX_URL=http://localhost:11434/v1
LOCAL_MLX_MODEL=deepseek-r1:14b
```

The model name must match `ollama list`.

### Bugs and how to debug

**Bug: Screening still says an API key is required.**  
The provider in the request or in `.env` is not `local`. Set `AI_PROVIDER=local`, choose Local Model in Settings, save, and try again. Cloud options are supposed to ask for a key. Local is not.

**Bug: `vercel dev` stops and asks for a confirmation.**  
The script must pass `--yes`: `vercel dev --yes`. The first time, Vercel may also ask the learner to log in. They can continue without linking the folder to an online project.

**Bug: `mlx_lm.server: command not found`.**  
Activating `.venv` inside the script did not put `mlx_lm.server` on the PATH. In `start-local.sh`, replace the bare command with the binary in the virtual environment:

```bash
"$VENV/bin/mlx_lm.server" --model "$MODEL" --port "$MLX_PORT" &
```

`VENV` is already `$PROJECT_DIR/.venv`. Then run `./start-local.sh` again.

**Bug: `cd: no such file or directory` for an old Desktop path, while the script still starts.**  
The project folder was moved. The failed `cd` was a separate command using a path that no longer exists. Run `./start-local.sh` from the folder that actually contains the script. The script finds its own folder with `dirname`. Do not hard-code `/Users/.../Desktop/cv_screening`.

**Bug: `ERROR: MLX server did not start in time.`**  
The model is still loading, port 8080 is already taken, or the server binary was not found and exited at once. Check the lines above that error. Free port 8080, fix the binary path, and start again. The second start is faster because the weights are already on disk.

**Bug: The site says the local model backend is unavailable.**  
`start-local.sh` is not running, or it exited. Leave that terminal open. Ctrl+C stops both the model server and the website.

---

## Section 7 — Settings: local or a cloud key

### Teaching points

- Settings has one provider list.
- **Local Model** is the first option. Choosing it hides the API key field and shows the model name and `localhost:8080`.
- Anthropic, OpenAI, xAI, and DeepSeek API stay on the list. Choosing one of those shows the key field again.
- The learner clicks **Save AI settings** after changing provider.
- When a CV is screened with the local option, the result label names that model (in the session: analysed by DeepSeek, local). A cloud run names Claude, GPT-4o, or Grok instead.
- The key, when they use a cloud provider, stays in this browser only.

### Steps

1. Open Settings.
2. Choose **Local Model**. Confirm the API key box is hidden and the model name is visible.
3. Save.
4. Screen one short practice CV.
5. Confirm the result label says the local model, not a cloud vendor.
6. Switch to a cloud provider and confirm the key field comes back. Switch back to local before the end of class if the exercise is about privacy.

### Bugs and how to debug

**Bug: Local is selected but the key field is still on screen, or a cloud provider is selected and the key field is hidden.**  
The provider dropdown must call the change handler (`onAiProviderChange`) both when the learner changes it and when the page restores a saved choice. Reload the page after saving. If the handler never runs, the two blocks stay in the wrong state.

**Bug: The label still says a cloud vendor after a local run.**  
The screening result did not store which provider ran. The local path and the cloud path both need to record the provider on that candidate before the label is drawn.

**Bug: Local screening never reaches the model.**  
The page must call `/api/analyse-cv` with `provider: "local"` in the body. It must not try to call port 8080 directly from the browser, and it must not demand `API_BASE` to be a public URL during `vercel dev`. Same machine, port 3000, relative `/api/analyse-cv` is correct.

---

## Section 8 — Done when this is true

- The spec was read, and the model size matches the memory table.
- A local model has answered one prompt on this computer.
- `./start-local.sh` is running, and `http://localhost:3000` opens.
- Settings is on Local Model, with no API key filled in.
- One practice CV returns a screening, and the label names the local model.

If any of those is missing, go back to the section that owns that bug. Do not paste a real CV into a cloud model to "finish the exercise".
