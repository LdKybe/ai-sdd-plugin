# Starting a Role as a Session

For whoever the user is talking to: the orchestrator, or a spec manager the user opened directly.

A conversation that is an agent of an SDD dashboard does not start a session for a role that is an agent there too: it asks that agent by a comment, as `rules/dashboard.md` says ("Working with the other agents"). This rule is for every other case.

Choose a short name, such as `login-1`, and use a new one for every start.

1. Write the prompt to `.kiro/handoff/<session>.prompt.md` with the Write tool. Passing it as a file keeps the user's words free of shell quoting. Include:
   - the spec's name, and as the first line where it is worked on: "Work in `<folder>` (branch `spec/<name>`)." (`rules/workspace.md`; a spec manager that starts a new spec sets the folder up itself)
   - what to do, and the reasons or answers from the previous step
   - what the user said, quoted word for word and marked as the user's words
   - "When you finish, write what you return to `.kiro/handoff/<session>.md` with the Write tool, as your last action."
2. Start it from the project's top folder:
   ```bash
   claude --agent <role> --bg --name <session> "Read .kiro/handoff/<session>.prompt.md and do what it says."
   ```
   If this environment gives you an MCP tool or a built-in Claude Code tool that starts sessions, use that instead, with the same prompt and the role's file `agents/<role>.md` as its instructions.
3. Wait for the report with a Bash command run in the background, so that you are notified when it ends:
   ```bash
   for i in $(seq 110); do [ -f .kiro/handoff/<session>.md ] && break; sleep 15; done; claude agents --json --all
   ```
   Allow it 30 minutes. While you wait, answer the user as usual.
4. When it ends, read the report. If there is none, look the session up in the list:
   - `working`: wait again.
   - `blocked`: it needs the user, usually for a permission. Tell the user what it waits for and that `claude attach <id>` opens it. Then wait again.
   - `done`, `failed`, or `stopped`: read `claude logs <id>`, then the spec's documents, and start a new session that continues from them. After two such failures in a row, tell the user and stop.

Run one session at a time for one spec: its roles share the spec's folder. Never guess at a result before the report is there.

## When a session cannot be started

For example, not signed in, or background sessions are turned off. Tell the user the reason in one line. For `Workspace not trusted`, add that they can run `claude` once in this folder and accept the prompt to get sessions next time. Then:

- **`sdd:kiro-validator`, `sdd:kiro-reflector`**: start them as subagents, with the same prompt without the report file.
- **`sdd:kiro-spec-manager`**: as a subagent it could not call anyone where nested subagents are off. Do its work yourself, following `agents/kiro-spec-manager.md`.
- If the type of a role is not registered (roles are loaded when a session starts), use `general-purpose` and begin the prompt with "Your role is defined in `agents/<role>.md`: read it and follow it as your own instructions."
