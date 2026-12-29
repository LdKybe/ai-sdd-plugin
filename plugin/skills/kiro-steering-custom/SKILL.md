---
name: kiro-steering-custom
description: Create custom steering documents for specialized project contexts. Use when creating domain-specific steering files.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
metadata:
  shared-rules: "steering-principles.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-steering-custom Skill

Create a steering document for one specialized domain (API standards, testing, security, ...) beyond the core files `product.md`, `tech.md`, and `structure.md`. Custom files are loaded as project memory exactly like the core ones.

## Rules that always hold

- **One domain per file**, written as patterns with concrete examples, not as a list of every file or component. Keep to 100-200 lines (a 2-3 minute read).
- **No secrets or sensitive data.** Steering is read into every conversation.
- Do not repeat what the core steering files already say.
- Leave agent tooling directories (`.cursor/`, `.gemini/`, `.claude/`) out. Light references to `.kiro/specs/` and `.kiro/steering/` are fine; other `.kiro/` directories are not project knowledge.

Read `rules/steering-principles.md` before writing; the same granularity principles apply as for core steering. Skip reading what the conversation already holds.

## Steps

1. **Ask the user** what they need: the domain or topic, and the specific requirements or patterns to document.
2. **Template**: if `templates/steering-custom/{name}.md` exists for the domain, read it and use it as the starting point, adapted to this project. Without a template, write from domain knowledge.
3. **Analyze the codebase** for the patterns of that domain. It can run in parallel with reading the template and the principles.
4. **Write** the document: the template's structure if there is one, the project's actual patterns as content.
5. **Create the file** at `.kiro/steering/{name}.md`.

Templates in `templates/steering-custom/`:

- `api-standards.md`: REST/GraphQL conventions, error handling
- `testing.md`: test organization, mocking, coverage. The tests of a spec follow `rules/test-rules.md`. Where the template's "Test Types" and "Mocking & Data" differ from it, write what `test-rules.md` says: behavior tests through the outermost function, a few marked `boundary` checks, and fakes only for the boundaries the design lists.
- `security.md`: auth patterns, input validation, secrets
- `database.md`: schema design, migrations, query patterns
- `error-handling.md`: error types, logging, retry strategies
- `authentication.md`: auth flows, permissions, session management
- `deployment.md`: CI/CD, environments, rollback procedures

## Output

A chat summary; the file itself is written directly. Headed `Custom Steering Created`: `## Created:` with where it was created, `## Based On:` with the template, the code analyzed, and the patterns extracted, and `## Content:` with what it covers, with a note to review and adjust it.
