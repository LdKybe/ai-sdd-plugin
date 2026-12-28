# ai-sdd-plugin

The Claude Code plugin `sdd`: the skills and roles with which a person and AI develop software together, driven by specs. The dashboard the agents can report to is a separate repository.

- `skills/`: the skills. `agents/`: the roles. `rules/`, `templates/`: what several skills share. `scripts/sdd_agent.py`: the client agents report to the dashboard with. `scripts/sdd_qa.py`: makes and checks the index of a spec's QA record. `scripts/sdd_mutate.py`: mutation testing for Python, so that the quality gate gives the same result to everyone. `scripts/sdd_lean.py`: the Lean check of `rules/lean.md`; its tests are in `tests/` (`python3 -m unittest discover tests`, with Lean installed).
- It is installed as the plugin `sdd` (`.claude-plugin/marketplace.json`), so skills are `/sdd:kiro-…` and roles `sdd:kiro-…`. In a skill or a role, write a path into the plugin as `${CLAUDE_PLUGIN_ROOT}/rules/…`; inside rule and template files, write `rules/…`.
- The `kiro-*` skills except `kiro-orchestration` and `kiro-reflect` began as the text of cc-sdd 3.1.0 and keep its process, not its wording. When a rule of this plugin replaces something in a skill, write the rule in that place and delete the replaced text; never leave both.
- A `SKILL.md` stays under 500 lines and 5,000 tokens (about 20,000 characters), with the rules that always hold at the top: after a compaction, Claude Code keeps only the first 5,000 tokens of a skill. Leave out what is said twice and what Claude knows anyway, but never a rule. Point to a rule file directly from the skill, and say when to read it. A rule file over 100 lines starts with a `Contents:` line.
- Write skills, rules, roles, and templates in English only (the one exception: the Japanese words and headings listed as data in `templates/settings/rules/qa-style.yaml`). Talk to the user, and write spec documents, in the user's language.
- `docs/ja/` is a Japanese translation of `plugin/{skills,agents,rules,templates}/`, line for line, for people to read; Claude Code does not load it. The English is the one that counts. Change the translation in the same pull request as the English. In it, use common technical terms (接続, 追加, 確認) rather than native-Japanese paraphrases (つなぐ, 足す, 確かめる).
- No hooks, no MCP servers, no `bin/`. The skills use what Claude Code has built in, git, and, only when a dashboard is connected, the client script.
- The user talks to the orchestrator or to a spec manager. The roles directly below the orchestrator (spec manager, validator, reflector) run as sessions of their own, and so does the implementer, which the spec manager starts. Everything else they call are subagents, and a subagent never needs to start another: the process has to work with nested subagents turned off (`plugin/rules/roles.md`).
- Do not drop a setting, a check, or a concept of the original plugin on your own. What was meant to go is its MCP tools and its hooks.
- Say a rule in one place. Shared rules go into `plugin/rules/`, and skills point to them.
- After a change, run `claude plugin validate ./plugin`.
- Raise `version` in `plugin/.claude-plugin/plugin.json` with every change, or installed copies do not update.
- Nothing of one installation goes in here: no key, no account id, no address of a deployed dashboard.
