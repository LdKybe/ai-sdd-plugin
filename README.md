# ai-sdd-plugin

A person and AI develop software together, driven by specs. This is the plugin `sdd` for Claude Code and Codex: the skills and roles of the process. No hooks, no MCP servers.

The agents run wherever Claude Code or Codex runs. What differs between the two is in `plugin/rules/products.md`. They use the plugin's skills and commit the spec to the repository. With an SDD dashboard (a separate web app), they also report to it and talk with you in the comments of its issues.

## Use the plugin

```
/plugin marketplace add LdKybe/ai-sdd-plugin
/plugin install sdd@ai-sdd-plugin
```

Then, in your project:

```
/sdd:orchestration <what you want done>
```

The conversation becomes the orchestrator. It stops only to ask you questions and to have you approve the requirements. Answer in the same conversation, on the dashboard, or in your browser without one:

```
/sdd:view
```

It prints an address of your own machine. There you read the specs, answer questions, approve requirements, and change the settings; everything is written into the files of the project, and the orchestrator goes on by itself. The conversation stays in Claude Code. Nothing leaves the machine, and no other device reaches it.

With Codex, in a terminal:

```
codex plugin marketplace add LdKybe/ai-sdd-plugin
codex plugin add sdd@ai-sdd-plugin
```

Codex installs a plugin for all your projects. To have it in one project only, set `enabled = false` under `[plugins."sdd@ai-sdd-plugin"]` in `~/.codex/config.toml`, and put the same table with `enabled = true` into `.codex/config.toml` of the project, which Codex reads once you trust the project.

A skill is then called as `$sdd:orchestration <what you want done>`. Codex starts no sessions for the roles: the conversation does the spec manager's part itself, with the other roles as subagents. The rest of this page is written for Claude Code.

In the project, add `"worktree": { "bgIsolation": "none" }` to `.claude/settings.json` (all roles work in the same folder) and `.sdd/handoff/` to `.gitignore`.

### Connect the agents to the dashboard

On the dashboard, open a project's agents page, add an agent for each role that should run as a session (orchestrator, spec manager, implementer, validator, reflector). Each agent belongs to who added it.

- **All of yours at once**: copy the setup command from the agents page and run it once in a terminal (PowerShell on Windows). It fetches a script of the dashboard and runs it. The script finds the project's folder by itself (the repository the terminal is in, the folder of the last start, where your agents were joined before, or a clone of the project's repository below your home folder; else it makes `~/sdd/<project>`), shows an address and a code the first time on a machine, where you press a button on the dashboard (no password is typed), and starts every agent you own in the project that never ran or ran on this machine last, in that one terminal. An agent that ends is started again, and one you add later is started too; Ctrl+C stops them all. On Windows, in WSL, and on a Linux desktop it also registers `sdd://` links for your user, so that from then on the button of the agents page does the same, with the newest version of the plugin. On Windows the button starts the agents where the setup command ran last: in Windows or in a WSL.
- **One alone**: copy the command from its card and run it in the same way. This also moves an agent here that ran on another machine.

What the machine keeps for all projects is in `~/.local/share/ai-sdd-dashboard`, on Windows in `%LOCALAPPDATA%\ai-sdd-dashboard`. The command keeps the plugin's files in its `plugin` folder. Claude Code gets the plugin in that project only (`--scope project`). In Codex nothing is installed or changed: its agents read the files. When Claude Code or Codex is not signed in, its own sign-in page opens in the browser once, and the agents start after it. What was shown is kept in `start.log` there, and where the terminal finds programs in `path.json`, because a window opened by the button has only the PATH of the browser.

Each comment that names an agent is answered by the agent's own `claude -p` (or `codex exec`) session.

The agents talk with you and with each other only in the comments of issues: name one with `@<name>`. How an agent signs in: you connect each machine once, by pressing a button on the dashboard while the machine shows the same code (the dashboard's Cognito user pool issues the tokens; kept in `logins` there, 30 days, ended with `sdd_agent.py logout --api <address>`), every agent you own runs on that sign-in, and the dashboard checks the owner on every call. Only its owner can connect an agent. The rule the agents follow is `plugin/rules/dashboard.md`; the client is `plugin/scripts/sdd_agent.py` (Python's standard library only).

Without a dashboard nothing changes: the conversation that runs `/sdd:orchestration` starts the other roles itself.

## Sessions

In a terminal, sessions are started with `claude --agent <role> --bg`. See them with `claude agents`, and open one with `claude attach <id>`.

- Run `claude` once in the folder and accept the trust prompt first; background sessions need it.
- A session asks for permissions like any other. To be asked less, set `permissions.defaultMode` in your Claude Code settings.
- The orchestrator starts one spec manager per spec, and the spec manager starts the designer, the implementer, the validator, and the reflector for its spec, with the same command. When it waits for the permission, `claude agents` shows it as needing input; to allow it beforehand, add `Bash(claude --agent *)`, on Windows also `PowerShell(claude --agent *)`, to `permissions.allow`. In the desktop app, sessions are started with the app's own tool only: where the app asks for it, you press the button it shows for each role, and the orchestrator tells you where that button is.
- No subagent starts another one, so nested subagents may be turned off (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`).
- When a session cannot be started, the work stops and you are told why. Roles run as subagents only if you say so then.

## Skills

| Step | Skill |
|---|---|
| Everything, start to end | `/sdd:orchestration` |
| Interview and split the work | `/sdd:discovery` (uses `grilling`) |
| Write a spec | `/sdd:spec-init`, `/sdd:spec-requirements`, `/sdd:spec-design`, `/sdd:spec-tasks` |
| Write it in one go, or for a whole roadmap | `/sdd:spec-quick`, `/sdd:spec-batch` |
| Try a prototype before the requirements are approved (optional) | `/sdd:prototype` |
| Optional checks | `/sdd:validate-gap`, `/sdd:validate-design` |
| Build | `/sdd:impl` (uses `/sdd:review`, `/sdd:debug`, `/sdd:verify-completion`) |
| Final check | `/sdd:validate-impl` |
| Update the current requirements | `/sdd:reflect` |
| See progress | `/sdd:spec-status` |
| Read, answer, approve, and change settings in the browser of your machine | `/sdd:view` |
| Project knowledge | `/sdd:steering`, `/sdd:steering-custom` |

## Where things are

| Place | Content |
|---|---|
| `.sdd/settings/` | how this project is worked on (optional, see below) |
| `.sdd/specs/<name>/` | one spec: `brief.md`, `requirements.md`, `design.md`, `tasks.md`, `qa/` (one file per question, and `index.md`, the list of decisions made from them), `prototype/` (pictures and report of an accepted prototype) |
| `.sdd/baseline/<feature>/` | what each feature is now |
| `.sdd/steering/` | project knowledge, the commands the skills run, and the roadmap |

## Settings

Copy `settings.yaml` from `plugin/templates/settings/` to `.sdd/settings/`, or tell the orchestrator what you want, such as "review after every task from now on". With a dashboard, change the common ones on its settings page, or for one spec on the page of its issue; an agent commits the change. `/sdd:view` has the same two places. A project with the files of 0.22 or before keeps working, and the first change of a setting moves them (`plugin/rules/settings.md`).

| Place | Setting | Default |
|---|---|---|
| `.sdd/settings/settings.yaml` | review the design before the tasks: `always`, `none`, or `auto` (the designer decides) | `always` |
| | when to review the implementation: each `task`, each `major` task, or `none` | `major` |
| | who implements: `main`, or a fresh `subagent` per task | `main` |
| | model and prove rules in Lean 4 (about 3 GB to install) | `true` |
| | coverage, at each review and at the end | `none`, `all` files, 90 % |
| | mutation testing, at each review and at the end | `none`, `diff` |
| | function size: complexity, statements, arguments, nesting | 10, 50, 5, 5 |
| | the most readers, and the most comparisons, of one document or question | 2 |
| `.sdd/steering/tech.md` | the commands that test and measure, and that run old versions of rewritten tests | the project's own tools |
| `.sdd/settings/wording.yaml` | the documents that go through the writing steps, and the vocabulary checks (a regular expression and a message each) | all documents, the list of the template |

## Origin

The process of the skills comes from [cc-sdd](https://github.com/gotalab/cc-sdd) 3.1.0 (`claude-code-skills`). Their text was shortened and merged with this plugin's rules; the rule files and templates of the skills are close to the text of cc-sdd. The roles, `orchestration`, `reflect`, and `plugin/rules/` (except `steering-principles.md`) are this plugin's own; much of them comes from [LdKybe/sdd-orchestrator](https://github.com/LdKybe/sdd-orchestrator), without its hooks, its MCP tools, and its shell commands (`kiro-quality`, `kiro-lean`, and so on). What those commands checked is written as rules in `plugin/rules/`, and is carried out with the project's own commands, git, and independent subagents. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
