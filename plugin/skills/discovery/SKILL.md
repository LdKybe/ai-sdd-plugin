---
name: discovery
description: Entry point for new work. Determines whether the work needs a new spec, several specs, or no spec, and refines ideas through structured dialogue.
allowed-tools: Read, Write, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
argument-hint: <idea-or-request>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type. Where a rule or template file of this skill differs from this text, this text holds.

Workspace: work in the spec's own git worktree, on its branch `spec/<name>` (`rules/workspace.md`). Set both up before writing the spec's first file.

# discovery

Turn a request into something the spec skills can continue from: `brief.md` per spec, and `roadmap.md` when there are several, or small items beside one.

## Rules that always hold

- **Every request that needs a spec gets a new one**, also when it changes an existing feature. It is written against `.sdd/baseline/<feature>/`, which holds what the feature is now (`rules/baseline.md`). A completed spec is never extended.
- **Decided by you and reported, not asked**: whether a spec is needed, each one's change size (`rules/change-size.md`), and whether it is a Lean target (`rules/lean.md`). Tell the user in Step 8, with the reasons. The user can still change them.
- **Several specs need the user's approval** before Step 7 (`rules/split.md`).
- **Questions** go into the QA record at `.sdd/specs/<feature-name>/qa/` first (`rules/qa-record.md`), and so does the choice of the approach. While one is not settled, do not go on to Step 7. While you wait, keep the user's words and the research so far under `findings` in `interview.yaml`.
- **Existing behavior** the user did not ask to remove stays (`rules/behavior.md`). Moving parts between specs does not create a removal.

## Steps

### Step 1: Look around

Read only the outline: name, phase, and approvals in each `.sdd/specs/*/spec.json`, which files exist in `.sdd/steering/`, `roadmap.md` if there is one, and what is in the top folder, no deeper. With neither specs nor steering, it is a new project. An existing `roadmap.md` restores the context of the project: read it before you ask anything, and take the next spec from the state of the finished ones.

### Step 2: Decide the path

- **No spec**: a bug fix, a config change, a simple refactoring, or a trivial addition, with no part that needs a spec. Recommend doing it directly, and stop.
- **One spec**: the request fits in one spec, also when it changes an existing feature or has several seams inside. Small items beside it that need no spec stay out of it; list them under `## Direct Implementation Candidates` of `roadmap.md`.
- **Several specs**: it spans several domains, or one spec would need 20 tasks or more. Small items that need no spec are listed separately.

### Step 3: Load what the interview needs

Read `product.md`, `tech.md`, the requirements of neighboring specs, and `.sdd/baseline/<feature>/requirements.md` of each feature that changes. Unless the request is small or obvious and the listing of Step 1 is enough, have a subagent explore the code and return a summary under 200 lines: tech stack and frameworks, structure and key modules, patterns and conventions, the areas the request touches, and for several specs the natural boundaries, the existing module separation, and what extends an existing feature or is new. Keep what you load yourself under about 500 lines.

### Step 4: Interview

Steps 4 to 6 are one interview: call the skill `grilling` and ask in rounds, not one question at a time. Before a round, walk through the finished thing as the user would use it, from first use to last, and add what is still undecided. Check that following every recommended answer works. When every question is settled, go on without asking for a last confirmation.

What to find out, boundaries before details: who has the problem and what it costs them; what should be true when it is done; where the work could be split so that the parts can be implemented independently (look for seams, do not assign owners yet); what is out, even if related; what extends existing features and what is new; what it depends on and what will depend on it; constraints (technology, timeline, compatibility). Ask only what you cannot infer from what you loaded, skip what steering already answers, and clarify the user's intent through questions, not assumptions. When the user already gave a clear description, skip to Step 5.

`./rules/discovery-research.md` in this skill's folder says when to research similar systems (here), technology options and viability (Step 5), and how.

### Step 5: Approaches

Propose 2-3 concrete approaches, each with a one-line summary, how it works (2-3 sentences), pros, cons and risks, and rough effort (small, medium, large). Recommend one and say why. Answer the user's questions about them. Once the user chose, run the viability check; if it finds a problem, show it and choose again.

Skip this step when the request leaves nothing to choose, and say so in the brief.

### Step 6: Settle the shape

Narrow the scope if needed: prefer smaller increments that can be delivered, with cleaner seams. For several specs: each is one boundary, every dependency is stated, items that need no spec stay out of the specs, and you weigh vertical slices (end-to-end value) against horizontal layers. Then propose the split and wait for the approval, as `rules/split.md` says.

### Step 7: Write the files

Write them to their files before you name a next command, and read them back: what stays only in the conversation is lost when it ends. Write as `rules/spec-language.md` says, a brief in English first, as `en/brief.md` (`rules/writing.md`).

For each spec, `.sdd/specs/<feature-name>/brief.md`:

```markdown
# Brief: <feature-name>

## Problem
[who has the problem, what pain it causes]
## Current State
[what exists today, what's the gap]
## Desired Outcome
[what should be true when done]
## Approach
[chosen approach and why]
## Scope
- **In**: [what is included, one item per line, each ending with its source: (request) or (Q-03)]
- **Out**: [what is excluded, the same way]
## Boundary Candidates
- [responsibility seam]
## Out of Boundary
- [explicit non-goals this spec does not own]
## Upstream / Downstream
- **Upstream**: [existing systems/specs this depends on]
- **Downstream**: [likely consumers or follow-on specs]
## Existing Spec Touchpoints
- **Extends**: [existing features this work changes, if any]
- **Adjacent**: [neighbor specs or modules to avoid overlapping]
## Constraints
[technology, compatibility, or other constraints]
## User's Words
- First request, YYYY-MM-DD: "[the sentences exactly as the user wrote them]"
- [each later instruction, the same way]
## Baseline
- **Changes**: [existing features this spec changes, and whether they have a baseline]
- **New features**: [features this spec creates]
## Change Size
- **Size**: small | standard | large
- **Reason**: [the criterion in rules/change-size.md]
## Lean
- **Target**: yes | no
- **Reason**: [by the criteria of rules/lean.md]
## QA
- Interview record: `.sdd/specs/<feature-name>/qa/` (or: none)
```

A scope item that neither the request nor an answer covers is not written; ask instead. An item that removes something says what the user can no longer do.

Write the research to `.sdd/specs/<feature>/research.md`.

For several specs, or one spec with such small items beside it, write every brief, and `.sdd/steering/roadmap.md`. When a roadmap exists already, also for one spec, keep what is there and its completed items, add the new specs as a new phase, change scope or order only where it changed, and write the brief of the next spec only.

```markdown
# Roadmap

## Overview
[Project goal and chosen approach -- 1-2 paragraphs]
## Approach Decision
- **Chosen**: [approach name and summary]
- **Why**: [key reasoning]
- **Rejected alternatives**: [what was considered and why it was rejected]
## Scope
- **In**: [what the overall project includes]
- **Out**: [what is explicitly excluded]
## Constraints
[technology, compatibility, timeline, or other project-wide constraints]
## Boundary Strategy
- **Why this split**: [why these boundaries improve independence]
- **Shared seams to watch**: [cross-spec boundaries needing careful review]
## Direct Implementation Candidates
- [ ] small-item-a -- [why it needs no spec]
## Specs (dependency order)
- [ ] feature-a -- [one-line description]. Dependencies: none
- [ ] feature-b -- [one-line description]. Dependencies: feature-a
- [ ] feature-c -- [one-line description]. Dependencies: feature-a, feature-b
## QA
- [path of the interview record]
```

Take each `brief.md` and `research.md` through the steps of `rules/writing.md`, commit the files by path, and push the branch.

### Step 8: Hand over

Tell the user what will be made and in what order, with the decisions above. Name the next command and stop; do not run it: the skill `spec-init <feature>`, for several specs the first in the order. The skill `spec-quick <feature>` when the user explicitly wants to continue at once, the skill `spec-batch` only when the user wants all specs at once. Also mention the skill `orchestration`, which carries the specs to the end.
