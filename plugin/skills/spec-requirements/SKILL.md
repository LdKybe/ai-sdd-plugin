---
name: spec-requirements
description: Generate EARS-format requirements based on project description and steering context. Use when generating requirements from project description.
allowed-tools: Read, Write, Edit, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
metadata:
  shared-rules: "ears-format.md, requirements-review-gate.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type. Where a rule or template file of this skill differs from this text, this text holds.

# spec-requirements

Write `.sdd/specs/{feature}/requirements.md`: what the feature must do, as numbered requirements with EARS acceptance criteria. How it is built belongs to the design.

## Rules that always hold

- **Every acceptance criterion names its source, and nothing without a source enters `requirements.md`** (`rules/requirement-sources.md`). End each criterion with its mark: `(brief)`, `(request)`, `(Q-03)`, `(prototype)`, or several. What you find by research, in the code, or by your own judgment is not a source: it is a proposal, and the user is asked about it. This also holds where the review gate says to repair missing coverage: a journey, an error case, or an edge condition that no source covers is a proposal, not a repair.
- **Existing behavior** the user did not ask to remove stays (`rules/behavior.md`). For each criterion you replace, ask what a user can do today that they could not do afterwards.
- **Questions** go into the QA record (`rules/qa-record.md`). Ask the proposals and the questions of the draft in one round, as many as are needed; do not write your own assumption instead. Where the description can be read in several ways on scope, behavior, or a boundary condition, ask before you write that requirement. While one is not settled, do not carry out Step 5 or ask for the approval.
- **Language**: headings, labels, and the EARS words stay in English; the content of `requirements.md` is in the language of `spec.json` (English when it names none; `rules/spec-language.md`). It is written in English first, as `en/requirements.md` (`rules/writing.md`).

## What belongs here

Requirements describe what a user can observe. If a criterion can be written without naming a technology, it belongs here; if it needs a technology choice, it belongs to the design.

- **Ask the user about**: what is included and excluded; what the user sees when something happens; business rules, limits, error conditions, and special cases; response time, availability, and security as the user meets them; what the feature relies on and does not own, where that changes what a user or operator sees.
- **Do not ask about**: the technology stack, architecture patterns, API design, data models, component structure or ownership, and how to reach the non-functional requirements.

## Steps

### Step 1: Gather context

- `spec.json`, `brief.md`, the QA record, and `requirements.md` for the project description; when that is missing, ask for it
- when `prototype` in `spec.json` is `recorded`: `rules/prototype.md`, `prototype/index.md`, and its pictures. Revise the draft by them
- `product.md`, `tech.md`, and `structure.md` in `.sdd/steering/`; when there are none, say that this may lower the quality
- `rules/baseline.md`, `.sdd/baseline/<feature>/requirements.md` of each feature the spec changes, and the source files that make those features behave as they do now, with their callers

Reuse what the conversation already holds. Read further steering files only when they are directly relevant to feature scope, user personas, business or domain rules, compliance or security constraints, operational constraints, or existing product boundaries. Use the skills the user asked for and those that fit the task's domain (design, accessibility, UX), chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need. Required checks, host rules, and project rules stay.

### Step 2: Read the rules, and research

Read `./rules/ears-format.md` and `./rules/requirements-review-gate.md` in this skill's folder, and `templates/specs/requirements.md`. If the template is missing, say so with its path, and use a basic structure.

Where it keeps exploration out of this conversation, have subagents return short summaries (under 150 lines): existing features, interfaces, and patterns in the code that the requirements touch; when it is needed, outside knowledge of the domain (requirements, standards, best practices); the parts of many steering files or playbooks that matter here. Not for a new project with little code. Bring the results together before you draft.

### Step 3: Draft

Keep the draft in the conversation until the review gate passes.

- The requirements are aligned with the steering context.
- Group related behavior into requirements. Each heading starts with a numeric ID ("Requirement 1"), never a letter; change existing ones to numbers and keep the mapping.
- Every criterion is in EARS form, testable, and has one meaning, with a fitting subject (for software, the system or service).
- Besides the template's sections, the document has:
  - `## Project Description (Input)`, kept as it is, before `## Introduction`
  - `## Boundary Context` always, and its **Out of scope** is never empty; when the sources do not say what is out, ask. It says what the feature covers and expects from its neighbors, not who owns which component
  - on the line right after each requirement's heading, its baseline mark: `_Baseline: <feature> new_` or `_Baseline: <feature> R-<number>_`
  - at the end, `## Behavior Removals` (`- none` when nothing is removed), and `## Baseline Removals` when the spec removes current requirements

### Step 4: Review

1. Run the Requirements Review Gate. Repair what is local to the draft and run it again, at most 2 repair passes. A real ambiguity or contradiction is a question to the user.
2. Write the draft to `en/requirements.md` so that the reviewers can read it, and leave `approvals.requirements.generated` at `false`. A fresh subagent each does the source review (`requirement-sources.md`) and the reading of existing behavior (`behavior.md`, "Before the requirements go to the user"; not for a project that has no app and no baseline yet). If you cannot launch one, set `phase: "requirements-drafted"`, commit, and follow "Helpers" in `rules/roles.md`.
3. Once the text is final, take it through the remaining steps of `rules/writing.md`, which write `requirements.md`.

### Step 5: Finish

In `spec.json`, set `phase: "requirements-generated"`, `approvals.requirements` to `generated: true` and `approved: false`, a `recorded` `prototype` to `in-requirements`, and `updated_at`. Commit `requirements.md`, `en/requirements.md`, `wording-review.yaml`, `spec.json`, and `qa/`, and push.

## Output

Under 300 words, not counting the removals, with Markdown headings, in the language of `spec.json`:
- the requirement areas in 3-5 bullets, the files written, and that the review gate passed
- every item of `## Behavior Removals` in full, or that nothing is removed
- the change size with its reason, when it is known
- the link of the prototype's report, if there is one
- a request to approve, or to say what is missing or has to change. For changes, run this skill again. When the spec changes a screen and has no prototype, add in one line that one can be made first (the skill `prototype {feature}`)

**Approval**: when the user approves in this conversation, set `approvals.requirements.approved: true` and `updated_at` (for a `small` spec also `ready_for_implementation: true`), and commit it as `docs(<feature>): requirements approved`. A `small` spec goes straight on to the skill `impl {feature}` (`rules/change-size.md`).

Next, for the other sizes: the skill `spec-design {feature}`, or with `-y` to approve the requirements and go straight on. In existing code, the skill `validate-gap {feature}` first is recommended, but optional.
