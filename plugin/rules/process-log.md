# The Process Log of a Spec

`.kiro/specs/<name>/process-log.md` keeps, one line each, the points where the work on a spec did not go straight. Its lines are the material for improving the process later; the reflector reads them after the reflection (`rules/process-review.md`), and no other step of a spec does. Only the spec manager writes it, at the moment the event reaches it.

## What gets a line

| Event | When the spec manager writes it |
|---|---|
| `NO-GO` | the final validation's `NO-GO` reaches it, before it starts the implementer |
| `STUCK` | before it returns `STUCK` |
| `REJECTED` | a role's report names a review that returned `REJECTED` |
| `USER-CHANGE` | the user asks to change something a role already produced: approved requirements, the design, the tasks, or code |

Nothing else gets a line. What another record already holds is not written again:

- An answer to a question is in `qa/` (`rules/qa-record.md`): no line.
- A blocked task and a debugger's findings are in `tasks.md` (`_Blocked:_`, `## Implementation Notes`), and a fix is in its `fix(...)` commit: the line points to the task or the commit and does not repeat the text.

## The line

```
- <time, ISO 8601 with offset> | <role> | <event> | <skill and step, or -> | <what happened>
```

- `<role>`: the role whose work the event is about (`designer`, `implementer`, `validator`, `spec-manager`).
- `<skill and step>`: the skill and the step that role was following, as its report says (`kiro-impl 3`). Write `-` when the report does not say; do not guess.
- `<what happened>`: one sentence in the spec's language (`rules/spec-language.md`), or a pointer: a task id, a short SHA, a finding's id in the validation report. For `USER-CHANGE`, the user's words, quoted and shortened to one sentence.
- No key, password, or other secret, and no judgement about the cause: the line says what happened.

## Writing it

Create the file with the heading `# Process Log` when the first event comes. Append the line at the end, never change earlier lines, and commit the file by path as `docs(<spec>): process log`, then push.
