# Writing: Documents and Questions Before the User Sees Them

The user answers the questions and approves the requirements without having followed the work, and reads every document in their own language (`language` in `spec.json`). The agents build from the design and the tasks, which are written in English for them and copied into the user's language for the screens.

## Which version counts

| What | The file in its usual place is in | The other version | Steps, in this order |
|---|---|---|---|
| a question (`qa/Q-01.yaml`) | the user's language | none | 1, 4, 2, 6 |
| `brief.md`, `requirements.md` | the user's language | English: `en/brief.md`, `en/requirements.md` | 1, 2, 3, 4, 5, 6 |
| `design.md`, `tasks.md` | English | the user's language: `<language>/design.md`, `<language>/tasks.md` (`ja/design.md`) | 1, 3, 4, 6 |
| `research.md` | the user's language | none | 1, 4, 6 |

The file in its usual place, directly in `.sdd/specs/<name>/` or in its `qa/`, is the one that counts: every role reads and changes that one. Only these steps read and write `en/` and `<language>/`. The screens show the user the version in their language. When the spec's `language` is English there is one version of everything, in its usual place: leave out steps 3 and 5.

The steps are taken whenever a question is written or rewritten, and whenever a document that `review.documents` of `.sdd/settings/wording.yaml` lists (default: all five) is written or changed. Not: `implementation.md`, notes added while implementing, chat replies, reports between agents, and the answer, conclusion, and history of a question.

## Steps

1. **Write it**, a document as its skill says and a question as `rules/qa-record.md` says ("Writing a question"): `brief.md` and `requirements.md` in English below `en/`, `design.md` and `tasks.md` in English in their place, a question and `research.md` in the user's language, with the wording step 3 asks for. Write what the user reads as you would hand it to a manager or a senior colleague who knows nothing about this project.
   - State a fact only after you confirmed it in the record: the files, logs, and settings of the repository. Nothing from memory. What is not confirmed is written as not confirmed, never in the form of a fact.
   - Use general terms. A name that only the people or agents doing the work use is replaced by what the thing is.
   - A name shown on a screen, a quote of the user, and a product or code name stay in their own language.
2. **A reader who knows nothing reads it.** Launch a fresh subagent. Its whole prompt is the text of `rules/writing-reader-question.md` for a question, or of `rules/writing-reader-document.md` for `en/brief.md` and `en/requirements.md`, with the paths filled in, and nothing else: no history, no reasons, no summary. One reader reads one question or one document. With `en/requirements.md` it also gets `en/brief.md` and `qa/index.md`. On `VERDICT: PASS`, go on. On `FAIL`, fix every `cannot tell`, every statement it cannot judge, every guessed word, and every `NOT NEEDED` item you agree with: reword or replace before you add, and confirm in the record what you add. After a change to a question, do step 4 again. Then another fresh reader reads it. After `wording.max_reviews` readers (`.sdd/settings/settings.yaml`, default 2), fix what the last one found and go on.
3. **Write it in the user's language**: `brief.md` and `requirements.md` in their place, from `en/`; the copy of `design.md` and of `tasks.md` below `<language>/`, once the reviews its skill asks for have passed. Do not translate sentence by sentence. Read the English, a section at a time, put it aside, and write the same content the way an engineer who works in that language writes to a manager or to colleagues.
   - Everything the English states is there: every fact, number, condition, and limitation. Nothing is added.
   - The form is that of the English: the headings and their order, the numbering, the items of each list with their checkboxes, the rows and columns of each table, and everything `rules/spec-language.md` keeps as it is.
   - Use the word a colleague writes in a work chat or a report: not a casual paraphrase, and not a legal or literary term.
   - For Japanese, follow "Japanese" below.
4. **Vocabulary check** of what is in the user's language, always with the script, never by eye:

   ```
   python <plugin>/scripts/sdd_wording.py .sdd/specs/<name>
   ```

   It searches each document as the user reads it, and takes files instead of the folder, too. For every place it prints, change the text as the message says, unless the pattern matched part of another word or the change would alter the meaning. Run it again until every place it still prints is one you decided to keep. Exit code 2 means that nothing was searched: mend what it names and run it again.
5. **Comparison** of `brief.md` and of `requirements.md` with their English. Launch a fresh subagent whose whole prompt is the text of `rules/writing-compare.md` with the two paths filled in. On `RESULT: SAME`, go on. For every difference, correct the version that is wrong, as the record shows; after a change to the version in the user's language, do step 4 again. Then another fresh subagent compares. After `wording.max_reviews` comparisons, correct what the last one found and go on.
6. **Record** it in `.sdd/specs/<name>/wording-review.yaml`, and commit the record with the versions:

   ```yaml
   requirements.md: { hash: <git hash-object of the file>, en: <git hash-object of en/requirements.md>, readers: 1, comparisons: 1 }
   design.md: { hash: <git hash-object of the file>, ja: <git hash-object of ja/design.md> }
   qa/Q-01.yaml: { hash: ..., readers: 2, kept: ['<the text the script prints>: <why it stays>'] }
   ```

   `kept` has one entry for each place the script still prints in the file or its copy; leave it out when there is none.

A file whose hash differs from the record has not been through the steps. Compare a question right before you tell the user about it, and the documents of a phase right before you mark the phase as generated in `spec.json` and tell the user.

If you cannot launch a subagent, follow "Helpers" in `rules/roles.md`.

## A later change

Change the file that counts as its skill says, then take the changed part through the steps of its row: the same part of the other version is written again, never the whole file.

- A comment of the user on `<language>/design.md` or `<language>/tasks.md` is about the document: change `design.md` or `tasks.md`, then the same part of the copy.
- Recording an answer or a conclusion, ticking a task, and adding an annotation line or a line to `## Implementation Notes` need no new pass, are not copied, and leave the record as it is: its hash stays that of the file as it went through the steps, and the file is not compared again. The screens take the checkboxes of the tasks from `tasks.md`.

## Japanese

Write the way a Japanese engineer writes a 相談 to their manager, or a document for colleagues:

- Japanese order: the topic first, then what happened, then what is asked or what follows. Events are told in the order they happened. Join sentences with the connectives a Japanese writer uses (そのため, ただし, 一方).
- One point per sentence, but not a run of very short sentences: a result and its reason are one sentence (〜ため〜でした). Where the English stacks modifiers on a noun, write two sentences instead of one long modifier before the noun.
- An action is a verb, not nouns joined by の, での, or による: テストを実行するために, not テストの実行には.
- People and the team do things. A thing does not "require", "allow", or "cause": write 〜する必要があります, 〜できます, 〜のため.
- No あなた, no 私たち, no それ or これ standing for a whole clause. Leave the subject out where Japanese leaves it out; name the role where it is needed.
- No 「、」 after a short subject: 画面は変わりません, not 画面は、変わりません.
- Running text is in polite form (です・ます). In a document, list items, table cells, and acceptance criteria are in plain form (常体).
- In a question, the title is the decision as a question (〜するか). In a choice, the name is followed by 「:」, and the labels are コスト and デメリット.

## The vocabulary checks

The script searches for `checks` in `.sdd/settings/wording.yaml`: each entry has a `pattern`, a regular expression as Python's `re` reads it, and a `message`, which says what to write instead. Without `checks` in the file, the list of the template counts (`templates/settings/wording.yaml`). The script leaves out what stands inside code and quotation marks, and reads the file as `rules/settings.md` says ("Where to read").

The user changes the list on the dashboard or on their screen (`rules/dashboard.md`, `rules/view.md`). When the user calls a word unnatural in the chat, add it as `rules/settings.md` says ("Changing one"): write as `pattern` the part of the word that stays the same when it is inflected, and shut out the words that only contain it with a lookbehind or a lookahead.
