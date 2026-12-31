# Answers, Approvals, and Settings Given on the User's Screen

The user can open the specs in their browser with the skill `view`, and answer, approve, and change settings there. Starting it is theirs; nothing here depends on whether it runs. An agent of a dashboard skips this rule.

## What the screen writes

It writes into the files at once and commits nothing:

- **An answer**: `answer` in `qa/Q-<number>.yaml`. The question stays `open` until an agent accepts it (`rules/qa-record.md`, "Receiving answers").
- **The approval of the requirements**: `approvals.requirements.approved: true` in `spec.json`, for a `small` spec also `ready_for_implementation: true`. When `spec.json` says so and that is not committed, the user approved it there: an explicit yes. The spec manager commits it like any approval.
- **The settings of one spec**: `settings` in its `spec.json` (`rules/settings.md`). The spec manager commits them like an approval. When `settings.lean` does not match `lean_target`, it first follows `rules/lean.md`, "Who decides".
- **The settings of the project**: `.sdd/settings/settings.yaml` in the main checkout. They count at once. When that file holds a change that is not on `origin`, the orchestrator commits it before it starts or continues a spec manager, without asking (without an orchestrator, the spec manager does): make the same change as `rules/settings.md` says, "Changing one", and once it is on `origin`, drop the one in the main checkout and run `git pull --ff-only` there.

Never write any of them for the user, and never undo one.

## Going on after it

Nothing the user does on the screen starts or continues a conversation. The work goes on when the user says so in the conversation, such as "continue": then read the answers and approvals from the files.
