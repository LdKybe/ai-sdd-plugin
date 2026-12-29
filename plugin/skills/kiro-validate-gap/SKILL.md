---
name: kiro-validate-gap
description: Analyze implementation gap between requirements and existing codebase. Use when planning integration with existing systems.
allowed-tools: Read, Write, Grep, Glob, WebSearch, WebFetch
argument-hint: <feature-name>
metadata:
  shared-rules: "gap-analysis.md"
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-validate-gap Skill

Compare the requirements of a spec with the existing codebase and write what you find to `.kiro/specs/{feature}/research.md`, so the design phase starts from what is actually there. This is optional, and most useful when the feature lands in existing code.

## Rules that always hold

- If `.kiro/specs/{feature}/requirements.md` does not exist, stop and point to the skill `kiro-spec-requirements {feature}`.
- If the requirements are not approved yet, say so and proceed; a gap analysis can also inform a revision of the requirements.
- This skill informs and does not decide: present findings and the viable options with their trade-offs, and leave the choice to the design phase. Where the investigation did not reach, say so as "Research Needed" instead of guessing.
- An existing `research.md` is appended to, after a horizontal rule `---`. Earlier research (from discovery, for example) stays as it is, because the design phase reads all of it.
- Write the analysis in the language set in `spec.json`, `en` when it names none, as `rules/spec-language.md` says.

## Steps

### 1. Gather context

Reuse what the conversation already holds and load only what is missing:
- `.kiro/specs/{feature}/spec.json` and `.kiro/specs/{feature}/requirements.md`
- Steering: `product.md`, `tech.md`, `structure.md` (when there are none, say that this may lower the quality); other steering files only when they bear on the feature's domain rules, integrations, runtime prerequisites, compliance or security constraints, or existing product boundaries
- Skills the user asked for, and local skills or playbooks relevant to the current task or the feature's domain (design, accessibility, UX); chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need, and keep the required checks, host rules, and project rules
- `.kiro/baseline/<feature>/` of each feature the spec changes
- `./rules/gap-analysis.md` from this skill's directory (what to investigate and what the analysis contains)

### 2. Investigate

Following `./rules/gap-analysis.md`. Loading the context, the codebase, and the external dependencies are independent and can be handled in parallel; bring the findings together before the analysis:
- **The codebase**, searched thoroughly: existing implementations, architecture patterns, integration points, and where it can be extended.
- **External dependencies**, when the feature has any: compatibility, version constraints, known integration problems, best practices. Search the web when needed.
- **Approaches**: compare extending existing components, creating new ones, and a hybrid.

A complex integration that stays unclear is flagged for research in the design phase; it does not block the analysis.

### 3. Write the analysis

Write the analysis, with the contents listed in the rule file's Output Checklist, to `.kiro/specs/{feature}/research.md`. Read it back, commit it by path, and push.

## Output

In the language of `spec.json`, under 300 words, with Markdown headings: a summary of 3-5 bullets (scope, main challenges, recommendations for the design phase), where the analysis was written and which approach it used, and the next step: review the findings, then the skill `kiro-spec-design {feature}`, or `kiro-spec-design {feature} -y` to approve the requirements and go straight on.
