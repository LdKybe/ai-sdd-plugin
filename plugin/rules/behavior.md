# Existing Behavior: Keep What the User Did Not Ask to Remove

A spec is a request to change what exists. Behavior the spec does not mention stays. **Existing behavior** is what a user can see the project do before the spec starts, and every criterion of the current requirements in `.kiro/baseline/`.

## What may remove existing behavior

- **Not mentioned means kept**, in the requirements, the design, the tasks, and the code.
- **Only two grounds remove it**: the user's own words, quoted as written, or a `settled` question in the QA record. They must ask for the removal of *that* behavior. A summary an agent wrote (the brief's scope, the design, a report) is not a ground.
- **Never a ground**, however sound it looks: "it is tied to what the user wants removed", "there is a substitute", "it cannot work in this environment anyway", "the design gets simpler without it".
- Never write such a removal down as an assumption. An instruction to go on without asking does not cover removals.
- A removal that turns out to be needed while designing, planning, or implementing is a question to the user. Until it is settled, the behavior stays.

An internal rework that changes nothing a user can see is not a removal.

## The records

**`## User's Words` in `brief.md`**: what the user wrote about this spec, sentence for sentence, with the date. Later instructions are added. Without a brief, `## Project Description (Input)` of `requirements.md` takes its place.

**`## Behavior Removals` in `requirements.md`**: the user approves this list with the requirements.

```markdown
## Behavior Removals
- D-1: Users can no longer pick a role before starting a conversation (user "drop the idea of roles")
- D-2: The list can no longer be filtered by finished conversations (Q-03)
```

Each item says what the user can no longer do and ends with its ground. With nothing to remove, write `- none`.

**`behavior.md` in the spec's folder**: where each thing went that is gone. Whoever removes or moves something writes the line in the same commit, while they still know why. The left side is a criterion of the current requirements, a test, a file, or a group of lines; the right side is one of these:

```markdown
## Accounts
- login R-4.2 -> 2.3                              (this criterion says the same, or asked for this change)
- tests/list.test.js::filters finished -> D-2     (an item of the removals)
- src/list.js:12-20 -> src/filter.js "applyFilter"  (moved there)
- src/list.js:31 -> internal: unused variable     (no user can see it)
- src/date.js:8-9 -> commit 5d6e7f8               (another change removed it)
```

`internal` is never right for a changed message, default, order, limit, or permission, or for an error that is no longer reported. If no true right side exists, the behavior goes back in, or you ask. Without anything gone, there is no file.

## Checking

Two readings by a fresh subagent that did not write the documents or the code. Give it paths, never your reasons or the answer you expect.

### Before the requirements go to the user

Give it the user's words, the `settled` questions, the draft requirements, `behavior.md` if there is one, the current requirements of each feature that changes, and the source files that implement them. Ask it to return only:
1. for each item of `## Behavior Removals`: `DECIDED`, with the quoted ground, or `INFERRED`
2. for each current criterion the spec replaces: `SAME`, or `WEAKER` with what is lost
3. `UNLISTED`: existing behavior that would be gone if the requirements were followed as written, with file and line

### At the final validation

**First run the old tests.** For each test file the spec changed or deleted, run its version from `baseline_start` against the present code, as `behavior` in the commands of `tech.md` says (`settings.md`; without it, with the project's own test command). Do it in a temporary `git worktree` with the old test files and their helpers checked out, and remove it afterwards. A test that passed at `baseline_start` and fails now is a finding, unless an account explains it: the behavior it made sure of was asked to change (`-> 2.1`, `-> D-1`), or it only relied on the inside (`-> internal: ...`). Say how many ran, how many failed, and which could not run and why.

**Then have a fresh subagent read.** Give it the same sources, the result of the old tests, the approved requirements, and the range `<baseline_start>..HEAD`. Ask it to read every deleted or rewritten line of source and tests in `git diff`, and return only:
1. `GONE`: existing behavior that is gone or weaker and that no item of `## Behavior Removals` covers, with file and line before and after
2. for each existing test that was deleted or rewritten: what the old version made sure of, and whether that still holds, is an approved change, or is gone
3. for each line under `## Accounts`: `TRUE`, or `FALSE` with the reason

Added lines can remove behavior too: an early return, an override, a narrower condition. Tell it to look for these.

### What to do with the result

`INFERRED`, `WEAKER`, `UNLISTED`, `GONE`, and `FALSE` are findings. Change the document or the source so that the behavior stays, or ask the user. Do not argue with the reader or look for a second reader who agrees. While one is left, the requirements are not put up for approval and the validation is `NO-GO`. Corrected items are read again.

## Work git cannot undo

A task that destroys or converts something git does not hold (stored data, for example) gets a task of its own after the others, and the task before it carries `_Behavior check: <what cannot be brought back>_`. That task is reviewed as soon as it is done, with the final-validation reading above, and the destroying task does not start until the review is `APPROVED`. Do the same reading before a deployment that comes before the final validation.
