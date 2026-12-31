# Starting a Role as a Session

The orchestrator starts the spec manager of each spec, and the spec manager starts every other role for its spec.

A conversation that is an agent of an SDD dashboard does not start a session for a role that is an agent there too: it asks that agent by a comment, as `rules/dashboard.md` says ("Working with the other agents"). This rule is for every other case.

Choose a short name, such as `login-1` for the spec manager of `login` and `login-impl-1` for its implementer, and use a new one for every new session. `.sdd/handoff/` is in the main checkout (`rules/workspace.md`): from a spec's folder, write its absolute path in the prompt and in the commands below.

1. Write the prompt to `.sdd/handoff/<session>.prompt.md` with your means of writing files, not through the shell. Passing it as a file keeps the user's words free of shell quoting. Include:
   - the spec's name, and as the first line where it is worked on: "Work in `<folder>` (branch `spec/<name>`)." (`rules/workspace.md`; a spec manager that starts a new spec sets the folder up itself)
   - what to do, and the reasons or answers from the previous step
   - what the user said, quoted word for word and marked as the user's words
   - "When you finish, write what you return to `.sdd/handoff/<session>.md` as your last action."
2. Start it from the project's top folder, as `rules/products.md` says for your product, with the words "Read .sdd/handoff/<session>.prompt.md and do what it says."
3. Wait for the report with a command run in the background, so that you are notified when it ends:
   ```bash
   for i in $(seq 110); do [ -f .sdd/handoff/<session>.md ] && break; sleep 15; done; <list the sessions>
   ```
   Allow it 30 minutes. `rules/products.md` has the command that lists the sessions. While you wait, answer the user as usual. A spec manager that the user is not talking to waits in the foreground instead, with `seq 36` and a timeout of 10 minutes, again and again until the report is there: ending its turn would look as if it had finished.
4. When it ends, read the report. If there is none, look the session up in the list:
   - `working`: wait again.
   - `blocked`: it needs the user, usually for a permission. Tell the user what it waits for and how to open it (`rules/products.md`). Then wait again. A spec manager that the user is not talking to returns `WAITING` with that instead, and waits for the same session when it is started again.
   - `done`, `failed`, or `stopped`: read its log (`rules/products.md`), then the spec's documents, and start a new session that continues from them. After two such failures in a row, tell the user and stop.

A spec has one spec manager. To start it again means to go on with the session it has: delete its old report, write its prompt file anew, send that session the words of step 2 (`rules/products.md`), and wait as in step 3. Start a new session only when the list no longer has that one, or shows it as failed or stopped.

Run one session at a time for one spec: its roles share the spec's folder. A spec manager that waits for a role changes nothing there (except the spec's settings, `rules/dashboard.md`), so the two do not count as two. Never guess at a result before the report is there.

## When a session cannot be started

For example, it is not signed in, background sessions are turned off, the command was refused, or nobody is there to allow it (a session without a conversation). Do not put a subagent in the session's place, and do not try another way to start it, nor have another session do it. Tell the user the reason and what they can do about it (`rules/products.md`), and stop until they answer; a spec manager that the user is not talking to returns `WAITING` with that instead. Then start the role again.

Only in a product that has no sessions, or when the user, told the reason, says in their own words to go on without them:

- **`designer`, `implementer`, `validator`, `reflector`**: start them as subagents, with the same prompt without the report file.
- **`spec-manager`**: as a subagent it could not call anyone where nested subagents are off. Do its work yourself, following `agents/spec-manager.md`.
- If the type of a role is not registered (roles are loaded when a session starts), use a general subagent and begin the prompt with "Your role is defined in `agents/<role>.md`: read it and follow it as your own instructions."
