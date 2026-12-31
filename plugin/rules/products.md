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
- In the desktop app, start, list, and open sessions with the app's own tools only (`start_session` to start one), and never with a `claude` command, also when the app refuses. Begin the words with "Your role is defined in `<plugin>/agents/<role>.md`: read it and follow it as your own instructions." The app takes a start only in a turn that the user typed in that session: when it refuses, that is a session that cannot be started (`rules/sessions.md`).
- Write to one that is there: the `SendMessage` tool, with the session's name. When the message is held or refused, tell the user, and start no second session for it.
- List: `claude agents --json --all`
- Open one that waits for the user: `claude attach <id>`
- Log: `claude logs <id>`
- The command waits for a permission or is refused: the user can add `Bash(claude --agent *)`, on Windows also `PowerShell(claude --agent *)`, to `permissions.allow` in their settings. Never add it yourself.
- `claude` is not found: the user installs the Claude Code CLI and signs in with it.
- `Workspace not trusted`: the user can run `claude` once in this folder and accept the prompt to get sessions next time.
