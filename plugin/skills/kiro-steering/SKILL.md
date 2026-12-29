---
name: kiro-steering
description: Maintain .kiro/steering/ as persistent project memory (bootstrap/sync). Use when initializing or updating steering documents.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
metadata:
  shared-rules: "steering-principles.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-steering Skill

Maintain `.kiro/steering/` as the project's persistent memory: create the three core files from the codebase the first time (bootstrap), and keep steering and code aligned afterwards (sync). Every `.kiro/steering/*.md` file, core or custom, is loaded as project memory and treated the same.

## Rules that always hold

- **Patterns and principles, not exhaustive lists.** The test: if new code follows the existing patterns, steering should not need updating. Describe how the directory tree is organized, with an example, instead of listing its files; a catalog goes stale with every commit.
- **No keys, passwords, or secrets** in steering. These files are read into every conversation.
- **Add, don't replace.** Sections the user wrote stay. When in doubt whether steering or code is right, report both states and ask.
- `.kiro/settings/` content is not documented in steering: settings are metadata, not project knowledge.
- **The commands in `tech.md`** (the `yaml` block that starts with `# sdd-commands`) are read by the skills and a script: keep the block, its first line, and its values, also when the rest of the file is written anew. For a new `tech.md`, fill in only commands the project's own automation runs, and leave the rest as the template has it (`rules/settings.md`).

Read `rules/steering-principles.md` before writing; it holds what belongs in each file.

## Steps

Look at `.kiro/steering/`. If it is empty or any core file (`product.md`, `tech.md`, `structure.md`) is missing, bootstrap. If all three exist, sync. Reuse steering already in the conversation instead of rereading it, and read code when a question needs it rather than everything upfront: `Glob` for source and config files, `Grep` for patterns, `Read` for steering, docs, and configs, `ls` for the structure.

### Bootstrap

1. Read the templates in `templates/steering/`.
2. Analyze the codebase. The three areas are independent of each other and can be analyzed in parallel:
   - **Product**: README, manifests, documentation, for purpose, value, and core capabilities
   - **Tech**: config files, dependencies, frameworks, for technology decisions and conventions
   - **Structure**: directory tree, naming, import patterns, for how the code is organized
3. Extract the patterns that guide decisions from what you found.
4. Generate the steering files, following the templates.
5. Present a summary for the user to review.

### Sync

1. Read all existing steering (`.kiro/steering/*.md`).
2. Analyze the codebase for changes.
3. Detect drift:
   - **Steering → code**: something steering describes is missing from the code → warning
   - **Code → steering**: a new pattern steering does not describe → update candidate
   - **Custom files**: check they are still relevant
4. Propose updates that add to the existing files and keep the user's sections.
5. Report updates, warnings, and recommendations.

## Output

A chat summary; the files themselves are written directly.

- Bootstrap, headed `Steering Created`: under `## Generated:` the files generated with one line each on what they capture, and a request to review and approve them as the source of truth.
- Sync, headed `Steering Updated`: `## Changes:` with what changed per file, `## Code Drift:` with the drift found, and `## Recommendations:` (for example a custom steering file worth adding).
