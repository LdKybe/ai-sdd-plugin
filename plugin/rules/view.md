# Answers and Approvals Given on the User's Screen

The user can open the specs in their browser with the skill `view`, and answer and approve there. Starting it is theirs; nothing here depends on whether it runs. An agent of a dashboard skips this rule.

## What the screen writes

It writes into the files of the spec's folder at once and commits nothing:

- **An answer**: `answer` in `qa/Q-<number>.yaml`. The question stays `open` until an agent accepts it (`rules/qa-record.md`, "Receiving answers").
- **The approval of the requirements**: `approvals.requirements.approved: true` in `spec.json`, for a `small` spec also `ready_for_implementation: true`. When `spec.json` says so and that is not committed, the user approved it there: an explicit yes. The spec manager commits it like any approval.

Never write either of them for the user, and never undo one.

## Waiting for it

For the orchestrator, after it has asked for answers or for the approval of requirements and before it ends its turn:

1. Run `python <plugin>/scripts/sdd_view.py wait <the spec's folder>` in the background, with the folder in the spec's own worktree. It ends when no question of the spec is without an answer and no approval is missing.
2. When it ends, go on as if the user had said "continue".
3. When the user answers in the conversation instead, stop the command and go on with what they said.

Run it once per spec that waits. Where the end of a background command does not call you back, leave it out: the user says "continue".
