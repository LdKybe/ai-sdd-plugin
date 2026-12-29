---
name: kiro-validate-design
description: Interactive technical design quality review and validation. Use when reviewing design before implementation.
allowed-tools: Read, Grep, Glob, AskUserQuestion
argument-hint: <feature-name>
metadata:
  shared-rules: "design-review.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type. Where a rule or template file of this skill differs from this text, this text holds.

# kiro-validate-design Skill

Review a technical design with the user and decide whether it is solid enough to move on to tasks: a GO/NO-GO decision, at most 3 critical issues, and the strengths worth keeping. This is recommended but optional; it catches problems before they become tasks.

## Rules that always hold

- If `.kiro/specs/{feature}/design.md` does not exist, stop and point to the skill `kiro-spec-design {feature}`. If `spec.json` does not mark the design as generated, say so and review anyway.
- **Questions**: a decision only the user can make goes into the QA record (`rules/qa-record.md`).
- As the role `kiro-designer`, do not start a dialogue: return the review.
- **Existing behavior**: a design that removes something `## Behavior Removals` does not list is a critical issue (`rules/behavior.md`).
- **A section a `standard` design leaves out** is not a finding (`rules/change-size.md`).
- Moving on to tasks after GO does not wait for the user's approval: give the next command.
- At most 3 critical issues, only those that significantly affect success. The review is quality assurance, not a search for perfection: accept acceptable risk, since a longer list buries the issues that matter.
- Review in the language set in `spec.json`, `en` when it names none.

## Steps

### 1. Gather context

Reuse what the conversation already holds and load only what is missing. The documents and the codebase can be read in parallel; bring the findings together before the review:
- `.kiro/specs/{feature}/spec.json`, `requirements.md`, and `.kiro/specs/{feature}/design.md`
- Steering: `product.md`, `tech.md`, `structure.md` (when there are none, say that this may lower the quality); other steering files only when they bear on architecture boundaries, integrations, runtime prerequisites, domain rules, security or performance constraints, or team conventions that affect implementation readiness
- Skills the user asked for, and local skills or playbooks relevant to the current task or the feature's domain (design, accessibility, UX); chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need, and keep the required checks, host rules, and project rules
- `./rules/design-review.md` from this skill's directory (review criteria, process, and output format)
- The codebase: the existing architecture patterns, naming conventions, and component structure the design has to fit

### 2. Review

Follow the process in `./rules/design-review.md`: Analysis → Critical Issues → Strengths → GO/NO-GO.
- Take the conversation into account: the earlier discussion of the requirements and the design intent the user stated.
- Review with the user rather than handing down a verdict: explain the findings, ask clarifying questions, and propose alternatives. Every suggestion has to be something that can actually be done.
- Name the strengths as well as the weaknesses.

### 3. Decide and point to the next step

Give a clear GO/NO-GO decision with its rationale, then:
- **GO**: apply agreed improvements if any, then the skill `kiro-spec-tasks {feature}`, which records the design as approved.
- **NO-GO**: address the critical issues, re-run the skill `kiro-spec-design {feature}`, then validate again with the skill `kiro-validate-design {feature}`.

## Output

In the language of `spec.json`, in the output format of `./rules/design-review.md`: a review summary of 2-3 sentences, the critical issues (at most 3), 1-2 design strengths, and the final assessment with the next steps.
