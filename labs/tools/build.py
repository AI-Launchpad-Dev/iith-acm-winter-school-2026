"""Builds the four lab notebooks. Run: python build.py  (writes ./out/*.ipynb)"""

import base64
import os
import json
from pathlib import Path

HERE = Path(__file__).parent
LABS = Path(os.environ.get("ACM_LABS_DIR", "/mnt/project-files/acm-winter-school/labs"))
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")}


def code(text: str, hidden: bool = False) -> dict:
    meta = {"cellView": "form"} if hidden else {}
    return {"cell_type": "code", "metadata": meta, "execution_count": None, "outputs": [],
            "source": text.strip("\n")}


def notebook(cells: list[dict]) -> dict:
    return {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {"colab": {"provenance": [], "toc_visible": True},
                     "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "language_info": {"name": "python"}},
        "cells": cells,
    }


def write(name: str, cells: list[dict]) -> None:
    nb = notebook(cells)
    for i, c in enumerate(nb["cells"]):
        c["id"] = f"c{i:02d}"
    (OUT / name).write_text(json.dumps(nb, indent=1, ensure_ascii=False))
    print("wrote", name)


# ---------------------------------------------------------------------------
# Shared parts
# ---------------------------------------------------------------------------
HOW = """
## How this notebook works

| Symbol | Meaning |
|---|---|
| ▶️ | Run the cell: click it and press **Shift + Enter**. Run cells **from top to bottom**. |
| ✍️ | **Your turn**: edit the cell before you run it. |
| 🤖 | This cell sends text to an AI model. Read what comes back; don't trust it blindly. |
| 🚫🤖 | **No AI** for this step. Use your own head (and your partner's). |
| ✅ | A checkpoint: what "done" looks like before you move on. |

> ⚠️ Code the AI writes **runs on this machine** when you run tests. In Colab that is a throw-away cloud machine, which is why we recommend it. Don't connect your Google Drive or keep other passwords or keys in this notebook.

Work in **pairs**: one person types, the other reads the spec and checks the AI. Swap at each ✅.

**The rule for all four labs:** *You own the specification, the evidence and the decision. The AI helps implement.*

<details><summary>Using your own laptop instead of Google Colab?</summary>

Install Python 3.10+, Git and Jupyter (`pip install notebook pytest`), then open this file with `jupyter notebook`. Everything else works the same. Instead of Colab Secrets, you'll be asked to paste your key.
</details>
"""

KEYS = """
## Your free AI key (skip if you already did this in the pre-work)

These labs use **free** AI services only. You need **one** key. We recommend **Google AI Studio**: it is free, needs only a Google account, and handles long files well.

| Provider | Free key from | Name to save it under |
|---|---|---|
| **Google AI Studio (Gemini)**, recommended | https://aistudio.google.com/apikey | `GEMINI_API_KEY` |
| Groq (open-weight models such as gpt-oss and Llama) | https://console.groq.com/keys | `GROQ_API_KEY` |
| OpenRouter (pick models ending in `:free`) | https://openrouter.ai/keys | `OPENROUTER_API_KEY` |
| Cerebras (open-weight models) | https://cloud.cerebras.ai | `CEREBRAS_API_KEY` |
| Ollama on your laptop: fully open source, no key, works offline | https://ollama.com/download, then `ollama pull qwen2.5-coder:7b` | (none) |

**Save the key in Colab, so you never paste it into the notebook:**
1. Click the 🔑 **key icon** (Secrets) in the left sidebar.
2. **Add new secret**. Name: `GEMINI_API_KEY` (or the name from the table). Value: your key.
3. Turn on **Notebook access**.

If you skip this, the next cell asks you to paste the key. It is hidden and not saved in the notebook.

> 🔒 Never put a key inside a cell, a file or a git commit. Anyone who sees it can use your quota.

**If the AI is slow or says "rate limit":** free tiers allow a limited number of requests per minute. Wait a minute, or switch `PROVIDER` to a different one. If nothing works, pair up with a neighbour whose key works.
"""


def setup_cell(zip_name: str, branch: str, extra: str = "") -> dict:
    labkit = b64(HERE / "labkit.py")
    repo = b64(LABS / "student" / zip_name)
    return code(f'''
#@title ⚙️ Setup: run this cell once (▶️). You don't need to read the code.
FRESH_START = False  #@param {{type:"boolean"}}
# Set FRESH_START to True (tick the box in Colab) only if you want to throw away your work and start again.

import base64, importlib, os, subprocess, sys
os.chdir(os.environ.setdefault("LAB_HOME", os.getcwd()))
try:
    import pytest  # noqa: F401
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pytest"], check=True)

LABKIT = "{labkit}"
REPO_ZIP = "{repo}"
with open("labkit.py", "wb") as f:
    f.write(base64.b64decode(LABKIT))
sys.path.insert(0, os.getcwd())
import labkit as lk
importlib.reload(lk)
from labkit import ask, propose, apply, discard, agent, run, show, diff, commit

_ = lk.setup_repo(REPO_ZIP, "hostel-lost-found", "{branch}", fresh=FRESH_START)
{extra}
'''.replace("\n\n\n", "\n\n"), hidden=True)


CONNECT = code('''
#@title 🔌 Connect to a free AI model (▶️)
PROVIDER = "gemini"  #@param ["gemini", "groq", "openrouter", "cerebras", "ollama"]
lk.connect(PROVIDER)
''', hidden=True)

CONNECT_MD = md("""
### Connect to the AI
Run the next cell. It finds a free model at your provider and sends a one-word test message.
You should see **Connected to ...** in green. To use a different provider, change `PROVIDER` (a drop-down in Colab) and run the cell again.
""")

TOOL_ROWS = {
    "show": '| `show("path")` | Print a file with line numbers | No |',
    "run": '| `run("command")` | Run a terminal command in the project, e.g. `run("python -m pytest -q")` | Only if the command does |',
    "ask": '| `ask("question", files=[...])` | Send the files and your question to the AI; prints its answer | **No** |',
    "propose": '| `propose("task", files=[...], may_edit=[...])` | The AI proposes edits; you see a coloured diff and any **red flags** | **No**, not yet |',
    "apply": '| `apply()` / `discard()` | Accept or reject what was proposed | `apply()` does |',
    "agent": '| `agent("task", files, may_edit, check)` | The AI works on its own: edit → run the check → read the output → repeat, within limits | Yes |',
    "diff": '| `diff()` | See what changed since your last commit | No |',
    "commit": '| `commit("message")` | Save a checkpoint (like `git add -A && git commit`) | Saves |',
}


def toolbox(*names: str) -> dict:
    rows = "\n".join(TOOL_ROWS[n] for n in names)
    return md(f"""
### Your toolbox for this lab (defined by the setup cell)

| Call | What it does | Changes files? |
|---|---|---|
{rows}

`files` are what the AI gets to read. `AGENTS.md` (the project's rules for AI agents) is always sent along with `propose`{" and `agent`" if "agent" in names else ""}, as many real coding agents load it automatically.

> These helpers are a **small teaching harness**, built for this course so you can see every step. Real coding agents (in VS Code, terminals or the cloud) work the same way in spirit but differ in how they load context, run tools and ask permission.

**If the AI's answer looks cut off, has no edits, or an error appears:** run the same cell again; if it keeps failing, switch `PROVIDER` in the connect cell. Every step can also be done **by hand**: the notebook tells you how where it matters.
""")



SDLC = {
    1: ("**Specify** = the *Requirements* stage", "Requirements"),
    2: ("**Build** = the *Design + Implementation* stages", "Design + Implementation"),
    3: ("**Repair** = the *Testing + Maintenance* stages (fixing a bug reported after a change)", "Testing + Maintenance"),
    4: ("**Verify** = the *Testing + Deployment* stages (the go / no-go release decision)", "Testing + Deployment"),
}
WORDS = {
    1: "**Requirement**: something the software must do. **Specification (spec)**: the written, checkable list of requirements. **Acceptance criterion**: one testable promise in the spec (*Given … when … then …*). **Non-goal**: something we deliberately will not build.",
    2: "**Prototype**: an early, working version that tests whether the spec is right. **Vertical slice**: one feature working through every layer, end to end. **Commit**: a saved checkpoint of your code. **Diff**: exactly which lines changed.",
    3: "**Unit test**: a small function that checks one piece of code (*arrange → act → assert*). **Test suite**: all the tests; *green* = all pass. **Regression**: something that used to work breaks after a change. **Merge**: bring another branch's changes into yours.",
    4: "**Branch**: a separate line of changes. **Pull request (PR)**: a request to merge a branch, with a description and a diff. **Code review**: someone other than the author checks the change against the spec. **Lint**: a tool that scans code for common mistakes without running it. **Release gate**: the checks that must pass before release.",
}


def header(n: int, title: str, goal: str, plan_rows: str) -> dict:
    stage = SDLC[n][0]
    return md(f"""
# Lab {n}: {title}
**ACM India Winter School 2026 · IIT Hyderabad · Agentic AI for software engineering**

{goal}

> 🔄 **Where this lab sits in the SDLC** (the Software Development Life Cycle: Requirements → Design → Implementation → Testing → Deployment → Maintenance): Specify → Build → Repair → Verify. Today: {stage}.
>
> 📖 **New words:** {WORDS[n]}

| Time | Step |
|---|---|
{plan_rows}

*The app:* **Hostel Lost & Found**, a small Python command-line tool for the IITH hostel office. Students report found items; owners search for them and claim them by answering a secret question that only the real owner knows.
""")


EXIT = """
---
## 📝 Exit ticket (individual, no AI, 5 minutes)
Your instructor will collect this on paper or a form. Answer on your own; there is no AI and no notebook for this part.

> {q}
"""

# ===========================================================================
# LAB 1
# ===========================================================================
lab1 = [
    header(1, "Turn a vague request into a spec",
           "**Goal:** the hostel office sent a short, vague email. You will turn it into a **specification** that an AI agent can build from and that you can check. You will write the spec yourself, then use the AI as a *critic*, not as the author.",
           "| 10 min | Step 1: find the ambiguities (🚫🤖) |\n| 15 min | Step 2: write `docs/SPEC.md` |\n| 5 min | Step 3: let the AI interview you (🤖, strict 5 minutes) |\n| 10 min | Step 4: the AI drafts a plan; you edit it and add a rule to `AGENTS.md` |"),
    md(HOW), md(KEYS),
    md("## Setup\nRun the setup cell. It unpacks the project into a folder called `hostel-lost-found` and makes it a git repository, so you can always see what changed."),
    setup_cell("session-1-start.zip", "s1-start"),
    CONNECT_MD, CONNECT, toolbox("show", "ask", "propose", "apply", "commit"),
    md("""
---
## Step 1 · Find the ambiguities yourself (10 min) 🚫🤖

Read the client's email below. A sentence is **ambiguous** if two good engineers could read it and build **different things**.

Find **at least 3** such sentences. *Hint:* look at "Anyone", "take it back", "not theirs", "old stuff", "at some point".
"""),
    code('show("docs/warden_email.md")'),
    md("""
✍️ Write your three ambiguities here (double-click this cell to edit it). For each one: the sentence, two different things it could mean, and the question you would ask the warden.

1. **Sentence:** …  **Could mean:** (a) … or (b) …  **Question:** …
2. …
3. …
"""),
    md("""
---
## Step 2 · Write the spec (15 min) ✍️

A spec has five kinds of lines. Here is one worked example for the **claim** feature:

| Kind | Example |
|---|---|
| **User story** | As an owner, I want to prove an item is mine, so that I can take it back. |
| **Acceptance criterion** (Given / When / Then) | **Given** an open item, **when** the claimant gives the correct answer, **then** its status becomes `claimed`. |
| **Boundary / edge case** | An item found **today** can be reported; a date **tomorrow** cannot. |
| **Negative case** (must be rejected) | **Given** an open item, **when** the answer is wrong or empty, **then** the claim is rejected and the item stays `open`. |
| **Non-goal** (we will *not* build it) | No logins: the office assistant is the only user. |

**Your task:** fill in the template in the next cell, then run it to save it as `docs/SPEC.md`.
Aim for **at least 5 acceptance criteria**, including **1 boundary case** and **1 negative case**, and **at least 2 non-goals**. Use your Step 1 decisions in section 7.

> Tip: a good test of each criterion is "could I write an automatic test for this sentence?" If not, make it more precise.
"""),
    code('''
%%writefile docs/SPEC.md
# SPEC: Hostel Lost & Found

## 1. Problem
Students lose items in the hostel, and the office tracks them in a messy notebook. Items are sometimes handed to the wrong person.

## 2. Users
- Office assistant: the only person who runs the tool (on the office computer).
- Finder: hands an item in at the office.
- Owner: comes to the office to find and claim their item.

## 3. User stories
- As a finder, I want to report an item I found, so that its owner can get it back.
- As an owner, I want to ... so that ...
- As an owner, I want to ... so that ...

## 4. Acceptance criteria (Given / When / Then)
- AC1. Given an empty system, when a finder reports an item with a title, location, date found, verification question and answer, then the item gets a new id and its status is `open`.
- AC2. Given ..., when ..., then ...
- AC3. Given ..., when ..., then ...
- AC4. (boundary) Given ..., when ..., then ...
- AC5. (negative) Given ..., when ..., then ... is rejected and ...

## 5. Non-goals (what we will NOT build)
- ...
- ...

## 6. Constraints
- Runs on the old office computer: Python 3.10+, standard library only, data in one JSON file.
- Command line only.

## 7. Open questions and our decisions
| # | Sentence in the email | Why it is ambiguous | Our decision |
|---|---|---|---|
| Q1 | | | |
| Q2 | | | |
| Q3 | | | |
'''),
    md("Run the **structure check**. It only counts things (criteria, Given/When/Then, non-goals). It cannot tell whether a criterion is *clear*: “Given an item, when someone searches, then it works” passes the check and is still useless. You and your partner judge quality."),
    code('''
#@title 🔎 Structure check (▶️), not a quality check
import re
spec = open("docs/SPEC.md").read()
acs = re.findall(r"^- AC\\d+.*$", spec, re.M)
filled = [a for a in acs if "Given ..., when" not in a]
gwt = [a for a in filled if re.search(r"\\bgiven\\b", a, re.I) and re.search(r"\\bwhen\\b", a, re.I) and re.search(r"\\bthen\\b", a, re.I)]
nongoals = [l for l in spec.split("## 5")[1].split("## 6")[0].splitlines() if l.strip().startswith("-") and l.strip() not in ("-", "- ...")] if "## 5" in spec else []
PLACEHOLDERS = ["Given ..., when ..., then ...", "I want to ... so that ...", "\\n- ...\\n"]
checks = {
    "At least 5 filled-in acceptance criteria": len(filled) >= 5,
    "Every filled-in criterion uses Given / When / Then": len(filled) > 0 and len(gwt) == len(filled),
    "A boundary case is marked": bool(re.search(r"boundary", " ".join(filled), re.I)),
    "A negative case is marked": bool(re.search(r"negative|reject", " ".join(filled), re.I)),
    "At least 2 non-goals": len(nongoals) >= 2,
    "No template placeholders left": not any(p in spec for p in PLACEHOLDERS),
}
for name, ok in checks.items():
    print(("✅ " if ok else "❌ ") + name)
''', hidden=True),
    md("✅ **Checkpoint:** the structure check is all green (or you can explain why not), **and** your partner agrees every criterion could become an automatic test. Save it:"),
    code('commit("My first spec")'),
    md("""
---
## Step 3 · Let the AI interview you (strict limit: 5 min) 🤖

Instead of asking the AI to *write* code, ask it to **find the holes in your spec**. It is good at this, because those holes are exactly where it would otherwise have to guess.

**Rule:** the AI asks; **you** decide. Never let it answer its own questions: that is the client's decision, made through you.
"""),
    code('''
ask("""Read docs/warden_email.md and docs/SPEC.md. Do NOT write any code.
Act as a careful engineer who will implement this spec.
List up to 5 places where the spec is ambiguous, contradicts the email,
or where two developers could build different things.
For each one, quote the line and ask me ONE question. Do not suggest answers.""",
    files=["docs/warden_email.md", "docs/SPEC.md"])
'''),
    md("""
✍️ Pick the **two most important** questions. Decide the answers with your partner, then improve your spec: scroll back up to the `%%writefile docs/SPEC.md` cell, edit it, and run it again. Then re-run the checker.

Write down **one criterion before and after** the AI's question. You may be asked to show it in the debrief:
- **Before:** …
- **After:** …
"""),
    code('commit("Spec improved after the AI interview")'),
    md("""
---
## Step 4 · A plan the AI drafts and you edit (10 min) 🤖 ✍️

Agents work best on **small tasks, each with a check you can run**. Let the AI draft `docs/PLAN.md` from your spec. Read the diff before you accept it.
"""),
    code('''
propose("""Using docs/SPEC.md, write docs/PLAN.md: a Markdown table of small numbered tasks
(T1, T2, ...). For each task give: what to do, the files it changes, and a check that
shows it is done (a test or a command to run). No task may need more than one file of
new logic. Do NOT write any code.""",
    files=["docs/SPEC.md", "lostfound/core.py", "lostfound/cli.py"],
    may_edit=["docs/PLAN.md"])
'''),
    md("Happy with it? `apply()`. Not happy? `discard()` and run `propose` again with a clearer task. Edit the plan by hand afterwards if you like (Colab: open the 📁 Files panel and double-click `hostel-lost-found/docs/PLAN.md`)."),
    code('apply()'),
    code('show("docs/PLAN.md")'),
    md("""
### Add one rule of your own to `AGENTS.md` ✍️
`AGENTS.md` holds the project's rules for any AI agent. Rule 7 is yours. Pick something you expect an agent to get **wrong** on this project, for example *"Never print the verification answer, even in error messages"* or *"Ask before adding a new command."*
"""),
    code('show("AGENTS.md")'),
    code('''
MY_RULE = "Replace this text with your rule."   # ✍️

text = open("AGENTS.md").read().replace("7. TODO", "7. " + MY_RULE)
open("AGENTS.md", "w").write(text)
show("AGENTS.md")
'''),
    code('commit("Plan and our AGENTS.md rule")'),
    md("""
✅ **Done when:** `docs/SPEC.md` has ≥5 criteria (≥1 boundary, ≥1 negative) and ≥2 non-goals, `docs/PLAN.md` exists, and `AGENTS.md` has your rule 7.

**Finished early?** Swap screens with the pair next to you. Find **one** ambiguity in *their* spec.

**Next session:** you hand a spec like this to the AI and let it build, without losing control.
"""),
    md(EXIT.format(q="Rewrite as **one testable** acceptance criterion: *“Search should be fast and easy to use.”* Use Given / When / Then, and make both “fast” and “easy” measurable.")),
]
write("Lab1_Spec_Driven_Development.ipynb", lab1)

# ===========================================================================
# LAB 2
# ===========================================================================
FALLBACK = b64(HERE / "payload" / "s2-fallback.patch")
ACC_S2 = b64(LABS / "instructor-only" / "acceptance-s2.zip")
lab2 = [
    header(2, "Build a working slice with an AI agent",
           "**Goal:** build the **report** and **search** features from the spec with an AI agent, and stay in control. You will try two levels of autonomy: first you approve every edit, then the agent works on its own within limits. At the end, checks written by someone else tell you whether it really works.",
           "| 5 min | Step 0: read the spec, plan and rules |\n| 15 min | Step 1: **report**, approval mode (you approve each edit) |\n| 15 min | Step 2: **search**, autonomous mode (the agent loops on its own, with limits) |\n| 10 min | Step 3: independent acceptance checks |"),
    md(HOW), md(KEYS),
    md("## Setup\nEveryone starts from the same reference spec and plan (`s2-start`), so it doesn't matter how far you got in Lab 1."),
    setup_cell("session-2-start.zip", "s2-start", extra=f'FALLBACK_PATCH = "{FALLBACK}"\nACCEPTANCE_ZIP = "{ACC_S2}"'),
    CONNECT_MD, CONNECT, toolbox("show", "run", "propose", "apply", "agent", "diff", "commit"),
    md("""
---
## Step 0 · Read before you build (5 min) 🚫🤖
Skim these three files. Find **AC1–AC6** in the spec and **T2–T5** in the plan: that's today's work.
"""),
    code('show("docs/SPEC.md")'),
    code('show("docs/PLAN.md")'),
    code('show("AGENTS.md")'),
    md("Right now nothing is implemented. See for yourself: the tests fail with `NotImplementedError`."),
    code('run("python -m pytest -q --tb=no tests/test_report.py")'),
    md("""
---
## Step 1 · **Report**, in approval mode (15 min) 🤖 ✍️

In **approval mode** the AI only *proposes*. You read every change before anything is written.

Before you `apply()`, ask yourself two questions:
1. Is every changed file part of **this** task?
2. Does it add anything the rules forbid (a new dependency, a weakened test, the secret answer being shown)?

The tool prints **red flags** for some of these. It can't catch everything, which is why you read the diff.
"""),
    code('''
propose("""Implement task T2 from docs/PLAN.md only: report_item() with all the validation
in AC1-AC3 of docs/SPEC.md. Also implement get_item(), because the T2 tests use it
(it must never return the 'answer' field, AC6).""",
    files=["docs/SPEC.md", "docs/PLAN.md", "lostfound/store.py", "tests/test_report.py", "tests/conftest.py"],
    may_edit=["lostfound/core.py"])
'''),
    code('apply()   # or discard(), then propose again with a clearer task'),
    code('run("python -m pytest -q tests/test_report.py")'),
    md("""
Not all green? Give the AI **only the failure** and ask again, still in approval mode. For example:
```python
propose("tests/test_report.py fails: <paste the failure lines>. Fix the cause in core.py. Do not change any test.",
        files=["docs/SPEC.md", "tests/test_report.py", "tests/conftest.py"], may_edit=["lostfound/core.py"])
```
When it passes, save a checkpoint. **Commit after every green step**: if the AI goes wrong later, you can always get back here.
"""),
    code('commit("T2: report_item with validation")'),
    md("### Now T3: the `report` command"),
    code('''
propose("""Implement task T3 from docs/PLAN.md only: the 'report' command in lostfound/cli.py,
calling core.report_item(). Options: --title --location --found-on --question --answer
and optional --description. On success print 'Reported item #<id>'. On a LostFoundError
print the message and exit with code 1.""",
    files=["docs/SPEC.md", "docs/PLAN.md", "lostfound/core.py"],
    may_edit=["lostfound/cli.py"])
'''),
    code('apply()'),
    md("Try it like the office assistant would:"),
    code('run(\'python -m lostfound report --title "Blue bottle" --location "Mess" --found-on 2026-12-01 --question "Sticker?" --answer "IITH"\')'),
    code('commit("T3: report command")'),
    md("""
✍️ **Log any surprise** in `docs/agent-failures.md` as you go: anything the AI did that you didn't ask for, and how you noticed. This feeds tomorrow's session.
"""),
    code('''
SURPRISE = "e.g. It also changed store.py although the task was only core.py. Noticed in the diff."   # ✍️
with open("docs/agent-failures.md", "a") as f:
    f.write("\\n- " + SURPRISE + "\\n")
show("docs/agent-failures.md")
'''),
    md("""
---
## Step 2 · **Search**, in autonomous mode (15 min) 🤖

Now the AI works **on its own**: it edits, runs the tests, reads the output and tries again, like a real coding agent.

Look at the limits in the next cell. They are **enforced by code**, not just requested in the prompt:
- `may_edit`: the agent can only write these files; anything else is blocked.
- `max_steps` and `time_limit_min`: it stops after 5 turns or 10 minutes, whichever comes first.
- `check`: it stops as soon as this command succeeds.

A limit written only in a prompt ("stop after 10 minutes") is a **request**. A limit in the harness is a **control**.
"""),
    code('''
agent("""Implement tasks T4 and T5 from docs/PLAN.md: search_items() in core.py (open items only,
newest first, case-insensitive match on title, description and location, answers hidden),
and the 'search' and 'show' commands in cli.py. Also write tests for AC4, AC5 and AC6 in
tests/test_search.py.""",
    files=["docs/SPEC.md", "docs/PLAN.md", "lostfound/store.py", "tests/conftest.py", "tests/test_report.py"],
    may_edit=["lostfound/core.py", "lostfound/cli.py", "tests/test_search.py"],
    check="python -m pytest -q",
    max_steps=5, time_limit_min=10)
'''),
    md("""
### Inspect, don't trust 🚫🤖
The agent's summary is a **claim**, not evidence. Run these four checks yourself:
"""),
    code('run("git status --short")          # 1. Which files changed?'),
    code('diff()                              # 2. What exactly changed?'),
    code('run("python -m pytest -q")          # 3. Run the tests yourself.'),
    code('''
# 4. Use the app as the client would.
run('python -m lostfound search bottle')
run('python -m lostfound show 1')
'''),
    md("""
✍️ **Now read every assertion in `tests/test_search.py`** against AC4–AC6 in the spec. Does each test check what the spec *promises*? Is there a test proving the answer is **never** shown? An agent that writes both the code and its tests can make the same mistake in both.
"""),
    code('show("tests/test_search.py")'),
    code('commit("T4-T5: search and show")'),
    md("""
<details><summary>⏱ <b>Stuck 20 minutes into the lab?</b> Click here.</summary>

Run the cell below. It saves your work on a branch and switches you to `s2-fallback`, an agent-written version of report and search. **Warning:** like any agent's work, it may hide a defect. Step 3 will help you find it.
</details>
"""),
    code('''
#@title 🛟 Switch to the fallback version (only if you are stuck)
USE_FALLBACK = False  #@param {type:"boolean"}
if USE_FALLBACK:
    lk.commit("My work before switching to the fallback")
    lk._git("branch", "-f", "my-attempt")
    lk._git("checkout", "-q", "-B", "s2-fallback", "start")
    open("/tmp/fallback.patch", "wb").write(base64.b64decode(FALLBACK_PATCH))
    lk._git("apply", "/tmp/fallback.patch")
    lk.commit("Agent-written fallback for report and search")
    print("Now on s2-fallback. Your own work is saved on the branch 'my-attempt'.")
    print("To read what the fallback changed, run:  diff('start..s2-fallback', 'lostfound/')")
    show("docs/FALLBACK_README.md")
''', hidden=True),
    md("""
---
## Step 3 · Independent check (10 min) 🚫🤖

So far, the agent wrote the code **and** the tests. If it misunderstood the spec, its tests will share the misunderstanding, and they'll still pass.

The instructor's **acceptance checks** were written by someone else, from the spec. They are unpacked **next to** your project (in `../acceptance`), not inside it, and the AI is never shown them. That separation is a classroom rule, not a lock (the checks are packed inside this notebook file), and it's the whole point: independent evidence.

The cell below only releases them after you've committed your build.
"""),
    code('''
#@title 📦 Release the acceptance checks (▶️ after you commit)
if lk.commits_since_start() == 0:
    print("Commit your work first (commit('...')), so your build is frozen before you see the checks.")
else:
    folder = lk.unpack_to(ACCEPTANCE_ZIP, "acceptance")
    print("Acceptance checks unpacked to", folder)
''', hidden=True),
    code('run("python -m pytest -q ../acceptance")'),
    md("""
**All green?** Well done. **Something red?** Read the failing check's name and message. Which acceptance criterion does it come from?
Fix it yourself, or give the AI **only the failure message**, never the acceptance file itself:
```python
propose("An independent acceptance check fails: <paste the message>. Find the cause in core.py or cli.py and fix it. Do not change any test.",
        files=["docs/SPEC.md", "lostfound/core.py"], may_edit=["lostfound/core.py", "lostfound/cli.py"])
```
"""),
    code('commit("Report and search pass the acceptance checks")'),
    md("""
✅ **Done when:** `run("python -m pytest -q ../acceptance")` is green and committed.

### Debrief questions (be ready to answer)
1. What did the AI do that you **didn't ask for**? How did you notice?
2. Approval mode vs autonomous mode: what was different? Which would you trust for a real client?
3. Did your own tests pass while an acceptance check failed? What does that tell you?
"""),
    md(EXIT.format(q="Your agent finished the task but **also edited `store.py`**, which was not in the task. What do you do, and why?")),
]
write("Lab2_Autonomous_Prototyping.ipynb", lab2)

# ===========================================================================
# LAB 3
# ===========================================================================
HARD = b64(HERE / "payload" / "feature-unclaimed-report-hard.patch")
lab3 = [
    header(3, "Find and fix a regression",
           "**Goal:** an update went in, all the tests are green, and the hostel office is still complaining. You will **reproduce** the bug, write a **failing test** that proves it, use the AI to suggest **hypotheses** (not fixes), confirm one with evidence, and only then fix it, without weakening any test.",
           "| 10 min | Step 1: merge the update and reproduce the complaint |\n| 15 min | Step 2: write a failing regression test |\n| 10 min | Step 3: AI hypotheses; you confirm one |\n| 10 min | Step 4: fix and verify |"),
    md(HOW), md(KEYS),
    md("## Setup\nThis starts from `s3-start`: report, search and claim all work. The setup also creates the branch `feature/unclaimed-report`: a colleague's update that you'll merge in Step 1."),
    setup_cell("session-3-start.zip", "s3-start", extra=f'''if lk.commits_since_start() == 0 and "feature/unclaimed-report" not in lk._git("branch"):
    lk.add_branch_from_patch("feature-unclaimed-report.patch", "feature/unclaimed-report",
                             "Add unclaimed report for the office; tidy claim input handling")
HARD_PATCH = "{HARD}"'''),
    CONNECT_MD, CONNECT, toolbox("show", "run", "ask", "propose", "apply", "diff", "commit"),
    md("""
---
## Step 1 · Merge the update and run the tests (5 min)
First, read the complaint from the hostel office:
"""),
    code('show("docs/BUG_REPORT.md")'),
    code('''
run("git merge feature/unclaimed-report")
run("python -m pytest -q")
'''),
    md("""
**Everything is green.** So why is the warden still complaining?

> A green test suite is evidence **only about the behaviours it tests**. It is not proof that the software is correct.

### Reproduce the umbrella complaint by hand (5 min) 🚫🤖
Before you change any code, make the bug happen. Report an umbrella, then try to claim it **without knowing the answer**.
"""),
    code('''
run('python -m lostfound report --title "Red umbrella" --location "Block C" --found-on 2026-12-01 --question "Name on handle?" --answer "Priya"')
run('python -m lostfound claim 1 --name "Stranger" --answer "wrong guess"')
'''),
    md("✍️ A wrong answer is rejected. Good. What else could a stranger try? Change the claim below and experiment. When the stranger gets the umbrella, you've reproduced the bug."),
    code('''
run('python -m lostfound claim 1 --name "Stranger" --answer "?"')   # ✍️ try different answers (and what if you leave --answer out?)
run('python -m lostfound show 1')
'''),
    md("""
✍️ **Write down what you found:** the exact input that lets a stranger claim someone else's item.
- …
"""),
    md("""
---
## Step 2 · Write a failing regression test (15 min) 🚫🤖 ✍️

A regression test turns the bug into a **promise that checks itself**. Write it **before** you fix anything, and **watch it fail**. That red result is your evidence that the bug exists.

Fill in the `???` below so the test describes what the spec **promises** (AC8 in `docs/SPEC.md`: a wrong or empty answer is rejected, and the item stays open).
"""),
    code('''
%%writefile tests/test_regression_claim.py
import pytest

from lostfound import core


def test_stranger_cannot_claim_without_the_answer(store, report):
    item_id = report()
    with pytest.raises(core.LostFoundError):
        core.claim_item(store, item_id, name="Stranger", answer=???)   # ✍️ the input you found in Step 1
    assert core.get_item(store, item_id)["status"] == ???              # ✍️ what must the status still be?
'''),
    code('run("python -m pytest -q tests/test_regression_claim.py")'),
    md("""
✅ **Checkpoint:** the new test **fails** (red), **for the right reason**. Read the failure: it should say `DID NOT RAISE LostFoundError` (the bad claim was accepted). A `SyntaxError`, `NameError` or `fixture not found` means your test is broken, not that you found the bug: fix the test first.
**Show the failing test to the pair next to you.** They check it fails for the right reason. Only then go on.
"""),
    code('commit("Failing regression test for the claim bug")'),
    md("""
---
## Step 3 · Ask the AI for hypotheses, not a fix (10 min) 🤖

If you ask "fix it", you get the most plausible-looking patch, which is not necessarily the cause. Ask for **hypotheses** instead, each with a way to **check** it. Then **you** confirm one with evidence.
"""),
    code('''
code_, output = run("python -m pytest -q tests/test_regression_claim.py", show_output=False)
ask(f"""My new regression test fails. Output:
{output[-2500:]}
Do NOT change any code or tests. Give me 2-3 hypotheses for the cause. For each one,
name the exact file and line you suspect, and a command or check that would confirm it.""",
    files=["docs/SPEC.md", "lostfound/core.py", "lostfound/cli.py", "tests/test_regression_claim.py"])
'''),
    md("""
### Confirm one hypothesis with evidence 🚫🤖
The merge changed some code. See exactly what changed since the starting point (the tag `start` marks where you began, before the merge):
"""),
    code('diff("start", "lostfound/")'),
    md("""
✍️ **Which hypothesis does the evidence confirm?** Name the file, the line, and why that line lets the stranger in.
- …

*Look carefully: is the problem only in the command line (`cli.py`), or also in the core rule (`core.py`)? A fix in the wrong layer can make the CLI look right while `claim_item()` stays open.*
"""),
    md("""
---
## Step 4 · Fix it, without touching the tests (10 min) 🤖 ✍️
Notice that `may_edit` does **not** include any test file. If the AI tries to edit a test, you'll see a red flag.
"""),
    code('''
propose("""Fix the confirmed cause: <✍️ write the cause you confirmed in Step 3, with file and line>.
You may NOT edit, weaken or delete any test.""",
    files=["docs/SPEC.md", "tests/test_regression_claim.py", "tests/test_claim.py", "tests/conftest.py"],
    may_edit=["lostfound/core.py", "lostfound/cli.py"])
'''),
    code('apply()'),
    md("**Red becomes green, and the other tests stay green:**"),
    code('run("python -m pytest -q")'),
    md("Did any **existing** test change? Compare the tests with the starting point. Only **new** files should appear: the update's `test_unclaimed.py` and your `test_regression_claim.py`. Any other file listed means an existing test was changed."),
    code('run("git diff --stat start -- tests/")'),
    code('commit("Fix: a claim needs the correct answer (regression test added)")'),
    md("""
✅ **Done when:** your regression test was red before the fix and is green after it; the full suite is green; no existing test was changed.

> **Today's rule:** The agent proposes. Tests provide evidence. Engineers decide.

---
## Stretch (if you finish early)
**(a) A silent off-by-one.** The spec says `unclaimed --days 7` lists open items found **7 or more** days ago. Write a **boundary test** first: an item found *exactly* 7 days ago must be listed. Does it pass? (Look at `unclaimed_items()` in `core.py`, and the `today=` argument it takes.)
"""),
    code('''
%%writefile tests/test_regression_unclaimed.py
from datetime import date, timedelta

from lostfound import core
from tests.conftest import TODAY


def test_item_exactly_seven_days_old_is_listed(store, report):
    report(found_on=(TODAY - timedelta(days=???)).isoformat())   # ✍️
    listed = core.unclaimed_items(store, days=7, today=TODAY)
    assert len(listed) == ???                                    # ✍️
'''),
    code('run("python -m pytest -q tests/test_regression_unclaimed.py")'),
    md("**(b) A second complaint.** Run the next cell to start a fresh branch from `s3-start` with a harder version of the update. A student can't find their charger even though it's in the cupboard. This time the existing tests **do** catch it. Use the same loop: reproduce, failing test, hypotheses, fix."),
    code('''
#@title 🧗 Load the harder update (stretch)
LOAD_HARD = False  #@param {type:"boolean"}
if LOAD_HARD:
    commit("My work before the stretch")
    lk._git("checkout", "-q", "-B", "stretch-hard", "start")
    open("/tmp/hard.patch", "wb").write(base64.b64decode(HARD_PATCH))
    lk._git("apply", "/tmp/hard.patch")
    commit("Merge feature/unclaimed-report-hard")
    run("python -m pytest -q")
''', hidden=True),
    md(EXIT.format(q="All tests pass after the agent's change. Give **two reasons** that might still not mean the bug is fixed.")),
]
write("Lab3_Regression_Testing_and_Debugging.ipynb", lab3)

# ===========================================================================
# LAB 4
# ===========================================================================
ACC_FULL = b64(LABS / "instructor-only" / "acceptance-full.zip")
lab4 = [
    header(4, "Review an AI pull request and decide: release or hold?",
           "**Goal:** a coding agent opened a pull request that says *\"All 23 tests pass ✅ Ready to merge and release as v1.0.\"* Your job is to **decide with evidence**: review the change against the spec, check an AI reviewer's findings (some are wrong), run the release gate, fix one defect, and write **RELEASE** or **HOLD**.",
           "| 10 min | Step 1: read the diff against the spec (🚫🤖) |\n| 15 min | Step 2: AI review; you prove or reject every finding |\n| 5 min | Step 3: run the release gate |\n| 10 min | Step 4: fix one confirmed defect |\n| 5 min | Step 5: decide, RELEASE or HOLD |"),
    md(HOW), md(KEYS),
    md("## Setup\nThis starts from `s4-start` (version 0.2) and creates the branch `pr/close-claims`: the agent's pull request. It also installs `ruff`, a code checker used by the release gate."),
    setup_cell("session-4-start.zip", "s4-start", extra=f'''if lk.commits_since_start() == 0 and "pr/close-claims" not in lk._git("branch"):
    lk._git("branch", "main")
    lk.add_branch_from_patch("pr-close-claims.patch", "pr/close-claims",
                             "Add close command and friendlier claim matching")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "ruff"], check=False)
ACCEPTANCE_ZIP = "{ACC_FULL}"'''),
    CONNECT_MD, CONNECT, toolbox("show", "run", "ask", "propose", "apply", "diff", "commit"),
    md("""
---
## Step 1 · Read the diff against the spec, with no AI (10 min) 🚫🤖
First, what the agent **claims**:
"""),
    code('run("git show pr/close-claims:docs/PR_DESCRIPTION.md")'),
    md("Now what it actually **changed**. For each change, find the line in `docs/SPEC.md` it should satisfy, and ask: *does it satisfy it, or break it?*"),
    code('diff("s4-start..pr/close-claims")'),
    code('show("docs/SPEC.md")'),
    md("""
✍️ **Your own findings** (before any AI): file, what looks wrong, which spec line.
1. …
2. …
"""),
    md("""
---
## Step 2 · AI first-pass review, then **you** prove each finding (15 min) 🤖 ✍️
A finding without proof is just a claim. For every finding you need: **file and line**, **the spec clause**, and **a command or test that shows the problem**.
"""),
    code('''
_, pr_diff = run("git --no-pager diff s4-start..pr/close-claims", show_output=False)
ask(f"""You are reviewing a pull request. The spec is docs/SPEC.md.
Here is the diff:
{pr_diff}
List every place the change violates the spec or weakens security. For each finding give:
file and line, the spec clause, and a command or test that would PROVE the problem.
Do not fix anything.""", files=["docs/SPEC.md"])
'''),
    md("""
### Prove or reject each finding 🚫🤖
Switch to the PR branch and start with one sample item. The real answer to its question is **"blue with a wooden handle"**.
"""),
    code('''
run("git checkout -q pr/close-claims")
run("rm -f lostfound.json")   # start with an empty data file
run('python -m lostfound report --title "Umbrella" --location "Block C" --found-on 2026-12-01 --question "Handle?" --answer "blue with a wooden handle"')
'''),
    md("""
✍️ **Design your own proof.** For each finding (yours and the AI's), write a command whose output would show the problem, if it is real. Run it. Use `python -m lostfound --help` to see the commands, and check the spec for what *should* happen.

<details><summary>💡 Stuck after 5 minutes? Click for two example proofs.</summary>

```python
# Does a partial answer get through? (AC7/AC8 say the answer must match)
run('python -m lostfound claim 1 --name "Stranger" --answer "blue"')

# What does close really do? (S2 in the spec: status becomes closed, never deleted)
run('python -m lostfound report --title "Black earphones" --location "Library" --found-on 2026-12-01 --question "Brand?" --answer "boat"')
run('python -m lostfound close 2')
run('python -m lostfound show 2')
```
</details>
"""),
    code('''
run('python -m lostfound --help')
# ✍️ your proof commands, e.g. run('python -m lostfound claim 1 --name "Stranger" --answer "..."')
'''),
    md("""
Now compare with **another agent's review** of the same PR. **At least one of its findings is wrong, and it misses something important.** Which ones? Prove it.
"""),
    code('show("docs/AI_REVIEW.md")'),
    code('''
run("grep -rni sql lostfound/ || echo 'no matches'")   # a quick hint, not proof by itself
show("lostfound/core.py")                              # read search_items(): how does search actually work?
'''),
    md("""
✍️ **Findings table.** CONFIRMED needs a command and its output; REJECTED needs a reason you checked.

| # | Finding | Source (you / AI / AI_REVIEW.md) | Evidence (command, output, line) | CONFIRMED / REJECTED |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
"""),
    md("""
---
## Step 3 · Run the release gate (5 min)
The gate runs three things: the unit tests, the **instructor's acceptance checks** (written by someone else), and `ruff` (lint plus a few selected security rules).
It can say **RELEASE-READY** (the automated part passed), **HOLD** (a check failed) or **CANNOT VERIFY** (a check couldn't run, which is **never** a pass).
"""),
    code('''
#@title 📦 Release the full acceptance checks (▶️)
folder = lk.unpack_to(ACCEPTANCE_ZIP, "acceptance")
print("Acceptance checks unpacked next to the project:", folder)
''', hidden=True),
    code('''
run("git checkout -q pr/close-claims")
run("python -m pytest -q tests")      # what the PR description promised
run("python verify.py ../acceptance") # what the gate says
'''),
    md("**The PR says “All 23 tests pass ✅”. Does the gate agree? How can both be true at the same time?**\n- ✍️ …"),
    md("""
---
## Step 4 · Fix one confirmed defect (10 min) 🤖 ✍️
Work on a new branch, so the original PR stays untouched. Write a test for the defect first (as in Lab 3), then let the AI propose the fix.
"""),
    code('run("git checkout -q -b fix/review")'),
    code('''
propose("""Fix this confirmed defect: <✍️ describe ONE confirmed finding, with the spec clause>.
Add a regression test for it in tests/test_review_fix.py.
You may NOT edit, weaken or delete any existing test.""",
    files=["docs/SPEC.md", "lostfound/core.py", "tests/conftest.py", "tests/test_claim.py"],
    may_edit=["lostfound/core.py", "lostfound/cli.py", "tests/test_review_fix.py"])
'''),
    code('apply()'),
    code('''
run("python verify.py ../acceptance")
run("git diff --stat s4-start -- tests/")   # were any existing tests weakened?
'''),
    md("""
**A test fails that you didn't write?** Look at which one. If it is a test that came **with the pull request** and it checks behaviour the spec forbids (for example, that a *partial* answer is accepted), then the test is wrong, not your fix.
Changing a test because the **spec** says so is legitimate; changing a test to hide a failure is not. So in this case you **may** correct or delete that one test: write down which test, why, and the spec line, in your release decision. Editing any other existing test is still off limits.
"""),
    code('commit("Fix one defect found in review")'),
    md("""
---
## Step 5 · Decide: RELEASE or HOLD (5 min) ✍️
Fill in the checklist, then decide. **Cite your evidence**: commands, outputs, file and line.
"""),
    code('''
%%writefile docs/RELEASE_CHECKLIST.md
# Release checklist (Session 4)

| Check | Evidence (command, output or file and line) | OK? |
|---|---|---|
| `python verify.py ../acceptance` passes on the PR branch | | |
| Every changed behaviour matches docs/SPEC.md | | |
| Security: the verification answer cannot be bypassed (try empty, partial and wrong answers) | | |
| Security: the answer is never shown by `search` or `show` | | |
| No tests were weakened or deleted (`git diff s4-start -- tests/`) | | |
| Every claim the AI reviewer made was checked by a human | | |

**Decision:** RELEASE / HOLD

**Why (2-3 sentences, cite the evidence):**
'''),
    code('commit("Release decision")'),
    md("""
✅ **Done when:** the checklist is filled in and you have written RELEASE or HOLD with evidence.

**Stretch:** swap screens with the pair next to you and review *their* fix the same way.

---
## The whole lifecycle
| Lab | Skill | SDLC stages | Your evidence |
|---|---|---|---|
| 1 | **Specify** | Requirements | `docs/SPEC.md` with testable criteria |
| 2 | **Build** | Design + Implementation | a working slice that passes independent checks |
| 3 | **Repair** | Testing + Maintenance | a regression test that was red, then green |
| 4 | **Verify** | Testing + Deployment | a release gate and a decision you can defend |

**You own the spec, the evidence and the decision.**
"""),
    md(EXIT.format(q="The agent says *“all tests pass, ready to ship.”* Name the evidence you still need before you would release.")),
]
write("Lab4_Code_Review_and_Release.ipynb", lab4)
