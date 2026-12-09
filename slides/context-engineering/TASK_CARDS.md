# Prompt Repair Challenge: task cards

Print one card per pair, or show them on screen. Each card has a bad prompt and the facts you may use to repair it. Use only these facts; don't invent requirements. Choose what matters: don't paste the whole card.

Steps (10 min): **Diagnose** (2 min): which of the three tests does it fail? **Repair** (3 min): rewrite it with SCOPE, and predict what will improve. **Run both** (3 min): same free model, two fresh chats; compare against your E. **Swap + exit** (2 min): another pair runs the three tests on your rewrite; then answer the exit question.

The three tests: **Two‑people** (could two competent people read it differently?), **New‑colleague** (would a smart teammate with no memory of you have what they need?), **Spot‑the‑wrong‑answer** (could you tell a correct answer from a convincing wrong one?).

SCOPE: **S**ituation · **C**onstraints · **O**bjective · **P**roduct · **E**vidence (facts/examples you supply, and how correctness is checked).

---

## Card A · coding

> Bad prompt: "Write Python code to search lost items."

Facts you may use:
- App: "Hostel Lost & Found", a Python 3 command-line tool. Items are stored in `items.json` as a list of dicts with keys `id` (int), `title`, `description`, `location`, `status` (`"open"` or `"claimed"`), `found_on` (ISO date string).
- The warden wants: search ignores upper/lower case; a word can match title, description or location; claimed items are not shown; newest items first.
- Standard library only. The JSON format must not change.
- Example: query `blue bottle` should find item 12, title "Milton water bottle", description "Blue, steel", location "Library 2nd floor".
- You want: one function `search(items, query)` and a few pytest tests.

## Card B · debugging

> Bad prompt: "My Python program crashes. Fix it."

Facts you may use:
- Command: `python lf.py claim 7 --answer "red sticker"`
- Output:
  ```
  Traceback (most recent call last):
    File "lf.py", line 58, in <module>
      main()
    File "lf.py", line 51, in main
      claim(item_id, args.answer)
    File "lf.py", line 42, in claim
      if answer.strip().lower() == item["answer"].strip().lower():
  KeyError: 'answer'
  ```
- The function:
  ```python
  def claim(item_id, answer):
      items = load()
      item = next(i for i in items if i["id"] == item_id)
      if answer.strip().lower() == item["answer"].strip().lower():
          item["status"] = "claimed"
          save(items)
          print("Claimed")
      else:
          print("Claim rejected")
  ```
- Items reported before last week's update were saved without an `answer` field (the finder's secret question was added later). Item 7 is one of them.
- Expected: the program never crashes; for an item without an answer, print "This item needs the warden to verify the owner".
- You want: the cause explained first, the smallest fix, and one test that fails before the fix and passes after.

## Card C · learning

> Bad prompt: "Teach me dynamic programming."

Facts you may use (about the learner, you):
- 2nd-year CS student. Comfortable with recursion, Big-O, arrays and dictionaries in Python.
- Has seen the word "memoisation" but doesn't know when to use DP.
- Has 20 minutes tonight and a DSA quiz on Friday.
- Learns best from one worked example, then trying a similar problem alone.
- Does not want the answer to the practice problem until they have tried it.
- Wants to check understanding by explaining it back and being corrected.
