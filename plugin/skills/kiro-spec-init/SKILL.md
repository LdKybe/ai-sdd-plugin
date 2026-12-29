---
name: kiro-spec-init
description: Initialize a new specification with detailed project description
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
argument-hint: <project-description>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

Workspace: work in the spec's own git worktree, on its branch `spec/<name>` (`rules/workspace.md`). Set both up before writing the spec's first file.

# kiro-spec-init

Create `spec.json` and a `requirements.md` that holds only the project description. Later skills write the requirements, design, and tasks.

1. **Description.** If `.kiro/specs/{feature-name}/brief.md` exists for `$ARGUMENTS`, read it; it is the description. The description has to say (a) who has the problem, (b) the current situation, and (c) what should change. What is missing is a question to the user, as many as needed; do not fill a gap with your own assumption. Questions go into the QA record (`rules/qa-record.md`), and while one is not settled, do not write the two files.
2. **Name.** Kebab-case, 2-4 words if possible. If it is unclear, offer 2-3 names and ask. Use an existing folder that has no `spec.json` yet; discovery made it. If another spec has the name, append `-2`, `-3`, … and say so.
3. **Files.** Fill in `init.json` and `requirements-init.md` from `templates/specs/` and write them as `spec.json` and `requirements.md` to `.kiro/specs/{feature-name}/`. If a template is missing or a file cannot be written, stop with an error that names the path and what to check (the plugin's installation, permissions, disk space).
   - `{{FEATURE_NAME}}`: the name
   - `{{TIMESTAMP}}`: the current time, ISO 8601 (`date -u +"%Y-%m-%dT%H:%M:%SZ"`)
   - `{{LANG_CODE}}`: the code of the language the user writes in, `en` when unclear
   - `{{PROJECT_DESCRIPTION}}`: from the brief; without one, the user's sentences exactly as written
4. **Add to `spec.json`:**
   - `baseline_start`: the output of `git rev-parse HEAD`. Leave it out when there is no commit yet, and say that the final check of existing behavior will have no starting point.
   - when the brief has `## Change Size`: `change_size` and `change_size_reason`
   - when the brief has `## Lean`: `lean_target` (`true` or `false`) and `lean_target_reason`

Report in the language of `spec.json`, under 250 words, with Markdown headings and commands in code blocks: the name and why, the project in one sentence, the files with their paths, and the next command, the skill `kiro-spec-requirements <feature-name>`.
