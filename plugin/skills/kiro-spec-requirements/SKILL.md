---
name: kiro-spec-requirements
description: Write or revise a spec's requirements in EARS format from the brief, the answers, and the existing behavior.
argument-hint: <feature-name>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-requirements

Write `.kiro/specs/{feature}/requirements.md`: what the feature must do, as numbered requirements with acceptance criteria. How it is built belongs to the design.

## Rules that always hold

- Every criterion names its source, and nothing without a source enters (`${CLAUDE_PLUGIN_ROOT}/rules/requirement-sources.md`).
- Existing behavior stays unless the user asked to remove it (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`).
- Judgment questions go into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). While one is unsettled, `requirements.md` stays a draft: do not mark it generated or ask for approval.
- Scope, visible behavior, business rules, limits, and edge cases are the user's decisions. Technology, architecture, and data design are not asked here; they belong to the design.
- Write in the language of the spec, and keep the template's headings, labels, and EARS words in English (`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`).

## Steps

### 1. Read

- `spec.json`, `brief.md`, the current `requirements.md`, `research.md`, and of `qa/` what `qa-record.md` says under "Reading the record"
- `.kiro/steering/`
- `rules/ears-format.md` in this skill's folder, `${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`, and `${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements.md`
- `.kiro/baseline/<feature>/requirements.md` of each feature that changes
- the source files that make those features behave as they do now, and their callers. The code says what exists, not a document.

Use a subagent only to locate code across many folders or to gather outside knowledge from several pages.

### 2. Draft

Write the draft to `requirements.md`, keeping the project description. It is a draft until step 3 marks it generated.

- Group related behavior into requirements with numeric IDs. Each criterion states one observable behavior, in EARS form, and ends with its source mark.
- Put the baseline mark right after each heading, and list removed current requirements under `## Baseline Removals`.
- Fill in `Boundary Context`, continuing the brief's `Boundary Candidates`. `Out of scope` is never empty.
- Look for existing behavior that would be gone if the draft were followed as written: compare every criterion you replace, and ask what a user can do today that they could not do afterwards. Without a ground, write a requirement that keeps it, or prepare a question. List what the user did ask to remove under `## Behavior Removals`, and write in `behavior.md` where each current criterion went that is no longer there word for word.

### 3. Check, then mark it generated

1. Run `rules/requirements-review-gate.md` in this skill's folder on the draft, and repair it.
2. Launch the source review (`requirement-sources.md`) and the reading of existing behavior (`behavior.md`, "Before the requirements go to the user"), each with a fresh subagent. They can run at the same time. Skip the second when the project has no app and no baseline yet, and say so. If you cannot launch a subagent, commit the draft with `phase: "requirements-drafted"` in `spec.json`, list questions you hold at its end, and follow "Helpers" in `${CLAUDE_PLUGIN_ROOT}/rules/roles.md`. Repair what the reviews find.
3. If there are proposals or questions, write them all into the QA record in one round and stop. Continue from the draft when they are settled.
4. Have the finished document reviewed for wording (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`). A later change the user asks for is reviewed again.
5. Update `spec.json`: `phase: "requirements-generated"`, `approvals.requirements` to `generated: true` and `approved: false`, and `updated_at`. Commit both files.

## Output

In the user's language, briefly:
- the requirement areas in 3-5 bullets
- **what the user will no longer be able to do**: every item of `## Behavior Removals` in full, or that nothing is removed
- the change size and its reason, when it is known; for a `small` spec, that implementation starts right after the approval
- a request to approve or to say what to change

When the user approves in this conversation, set `approvals.requirements.approved: true` and `updated_at` (for a `small` spec also `ready_for_implementation: true`), and commit it with the requirements and `qa/` as `docs(<feature>): requirements approved`.

Next: `/sdd:kiro-spec-design {feature}`, or for a `small` spec `/sdd:kiro-impl {feature}`. `/sdd:kiro-validate-gap {feature}` is optional.
