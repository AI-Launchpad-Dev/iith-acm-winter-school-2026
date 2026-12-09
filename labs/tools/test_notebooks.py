"""Run every lab notebook end to end with a scripted fake model (no network).

The fake returns the reference solution's files, so each lab's happy path is exercised.
Student ✍️ placeholders are filled with reasonable answers.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).parent
REPO = Path(os.environ.get("ACM_INSTRUCTOR_REPO", "/home/user/build/hostel-lost-found"))


def git_show(ref: str, path: str) -> str:
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=REPO, capture_output=True, text=True, check=True).stdout


def block(path: str, content: str) -> str:
    return f"<<<FILE {path}\n{content.rstrip()}\n>>>END\n"


SOL = "solution"
lab3_core = git_show("feature/unclaimed-report", "lostfound/core.py").replace(
    'if given and given != item["answer"]:  # tidy: only compare when an answer was given',
    'if given != item["answer"]:')
lab4_core = git_show("pr/close-claims", "lostfound/core.py").replace(
    'if _normalise(answer) not in item["answer"]:', 'if _normalise(answer) != item["answer"]:')
lab4_test = '''import pytest

from lostfound import core


def test_partial_answer_is_rejected(store, report):
    item_id = report()
    with pytest.raises(core.LostFoundError):
        core.claim_item(store, item_id, name="Stranger", answer="IIT")
'''

CANNED = [
    # (substring in the last user message, reply)
    ("Reply with exactly: OK", "OK"),
    ("write docs/PLAN.md", "- Plan drafted\n" + block("docs/PLAN.md", git_show("s2-start", "docs/PLAN.md"))),
    ("Implement task T2", "- Implement report_item and get_item\n" + block("lostfound/core.py", git_show(SOL, "lostfound/core.py"))),
    ("Implement task T3", "- Add report command\n" + block("lostfound/cli.py", git_show(SOL, "lostfound/cli.py"))),
    ("Implement tasks T4 and T5", "- search\n" + block("lostfound/core.py", git_show(SOL, "lostfound/core.py"))
     + block("lostfound/cli.py", git_show(SOL, "lostfound/cli.py"))
     + block("tests/test_search.py", git_show(SOL, "tests/test_search.py"))),
    ("Fix the confirmed cause", "- Require the answer\n" + block("lostfound/core.py", lab3_core)
     + block("lostfound/cli.py", git_show("s3-start", "lostfound/cli.py"))),
    ("Fix this confirmed defect", "- Exact match\n" + block("lostfound/core.py", lab4_core)
     + block("tests/test_review_fix.py", lab4_test)),
    ("", "1. **Hypothesis** (canned answer from the fake model)"),
]

FAKE = f"""
import labkit as lk
_CANNED = {json.dumps(CANNED)}
def _fake_chat(messages, max_tokens=6000, quiet=False):
    last = messages[-1]["content"]
    for key, reply in _CANNED:
        if key in last:
            return reply
lk.chat = _fake_chat
def _fake_connect(provider="gemini", model=None):
    lk._state["model"] = "fake"
    print("Connected (fake)")
lk.connect = _fake_connect
"""

FILL = {
    "Lab2": [("USE_FALLBACK = False", "USE_FALLBACK = False")],
    "Lab1": [("MY_RULE = \"Replace this text with your rule.\"", "MY_RULE = \"Never print the verification answer.\"")],
    "Lab3": [('answer=???)', 'answer="")'), ('== ???              #', '== "open"              #'),
             ("timedelta(days=???)", "timedelta(days=7)"), ("len(listed) == ???", "len(listed) == 1"),
             ('--answer "?"', '--answer ""')],
}
SPEC_FILLED = git_show("s2-start", "docs/SPEC.md")


def prepare(path: Path) -> nbformat.NotebookNode:
    nb = nbformat.read(path, as_version=4)
    lab = path.name[:4]
    out = []
    for cell in nb.cells:
        if cell.cell_type == "code":
            for a, b in FILL.get(lab, []):
                cell.source = cell.source.replace(a, b)
            if cell.source.startswith("%%writefile docs/SPEC.md"):
                cell.source = "%%writefile docs/SPEC.md\n" + SPEC_FILLED.replace("AC8. *(negative)*", "AC8. (negative)").replace("AC3.", "AC3. (boundary)")
        out.append(cell)
        if cell.cell_type == "code" and "lk.setup_repo" in cell.source:
            out.append(nbformat.v4.new_code_cell(FAKE))
    nb.cells = out
    return nb


def main() -> int:
    failures = 0
    for path in sorted((HERE / "out").glob("Lab*.ipynb")):
        with tempfile.TemporaryDirectory() as tmp:
            nb = prepare(path)
            client = NotebookClient(nb, timeout=300, kernel_name="python3", resources={"metadata": {"path": tmp}},
                                    allow_errors=False)
            try:
                client.execute()
                status = "OK"
            except Exception as e:  # noqa: BLE001
                status = f"FAILED: {str(e)[:1500]}"
                failures += 1
            log = HERE / "test-logs" / (path.stem + ".txt")
            log.parent.mkdir(exist_ok=True)
            with log.open("w") as f:
                for c in nb.cells:
                    if c.cell_type != "code":
                        continue
                    f.write("\n### " + c.source.splitlines()[0][:100] + "\n")
                    for o in c.get("outputs", []):
                        f.write(o.get("text", "") if "text" in o else json.dumps(o.get("data", {}).get("text/plain", o.get("evalue", "")))[:3000])
            print(path.name, status)
    return failures


if __name__ == "__main__":
    sys.exit(main())
