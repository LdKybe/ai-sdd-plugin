---
name: kiro-spec-init
description: Initialize a new specification with detailed project description
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
argument-hint: <project-description>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

Workspace: work in the spec's own git worktree, on its branch `spec/<name>` (`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`). Set both up before writing the spec's first file.

# kiro-spec-init

Create `spec.json` and a `requirements.md` that holds only the project description. Later skills write the requirements, design, and tasks.

1. **Description.** If `.kiro/specs/{feature-name}/brief.md` exists for `$ARGUMENTS`, read it; it is the description. The description has to say (a) who has the problem, (b) the current situation, and (c) what should change. What is missing is a question to the user, as many as needed; do not fill a gap with your own assumption. Questions go into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`), and while one is not settled, do not write the two files.
2. **Name.** Kebab-case, 2-4 words if possible. If it is unclear, offer 2-3 names and ask. Use an existing folder that has no `spec.json` yet; discovery made it. If another spec has the name, append `-2`, `-3`, … and say so.
3. **Files.** Fill in `init.json` and `requirements-init.md` from `${CLAUDE_PLUGIN_ROOT}/templates/specs/` and write them as `spec.json` and `requirements.md` to `.kiro/specs/{feature-name}/`. If a template is missing or a file cannot be written, stop with an error that names the path and what to check (the plugin's installation, permissions, disk space).
   - `{{FEATURE_NAME}}`: the name
   - `{{TIMESTAMP}}`: the current time, ISO 8601 (`date -u +"%Y-%m-%dT%H:%M:%SZ"`)
   - `{{LANG_CODE}}`: the code of the language the user writes in, `en` when unclear
   - `{{PROJECT_DESCRIPTION}}`: from the brief; without one, the user's sentences exactly as written
4. **Add to `spec.json`:**
   - `baseline_start`: the output of `git rev-parse HEAD`. Leave it out when there is no commit yet, and say that the final check of existing behavior will have no starting point.
   - when the brief has `## Change Size`: `change_size` and `change_size_reason`
   - when the brief has `## Lean`: `lean_target` (`true` or `false`) and `lean_target_reason`

Report in the language of `spec.json`, under 250 words, with Markdown headings and commands in code blocks: the name and why, the project in one sentence, the files with their paths, and the next command, `/sdd:kiro-spec-requirements <feature-name>`.
