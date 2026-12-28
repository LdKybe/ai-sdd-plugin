# QA Review: Questions Before the User Sees Them

Before the user is told about a round of questions, a fresh subagent reads them as the user will, and the writer fixes what it finds. One reader takes the whole round. Only questions written or rewritten in this round are reviewed, not answers or conclusions.

## What to give the reader

Only the paths of this round's question files, of `interview.yaml` in the same folder, of `qa-record.md`, `wording-review.md`, and this file, and of `qa-style.yaml` (`.kiro/settings/rules/`, or the template). No conversation, no research, no reasons.

## What the reader checks

1. The headings, lengths, and words of `qa-style.yaml`: run `python <plugin>/scripts/sdd_wording.py <question files>` and judge each candidate it lists. A word used in its proper sense stays. A length may be exceeded only for something that cannot be shortened, such as a long name.
2. Each question, as a user who has seen neither the code nor the conversation:
   - Does the first line alone say what to decide?
   - Does it ask about one thing only?
   - Is there something the background should leave out: how it was investigated, file paths, function names, requirement numbers, the story of an earlier question?
   - Is there a term the user has not used and the question does not explain?
   - Does each choice say what the user gets and its main cost, in a sentence or two?
   - Can it be answered from this file alone?
3. The wording, by "What the reader looks for" in `wording-review.md`.

It returns, in number order, `Q-NN: OK`, or `Q-NN: FIX` with one line per point: the field, what is wrong, how to fix it, and for wording also the kind. It edits nothing.

## Rounds

Fix the points and have the same set read once more by a fresh reader. After the second review, fix what is left and tell the user, without a third. Record it as `wording-review.md` says.

If you cannot launch a subagent, follow "Helpers" in `roles.md`.
