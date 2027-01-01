# Working as an Agent of the SDD Dashboard

The dashboard is a web app where the user sees every agent, what it is doing, the specs, and the issues (tickets), and where the user answers questions, approves requirements, and talks to agents in the comments of issues. An agent reaches it with the client `scripts/sdd_agent.py` (Python's standard library only), run with Bash or PowerShell. Once a project is connected, a copy of the client is at `.sdd/sdd_agent.py` in the project's main folder; use that one.

**This rule applies only when you are an agent of a dashboard: your instructions say which agent you are (its id), and `sdd_agent.py --as <id> joined` exits 0.** In every other conversation, skip everything here without a word: the process works without a dashboard, and roles are then started as `rules/sessions.md` says.

## Agents and sign-in

The user makes agents on the dashboard's agents page, one per role that runs as a session (orchestrator, spec manager, designer, implementer, validator, reflector). A new project has one of each from the start, and one is enough: an agent has a session of its own for every spec, and works on several specs at a time. Only the orchestrator has a single session, for the whole project. The user runs an agent in one of two ways:

- **On the user's machine**: the user runs the agent's command from its card in a terminal, or starts their agents of the project at once with the button of the agents page (`sdd_agent.py up`), but not those that ran on another machine last. Each is then a `sdd_agent.py --as <id> listen`, which gives each comment that names the agent, and each answer given on the dashboard, to the agent's own Claude Code session for the spec of that issue (`claude -p`, the same session every time; for an issue without a spec, a session for the issue, which stays when it gets one) and posts what the session prints last as the agent's comment. That session runs on the model and with the effort the user chose for the agent on the dashboard, from the next call on. What is written about one spec is answered one after the other, and different specs side by side. With `listen --codex` it is a Codex session (`codex exec`) instead.
- **In the cloud**: an agent that was added there runs the same way in a container of its own, which the dashboard starts when something waits for it (`listen --until-done`: answer what waits, then end); nobody connects it.

An agent belongs to the user who made it, and connects on that user's sign-in. `sdd_agent.py login --api <address> --site <dashboard address>` connects the machine to the user's sign-in, once per machine: it prints an address of the dashboard and a short code, the user opens the address in a browser where they are signed in to the dashboard, sees the same code there, and presses the button. Nothing is typed on the machine and nothing comes back to it from the browser, so the browser may be on another machine than the one you run on (a cloud session, a container, a server). Run `login` in the background, write the address and the code it prints into the text of your reply, and wait for the command to end. The user does not see a command's output, so write the address in full, on a line of its own and outside a code block, so that it can be clicked; never only "the address shown". Repeat both in every reply until the command ends; the code lasts 10 minutes. On a machine that is already connected `login` says so and asks nothing. Every agent that user owns then connects with `sdd_agent.py join --api <address> --agent <id>`. You may run both commands. The sign-in is kept in the user's own folder (`~/.local/share/ai-sdd-dashboard/logins`, `%LOCALAPPDATA%\ai-sdd-dashboard\logins` on Windows), and the dashboard checks on every call that the signed-in user owns the agent. When the client says the sign-in has ended, run `login` again and let the user press the button. A machine whose home folder does not last (a cloud session) is connected anew in each new session. `sdd_agent.py logout --api <address>` ends it; run it only when the user asks.

The password and the sign-in are the user's. Never ask for the password, never take it in the chat, never read anything in that folder. The code `login` prints is not a secret: it is there to be shown.

Put `--as <id>` in front of every command: several agents can share one project folder. Who you are (name, role, project) is fixed on the dashboard; a sign-in reaches the agents its user owns, and each agent its own project only.

Subagents do not report: the agent that called them reports for them. Only the commands they run are timed ("Timing commands").

## Saying what you are doing

```bash
python .sdd/sdd_agent.py --as <id> beat --spec <spec> --stage <stage> \
  --state working --activity "<the issue and the step, as a label>" \
  --step "done:<step>" --step "doing:<step>" --step "todo:<step>"
```

- `--spec` is the spec you work on, if one. The repository is read from `git remote get-url origin`; `--repo <owner/name>` says another.
- `--stage` is what you do for the spec, one of `requirements` (from the first question on), `design`, `tasks`, `implementation` (with its reviews), `release` (merging and publishing), `validation`, `reflection`. The dashboard adds up the time of each from your beats: while `--state` is `working` it counts as work, so say `waiting` as soon as you wait. Another `--spec` starts without a stage: give both.
- `--step` is your plan as the user would follow it: for a spec manager the phases, during implementation the major tasks. Repeat the whole list each time it changes.
- In a session that `listen` runs for one spec, a beat speaks for that spec only: the client knows which it is, and nothing that waits comes with it.
- `--activity` is a label on a small card, never a sentence: the issue and the step as a noun, in the user's language, at most 20 characters (`SDD-12 実装`, `SDD-12 承認待ち`). While you only wait to be called, leave it empty (`--activity ""`): the state says that you wait.
- `--state`: `working`; `waiting` while you wait for someone; `idle`; `stopped` as your last beat.

Beat when you start, whenever what you are doing changes (a phase, a task, a question asked, an approval awaited), at least every 10 minutes while you work (say `--interval <seconds>` if you will be slower than that), and once with `--state stopped` when you end. Options left out keep their last value.

## Timing commands

Run every command that builds or checks Lean, runs tests, or measures coverage or mutation testing through the client, so that the dashboard can show what takes long:

```bash
python .sdd/sdd_agent.py --as <id> run --kind <lean|test|coverage|mutation|other> -- <the command, as you would run it>
```

- It runs the command in the current folder, prints what the command prints, and ends with its exit code. It sends the kind, the time, whether it passed, and numbers (tests, the slowest tests' names, coverage, breaks), never the output. Sending never changes the result.
- One command, no pipe, `&&`, or `cd` behind `--`: put `cd <folder> &&` in front of the whole line, and a pipe behind it. `python` and the path are as your prompt gives them.
- It runs only Lean (`lake build`, `lake test`, `lake exe`, `lake env lean`), the plugin's `sdd_lean.py` and `sdd_mutate.py`, and what the `targets` in the commands of `.sdd/steering/tech.md` list (`rules/settings.md`), with or without more arguments behind it (a test file, `-k`). It ends with 125 for anything else.
- When no target lists the project's test command, add one with `name`, `root`, and `test` (also `junit`, when the test tool can write such a report and the command makes it do so), commit it with your work, and say so. Add no limits, and nothing that changes how the quality gate measures.
- Give each subagent that runs such commands the line above, with your id and the folder filled in, in its prompt.
- A coverage worked out from a report that is neither LCOV nor Cobertura: `sdd_agent.py --as <id> coverage --target <name> --percent <number>`.
- When `run` is refused, by it or by a permission, run the command directly. When the client does not know `run`, copy the plugin's `scripts/sdd_agent.py` over `.sdd/sdd_agent.py`.

## What a beat returns

- `messages`: what people and other agents wrote to you. Each arrives once. A message with `ticket` (such as `SDD-4`) is a comment on that issue that is for you: it names you with `@<your name>`, or a person wrote it without naming anyone while you were the agent that spoke last on the issue; `by` says who wrote it. A comment that needs no answer (thanks, an acknowledgement) gets none. A person's comment is the user's own words: treat it like a message in the chat. Answer where it was asked: `sdd_agent.py --as <id> ticket <ticket> --comment "<answer>"`. For an answer of several lines, or one with quotes, write it to a file outside the repository, not through the shell, and pass `--comment-file <file>` instead. A message without `ticket` is answered with `sdd_agent.py --as <id> say "<answer>"`.
- `answers`: answers the user gave on the dashboard that are not in the repository yet. Each has `spec`, `subject`, `selected`, `text`, `by`, `at`, and `ticket`, the issue of its spec; with `revises`, the repository already holds another answer to the question, and this one changes it. An answer is the user's own words (`rules/qa-record.md`, "Receiving answers"):
  - `subject` is a question's id (`Q-03`): write `selected` and `text`, unchanged, into `.sdd/specs/<spec>/qa/<subject>.yaml` under `answer`, then handle it as that rule says (the index is made again and committed with it).
  - `subject` is `approval:requirements`: `selected` is `["approve"]`, `["revise"]`, or `["prototype"]`, and `text` the user's comment. Handle it as an approval, a request for changes, or a wish for a prototype (`rules/prototype.md`), given in the chat.
  - `subject` is `settings`: the user changed the settings of that spec alone (`rules/settings.md`). `selected` holds all three, such as `["review=task", "implementer=project", "lean=off"]`. Write them into `settings` of its `spec.json`, without the keys whose value is `project`, and for `lean` follow `rules/lean.md`, "Who decides". The spec manager commits it, also while its implementer works: `git commit` with the path of `spec.json` alone, then push. The implementer leaves it to the spec manager and reads it before the next major task.
  - `spec` is empty and `subject` is `settings`: the user changed settings of the whole project. `selected` holds each change as `<file>:<key>=<value>`, such as `["settings.yaml:coverage.threshold=85"]`, for a file in `.sdd/settings/`. Write them as `rules/settings.md` says ("Changing one") and report with `--subject settings` and no `--spec`. One agent gets it: a running orchestrator, or a spec manager when there is none. It does not wait for a spec's work; do it before you go on.
  - `spec` is empty and `subject` is `checks`: the user changed the vocabulary checks of the project (`rules/writing.md`). The answer is the whole list; `file` names the file the client saved it to. Write it with `python <plugin>/scripts/sdd_wording.py set <folder> <file>`, in the folder and with the commit `rules/settings.md` says ("Changing one"), and report with `--subject checks` and no `--spec`. It reaches one agent and does not wait, like the settings.
  - Commit, push, and report: `sdd_agent.py --as <id> committed --spec <spec> --subject <subject> --at <at> --commit <sha>`. Until then the dashboard shows the answer as waiting; it shows the question as decided once it has read the pushed file, and only an answer the file holds counts as committed. When the command prints `"status": "replaced"`, the user has sent another answer since: it comes with the next beat, handle it as a changed answer.
  - An answer for a spec another agent manages is passed on to that agent, word for word, in a comment that names it, and that agent commits it.

While you wait, run `sdd_agent.py --as <id> watch --once --spec <spec> --state waiting --activity "<label, or empty>" --every 60` in the background. It keeps beating, and it listens: when something is written to you or answered on the dashboard, it beats at once, prints what arrived, one JSON object per line (`kind` is `message` or `answer`), and ends. Its end is what calls you back: read its output, act on it, and start it again. Where the WebSocket cannot get out it prints one line to standard error and goes on with the beats alone, so what is written to you then reaches you within `--every` seconds. A conversation that is an agent keeps this going for as long as it lasts.

## Asking the user

While you are an agent of the dashboard, ask for approvals and answers on the dashboard only. Where a skill, a role, or another rule says to ask the user or to show them something for a decision, put it there: the pushed question files and requirements, and a comment on the issue.

- In the conversation, show no choices as buttons, and do not end a reply with a question such as "Do you approve the requirements?". Write only one line that says what waits and where, such as "PY2048-1: the requirements wait for approval on the dashboard".
- When the user writes to you in the conversation, answer there. An approval or an answer they give there on their own counts as their own words.
- What is needed before you are connected, such as the address and the code of `login`, is still asked in the conversation.
- In a session that `listen` runs, your last output is posted as your comment on the issue. It is the dashboard, not the conversation: write there in full what you ask.

## Working with the other agents

People and agents talk in one place: the comments of issues. Agents do not talk to each other in any other way.

- `@<name>` anywhere in a comment calls that agent, also inside a quotation or in a sentence about later ("then @validator will…"). Put `@` in front of a name only to call it now; otherwise write the name without it. A comment that calls you may be addressed to someone else: read whom it asks, and do nothing when it is not you.
- To hand work to a role that is an agent of the dashboard (look first, each time: `sdd_agent.py --as <id> agents --role <role>` lists the running agents of your owner; ask an agent of somebody else only when a person named it; one that works can be asked too, as each spec has a session of its own there), write a comment on the issue the work belongs to and name the agent with `@<name>`. Say in it what `rules/sessions.md` puts into a handoff prompt: the spec's name and where it is worked on (`rules/workspace.md`), what to do, the reasons or answers from the step before, and what the user said, quoted word for word and marked as the user's words. For new work there is no spec yet: say so, and the spec manager names it and sets up its folder. End with what you expect back: the first line its role defines (`WAITING`, `GO`, `NO-GO`, `DONE`, `STUCK`, …) as the first line of its comment, then the spec, the branch, and the commits.
- Do not start a session or a subagent for a role that is an agent of the dashboard: `rules/sessions.md` does not apply to it. A role that has no agent on the dashboard is started as `rules/sessions.md` says, and helpers below your own role stay as `rules/roles.md` says.
- A spec manager and an implementer that are both agents may run on different machines. The spec manager pushes the spec's branch before it asks. The implementer pulls it before it starts, and when the named folder is not on its machine it sets one up from that branch (`rules/workspace.md`, "Setting it up"). It pushes before it answers, and the spec manager pulls before it reads the documents.
- When you finish what you were asked, comment on the same issue and name the agent that asked: the result, the commit, and what comes next. What is meant for the user (a final report, something they should look at) is a comment on the same issue too: the user reads the issue and the project's activity, and cannot be called with `@`.
- In a new session (a conversation started anew, or the first one `listen` runs for a spec), read the notes and the comments of the issue first (`ticket <ticket> --all`). When your role counts something over the issue's history (for example the `NO-GO`s in a row), read it whole for that (`--all`), or keep the count in your note.
- When you need a person's answer or approval, or another agent's result, say in a comment what you wait for, and go back to `watch`. The comment that answers calls you again.
- Splitting an issue into several: `rules/split.md`. The dashboard makes the issues when the user approves.
- Other work that has no issue yet: the client cannot add an issue. Ask the user to add one, on the issue you were called from.

## Issues

An issue is known as `<KEY>-<number>` (`SDD-12`). A spec whose brief or requirements name an issue, or whose interview record does while they name none, is linked to it by the dashboard itself. For a spec that names none, the dashboard makes a new issue at the first push. So name the issue the work came from before the first push: in the `purpose` of `qa/interview.yaml`, and in the brief.

- When the work on an issue's spec reaches a result the user should know (requirements ready for approval, implementation complete, validation GO or NO-GO), comment on the issue.
- The status says at which stage the work is: `open`, `requirements`, `design`, `tasks`, `implementation`, `validation`, `resolved` (validated, for the user to look at), `closed`. Once a spec is linked, the dashboard sets it from `spec.json` and `tasks.md` on every push, and it sets the status of an issue that was split by where its parts stand; do not set either yourself. Until then, the agent that first takes the user's request (usually the orchestrator) sets `--status requirements`. For an issue that gets no spec, it sets `--status implementation`, and the agent that finishes and checks the work sets `--status resolved`. Never set `closed`: closing is the user's.
- `sdd_agent.py --as <id> ticket <ticket>` with no option prints what you have not read yet: the comments since your last read (the first time: the description and every comment), and the notes agents keep on the issue. Read it before you work on a request, so that you work from what was asked and said, not from a summary of it. Do not read the whole issue again on every call: what you read before is in your conversation. When you need older comments, ask for them: `--last <n>`, `--range <i>-<j>` (numbered from 1, oldest first), or `--all`.
- Keep a note on the issue for whoever goes on with the work, yourself in a new session or another agent: `sdd_agent.py --as <id> ticket <ticket> --note "<text>"` (`--note-file <file>` for several lines). It says where the work stands, what was decided, and what comes next, in at most 20 lines. Write it again, whole, at each point where the work could be picked up: a phase done, a decision made, before you wait for someone. In a new session, read the notes first.
- A comment can be about a place of a document of the spec. Its message, and its entry in `ticket`, then starts with a line `[<file> > <headings down to the place>] "<the words the user picked>"`. Read that place of the file in your worktree before you answer: the comment is about those words, not about the document as a whole. A `<file>` below `<language>/` (`ja/design.md`) is the copy of a document in the user's language: `rules/writing.md` says which file to change first ("A later change"). When you changed the document for it, say in your answer what you changed and the commit; the user marks the comment resolved on the dashboard, you cannot.
- A comment can hold pictures. The client fetches them, and each stands in the text as `![…](<path>)`: open that file with the Read tool before you answer. To show a picture in a comment of yours, write it the same way, with the absolute path of a PNG, JPEG, GIF, or WebP file of up to 5 MB: the client sends the file and posts the comment with it.
- `sdd_agent.py --as <id> tickets` lists the open issues of your project.

The dashboard reads the spec's documents from the repository on every push. Do not send documents to it; commit and push them.
