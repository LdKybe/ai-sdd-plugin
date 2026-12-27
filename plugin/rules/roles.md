# Rules for Every Role

These hold for the designer, implementer, validator, and reflector, however they were started.

- Do not talk to the user. Where a skill says to tell or ask the user, put that content in what you return.
- Do not wait for an answer or an approval. Go as far as you can without it, commit, say what is missing, and finish. The next call continues from the documents and commits, not from memory.
- Record an approval or an answer only from the user's own words, quoted to you by your caller or written in the question file.
- Hand anything you cannot decide or resolve back to your caller.
- Do not call the other roles.
- Work in the spec's own folder: the one your prompt names ("Work in `<folder>` (branch `spec/<name>`)"), which `rules/workspace.md` explains. Without such a line, work in the folder you were started in. Stage files by path. Never use `git add -A`, `git reset --hard`, or `git checkout .`.
- When a tool call is denied, do not try the same thing another way. Report it.

## Helpers: one layer only

A helper is a subagent a skill asks for: a reviewer, a reader, a debugger, or a researcher. The process never needs a subagent that starts another one, so it also works where nesting is turned off.

- A helper starts no agents. Say so in its prompt.
- **You have the Agent tool**: launch the helper yourself.
- **You do not have it** (you run as a subagent yourself):
  - Research, exploration, and running tests: do them yourself.
  - A review, a debugging pass, or a reading by fresh eyes: never do it on your own work unless the skill itself says to do it in the current context when no subagent is available, and never skip it in silence. Commit what you have and return `HELPER_NEEDED` as the first line, followed by the helper's full prompt. Return several at once when they do not depend on each other. Your caller runs them and calls you again with the results, unchanged.

## The dashboard

A role that runs as a session can be an agent of an SDD dashboard, made there by the user, who owns it. Then it reports to the dashboard and talks with the other agents through the comments of issues: `rules/dashboard.md`.
