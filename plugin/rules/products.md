# How Each Product Does It

The skills, roles, and rules say what to do; this file says how, in the product you run in. In a product that is not listed, use its own means for the same thing, and read the file of a skill or role where it has none.

| | Claude Code | Codex |
|---|---|---|
| Call the skill `<skill>` | the Skill tool with `sdd:<skill>` | read `skills/<skill>/SKILL.md` and follow it; `$ARGUMENTS` in it is what follows the name |
| Tell the user to run it | `/sdd:<skill> <arguments>` | `$sdd:<skill> <arguments>` |
| Launch a subagent | the Agent tool, type `general-purpose` when none is named | `spawn_agent`, without your history |
| Launch the role `<role>` as a subagent | the Agent tool with the type `sdd:<role>` | `spawn_agent`; begin the prompt as `rules/sessions.md` says for a role that is not registered |
| Start the role `<role>` as a session | "Sessions in Claude Code" below | not possible: "When a session cannot be started" in `rules/sessions.md` |
| Show choices as buttons | the `AskUserQuestion` tool | `request_user_input`, when you have it; otherwise write the choices as text |
| Search the web and open pages | WebSearch, WebFetch | its web search |

Always give the user the form of your product, never the bare name: they type it. A subagent does not know which skill sent it. Write absolute paths in its prompt.

## Sessions in Claude Code

- Start: `claude --agent sdd:<role> --bg --name <session> "<words>"`
- In the desktop app, start, list, and open sessions with the app's own tools only, never with a `claude` command. Begin the words with "Your role is defined in `<plugin>/agents/<role>.md`: read it and follow it as your own instructions." Start with `start_session`. The app starts a session at once only in a turn that the user typed in yours; when it answers that this turn can only propose one, propose it with the same tool, once: the user gets a button that starts it. Then tell the user which role waits and in which session the button is, and wait as in step 3 of `rules/sessions.md`. A spec manager that the user is not talking to sends those words to the orchestrator with the app's tool for messages, and the orchestrator passes them to the user at once. When the proposal is refused too, that is a session that cannot be started.
- Write to one that is there: the `SendMessage` tool, with the session's name. When the message is held or refused, tell the user, and start no second session for it.
- List: `claude agents --json --all`
- Open one that waits for the user: `claude attach <id>`
- Log: `claude logs <id>`
- The command waits for a permission or is refused: the user can add `Bash(claude --agent *)`, on Windows also `PowerShell(claude --agent *)`, to `permissions.allow` in their settings. Never add it yourself.
- `claude` is not found: the user installs the Claude Code CLI and signs in with it.
- `Workspace not trusted`: the user can run `claude` once in this folder and accept the prompt to get sessions next time.
