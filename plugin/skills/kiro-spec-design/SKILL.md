---
name: kiro-spec-design
description: Write or revise a spec's technical design from its approved requirements, with research where it is needed.
argument-hint: <feature-name> [-y]
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-design

Write `.kiro/specs/{feature}/design.md`: how the approved requirements are realized, with the responsibility boundary settled first. The investigation behind it goes to `research.md`.

## Rules that always hold

- **Approved requirements first.** Without `approvals.requirements.approved: true`, stop. `-y` is the user's approval: record and commit it (`docs(<feature>): requirements approved`), then go on.
- **A `small` spec gets no design.** Stop and point to `/sdd:kiro-impl {feature}`, unless the user names `standard` or `large` now (`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`).
- **No removal is decided here.** The design removes only what `## Behavior Removals` lists (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`).
- **Judgment questions** go into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`): a gap in the requirements, or a trade-off only the user can make. While one is unsettled, do not write `design.md`. A gap in the requirements is fixed there first.
- The design does not wait for approval. `/sdd:kiro-spec-tasks` records it as approved.
- Refer to requirements by their IDs (`1.1`). Write in the language of the spec, and keep the template's headings, table headers, and labels in English (`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`).

## Steps

### 1. Read

- everything in the spec's folder, including commits already made if it was `small` before
- `.kiro/steering/`, and `.kiro/baseline/<feature>/design.md` of each feature that changes
- `${CLAUDE_PLUGIN_ROOT}/templates/specs/design.md`, `rules/design-principles.md` in this skill's folder, and `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md`

If `spec.json` has no `change_size`, decide `standard` or `large` now.

### 2. Research

Read the rule that fits, in this skill's folder: `rules/design-discovery-full.md` for a new feature or a complex integration, `rules/design-discovery-light.md` for an extension. A simple addition needs neither. Do not repeat what `research.md` answers.

Read known code yourself. Use subagents to sweep many folders or to read several outside pages, and ask for a summary with sources. Record the results in `research.md` (template: `${CLAUDE_PLUGIN_ROOT}/templates/specs/research.md`).

### 3. Synthesize

Apply `rules/design-synthesis.md` yourself; it needs the whole picture.

### 4. Draft

- **Boundary first**: what this spec owns, what is out, what it may depend on, and what makes others check again.
- **File Structure Plan**: real paths, one responsibility each, with the requirement IDs they serve.
- **Design Decisions**: what a reader cannot recover from the code, why, and what was not chosen. Name any work that destroys or converts something git does not hold.
- **Testing Strategy**: the Test Interfaces and Test Boundaries tables, then what verifies each criterion.
- Other sections as the size calls for.
- **Lean**: follow "Design" in `${CLAUDE_PLUGIN_ROOT}/rules/lean.md`. Decide whether the spec is a target when `spec.json` does not say; for a target, write and prove the model first.

### 5. Check, then write

1. Run `rules/design-review-gate.md` on the draft and repair it. If a criterion for `large` turns up, raise the size and fill in the remaining sections.
2. Write `design.md` and `research.md`, and have them reviewed for wording (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`).
3. Update `spec.json`: `phase: "design-generated"`, `approvals.design` to `generated: true` and `approved: false`, the size and the Lean decision if they were made here, and `updated_at`. Commit these files.

## Output

The change size and whether the spec is a Lean target, each with its reason; for a target, the conditions, which are unproved, and the assumptions; the 2-3 findings that shaped the design, the main decisions, and the next command: `/sdd:kiro-spec-tasks {feature}`. `/sdd:kiro-validate-design {feature}` is an optional review before that.
