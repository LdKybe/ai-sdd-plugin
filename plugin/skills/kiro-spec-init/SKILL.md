---
name: kiro-spec-init
description: Create the folder and starting files of a new spec from a brief or a project description.
argument-hint: <feature-name or project description>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

Workspace: a spec is written and built on its own branch `spec/<name>` in its own git worktree, as `${CLAUDE_PLUGIN_ROOT}/rules/workspace.md` says. Set it up before writing the spec's first file, and work there.

# kiro-spec-init

Create `spec.json` and a `requirements.md` that holds only the project description. Later skills write the rest.

1. **Description.** If the argument names or matches a folder in `.kiro/specs/`, read its `brief.md` and settled questions; they are the description. The description has to say who has the problem, the situation now, and what should change. Ask for what is missing as a judgment question (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`) and stop. Write no file while a question is open.
2. **Name.** Kebab-case, 2-4 words. Use the existing folder when it has no `spec.json` yet. If another spec has the name, append `-2` and say so.
3. **Files.** Fill in `${CLAUDE_PLUGIN_ROOT}/templates/specs/init.json` and `requirements-init.md` from the same folder.
   - `{{TIMESTAMP}}`: the current UTC time, ISO 8601 (`date -u +%Y-%m-%dT%H:%M:%SZ`).
   - `{{LANGUAGE}}`: the code of the language the user writes in (`ja`, `en`, ...). The spec's documents are written in it.
   - `{{COMMIT}}`: `git rev-parse HEAD`. Leave the key out when there is no commit yet, and say that the final check of existing behavior will have no starting point.
   - `{{PROJECT_DESCRIPTION}}`: with a brief, a one-paragraph summary; without one, the user's sentences exactly as written.
   - When the brief has `## Change Size`, add `change_size` and `change_size_reason`. When it has `## Lean`, add `lean_target` (`true` or `false`) and `lean_target_reason`.

Report the name, the files, and the next command: `/sdd:kiro-spec-requirements <feature>`.
