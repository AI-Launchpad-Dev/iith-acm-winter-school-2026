# IIT Hyderabad · ACM India Winter School 2026

Slides and hands-on Colab labs for four sessions on **building software with AI coding agents**, taught at the ACM India Winter School 2026 (theme: *Agentic AI: Data, Memory and Systems for Autonomous AI*), IIT Hyderabad, 9–10 December 2026.

One small practice app, **Hostel Lost & Found** (a plain-Python CLI with JSON storage and pytest), runs through all four sessions. Each session follows the same shape: 5 min hook, 25 min concepts, 45 min lab, 10 min debrief, 5 min exit ticket.

| # | When | Session | Slides | Lab (opens in Colab) |
|---|---|---|---|---|
| 1 | 9 Dec, 14:00 | Spec-Driven Development with AI Coding Agents | [deck](slides/session-1-spec-driven-development/) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AI-Launchpad-Dev/iith-acm-winter-school-2026/blob/main/labs/notebooks/Lab1_Spec_Driven_Development.ipynb) |
| 2 | 9 Dec, 15:45 | Autonomous Prototyping with Coding Agents | [deck](slides/session-2-autonomous-prototyping/) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AI-Launchpad-Dev/iith-acm-winter-school-2026/blob/main/labs/notebooks/Lab2_Autonomous_Prototyping.ipynb) |
| 3 | 10 Dec, 09:00 | Regression Testing & Agent-Assisted Debugging | [deck](slides/session-3-regression-testing-and-debugging/) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AI-Launchpad-Dev/iith-acm-winter-school-2026/blob/main/labs/notebooks/Lab3_Regression_Testing_and_Debugging.ipynb) |
| 4 | 10 Dec, 10:45 | Code Review & Release Verification | [deck](slides/session-4-code-review-and-release/) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AI-Launchpad-Dev/iith-acm-winter-school-2026/blob/main/labs/notebooks/Lab4_Code_Review_and_Release.ipynb) |
| Bonus | 30 min (time TBC) | Context Engineering: writing prompts that work | [deck](slides/context-engineering/) | [task cards](slides/context-engineering/TASK_CARDS.md) (no notebook) |

## For students: running a lab

1. Click a **Open in Colab** badge above. You need a Google account; nothing to install.
2. Get **one free API key**. Recommended: [Google AI Studio (Gemini)](https://aistudio.google.com/apikey). Alternatives: [Groq](https://console.groq.com/keys), [OpenRouter](https://openrouter.ai/) (`:free` models only), [Cerebras](https://cloud.cerebras.ai/), or [Ollama](https://ollama.com/) on your own laptop (fully open source, works offline).
3. In Colab, open **Secrets** (the 🔑 icon on the left), add your key as `GEMINI_API_KEY` (or `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `CEREBRAS_API_KEY`) and allow notebook access. You can also paste it at the hidden prompt when asked.
4. Run the cells top to bottom. Each notebook explains every step, sets up its own copy of the project, and tells you when you're done.

**Never paste an API key into a notebook cell, a commit, or this repo.** Keys stay in Colab Secrets.

Prefer your own laptop? Python 3.10+ and Git, then `pip install notebook pytest` and `jupyter notebook`. A plain editor-based version of the labs is in [labs/LAB_HANDOUTS_local_setup.md](labs/LAB_HANDOUTS_local_setup.md), with starter projects in [labs/starter/](labs/starter/).

## Repository layout

```
slides/
  session-N-*/          one deck per session
    index.html          static viewer: open in a browser, print to PDF for a handout
    deck.json, deck.css, slides/*.html   deck source (one HTML file per slide, speaker notes in <aside>)
  SLIDE_SCRIPT.md       slide-by-slide script with speaker notes, all four sessions
labs/
  notebooks/            the four self-contained Colab notebooks (start here)
  starter/              session-N-start.zip, the practice app at each checkpoint
  tools/                labkit.py (the notebooks' small AI helper), notebook build and test scripts
  INSTRUCTOR_NOTES.md   how the labs work, providers, what was tested
  LAB_HANDOUTS_local_setup.md   the labs without notebooks, for a local editor setup
docs/
  prework-email-draft.md
```

## How the labs keep the AI honest

`labkit` talks to any OpenAI-compatible endpoint using only the Python standard library. `propose()` shows a diff with **red flags** (a file outside the task, an existing test changed, a new dependency) and writes nothing until you call `apply()`. `agent()` runs a bounded edit, test, retry loop where the limits on files, steps and time are **enforced by the harness**, not just requested in the prompt. That gap between *asked* and *enforced* is one of the ideas the sessions teach.

## Not in this repo

Answer keys, the reference solution and the instructor's build inputs are kept private. The acceptance checks students run in Labs 2 and 4 are packed inside those notebooks, released only after the student commits their own work.
