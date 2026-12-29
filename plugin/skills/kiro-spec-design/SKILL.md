---
name: kiro-spec-design
description: Generate comprehensive technical design translating requirements (WHAT) into architecture (HOW) with discovery process. Use when creating architecture from requirements.
allowed-tools: Read, Write, Edit, Grep, Glob, WebSearch, WebFetch, Agent
argument-hint: <feature-name> [-y]
metadata:
  shared-rules: "design-principles.md, design-discovery-full.md, design-discovery-light.md, design-synthesis.md, design-review-gate.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type. Where a rule or template file of this skill differs from this text, this text holds.

# kiro-spec-design

Write `.kiro/specs/{feature}/design.md`: how the approved requirements are realized, with the responsibility boundary explicit enough to guide the tasks and the review. The investigation behind it goes to `research.md`.

## Rules that always hold

- **Approved requirements first.** When they are missing, stop and name the skill `kiro-spec-requirements {feature}`; when they are not approved, stop, say so, and name the skill `kiro-spec-design {feature} -y`. `-y` is the user's approval: use it only when the user gave it, or when the skill that runs this one says so after the user agreed. With it, set `approvals.requirements.approved: true` in `spec.json` before you go on. It does not answer a question.
- **Change size** (`rules/change-size.md`): a `small` spec gets no design; stop and point to the skill `kiro-impl {feature}`. When `spec.json` has no `change_size`, decide `standard` or `large` now. As soon as a criterion for `large` holds, raise the size and fill in the rest.
- **The design removes only what `## Behavior Removals` lists** (`rules/behavior.md`). "Simplify" in `./rules/design-synthesis.md` is about how things are built, not about what the user can do.
- **Prototype**: when the requirements point to its pictures, open them, and design as `rules/prototype.md` says, "From the requirements to the code".
- **Questions**: a gap in the requirements, or a trade-off only the user can decide, goes into the QA record (`rules/qa-record.md`). While one is not settled, do not write `design.md`. A gap in the requirements is fixed in `requirements.md`, never papered over here.
- **The design does not wait for the user's approval.** Report it and name the next command; the skill `kiro-spec-tasks` records it as approved.
- **Requirement IDs**: only the numeric ones of `requirements.md` (`1.1`). When it has none, or headings like "Requirement A", stop and have it fixed.
- **Language**: headings, table headers, and labels stay in English; the content is written in the language of `spec.json` (`rules/spec-language.md`).

## Steps

### Step 1: Gather context

- `spec.json`, `requirements.md`, the QA record, `research.md`, and an existing `design.md`, which you revise instead of starting over
- `product.md`, `tech.md`, and `structure.md` in `.kiro/steering/` (when they are missing, go on and say so), and `.kiro/baseline/<feature>/design.md` of each feature the spec changes
- `templates/specs/design.md` and `templates/specs/research.md`, and `./rules/design-principles.md` in this skill's folder. If a template is missing, say so with its path, and go on with a basic structure

Reuse what the conversation already holds. Read further steering files only when they are directly relevant to requirement coverage, architecture boundaries, integrations, runtime prerequisites, security or performance constraints, or team conventions that affect implementation readiness. Use the skills the user asked for and those that fit the task's domain (design, accessibility, UX), chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need. Required checks, host rules, and project rules stay. Consult the skills of the domain also when you build by hand without a new library.

### Step 2: Research

Classify the feature and read the rule that fits, in this skill's folder:
- **New feature or complex integration**: `./rules/design-discovery-full.md`, with a web search for current practice, dependencies (APIs, versions, compatibility), official documentation, known issues, performance, and security
- **Extension**: `./rules/design-discovery-light.md`, with a look at the integration points, existing patterns, code conventions, and compatibility
- **Simple addition** (CRUD, UI): a quick check of the existing patterns, without subagents

Codebase analysis and outside research do not depend on each other. Give them to subagents where that keeps raw data out of this conversation, and ask for a summary of findings.

Create or update `research.md` in the structure of its template, and keep what discovery or the gap analysis wrote there: scope and key findings, what was investigated with sources and implications, API contracts and constraints, existing patterns to follow or extend, the architecture options, decisions with their reasons, integration points and dependencies, risks with their mitigations, boundary candidates, what is out of the boundary, likely revalidation triggers, and, briefly, the skills you consulted with the guidance used.

### Step 3: Synthesize

Apply `./rules/design-synthesis.md` yourself; it needs the whole picture. Record the generalizations, build-or-adopt decisions, and simplifications in `research.md`.

**Lean**: when `spec.json` does not say whether the spec is a Lean target, decide it now. For a target, write the model and prove its conditions before Step 4, and add `## Lean Model` to `design.md` (`rules/lean.md`, "Design").

### Step 4: Draft

Follow the structure and instructions of the template. Keep the draft in the conversation until the review gate of Step 5 passes.

- **Sections**: a `standard` design has `## Boundary Commitments`, `## File Structure Plan`, `## Design Decisions`, and `## Testing Strategy`, and another section of the template only when an implementer would build the wrong thing without it. A `large` design has them all.
- **Boundary first**: before anything else, what this spec owns, what it does not own, which dependencies are allowed, and which changes make others validate again.
- **File Structure Plan**: concrete paths, each with one clear responsibility, and whether the file is created or changed, as the codebase shows. It drives the `_Boundary:_` of the tasks; a vague one produces a vague implementation.
- **`## Design Decisions`**, before `## File Structure Plan`: what a reader cannot recover from the code. Per decision, **Decision**, **Why**, and **Not chosen**. `research.md` keeps the investigation behind them. Work that destroys or converts something git does not hold gets a decision that names it.
- **`## Testing Strategy`** starts with the tables of `rules/test-interfaces.md`, "Design". Derive each item from an acceptance criterion: name the component and behavior, and what is verified and why, not "test login works". Tests follow `rules/test-rules.md`.
- **Without `## Requirements Traceability`**, each requirement ID stands on the entry of the File Structure Plan or the decision that realizes it, and on the item of the Testing Strategy that verifies it.
- **Types**: strong typing in the way of the project's language. Explicit types and no unsafe casts in statically typed ones, never `any` in TypeScript, type hints and validation at the boundaries in dynamic ones. Public interfaces are documented.
- The design aligns with the steering context and the existing patterns. Use the findings of Steps 2 and 3 throughout, and diagrams where the architecture is complex.

### Step 5: Review the draft

Run `./rules/design-review-gate.md` on the sections the design has; a section left out by its size is not a finding. Verify requirements coverage, architecture readiness, and implementation executability before you finalize the design. Repair what is local to the draft and review again, at most 2 repair passes. A real gap in the requirements stops the design: name it, and say to run this skill again once `requirements.md` is fixed.

Then write `design.md` and `research.md`, leave `spec.json` as it is, and have both files reviewed for wording by a fresh subagent (`rules/wording-review.md`). If you cannot launch one, commit and follow "Helpers" in `rules/roles.md`.

### Step 6: Record

Once the wording is settled, in `spec.json`, set `phase: "design-generated"`, `approvals.design` to `generated: true` and `approved: false`, `approvals.requirements.approved: true`, and `updated_at`. Commit the files by path and push.

## Output

Under 200 words, in the language of `spec.json`: the files, which kind of research ran, the 2-3 findings that shaped the design, that the review gate passed, the change size and the Lean decision with their reasons, and the next command, the skill `kiro-spec-tasks {feature}`. The skill `kiro-validate-design {feature}` is an optional review before that. For changes, run this skill again.
