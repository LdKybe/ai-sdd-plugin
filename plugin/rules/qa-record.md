# QA Record: Questions to the User in Spec Work

Contents: What goes into the record · Where it lives · The index · Writing a question · A round · Status · Receiving answers · Who writes and who asks · Resuming

Rules for every question put to the user during spec work, at every phase, and for the record that holds those questions. Read it before you write the first question of a phase, and again after a resume.

## What goes into the record

A **judgment question** is one whose answer changes the spec's documents or the implementation: scope, behavior, edge cases, which option to take, what to do when a plan turns out wrong.

- Every judgment question goes into the QA record before the user sees it. A question asked only in the chat is lost to later phases and to other sessions.
- **Facts are not questions.** Look up what the code, configuration, documents, steering, or research can answer.
- **How you work is not a question**: the folder, the branch, git, the order of the steps. Follow the rules, and where they leave it open, decide it yourself and report it. A permission your product needs for a command is asked for as a permission, never as a question of the record.
- **The requirements approval is not a judgment question.** It is asked in the chat (by an agent of a dashboard, on the dashboard: `rules/dashboard.md`, "Asking the user") or given on the user's screen (`rules/view.md`), and recorded in `spec.json`. If the approval comes with a decision about content ("approved, but drop X"), record that decision as a question with its answer.
- Existing behavior the request does not mention is kept without asking (`rules/behavior.md`).

## Where it lives

`.sdd/specs/<name>/qa/`, one record per spec, for all its phases:

| File | Content |
|---|---|
| `interview.yaml` | purpose, findings (facts you looked up, with sources), assumptions |
| `Q-01.yaml`, `Q-02.yaml`, ... | one question each: the question, its choices, the answer, and the conclusion together |
| `index.md` | every question in one line: number, status, the decision (while undecided: what is being decided), what it changed |

Templates: `templates/specs/qa/`. Keep the field names, their order, and the fixed values in English; write the text in the spec's `language`.

- Create `interview.yaml` before the first question.
- If the spec's name is not decided, use the folder of the name you recommend. A record never moves: if the name changes, add a line `QA: .sdd/specs/<old-name>/qa/` to the Project Description in the new spec's `requirements.md`.
- When discovery splits the work into several specs, the interview stays in one folder. Every brief points to it, and later questions go into each spec's own `qa/`, with the interview's path under `findings`.
- Number questions through the whole record. Never renumber, reuse a number, or delete a question file.

## The index

`index.md` is how a decision is found without reading every question. It is made from the question files and never written by hand:

```
python <plugin>/scripts/sdd_qa.py index .sdd/specs/<name>
```

- Run it after every change to a question file (a new question, an answer recorded, a status or a conclusion changed), and commit `index.md` in the same commit as the question files.
- `python <plugin>/scripts/sdd_qa.py check .sdd/specs/<name>` exits 0 only when the index is what the files give. Run it before you tell the user about a round, and before a phase's document is marked generated; a non-zero exit is fixed by running `index`, never by editing `index.md`.
- A record with `interview.yaml` and no question has an index with no rows.

**Reading the record.** Read `interview.yaml` and `index.md`. That is the whole record for ordinary work: every decision is a line of the index. Open a question's file only when it is `open` or `answered`, when you are about to change what it decided, or when you need its reasons or choices. Do not read all question files to learn the decisions.

## Writing a question

The user reads a question without having followed the work, and answers from that one file alone. Write it the way you would write a question to a manager or a senior colleague who knows nothing about this project: not what is being built, not the current stage, and none of the names used in the work. That reader has little time: a question that is long is not read.

A question has four parts, each said once:

- `title`: the decision you ask for, in a few words, without listing the choices.
- `background`: what is being built, the current stage, the problem that occurred, the cause of the problem, why that cause arose, and what the problem affects. This says what it covers, not its outline: it is plain prose in short paragraphs, without headings or labels, in this order: what is being built and how far it is, the problem, its cause. An item takes a clause when a clause says it.
- `choices`: 2 to 4. The `text` of each is its name, what the user gets in one sentence, in terms of what they will see, `Cost:` with the time or money as a number (an estimate is marked as an estimate), and `Downside:` with what is given up in one sentence; the two labels are in the user's language. Leave `Cost:` out of every choice when the costs are too close or too small to change the decision. Nothing in it says again what its name or another sentence of it says. `select` is `single` when the choices exclude each other, otherwise `multiple`.
- `recommendation`: the letter(s) and the reason, without restating the choice. Every question has one.

Write what the user needs in order to decide, not what you needed in order to find out:

- Say each thing directly and once.
- Say what a thing is for the user, not its exact name and not its parts. Give an exact name only when the user will look it up or act on it. Leave out file paths, function names, and requirement numbers.
- State a fact; do not say where you found it.
- Do not describe your own work: which files, documents, or tasks change.
- Tell an earlier event only as far as this decision needs it. An earlier decision is one clause, not its story.
- No examples. No sentence that only announces another. Nothing said twice.

When nothing changes with the answer, do not ask.

- An open question (about the user's goal or pain itself) has `select: open` and `choices: []`; `recommendation` holds your current reading of the goal.
- Use block style (`|`) for text that can run over a line, and quote values YAML could misread (dates, `yes`, `no`, text with `: ` or ` #`).

**A question about removing existing behavior** says what the user will no longer be able to do, why it cannot be kept together with the request, and offers keeping it, with its cost.

Before telling the user, take each question through the steps of `rules/writing.md`.

## A round

1. Write every question that can be answered now. One that depends on another open question waits for the next round. Then take each of them through the steps of `rules/writing.md`.
2. Tell the user: the folder, and for each question its number, title, choices, and recommendation. Say that they can answer by number ("Q-04: A"), in their own words, or accept all recommendations at once. In a conversation with the user you may also show the choices as buttons (`rules/products.md`), but not as an agent of a dashboard (`rules/dashboard.md`, "Asking the user"); the file stays the record.
3. Stop. Do not go on with work the answer affects.

**The gate**: while a question of the phase is `open` or `answered`, do not mark the phase's document as generated (a draft may stand), advance `phase` or `approvals`, or mark a task done. `-y` and `--auto` skip the approval prompt, never a question.

## Status

| Value | Meaning |
|---|---|
| `open` | no answer yet |
| `answered` | the user wrote an answer into the file; nobody has accepted it yet |
| `settled` | accepted; `conclusion` is filled in |
| `withdrawn` | no longer needed; `conclusion` holds the reason |

## Receiving answers

Answers come in the chat, through the agent that called you (the user's words, quoted), or in the file (`answer.selected`, `answer.text`).

1. Read the question files. An `open` question with something under `answer` counts as `answered`. Never overwrite an answer the user wrote.
2. Record a chat answer: letters into `answer.selected`, the user's added words into `answer.text`. "As recommended" selects the recommended letters; for an open question, write the accepted reading into `answer.text`.
3. **The user's own words are a decision, with or without a letter.** Read them together with the question, its choices, the recommendation, and what the user said before, and take the reading that fits best; it may be something no choice offers. Leave `answer` as the user gave it. Tell the user in one line how you read it, so that they correct only a wrong reading (then step 6).
4. Ask again only when no reading can be found even so, or when a wrong one could not be undone. Then move the answer to `history`, empty `answer`, set `open`, and say what was unclear.
5. Otherwise set `settled` and write `conclusion`: one sentence that states the decision and can be understood alone, never only a letter. It is the line of the index, so it says what was decided, not what was asked. When the decision changed a document, write where into `affects` (`requirements 2.1`, `design: Data model`).
6. A changed answer: move the old one to `history`, record the new one, rewrite `conclusion`, and check every question and document that rested on the old one.
7. A question that lost its premise: set `withdrawn` with the reason, or ask a new one under a new number and note the relation in both: the old one gets `changed_by: 'Q-<new>'` and keeps its line in the index, so that nobody goes back to the old decision.

An entry of `history` has `at` (the time), `selected`, `text`, and `note` (why it no longer counts), the newest last. Copy `text` whole: when a question is asked again, the screen shows the user what they wrote from there.

Only the user's own words are an answer. Another agent's summary or opinion is not.

## Who writes and who asks

- **A conversation with the user** writes the questions and asks them.
- **`designer`** writes the questions of its own work, takes them through the steps of `rules/writing.md`, and returns their numbers to its caller.
- **`implementer`, `validator`, `reflector`** and every reviewer, debugger, or research subagent do not write to the record. They return the point under `QUESTION:` with the facts and a recommendation.
- **`spec-manager`** writes the questions other roles raise, reads and records the answers, and reports how it read those given in the user's own words. When the user talks to it directly, it asks them itself.
- **The orchestrator** shows the open questions to the user and passes the answers on word for word, without a remark on whether they decide it.

## Resuming

Read `interview.yaml` and `index.md`, and the unsettled questions in full ("Reading the record"). Do not ask a `settled` question again. A record written before there was an index has none: make it with `sdd_qa.py index` and commit it.
