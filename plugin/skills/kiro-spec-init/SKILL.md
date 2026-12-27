---
name: kiro-spec-init
description: Initialize a new specification with detailed project description
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
argument-hint: <project-description>
---

<!-- sdd:begin -->
## Additions of the sdd plugin

The text outside these marks is that of cc-sdd 3.1.0, with only names and paths adapted. Where it and an addition differ, the addition holds. `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder; inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

- **Workspace**: before writing the spec's first file, set up its branch `spec/<name>` and its git worktree, and work there (`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`).
- **Questions**: what Step 2 has to clarify goes into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). While a question is not settled, do not write `spec.json` and `requirements.md`.
- **`spec.json`** gets these keys as well:
  - `baseline_start`: the output of `git rev-parse HEAD`. Leave it out when there is no commit yet, and say that the final check of existing behavior will have no starting point.
  - when the brief has `## Change Size`: `change_size` and `change_size_reason`
  - when the brief has `## Lean`: `lean_target` (`true` or `false`) and `lean_target_reason`
- **Project Description** without a brief: the user's sentences exactly as written.
<!-- sdd:end -->

# Spec Initialization

<instructions>
## Core Task
Generate a unique feature name from the project description ($ARGUMENTS) and initialize the specification structure.

## Execution Steps
1. **Check for Brief**: If `.kiro/specs/{feature-name}/brief.md` exists (created by `/sdd:kiro-discovery`), read it. The brief contains problem, approach, scope, and constraints from the discovery session. Use this to pre-fill the project description and skip clarification questions that the brief already answers.
2. **Clarify Intent**: The Project Description in requirements.md must contain three elements: (a) who has the problem, (b) current situation, (c) what should change. If a brief.md exists and covers these, skip to step 3. Otherwise, ask the user to clarify before proceeding. Ask as many questions as needed; do not fill in gaps with your own assumptions.
3. **Check Uniqueness**: Verify `.kiro/specs/` for naming conflicts. If the directory already exists with only `brief.md` (no `spec.json`), use that directory (discovery created it).
4. **Create Directory**: `.kiro/specs/[feature-name]/` (skip if already exists from discovery)
5. **Initialize Files Using Templates**:
   - Read `${CLAUDE_PLUGIN_ROOT}/templates/specs/init.json`
   - Read `${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements-init.md`
   - Replace placeholders:
     - `{{FEATURE_NAME}}` → generated feature name
     - `{{TIMESTAMP}}` → current ISO 8601 timestamp
     - `{{PROJECT_DESCRIPTION}}` → from brief.md if available, otherwise $ARGUMENTS
     - `{{LANG_CODE}}` → language code (detect from user's input language, default to `en`)
   - Write `spec.json` and `requirements.md` to spec directory

## Important Constraints
- Do NOT generate requirements, design, or tasks. This skill only creates spec.json and requirements.md.
</instructions>

## Output Description
Provide output in the language specified in `spec.json` with the following structure:

1. **Generated Feature Name**: `feature-name` format with 1-2 sentence rationale
2. **Project Summary**: Brief summary (1 sentence)
3. **Created Files**: Bullet list with full paths
4. **Next Step**: Command block showing `/sdd:kiro-spec-requirements <feature-name>`

**Format Requirements**:
- Use Markdown headings (##, ###)
- Wrap commands in code blocks
- Keep total output concise (under 250 words)
- Use clear, professional language per `spec.json.language`

## Safety & Fallback
- **Ambiguous Feature Name**: If feature name generation is unclear, propose 2-3 options and ask user to select
- **Template Missing**: If template files don't exist in `${CLAUDE_PLUGIN_ROOT}/templates/specs/`, report error with specific missing file path and suggest checking repository setup
- **Directory Conflict**: If feature name already exists, append numeric suffix (e.g., `feature-name-2`) and notify user of automatic conflict resolution
- **Write Failure**: Report error with specific path and suggest checking permissions or disk space
