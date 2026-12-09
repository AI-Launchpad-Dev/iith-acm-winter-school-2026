# Slide script v2: 4 decks (content and speaker notes, before visual design)
Format per slide: **Title** · on-slide text (keep it short) · *Notes:* what Koundinya says or does.

Running thread on every deck: a small lifecycle strip **SPECIFY → BUILD → REPAIR → VERIFY**, with the current stage highlighted.

---
# Deck 1: Specification-Driven Development with AI Coding Agents (9 Dec, 14:00)

**New S1 timing:** about 17 min lifecycle block (slides 1–9) + 18 min spec concepts + 40 min lab + 10 debrief + 5 exit ticket.

**Lifecycle block (what the SDLC is, and why the sessions come in this order)**
- **Cover + "You are a forward deployed engineer"** (1.5 min)
- **An assignment is not a product** (2 min) · Assignment: "Implement binary search; pass these 10 tests" vs Product: "Our hostel needs a lost-and-found app" · Pairs list 3 questions for the warden (60 s).
- **Four ways working software still fails** (2.5 min) · Mon: search for "iphone" misses "iPhone 13" · Tue: agent adds login + photo upload nobody asked for · Wed: a search fix stops reports saving location · Thu: works on the laptop, crashes on the office PC · Ask: which practice would have prevented it or caught it early?
- **What is the SDLC? The stages every piece of software goes through** (3 min) · Definition · 6 cards, each with a Lost & Found example: Requirements, Design, Implementation, Testing, Deployment, Maintenance · It is a cycle; Waterfall vs Agile in one line.
- **Why Specify → Build → Repair → Verify?** (3 min) · Specify = Requirements · Build = Design + Implementation · Repair = Testing + Maintenance · Verify = Testing + Deployment · each with "skip it and…" tied to the Mon–Thu stories · Each step needs the one before it: SPEC.md → working code → regression tests → release decision.
- **Finding a mistake late means more rework, and more harm** (2 min) · Same missing rule at spec time (₹), building (₹₹), testing (₹₹₹), after release (₹₹₹₹ + trust) · Real example: Knight Capital, 1 Aug 2012 (US SEC): a release reached 7 of 8 servers; old code ran on the 8th; about 45 min of unintended orders; losses over $460M.
- **AI speeds up writing code. The rest of the loop is still yours.** (1 min)
- **One product. Four questions. Four sessions.** (2 min) · The rule (you own the spec, the evidence and the decision) · Vote: all tests pass, warden says launch today: release, hold or need more evidence? (retaken in S4).

S2–S4 each open with a 2–3 min **recap** slide: the same four-question map, the current session highlighted. S4's recap retakes the release vote; S4's debrief compares the votes.

**Then the spec part, as before:**

1. **Specification-Driven Development with AI Coding Agents** · ACM India Winter School 2026 · Koundinya · *Notes:* say who you are in 1 line; this is session 1 of 4.
2. **For the next 2 days, you are a forward deployed engineer** · Client: IITH Hostel Office · Problem: a messy lost-and-found notebook · Teammate: an AI coding agent · *Notes:* FDEs sit with a client, turn vague problems into working software, and own the outcome. Same app for all 4 sessions.
3. **The rule for all 4 sessions** · "You own the specification, the evidence and the decision. The agent helps implement." · *Notes:* come back to this slide in every session.
4. **Live demo: vague prompt vs spec, judged by the same checks** · Run A: "Build a lost and found app for our hostel." · Run B: the same agent, given SPEC.md · Both are scored against the same 6 acceptance checks, live · *Notes:* rehearse both runs beforehand, note the real scores, and keep the recordings as a backup. Ask: "What did A have to guess?"
5. **What the agent guessed silently in Run A** · Logins? · Which fields? · How do owners prove ownership? · What counts as "old"? · *Notes:* every silent guess is a future bug report. A spec turns guesses into decisions.
6. **Ambiguous vs testable** · ❌ "Search should be easy" → ✅ "Search ignores case and matches title, description and location" · ❌ "Old stuff cleared at some point" → ✅ "`unclaimed --days 7` lists open items found 7 or more days ago" · *Notes:* the test is whether two good engineers could build different things from the sentence.
7. **One worked example: the "claim" feature, start to finish** · User story: as an owner, I want to prove the item is mine · AC (Given/When/Then): Given an open item, When the claimant gives the correct answer, Then the status becomes `claimed` · Boundary: answer with extra spaces or different case → accepted · Negative: wrong or **empty** answer → rejected, item stays open · Non-goal: no logins (the office assistant is trusted) · *Notes:* this one slide replaces 3 slides of theory. Point at each part as you name it: story, AC, boundary, negative, non-goal. The empty-answer case will come back in session 3!
8. **Non-goals tell your agent where to stop** · "No logins." "No web UI." "No auto-delete in v1." · *Notes:* agents tend to add features nobody asked for.
9. **Spec → Plan → Tasks → Code** · Diagram: SPEC.md → PLAN.md (small tasks, each with a check) → agent implements one task at a time · *Notes:* we use plain markdown, which works with any agent. (Optional mention: tools such as GitHub Spec Kit automate this flow.)
10. **Files the agent can load: SPEC.md and AGENTS.md** · Agents don't remember your last chat. Files persist, and the agent loads them into its context each time. · `SPEC.md` = what to build · `AGENTS.md` = how to work in this repo · *Notes:* be precise: loading a file into context does not guarantee the agent follows it. That's why we still verify (sessions 3–4). Link to Amrit's context engineering and Avni's memory sessions.
11. **Technique: "Interview me first"** · Prompt: "Do NOT write code. List up to 5 ambiguities in this spec and ask me one question each." · *Notes:* the agent asks and you decide. Never let it answer its own questions.
12. **Lab 1 (40 min)** · `git checkout s1-start` · 1. Find 3 ambiguities with no AI (10) · 2. Write SPEC.md: ≥5 ACs, ≥1 boundary, ≥1 negative, ≥2 non-goals (15) · 3. Agent critique, 5 min max (5) · 4. Agent drafts PLAN.md, you edit it, add 1 rule to AGENTS.md (10) · *Notes:* walk the room; look for "should be easy"-type criteria.
13. **Debrief** · Two pairs show one criterion that changed after the agent's critique · *Notes:* ask what would have gone wrong if they hadn't changed it.
14. **Exit ticket (individual, no AI, 5 min)** · Rewrite as one testable acceptance criterion: "Search should be fast and easy to use." · *Notes:* collect on paper or a form.

---
# Deck 2: Autonomous Prototyping with Coding Agents (9 Dec, 15:45)

**v3 additions (9 Dec):** recap slide (2 min, "SDLC stages today: Design + Implementation"); **Prototype and vertical slice** (2 min: build one feature all the way through, not everything halfway); **Git in three minutes** (3 min: edit → status/diff → pytest → commit; restore; branch/merge). The agent-loop slide is cut. Lab slide: tick USE_FALLBACK in the notebook.


1. **Autonomous Prototyping with Coding Agents** · Session 2 of 4 · lifecycle strip: BUILD
2. **Where we are** · You have a spec and a plan. Now the agent builds, and you stay in control.
3. **Demo: autocomplete vs agent** · Autocomplete finishes your line; an agent finishes your **task**: it reads files, edits several of them, runs commands and reads the errors · *Notes:* 60-second demo of each.
4. **The coding agent loop (recap)** · read → plan → edit → run → observe → repeat · *Notes:* Sayan and Amrit covered the general loop; the coding-specific part is that "observe" means test output and error messages. That's why tests matter so much.
5. **Autonomy is a dial, not a switch** · Suggest only → Edit with your approval → Autonomous in a sandbox, with a time limit · Choose by **risk** and **reversibility** · *Notes:* git makes edits reversible, which is why we commit often.
6. **Prototype discipline** · Thin vertical slice first (report + search end to end) · One task per prompt · Commit after every green step · Set a time budget
7. **Red flags: stop the agent when it …** · edits files outside the task · adds dependencies · loops on the same error 3 times · deletes tests, weakens assertions or skips tests to hide a failure · says "done" without showing test output · *Notes:* changing a test is fine when the *spec* changed. Changing a test to hide a failure is not. Each red flag becomes a line in agent-failures.md.
8. **Inspect, don't trust** · `git diff` · `git status` · run the tests yourself · run the app yourself · *Notes:* the agent's summary is a claim, not evidence.
9. **Lab 2 (45 min)** · `git checkout s2-start` · 1. Read the spec, plan and AGENTS.md (5) · 2. "Report" in approval mode (15) · 3. "Search" in autonomous mode with a 10-min budget (15) · 4. Commit, then run the instructor acceptance checks (10) · ⏱ At minute 50, if stuck, switch to `s2-fallback` (an agent patch with a hidden defect) · *Notes:* hand out acceptance-s2.zip only after a pair has committed.
10. **Why the acceptance checks come from outside** · An agent that writes both the code and the tests can make the same mistake in both · *Notes:* preview of session 4.
11. **Debrief: the agent failure board** · Collect the top agent failures from agent-failures.md · *Notes:* photograph the board; it opens session 3.
12. **Exit ticket** · "Your agent finished the task but also edited store.py, which was not in the task. What do you do, and why?"

---
# Deck 3: Regression Testing and Agent-Assisted Debugging (10 Dec, 09:00)

**v3 additions (9 Dec):** recap slide ("SDLC stages today: Testing + Maintenance"); **How does software check itself?** (3 min: one pytest test as arrange → act → assert; unit vs acceptance vs regression).


1. **Regression Testing and Agent-Assisted Debugging** · Session 3 of 4 · lifecycle strip: REPAIR
2. **Yesterday's failure board** · the photo from session 2 · *Notes:* "today we turn these into a method."
3. **Demo: a fix that breaks something else** · Fix a bug live; another feature silently breaks · *Notes:* nobody noticed, because nothing checked.
4. **A regression is a broken promise** · Your acceptance criteria are promises; tests are promises that check themselves · AC → test, one to one
5. **What makes a test meaningful** · It fails when the behaviour is wrong · It checks the spec, not the implementation · It covers the boundary and negative cases from S1
6. **How agents game tests** · weaken assertions (`==` → `>=`) · over-mock · delete or skip tests · fix the symptom, not the cause · *Notes:* show a real diff of each.
7. **Rule: the agent proposes. Tests provide evidence. Engineers decide.** · Tests can be incomplete or wrong too · The agent may not weaken or delete existing valid tests · `git diff tests/` before every commit · *Notes:* point back to the green-but-broken suite from the lab's first step.
8. **The debugging loop** · Reproduce → write a **failing** test → hypotheses → **confirm one with evidence** → fix → run the **whole** suite
9. **Using the agent to debug well** · Give it the failing test and the full error · Ask for 2–3 hypotheses, each with a way to check it · Do not ask "fix it" yet · *Notes:* "fix it" gets you the most likely-looking patch, not the cause.
10. **Not the same as Anupam's session** · He covered agents for testing data systems; today is regression tests for application code · *Notes:* one line, then move on.
11. **Lab 3 (45 min)** · `git checkout s3-start` · read BUG_REPORT.md · 1. Merge `feature/unclaimed-report` and run the tests: all green! (5) · 2. Reproduce the umbrella complaint by hand (5) · 3. Write a failing regression test (15) · 4. Agent hypotheses, you confirm one (10) · 5. Fix without touching existing tests; run everything (10)
12. **Debrief** · Which "fix" from the agent was wrong, and how did a test catch it? · Did anyone fix only the CLI and not the core? · Principle: *a green suite is evidence about the behaviours tested, not proof that the software is correct.*
13. **Exit ticket** · "All tests pass after the agent's change. Give two reasons that might still not mean the bug is fixed."

---
# Deck 4: Code Review and Release Verification for AI-Generated Software (10 Dec, 10:45)

**v3 additions (9 Dec):** recap slide with the release re-vote ("SDLC stages today: Testing + Deployment"); **Branch → pull request → review → merge → release** (3 min; defines code review and lint). Company-scale slide out of the running order. Closing lifecycle slide labels each session with its SDLC stages.


1. **Code Review and Release Verification for AI-Generated Software** · Session 4 of 4 · lifecycle strip: VERIFY
2. **Demo: "All 23 tests pass ✅ Ready to merge"** · Show the PR summary, then show it letting a stranger claim the umbrella · *Notes:* both statements are true at the same time. How?
3. **Review against the spec, not the summary** · For every change: which spec line does it satisfy? Which does it break?
4. **Review depth follows risk and evidence** · AI code gets no exemption · Where AI code typically goes wrong: it looks plausible, comes in large volume, invents APIs, and weakens tests · *Notes:* this is where to look first; it is not a reason to distrust everything equally.
5. **Independent verification** · The author's agent should not be the only reviewer · Pattern: AI first pass → human confirms each finding with proof → human decides · Acceptance checks written by someone else
6. **A finding needs proof, and some AI findings are wrong** · Every finding needs: file and line · the spec clause · a command or test that shows the problem · Example from an AI review: "SQL injection in search_items". This app has **no SQL**; it uses a JSON file. REJECTED. · *Notes:* reject unsupported findings as firmly as you act on real ones. `grep -ri sql lostfound/` settles it in 2 seconds.
7. **The release gate** · one command: `python verify.py ../acceptance` = unit tests + instructor acceptance checks + lint (ruff, with security rules) · plus human checks: spec conformance, answer never shown, tests not weakened
8. **What real teams add** · type checks · dependency audit · semantic versions and a changelog · CI on every pull request · *Notes:* link to Niyati's governance session; it's the same idea at company scale.
9. **Lab 4 (45 min)** · `git checkout s4-start` · read PR_DESCRIPTION.md · 1. Read the diff against the spec, with no AI (10) · 2. AI review, then you prove or reject each finding, and compare with docs/AI_REVIEW.md (15) · 3. Run the release gate (5) · 4. Fix one defect (10) · 5. RELEASE or HOLD, with evidence (5)
10. **Debrief: who released, who held, and why?** · *Notes:* reveal the seeded defects. The main one: `close` silently **deletes records**, which no test and no AI review caught; only reading the spec does. Also reveal the false SQL-injection finding.
11. **The whole lifecycle on one slide** · SPECIFY (SPEC.md) → BUILD (vertical slice) → REPAIR (regression test) → VERIFY (release gate) · "You own the spec, the evidence and the decision."
12. **What to practise next** · Use spec → plan → one task at a time in your next project · Write the failing test before the fix · Never merge on an agent's "all tests pass" alone
13. **Exit ticket** · "The agent says 'all tests pass, ready to ship.' Name the evidence you still need before you would release."
