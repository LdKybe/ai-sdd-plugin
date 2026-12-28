# Wording Review: Documents and Questions Before the User Sees Them

The user reads the spec documents and questions. Before the user is told about one, a fresh subagent that did not write it reads it as natural language, and the writer fixes what it finds. This applies in every language.

## What is reviewed

- the documents in `review.documents` of `.kiro/settings/wording.yaml` (default: `brief.md`, `requirements.md`, `design.md`, `tasks.md`, `research.md`), whenever they were written or changed
- the text of every question that is not settled, together with its review in `qa-review.md`

Not reviewed: `implementation.md`, notes added while implementing, chat replies, and reports between agents.

## Steps

1. **The writer** has the text searched for the `words` in `.kiro/settings/wording.yaml` (for questions also for the words, headings, and lengths of `qa-style.yaml`), always with the script, never by eye:

   ```
   python <plugin>/scripts/sdd_wording.py .kiro/specs/<name>
   ```

   It takes files instead of the folder, too. It lists candidates, not errors, and leaves out what stands inside quotation marks, code, or a phrase under `allow`. Read every candidate in its sentence and decide one by one: replace the word where it has the sense that `why` objects to, and keep it where it is used in its proper sense. Never replace all of them at once, and never reword a correct sentence to shorten the list. Exit code 2 means that nothing was searched: mend what it names and run it again.
2. **A fresh subagent** reads it. Give it the file paths and this file, and nothing else: no history, no reasons, no summary of what the user wants. A reader who knows them reads past what the user will trip on. Several documents can go to one reader.
3. **The writer** fixes every finding without changing the meaning. Do not delete the passage, blur it, or put it in quotation marks instead. After the last fix, run the script of step 1 again: what it still lists must be what you decided to keep.
4. With findings, a second fresh reader reads it again. After `wording.max_reviews` rounds (`.kiro/settings/settings.yaml`, `settings.md`; default 2), fix the last findings and go on without another review.
5. **Record** it in `.kiro/specs/<name>/wording-review.yaml`, and commit it with the document:

   ```yaml
   requirements.md: { hash: <git hash-object of the file>, reviews: 2, by: reader }
   qa/Q-01.yaml: { hash: ..., reviews: 1, by: reader, kept: ['<word or length>: <why it is right here>'] }
   ```

   `kept` has one entry for each word, heading, or length that the script still lists in the file; leave it out when there is none. It shows that every candidate was read.

A document whose hash differs from the record has not been reviewed. Compare right before you mark a phase as generated in `spec.json` and before you tell the user. Recording an answer or a conclusion, ticking a task, and adding an annotation line need no new review.

If you cannot launch a subagent, follow "Helpers" in `roles.md`.

## What the reader looks for

Read it as the user, as ordinary text in its language:

- **Coined words**: a word that is in no dictionary and is no term of the field, used without explanation
- **Translated phrasing**: word order or idioms carried over from another language
- **Unusual sense**: a common word used to mean something else
- **Two readings**: a sentence whose meaning changes with where it is divided or what a word refers to

Leave alone: whether the content is right or complete, the choice of a decision, the document's format (the English headings, labels, and EARS words that `spec-language.md` keeps), and anything that is only a matter of taste. Change no file.

Return for each file `<file>: OK`, or `<file>: FIX` with one item per finding:

- **Quote**: the passage as written
- **Reason**: which of the four, and why
- **Fix**: wording with the same meaning
- **Kind**: `word` (likely to come up again) or `sentence` (only here)

## The list of words

Add each finding of the kind `word`, and each word the user calls unnatural, to `words` in `.kiro/settings/wording.yaml` (create it from the template), with `word`, `instead`, `why`, and `allow`. The next text is then searched for it. The script looks for `word` letter by letter, so write the part that stays the same when the word is inflected, not a description. Say in `why` which sense is meant when the word also has a proper one, and put a phrase that is always right into `allow`.
