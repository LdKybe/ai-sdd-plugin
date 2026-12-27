---
name: kiro-spec-requirements
description: Generate EARS-format requirements based on project description and steering context. Use when generating requirements from project description.
allowed-tools: Read, Write, Edit, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
metadata:
  shared-rules: "ears-format.md, requirements-review-gate.md"
---

<!-- sdd:begin -->
## Additions of the sdd plugin

The text outside these marks is that of cc-sdd 3.1.0, with only names and paths adapted. Where it and an addition differ, the addition holds. `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder; inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

- **Every acceptance criterion names its source, and nothing without a source enters `requirements.md`** (`${CLAUDE_PLUGIN_ROOT}/rules/requirement-sources.md`). End each criterion with its mark: `(brief)`, `(request)`, `(Q-03)`, or several. What you find by research, in the code, or by your own judgment is not a source: it is a proposal, and the user is asked about it. This also holds where the text below or the review gate says to repair missing coverage: a journey, an error case, or an edge condition that no source covers is a proposal, not a repair.
- **Language**: headings, labels, and the EARS words stay in English; the content is written in the language of `spec.json` (`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`).
- **Questions**: wherever the text below says to ask the user or to have them clarify, write the question into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). Ask the proposals and the questions of the draft in one round. While one is not settled, do not carry out Step 5 or ask for the approval.
- **Read as well** (Step 1): the QA record, `${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`, `.kiro/baseline/<feature>/requirements.md` of each feature the spec changes, and the source files that make those features behave as they do now, with their callers.
- **Existing behavior** the user did not ask to remove stays (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`). For each criterion you replace, ask what a user can do today that they could not do afterwards.
- **`requirements.md`** has, besides the template's sections:
  - `## Project Description (Input)`, kept as it is, before `## Introduction`
  - `## Boundary Context` always, and its **Out of scope** is never empty; when the sources do not say what is out, ask
  - on the line right after each requirement's heading, its baseline mark: `_Baseline: <feature> new_` or `_Baseline: <feature> R-<number>_`
  - at the end, `## Behavior Removals` (`- none` when nothing is removed), and `## Baseline Removals` when the spec removes current requirements
- **Reviews before Step 5**: write the draft to `requirements.md` so that the reviewers can read it, and leave `approvals.requirements.generated` at `false`. A fresh subagent each does the source review (`requirement-sources.md`), the reading of existing behavior (`behavior.md`, "Before the requirements go to the user"; not for a project that has no app and no baseline yet), and, once the text is final, the wording review (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`). If you cannot launch one, set `phase: "requirements-drafted"`, commit, and follow "Helpers" in `${CLAUDE_PLUGIN_ROOT}/rules/roles.md`.
- **Step 5** also sets `approvals.requirements.approved: false`. Commit `requirements.md`, `spec.json`, and `qa/`, and push.
- **Report as well**: every item of `## Behavior Removals` in full, or that nothing is removed; and the change size with its reason, when it is known.
- **Approval**: when the user approves in this conversation, set `approvals.requirements.approved: true` and `updated_at` (for a `small` spec also `ready_for_implementation: true`), and commit it as `docs(<feature>): requirements approved`. A `small` spec goes straight on to `/sdd:kiro-impl {feature}` (`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`).
<!-- sdd:end -->

# kiro-spec-requirements Skill

## Core Mission
- **Success Criteria**:
  - Create complete requirements document aligned with steering context
  - Follow the project's EARS patterns and constraints for all acceptance criteria
  - Focus on core functionality without implementation details
  - Make inclusion/exclusion boundaries explicit when scope could otherwise be misread
  - Update metadata to track generation status

## Execution Steps

### Step 1: Gather Context

Reuse steering/spec context already available from conversation; load missing context below.
Select skills for the current task even when steering/spec context is already available:
- Read `.kiro/specs/{feature}/spec.json` for language and metadata
- Read `.kiro/specs/{feature}/brief.md` if it exists (discovery context: problem, approach, scope decisions, boundary candidates)
- Read `.kiro/specs/{feature}/requirements.md` for project description
- Core steering context: `product.md`, `tech.md`, `structure.md`
- Additional steering files only when directly relevant to feature scope, user personas, business/domain rules, compliance/security constraints, operational constraints, or existing product boundaries
- Use explicitly requested skills and task-relevant local skills/playbooks, including design, accessibility, and UX. Select by description and read only needed guidance, even for small tasks; preserve required checks and host/project rules.

### Step 2: Read Guidelines
- Read `rules/ears-format.md` from this skill's directory for EARS syntax rules
- Read `rules/requirements-review-gate.md` from this skill's directory for pre-write review criteria
- Read `${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements.md` for document structure

#### Parallel Research (subagent dispatch)

The following research areas are independent. Decide the optimal decomposition based on project complexity -- split, merge, add, or skip subagents as needed.

**Delegate to subagent via Agent tool** (keeps exploration out of main context):
- **Codebase hints** (brownfield projects): Dispatch a subagent to explore existing implementations that inform requirement scope. Example prompt: "Explore this codebase for existing features related to [feature area]. Summarize: (1) what already exists, (2) relevant interfaces/APIs, (3) patterns that new requirements should align with. Return a summary under 150 lines."
- **Domain research** (when external knowledge is needed): Dispatch a subagent for WebSearch/WebFetch to research domain-specific requirements, standards, or best practices. Return a concise findings summary.
- **Additional steering and playbooks**: If many steering files or local agent playbooks exist, dispatch a subagent to scan them and return only the sections relevant to this feature.

For greenfield projects with minimal codebase, skip subagent dispatch and load context directly.

After all research completes, synthesize findings in main context before generating requirements.

### Step 3: Generate Requirements Draft
- Create initial requirements draft based on project description
- Group related functionality into logical requirement areas
- Apply EARS format to all acceptance criteria
- Use language specified in spec.json
- Preserve terminology continuity across phases:
  - discovery = `Boundary Candidates`
  - requirements = explicit inclusion/exclusion and adjacent expectations when needed
  - design = `Boundary Commitments`
  - tasks = `_Boundary:_`
- If scope could be misread, add lightweight boundary context without introducing implementation or architecture ownership detail
- Keep this as a draft until the review gate passes; do not write `requirements.md` yet

### Step 4: Review Requirements Draft
- Run the `Requirements Review Gate` from `rules/requirements-review-gate.md`
- Review coverage, EARS compliance, ambiguity, adjacent expectations, and scope boundaries before finalizing
- If issues are local to the draft, repair the requirements and review again
- Keep the review bounded to at most 2 repair passes
- If the draft exposes a real scope ambiguity or contradiction, stop and ask the user to clarify instead of writing guessed requirements

### Step 5: Finalize and Update Metadata
- Write `.kiro/specs/{feature}/requirements.md` only after the requirements review gate passes
- Set `phase: "requirements-generated"`
- Set `approvals.requirements.generated: true`
- Update `updated_at` timestamp

## Important Constraints

### Requirements Scope: WHAT, not HOW
Requirements describe user-observable behavior, not implementation. Use this to decide what belongs here vs. in design:

**Ask the user about (requirements scope):**
- Functional scope — what is included and what is excluded
- User-observable behavior — "when X happens, what should the user see/experience?"
- Business rules and edge cases — limits, error conditions, special cases
- Non-functional requirements visible to users — response time expectations, availability, security level
- Adjacent expectations only when they change user-visible behavior or operator expectations — what this feature relies on, and what it explicitly does not own

**Do not ask about (design scope — defer to design phase):**
- Technology stack choices (database, framework, language)
- Architecture patterns (microservices, monolith, event-driven)
- API design, data models, internal component structure
- How to achieve non-functional requirements (caching strategy, scaling approach)
- Internal ownership mapping, component seams, or implementation boundaries that belong in design

**Litmus test**: If an EARS acceptance criterion can be written without mentioning any technology, it belongs in requirements. If it requires a technology choice, it belongs in design.

### Other Constraints
- Each requirement must be testable and unambiguous. If the project description leaves room for multiple interpretations on scope, behavior, or boundary conditions, ask the user to clarify before generating that requirement. Ask as many questions as needed; do not generate requirements that contain your own assumptions.
- Choose appropriate subject for EARS statements (system/service name for software)
- Requirement headings in requirements.md MUST include a leading numeric ID only (for example: "Requirement 1", "1.", "2 Feature ..."); do not use alphabetic IDs like "Requirement A".

## Output Description
Provide output in the language specified in spec.json with:

1. **Generated Requirements Summary**: Brief overview of major requirement areas (3-5 bullets)
2. **Document Status**: Confirm requirements.md updated and spec.json metadata updated
3. **Review Gate**: Confirm the requirements review gate passed
4. **Next Steps**: Guide user on how to proceed (approve and continue, or modify)

**Format Requirements**:
- Use Markdown headings for clarity
- Include file paths in code blocks
- Keep summary concise (under 300 words)

## Safety & Fallback

### Error Scenarios
- **Missing Project Description**: If requirements.md lacks project description, ask user for feature details
- **Template Missing**: If template files don't exist, use inline fallback structure with warning
- **Language Undefined**: Default to English (`en`) if spec.json doesn't specify language
- **Incomplete Requirements**: After generation, explicitly ask user if requirements cover all expected functionality
- **Steering Directory Empty**: Warn user that project context is missing and may affect requirement quality
- **Non-numeric Requirement Headings**: If existing headings do not include a leading numeric ID (for example, they use "Requirement A"), normalize them to numeric IDs and keep that mapping consistent (never mix numeric and alphabetic labels).

### Next Phase: Design Generation

**If Requirements Approved**:
- **Optional Gap Analysis** (for existing codebases):
  - Run `/sdd:kiro-validate-gap {feature}` to analyze implementation gap
  - Recommended for brownfield projects; skip for greenfield
- Run `/sdd:kiro-spec-design {feature}` to proceed to design phase
- Or `/sdd:kiro-spec-design {feature} -y` to auto-approve requirements and proceed directly

**If Modifications Needed**:
- Provide feedback and re-run `/sdd:kiro-spec-requirements {feature}`
