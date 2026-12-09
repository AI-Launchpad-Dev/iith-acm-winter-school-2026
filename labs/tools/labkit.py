"""labkit: a tiny, transparent AI coding helper for the Hostel Lost & Found labs.

It talks to FREE LLM APIs that speak the OpenAI chat format (Google AI Studio,
Groq, OpenRouter, Cerebras) or to a local open-source model through Ollama.
Only the Python standard library is used.

The functions you will call in the labs:
    connect(provider)        pick a provider, find a model, check the key works
    ask(prompt, files)       ask a question about some files (never edits anything)
    propose(task, files, may_edit)   the AI proposes edits; you see the diff first
    apply() / discard()      accept or reject the proposed edits
    agent(task, files, may_edit, check)   bounded autonomous loop: edit, run, observe, repeat
    run(cmd)                 run a shell command in the project folder
    show(path), diff(), commit(msg)
"""

from __future__ import annotations

import base64
import difflib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

# ----------------------------------------------------------------------------
# Providers. All of these have a free tier or are fully open source.
# Model names change often, so connect() asks the provider which models exist
# and picks the first one from `prefer` that is available.
# ----------------------------------------------------------------------------
PROVIDERS = {
    "gemini": {
        "label": "Google AI Studio (Gemini), free tier",
        "base": "https://generativelanguage.googleapis.com/v1beta/openai",
        "key": "GEMINI_API_KEY",
        "signup": "https://aistudio.google.com/apikey",
        "prefer": ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite",
                   "gemini-2.0-flash"],
        "match": ["flash"],
    },
    "groq": {
        "label": "Groq, free tier (open-weight models)",
        "base": "https://api.groq.com/openai/v1",
        "key": "GROQ_API_KEY",
        "signup": "https://console.groq.com/keys",
        "max_tokens": 3000,   # Groq's free tier counts tokens per minute tightly
        "prefer": ["openai/gpt-oss-120b", "llama-3.3-70b-versatile", "qwen/qwen3-32b",
                   "openai/gpt-oss-20b"],
        "match": ["gpt-oss", "llama", "qwen"],
    },
    "openrouter": {
        "label": "OpenRouter, free models (ids end in :free)",
        "base": "https://openrouter.ai/api/v1",
        "key": "OPENROUTER_API_KEY",
        "signup": "https://openrouter.ai/keys",
        "prefer": ["qwen/qwen3-coder:free", "openai/gpt-oss-120b:free",
                   "meta-llama/llama-3.3-70b-instruct:free"],
        "match": [":free"],
    },
    "cerebras": {
        "label": "Cerebras, free tier (open-weight models)",
        "base": "https://api.cerebras.ai/v1",
        "key": "CEREBRAS_API_KEY",
        "signup": "https://cloud.cerebras.ai",
        "prefer": ["gpt-oss-120b", "qwen-3-235b-a22b-instruct-2507", "llama-3.3-70b"],
        "match": ["gpt-oss", "qwen", "llama"],
    },
    "ollama": {
        "label": "Ollama on your own laptop (open source, no key, works offline)",
        "base": "http://localhost:11434/v1",
        "key": None,
        "signup": "https://ollama.com/download",
        "prefer": ["qwen2.5-coder:7b", "qwen2.5-coder", "llama3.1:8b"],
        "match": ["coder", "llama", "qwen"],
    },
}

_state = {"provider": None, "model": None, "key": None, "base": None}
REPO: Path | None = None          # the project folder; set by setup_repo()
PATCHES: Path | None = None       # patch files kept outside the project
_pending: dict[str, str] = {}      # proposed edits waiting for apply()
_pending_flags: list[str] = []

# ----------------------------------------------------------------------------
# Small output helpers (Colab and Jupyter show ANSI colours)
# ----------------------------------------------------------------------------
GREEN, RED, YELLOW, BLUE, BOLD, END = "\033[32m", "\033[31m", "\033[33m", "\033[34m", "\033[1m", "\033[0m"


def _say(msg: str, colour: str = "") -> None:
    print(f"{colour}{msg}{END}" if colour else msg)


def _md(text: str) -> None:
    """Show the model's answer as formatted Markdown when possible."""
    try:
        from IPython.display import Markdown, display
        display(Markdown(text))
    except Exception:  # plain Python: just print
        print(text)


# ----------------------------------------------------------------------------
# Project setup (called by the hidden setup cell)
# ----------------------------------------------------------------------------
def _git(*args: str, check: bool = True) -> str:
    out = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    if check and out.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{out.stdout}{out.stderr}")
    return out.stdout


def setup_repo(zip_b64: str, folder: str, branch: str, fresh: bool = False) -> Path:
    """Unpack the session's starter project into ./<folder> and make it a git repo.
    Any *.patch files are moved out of the project into ./_patches."""
    global REPO, PATCHES
    target = Path(folder).resolve()
    if target.exists() and not fresh:
        REPO, PATCHES = target, target.parent / "_patches"
        os.chdir(REPO)
        _say(f"Project folder already exists, keeping your work: {REPO}", YELLOW)
        _say("(To start again from scratch, set FRESH_START = True in the setup cell and run it again.)")
        return REPO
    if target.exists():
        import shutil
        shutil.rmtree(target)
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(zip_b64))) as z:
        root = z.namelist()[0].split("/")[0]
        z.extractall(target.parent / "_unpack_tmp")
    (target.parent / "_unpack_tmp" / root).rename(target)
    (target.parent / "_unpack_tmp").rmdir()
    REPO = target
    PATCHES = target.parent / "_patches"
    PATCHES.mkdir(exist_ok=True)
    for patch in REPO.glob("*.patch"):
        patch.replace(PATCHES / patch.name)
    os.chdir(REPO)
    _git("init", "-q")
    _git("checkout", "-q", "-b", branch)
    _git("config", "user.name", "Student")
    _git("config", "user.email", "student@example.com")
    _git("add", "-A")
    _git("commit", "-q", "-m", f"Starting point: {branch}")
    _git("tag", "start")
    _say(f"Project ready in {REPO} (git branch: {branch})", GREEN)
    return REPO


def add_branch_from_patch(patch_file: str, branch: str, message: str) -> None:
    """Create `branch` = current branch + a patch file kept outside the project."""
    current = _git("rev-parse", "--abbrev-ref", "HEAD").strip()
    _git("checkout", "-q", "-b", branch)
    _git("apply", str(PATCHES / patch_file))
    _git("add", "-A")
    _git("commit", "-q", "-m", message)
    _git("checkout", "-q", current)


def unpack_to(zip_b64: str, dest: str) -> Path:
    """Unpack a zip (for example, acceptance checks) to a folder NEXT TO the project."""
    target = (REPO.parent / dest).resolve()
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(zip_b64))) as z:
        z.extractall(REPO.parent)
    return target


# ----------------------------------------------------------------------------
# Connecting to an LLM
# ----------------------------------------------------------------------------
def _get_key(name: str) -> str:
    if os.environ.get(name):
        return os.environ[name]
    try:  # Google Colab: the key icon (Secrets) in the left sidebar
        from google.colab import userdata  # type: ignore
        value = userdata.get(name)
        if value:
            return value
    except Exception:
        pass
    from getpass import getpass
    value = getpass(f"Paste your {name} (it is not shown and not saved): ").strip()
    os.environ[name] = value
    return value


def _http(method: str, url: str, body: dict | None = None, timeout: int = 180) -> dict:
    headers = {"Content-Type": "application/json"}
    if _state["key"]:
        headers["Authorization"] = f"Bearer {_state['key']}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def connect(provider: str = "gemini", model: str | None = None) -> None:
    """Choose a provider, find a working model, and send one test message."""
    if provider not in PROVIDERS:
        raise ValueError(f"Unknown provider {provider!r}. Choose one of: {', '.join(PROVIDERS)}")
    p = PROVIDERS[provider]
    _state.update(provider=provider, base=p["base"], model=None)
    _state["key"] = _get_key(p["key"]) if p["key"] else None
    if p["key"] and not _state["key"]:
        _say(f"No key given. Get a free key at {p['signup']}", RED)
        return
    if model is None:
        try:
            ids = [m["id"].removeprefix("models/") for m in _http("GET", p["base"] + "/models").get("data", [])]
        except Exception as e:  # noqa: BLE001
            _say(f"Could not list models ({_explain(e)}). Trying the default model.", YELLOW)
            ids = []
        if provider == "openrouter":   # only ever pick free models there
            ids = [m for m in ids if m.endswith(":free")]
        model = next((m for m in p["prefer"] if m in ids), None)
        if model is None and ids and provider in ("openrouter", "ollama"):
            # OpenRouter: the list was already filtered to free models. Ollama: local, always free.
            model = next((m for m in ids if any(k in m for k in p["match"])), ids[0])
        if model is None and ids:
            _say("None of the tested free models is offered to this key. Available: " + ", ".join(ids[:15]), YELLOW)
            _say("Ask your instructor, or try another provider. (Advanced: lk.connect(PROVIDER, model='...'))")
            return
        model = model or p["prefer"][0]
    _state["model"] = model
    try:
        reply = chat([{"role": "user", "content": "Reply with exactly: OK"}], max_tokens=20, quiet=True)
    except Exception as e:  # noqa: BLE001
        _say(f"Connection failed: {_explain(e)}", RED)
        _say(f"Check your key (get one at {p['signup']}) or try another provider.")
        return
    _say(f"Connected to {p['label']}", GREEN)
    _say(f"Model: {model}   (test reply: {reply.strip()[:40]!r})")


def _explain(e: Exception) -> str:
    if isinstance(e, urllib.error.HTTPError):
        code = e.code
        hint = {400: "the request was rejected (often a wrong model name)",
                401: "the API key is wrong", 413: "the request is too big for this free tier: send fewer files, or use the gemini provider", 403: "the key is not allowed to use this model",
                404: "model or address not found", 429: "rate limit: too many requests, wait a minute"}.get(code, "")
        try:
            detail = e.read().decode()[:300]
        except Exception:  # noqa: BLE001
            detail = ""
        return f"HTTP {code} {hint} {detail}".strip()
    if isinstance(e, urllib.error.URLError):
        return f"network problem: {e.reason}"
    return str(e)


def chat(messages: list[dict], max_tokens: int = 6000, quiet: bool = False) -> str:
    """Send a chat to the model and return its text. Retries politely on rate limits."""
    if not _state["model"]:
        raise RuntimeError("Not connected yet: run the connect cell first.")
    cap = PROVIDERS[_state["provider"]].get("max_tokens", max_tokens)
    body = {"model": _state["model"], "messages": messages, "temperature": 0.2,
            "max_tokens": min(max_tokens, cap)}
    for attempt in range(4):
        deadline = _state.get("deadline")
        left = (deadline - time.time()) if deadline else 180
        if left <= 0:
            raise RuntimeError("time limit reached")
        try:
            t0 = time.time()
            out = _http("POST", _state["base"] + "/chat/completions", body, timeout=int(max(10, min(180, left))))
            text = out["choices"][0]["message"].get("content") or ""
            if not quiet:
                _say(f"[{_state['model']} answered in {time.time() - t0:.0f}s]", BLUE)
            return text
        except TimeoutError:
            raise RuntimeError("the model took too long to answer") from None
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 3:
                wait = int(e.headers.get("Retry-After") or 0) or 15 * (attempt + 1)
                if deadline and time.time() + wait > deadline:
                    raise RuntimeError("rate limited, and the time limit would pass while waiting") from None
                _say(f"The provider is busy (HTTP {e.code}). Waiting {wait}s, then retrying...", YELLOW)
                time.sleep(min(wait, 60))
                continue
            raise RuntimeError(_explain(e)) from None
    raise RuntimeError("The provider kept refusing. Wait a minute or switch provider.")


# ----------------------------------------------------------------------------
# Giving the model context
# ----------------------------------------------------------------------------
SYSTEM = (
    "You are a careful AI coding assistant helping students on a small Python project "
    "called Hostel Lost & Found. Follow AGENTS.md and docs/SPEC.md exactly. "
    "Be honest: if you are unsure, say so. Keep answers short and concrete."
)


def _read(path: str) -> str:
    p = REPO / path
    return p.read_text() if p.exists() else "(this file does not exist yet)"


def _context(files: list[str], load_agents: bool) -> str:
    names = list(dict.fromkeys((["AGENTS.md"] if load_agents else []) + list(files)))
    parts = [f"### File: {n}\n```\n{_read(n)}\n```" for n in names]
    return "\n\n".join(parts)


def ask(prompt: str, files: list[str] = (), load_agents: bool = False) -> None:
    """Ask a question about some files. Nothing is changed on disk."""
    ctx = _context(list(files), load_agents)
    user = (ctx + "\n\n" if ctx else "") + prompt
    text = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}])
    _md(text)
    _state["last_answer"] = text


# ----------------------------------------------------------------------------
# Proposing and applying edits
# ----------------------------------------------------------------------------
EDIT_RULES = """
How to answer:
1. First, in 2-5 short bullet points, say what you will change and why.
2. Then give the COMPLETE new content of every file you change, in this exact format:

<<<FILE path/from/project/root.py
...the whole file, not just the changed part...
>>>END

Only change files you are allowed to change. Do not change anything else.
"""

_FILE_RE = re.compile(r"<<<FILE\s+(\S+)\s*\n(.*?)\n>>>END", re.S)


def _parse_edits(text: str) -> tuple[str, dict[str, str]]:
    edits = {}
    found = _FILE_RE.findall(text)
    paths = [p.strip() for p, _ in found]
    if len(paths) != len(set(paths)):
        raise RuntimeError("the AI gave the same file twice in one answer; nothing was used. Run the cell again.")
    for path, body in found:
        body = re.sub(r"^```[a-zA-Z]*\n", "", body)
        body = re.sub(r"\n```\s*$", "", body)
        edits[path.strip()] = body.rstrip("\n") + "\n"
    notes = _FILE_RE.sub("", text).strip()
    return notes, edits


def _stdlib(name: str) -> bool:
    return name in getattr(sys, "stdlib_module_names", ()) or name in ("lostfound", "tests", "pytest", "__future__")


def _red_flags(path: str, old: str, new: str, may_edit: list[str]) -> list[str]:
    flags = []
    if path not in may_edit:
        flags.append(f"{path}: this file is NOT in the task's list of files (scope creep)")
    if path.startswith("tests/") and old != "(this file does not exist yet)":
        removed = [ln for ln in old.splitlines() if ln.strip() and ln not in new.splitlines()]
        if removed:
            flags.append(f"{path}: changes or deletes {len(removed)} existing test line(s); "
                         "is a test being weakened?")
    for mod in re.findall(r"^\s*(?:from|import)\s+([a-zA-Z_][\w]*)", new, re.M):
        if not _stdlib(mod):
            flags.append(f"{path}: imports '{mod}', which is not in the standard library (AGENTS.md rule 1)")
    if path.startswith("../") or path.startswith("/"):
        flags.append(f"{path}: points outside the project folder")
    return flags


def _show_diff(path: str, old: str, new: str) -> None:
    old_lines = [] if old == "(this file does not exist yet)" else old.splitlines()
    lines = list(difflib.unified_diff(old_lines, new.splitlines(), f"a/{path}", f"b/{path}", lineterm="", n=2))
    if not lines:
        _say(f"{path}: no change")
        return
    for ln in lines:
        colour = GREEN if ln.startswith("+") else RED if ln.startswith("-") else BLUE if ln.startswith("@@") else ""
        _say(ln, colour)


def propose(task: str, files: list[str], may_edit: list[str]) -> None:
    """Ask the AI to propose edits. Shows the diff and red flags; writes NOTHING until apply()."""
    try:
        _propose(task, files, may_edit)
    except RuntimeError as e:
        _say(f"Problem: {e}", RED)


def _propose(task: str, files: list[str], may_edit: list[str], quiet: bool = False,
             history: list[dict] | None = None) -> dict[str, str]:
    """Ask the AI to propose edits. Shows the diff and red flags; writes NOTHING until apply()."""
    global _pending, _pending_flags
    allowed = "You may change ONLY these files: " + ", ".join(may_edit)
    user = f"{_context(list(files) + list(may_edit), True)}\n\nTASK:\n{task}\n\n{allowed}\n{EDIT_RULES}"
    msgs = [{"role": "system", "content": SYSTEM}] + (history or []) + [{"role": "user", "content": user}]
    text = chat(msgs)
    notes, edits = _parse_edits(text)
    if not edits:
        _say("The AI did not propose any file edits. Its answer:", YELLOW)
        _md(text)
        _pending, _pending_flags = {}, []
        return {}
    flags = []
    if not quiet:
        _say("The AI's plan:", BOLD)
        _md(notes or "(no explanation given)")
        _say("\nProposed changes (green = added, red = removed):", BOLD)
    for path, new in edits.items():
        old = _read(path)
        flags += _red_flags(path, old, new, may_edit)
        if not quiet:
            _show_diff(path, old, new)
    _pending, _pending_flags = edits, flags
    if flags:
        _say("\nRED FLAGS (decide before you apply):", RED + BOLD)
        for f in flags:
            _say("  - " + f, RED)
    if not quiet:
        _say("\nNothing has been written yet. Read the diff, then run apply() to accept or discard() to reject.",
             BOLD)
    return edits


def apply(skip: list[str] = ()) -> None:
    """Write the proposed edits to disk (except any paths listed in `skip`)."""
    global _pending
    if not _pending:
        _say("Nothing to apply. Run propose(...) first.", YELLOW)
        return
    outside = [p for p in _pending if p not in skip and REPO not in (REPO / p).resolve().parents]
    if outside:
        _say(f"Refused the whole proposal: {', '.join(outside)} is outside the project folder. Nothing was written.", RED)
        _pending = {}
        return
    for path, new in _pending.items():
        if path in skip:
            _say(f"Skipped {path}", YELLOW)
            continue
        target = (REPO / path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(new)
        _say(f"Wrote {path}", GREEN)
    _pending = {}


def discard() -> None:
    """Throw away the proposed edits."""
    global _pending
    _pending = {}
    _say("Proposed edits discarded. Nothing was written.", YELLOW)


# ----------------------------------------------------------------------------
# Running things in the project
# ----------------------------------------------------------------------------
def run(cmd: str, show_output: bool = True, timeout: int = 120):
    """Run a shell command in the project folder. 'python' means this notebook's Python.
    With show_output=False it prints nothing and returns (exit_code, output_text)."""
    if cmd.startswith("python "):
        cmd = shlex.quote(sys.executable) + cmd[len("python"):]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    if _state.get("deadline"):
        timeout = int(max(5, min(timeout, _state["deadline"] - time.time())))
    try:
        out = subprocess.run(cmd, shell=True, cwd=REPO, capture_output=True, text=True,
                             timeout=timeout, env=env)
        text, code = out.stdout + out.stderr, out.returncode
    except subprocess.TimeoutExpired:
        text, code = f"Stopped: the command took longer than {timeout}s.", 124
    if show_output:
        print(text.rstrip() or "(no output)")
        _say(f"[exit code {code}{': success' if code == 0 else ''}]", GREEN if code == 0 else RED)
        return None
    return code, text


def show(path: str) -> None:
    """Print a project file with line numbers."""
    for i, line in enumerate(_read(path).splitlines(), 1):
        print(f"{i:4} | {line}")


def diff(ref: str = "", paths: str = "") -> None:
    """Show what changed since the last commit (or since `ref`)."""
    run(f"git --no-pager diff --color=always {ref} -- {paths}".strip())


def commit(message: str) -> None:
    """Save a checkpoint of everything, like git add -A && git commit."""
    _git("add", "-A")
    out = subprocess.run(["git", "commit", "-q", "-m", message], cwd=REPO, capture_output=True, text=True)
    if out.returncode == 0:
        _say(f"Committed: {message}", GREEN)
    else:
        _say("Nothing new to commit.", YELLOW)


def commits_since_start() -> int:
    return int(_git("rev-list", "--count", "HEAD").strip()) - 1


# ----------------------------------------------------------------------------
# The bounded autonomous agent loop: propose -> apply -> run -> observe -> repeat
# ----------------------------------------------------------------------------
def _summary_line(output: str) -> str:
    lines = [ln for ln in output.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else "(no output)"


def agent(task: str, files: list[str], may_edit: list[str], check: str = "python -m pytest -q",
          max_steps: int = 5, time_limit_min: float = 10) -> None:
    """Let the AI work on its own, within limits that this CODE enforces:
    it may only write files in `may_edit`, it stops after `max_steps` turns or
    `time_limit_min` minutes, and it stops as soon as `check` passes."""
    start = time.time()
    _state["deadline"] = start + time_limit_min * 60
    history: list[dict] = []
    _say(f"Agent started. Limits: {max_steps} steps, {time_limit_min} minutes, may edit only {may_edit}.", BOLD)
    for step in range(1, max_steps + 1):
        if time.time() - start > time_limit_min * 60:
            _say("Time limit reached. Agent stopped.", YELLOW)
            break
        _say(f"\n--- Step {step}: the AI reads the files and proposes edits", BOLD)
        try:
            edits = _propose(task, files, may_edit, quiet=True, history=history)
        except RuntimeError as e:
            _say(f"Stopped: {e}", RED)
            break
        if not edits:
            break
        blocked = [p for p in edits if p not in may_edit]
        for p in blocked:
            _say(f"BLOCKED by the harness: it tried to edit {p}, which is not allowed.", RED)
        for p in edits:
            if p in may_edit and any(p in f and "existing test" in f for f in _pending_flags):
                blocked.append(p)
                _say(f"BLOCKED by the harness: it tried to change existing lines in the test file {p}.", RED)
        apply(skip=blocked)
        code, output = run(check, show_output=False)
        _say(f"Ran: {check}  ->  {_summary_line(output)}", GREEN if code == 0 else RED)
        if code == 0:
            _say("The check passes. Agent stopped.", GREEN)
            break
        history += [
            {"role": "assistant", "content": f"(I edited: {', '.join(edits)})"},
            {"role": "user", "content": "The check still fails. Output (last part):\n```\n"
                                         + output[-3000:] + "\n```\nFix the cause. Do not weaken tests."},
        ]
    else:
        _say("Step limit reached. Agent stopped.", YELLOW)
    _state["deadline"] = None
    _say(f"\nAgent finished after {time.time() - start:.0f}s. Files changed since the last commit:", BOLD)
    run("git status --short")
    _say("Now YOU inspect: diff(), run('python -m pytest -q'), and read every new test.", BOLD)
