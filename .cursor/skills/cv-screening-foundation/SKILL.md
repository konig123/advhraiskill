---
name: cv-screening-foundation
description: >
  Build the CV screening student foundation as one index.html frame with five
  sidebar screens (Screen CVs, Candidates, Compare, Questions, Settings) and
  no working product functions. Use when an instructor or student asks to
  create the CV screening foundation, starter frame, empty shell, or the
  same-looking page before vibe-coding functions. Also use when a later
  lesson adds the model call or P-level judgement: read
  references/analysis-report.md and copy the JSON fields and P4–P8 lines
  verbatim.
---

# CV screening foundation

Create the empty frame students vibe-code into. One `index.html`. No server, no database, no deploy.

## Foundation

1. Read `assets/index.html` in this skill. Copy it byte for byte. Do not redesign it and do not retype it from memory.
2. Write it to `student-cv-screening/index.html` under the open workspace.
3. If `student-cv-screening/index.html` already exists, stop and ask before replacing it.
4. Do not edit an existing instructor `index.html`, `api/`, `pii-masker.html`, or `.env`.
5. Open `student-cv-screening/index.html` in the browser. If `workshop-local-run` is available, use it with `kind=html` only to open that file. Do not create a Node app, `api/`, or `vercel dev`.

Done when the student can click all five sidebar items and each action button says it is not built yet.

After it is open, stop. Tell the student the frame is ready and the next lesson can add one function.

## What the frame already does

- Sidebar: Screen CVs, Candidates, Compare, Questions, Settings. Nothing else.
- `goView` switches screens.
- Empty states are visible.
- These controls call `notBuilt()`: Add from pasted text, file drop, Run AI Screening, Export CSV, Clear all, Generate Questions, Save AI settings, Clear saved key, Save Weights.
- Weight sliders only update their labels.
- In-memory `S` and `pastedCVs` start empty. Keep these ids stable when a later lesson fills them in: `jd-title`, `jd-text`, `cv-paste-text`, `cv-paste-name`, `cv-input`, `drop-zone`, `paste-list`, `cand-tbody`, `compare-body`, `q-cand`, `q-output`, `ai-user-provider`, `ai-user-api-key`, `w-jd`, `w-ai`.

## What a later lesson must keep

When a lesson adds the model call, read [references/analysis-report.md](references/analysis-report.md) first.

- Paste the prompt and the P-level lines unchanged.
- The model returns that JSON only. Do not rename fields. Do not add `overall`. The page calculates `overall` from `jdMatchScore`, `aiNativenessScore`, and the weights.
- `suggestedPLevel` is one of P4, P5, P6-1, P6-2, P7-1, P7-2, P7-3, P8.

During the foundation step, do not paste the prompt or the P-level table into the HTML.

## Stay on the foundation

If the student asks to add screening, redaction, scoring, compare, export, questions, Greenhouse, a database, or deploy while this skill is building the frame, do not add it. Finish the frame, name that request as the next lesson, and stop.

One lesson may change the file later. Add only the function the instructor names. Leave every other `notBuilt()` control in place.
