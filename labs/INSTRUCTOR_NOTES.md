# Lab notebooks: instructor notes

Four self-contained Jupyter notebooks, one per session. Each one includes the starter project, the patches it needs, the acceptance checks (released inside the notebook only after students commit) and `labkit`, a small AI helper. No repo link or download is needed on the day.

| Notebook | Session |
|---|---|
| Lab1_Spec_Driven_Development.ipynb | 9 Dec 14:00 |
| Lab2_Autonomous_Prototyping.ipynb | 9 Dec 15:45 |
| Lab3_Regression_Testing_and_Debugging.ipynb | 10 Dec 09:00 |
| Lab4_Code_Review_and_Release.ipynb | 10 Dec 10:45 |

## How students open them
- **Google Colab (recommended):** colab.research.google.com → File → Upload notebook, or share them from Google Drive. Nothing to install.
- **Own laptop:** Python 3.10+, Git, `pip install notebook pytest`, then `jupyter notebook`.

## AI providers (free or open source only)
Students need **one** free key. The notebook finds a working model automatically (model names change often).
- **Google AI Studio (Gemini)**, recommended: https://aistudio.google.com/apikey. Generous free tier, long context.
- **Groq**: https://console.groq.com/keys. Fast, open-weight models. Free-tier tokens per minute are tight, so labkit caps output at 3,000 tokens. Note: Groq's free tier changes on 14 Dec 2026, after the school.
- **OpenRouter** (`:free` models), **Cerebras**: alternatives.
- **Ollama**: fully open source and offline, as a fallback if the Wi‑Fi fails (`ollama pull qwen2.5-coder:7b`; needs about 8 GB of RAM).

Keys go into Colab **Secrets** (🔑) with names like `GEMINI_API_KEY`, or are pasted at a hidden prompt. They are never written into the notebook.

## What labkit does (all visible in tools/labkit.py)
- `ask()` reads files and answers. It never edits.
- `propose()` shows a coloured diff plus **red flags**: a file outside the task, an existing test changed, a non-stdlib import. Nothing is written until `apply()`.
- `agent()` is a bounded loop (edit → run check → feed output back). The harness enforces `may_edit`, `max_steps` and `time_limit_min`, which illustrates the S2 slide point about requested versus enforced limits.

## Tested
`tools/test_notebooks.py` runs all four notebooks end to end with a scripted fake model that returns the reference solution. All four pass. The real HTTP path was tested against a local OpenAI-compatible mock (connect, model discovery, 429 retry). It has **not** been tested with a real Gemini or Groq key: please run Lab 2 once with your own key before the session.

## Rebuild after editing
`cd tools && python build.py`, then `python test_notebooks.py`. Both need the instructor-only files (acceptance zips and the reference-solution repo), which are deliberately **not** in this public repo: point `ACM_LABS_DIR` and `ACM_INSTRUCTOR_REPO` at your private copies.
