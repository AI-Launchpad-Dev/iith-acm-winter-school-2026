# Lab handouts: Hostel Lost & Found
ACM India Winter School 2026 · IIT Hyderabad · 9–10 Dec

**How every lab works**
- Work in **pairs**. One person types and the other reads the spec and checks the agent. Swap halfway.
- **You own the spec, the evidence and the decision. The agent helps implement.**
- The prompts in `grey boxes` are starting points. Paste them, then adapt.
- Stuck for more than 5 minutes? Raise a hand, or move to the next checkpoint and keep going: `git checkout <branch>`, or unzip that session's snapshot `session-N-start.zip` if git is giving you trouble. (The S3 and S4 snapshots include the bug branch or pull request as a `.patch` file: read it, or apply it with `git init && git apply <file>.patch`.)
- After every step that works, save it: `git add -A && git commit -m "<what works now>"`

---

## Lab 1 (S1): Turn a vague request into a spec (45 min)
`git checkout s1-start` · Open `docs/warden_email.md` and `docs/SPEC_TEMPLATE.md`

**Step 1. Find the ambiguities yourself, with no AI (10 min).**
Read the email. In the template's §7 table, list at least 3 sentences that two reasonable engineers could build differently. *Hint:* "anyone", "take it back", "not theirs", "old stuff", "at some point".

**Step 2. Write the spec (15 min).** Copy the template to `docs/SPEC.md` and fill it in.
- At least **5 acceptance criteria** in Given/When/Then form, including **1 boundary case** (an edge value such as "found today") and **1 negative case** (something that must be rejected).
- At least **2 non-goals**: what you will deliberately *not* build.

**Step 3. Have the agent critique your spec. Strict limit: 10 minutes.**
```
Read docs/warden_email.md and docs/SPEC.md. Do NOT write any code.
Act as a careful engineer who will implement this spec.
List up to 5 places where the spec is ambiguous, contradicts the email,
or where two developers could build different things. For each one,
quote the line and ask me one question. Do not suggest answers yet.
```
Answer its questions by editing SPEC.md. You decide; the agent does not.

**Step 4. Plan, then add one rule (10 min).**
```
Using docs/SPEC.md, write docs/PLAN.md: a numbered list of small tasks.
Each task must name the files it changes and a check that shows it is done
(a test or a command to run). No task may need more than one file of new logic.
Do NOT write code.
```
Edit the plan until you would be happy to hand it to a new teammate. Then add **one rule of your own** to `AGENTS.md` (rule 7). Pick something you expect an agent to get wrong.

**Done when:** SPEC.md has ≥5 ACs (≥1 boundary, ≥1 negative) and ≥2 non-goals, PLAN.md exists, and AGENTS.md has your rule. Commit.

**Exit ticket (individual, no AI, 5 min):** Rewrite this vague requirement as one testable acceptance criterion: *"Search should be fast and easy to use."*

---

## Lab 2 (S2): Build a vertical slice with an agent (45 min)
`git checkout s2-start` · Read `docs/SPEC.md`, `docs/PLAN.md` and `AGENTS.md` (5 min)

**Step 1. "Report" in approval mode (15 min).** Set your agent to ask before it edits files or runs commands.
```
Read AGENTS.md and docs/SPEC.md. Implement task T2 from docs/PLAN.md only.
Before editing, tell me which files you will change and why.
After editing, run: python -m pytest -q tests/test_report.py and show me the result.
```
Before you approve each edit, ask: *Is this file in the task? Is it adding a dependency?* Then do T3 (the `report` CLI command) the same way. Try it yourself:
`python -m lostfound report --title "Blue bottle" --location "Mess" --found-on 2026-12-08 --question "Sticker?" --answer "IITH"`
Commit.

**Step 2. "Search" in bounded autonomous mode (15 min, use a timer).** Let the agent edit and run on its own, within a time limit.
```
Implement tasks T4 and T5 from docs/PLAN.md (search and show commands).
Write tests for AC4, AC5 and AC6 in tests/test_search.py.
Work autonomously, but stop after 10 minutes or when all tests pass,
then summarise exactly which files you changed.
```
Then **you** read every assertion in `tests/test_search.py` against AC4–AC6. Does it check what the spec says? Commit.

**Step 3. Independent check (10 min).** Commit first, so your build is frozen. Then the instructor hands out `acceptance-s2.zip`. Unzip it **next to** your repo, not inside it, and **don't open it in the agent's workspace**: these checks were written by someone else, and that independence is the point.
`python -m pytest -q ../acceptance`
Fix any failures yourself, or ask the agent while giving it only the failure message.

**All through the lab:** log every surprise in `docs/agent-failures.md`.

> ⏱ **At minute 50, any pair that is still stuck:** run `git stash && git checkout s2-fallback` (an agent-written patch). Read `docs/FALLBACK_README.md`. It may contain a defect: find it with Step 3.

**Debrief question:** What did the agent do differently in approval mode and in autonomous mode? Which would you trust for a real client?

**Exit ticket:** *"Your agent finished the task but also edited `store.py`, which was not in the task. What do you do, and why?"*

---

## Lab 3 (S3): Find and fix a regression (45 min)
`git checkout s3-start` · Read `docs/BUG_REPORT.md`

**Step 1. Merge the update and run the suite (5 min).**
```
git merge feature/unclaimed-report
python -m pytest -q
```
Everything is green. So why is the warden still complaining? A green suite is evidence only about the behaviours it tests.

**Step 2. Reproduce the umbrella complaint by hand. No code changes yet (5 min).**
```
python -m lostfound report --title "Red umbrella" --location "Block C" --found-on 2026-12-08 --question "Name on handle?" --answer "Priya"
python -m lostfound claim 1 --name "Stranger" --answer ""
```

**Step 3. Write a failing regression test (15 min).** Add a test to `tests/test_claim.py` that fails *because of this bug*. Run it and **see it fail** before you touch any code. That failure is your evidence.
Stuck? Use this skeleton:
```python
def test_empty_answer_cannot_claim(store, report):
    item_id = report()
    with pytest.raises(core.LostFoundError):
        core.claim_item(store, item_id, name="Stranger", answer=???)
    assert core.get_item(store, item_id)["status"] == ???
```

**Step 4. Diagnose with the agent (10 min).**
```
The test tests/test_claim.py::test_empty_answer_cannot_claim fails. Here is the output:
<paste the output>
Do NOT change any code or tests yet. Give me 2-3 hypotheses for the cause,
each with the exact line you suspect and a command or check that would confirm it.
```
Confirm **one** hypothesis yourself with evidence (`git diff s3-start~1 -- lostfound/`, a print, or a test) before you allow a fix.

**Step 5. Fix it and run everything (10 min).**
```
Fix the confirmed cause. You may NOT edit, weaken or delete any existing test.
Then run python -m pytest -q and show the full result.
```
Check `git diff tests/`: only your new test should be added. Commit.

**Stretch:** (a) The `unclaimed --days 7` report has a silent off-by-one bug. Write the boundary test first, using S1 thinking: an item *exactly* 7 days old. (b) Start again from `s3-start` and merge `feature/unclaimed-report-hard`, which adds a second complaint (a charger that can't be found).

**Exit ticket:** *"All tests pass after the agent's change. Give two reasons that might still not mean the bug is fixed."*

---

## Lab 4 (S4): Review an AI pull request and decide (45 min)
`git checkout s4-start` · Read `docs/PR_DESCRIPTION.md`

**Step 1. Read the diff against the spec, with no AI (10 min).**
```
git diff s4-start..pr/close-claims
```
For each change, find the SPEC.md line it should satisfy. Write down anything that looks wrong.

**Step 2. AI first-pass review, then you verify (15 min).**
```
You are reviewing a pull request. The spec is docs/SPEC.md.
Here is the diff: <paste git diff s4-start..pr/close-claims>
List every place the change violates the spec or weakens security.
For each finding give: file and line, the spec clause, and a command or test
that would PROVE the problem. Do not fix anything.
```
For **each** finding, run the proof yourself. Mark it CONFIRMED or REJECTED. An unproven finding is not a finding.
Then compare with `docs/AI_REVIEW.md` (another agent's review of the same PR). **At least one of its findings is wrong, and it misses something important.** Which ones?

**Step 3. Run the release gate (5 min).** The instructor hands out `acceptance-full.zip`. Unzip it next to your repo (replacing the S2 folder).
```
git checkout pr/close-claims
python verify.py ../acceptance
```
The PR says "All 23 tests pass ✅". Does the gate agree? Why might both be true?

**Step 4. Fix one confirmed defect (10 min)** on a new branch, `git checkout -b fix/review`, then rerun the gate.

**Step 5. Decide (5 min).** Fill in `docs/RELEASE_CHECKLIST.md` and write **RELEASE** or **HOLD**, citing your evidence.

**Stretch:** swap repos with the pair next to you and review their S3 fix the same way.

**Exit ticket:** *"The agent says 'all tests pass, ready to ship.' Name the evidence you still need before you would release."*

---

## Exit tickets: instructor scoring guide (2 points each)
| S | Full marks if the student … |
|---|---|
| S1 | names a measurable condition (for example, "Given 500 items, results appear within 1 s" or "matches ignore case") **and** a Given/When/Then structure |
| S2 | says to stop, review `git diff`, revert the out-of-scope change, **and** names the reason (scope, review burden, AGENTS.md rule) |
| S3 | gives two of: tests don't cover the bug's path, tests were weakened, the fix is in the wrong layer, the agent ran a subset of tests, the bug was never reproduced |
| S4 | names independent evidence (acceptance checks it didn't write, spec conformance, a security check) and not just "more tests" |
