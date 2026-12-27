---
name: kiro-discovery
description: Entry point for new work. Interviews the user, researches, decides whether the work needs a spec and how many, and writes the brief and the roadmap.
argument-hint: <idea or request>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

Workspace: a spec is written and built on its own branch `spec/<name>` in its own git worktree, as `${CLAUDE_PLUGIN_ROOT}/rules/workspace.md` says. Set it up before writing the spec's first file, and work there.

# kiro-discovery

Turn a request into something the spec skills can continue from: `brief.md` per spec, and `roadmap.md` when there are several.

## Rules that always hold

- Judgment questions go into the QA record at `.kiro/specs/<work-name>/qa/` (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). While one is unsettled, do not go on to Step 7. The approach question of Step 5 goes into the same round as the others when it does not depend on their answers.
- While you wait for answers, keep the user's words and the research so far under `findings` in `interview.yaml`. They move to `brief.md` and `research.md` in Step 7.
- Whether to make a spec, how many, and how large is your decision by the rules here. Tell the user at the end; do not ask.
- Existing behavior stays unless the user asked to remove it (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`). If it cannot be kept together with the request, that is a question.
- Every request that needs a spec gets a new one, also when it changes an existing feature. A completed spec is never extended.
- Discovery ends by naming the next command. It does not write requirements.

## Steps

### Step 1: Look around

Read only the outline: the `spec.json` of each spec, which files exist in `.kiro/steering/`, `roadmap.md` if there is one, the top-level folders, and any QA record already open for this work.

### Step 2: Decide the path

- **No spec**: a bug fix, a config change, a simple refactoring, or a small addition that changes no requirement of an existing feature. Say so, recommend doing it directly, and stop.
- **One spec**: the request fits inside one responsibility boundary.
- **Several specs**: it spans several, or one spec would need 20 tasks or more. Small items that need no spec are listed separately.

Choose a kebab-case work name for the interview; for one spec, it is the feature's name. If the interview or the research shows another path fits better, change it in Step 6.

### Step 3: Load what the interview needs

Read `product.md` and `tech.md`, the requirements of neighboring specs, and `.kiro/baseline/<feature>/requirements.md` of each feature that changes. For a larger request, have a subagent explore the code and return a summary under 200 lines: stack, structure, conventions, and the areas the request touches.

### Step 4: Interview

Call the `grilling` skill with the Skill tool and interview that way: a tree of decisions, asked in rounds, each with a recommended answer, and with facts looked up by you. These points replace what grilling says:

- Questions are written into the QA record first, in the form `qa-record.md` gives.
- What steering, existing specs, or research already answers is not asked.
- Before you put a round to the user, walk through the finished thing as they would use it, first use to last, with concrete examples, and add what is still undecided. Check that the recommended answers work together and can be done, so that following all of them needs no second round.
- When every question is settled and nothing is left to ask, go on without asking for a final confirmation. The user confirms the understanding by approving the requirements.

Cover, in this order: who has the problem and what it costs them; what should be true when it is done; where the work could be split; what is out; what changes in existing features; what it depends on and what will depend on it; constraints. Ask only what you cannot infer.

After the first two are clear, run the "Similar systems" research of `rules/discovery-research.md` in this skill's folder.

### Step 5: Approaches

Run the "Technology options" research of the same file. Propose 2-3 approaches, each with how it works, pros, cons, effort, and the findings it rests on. Recommend one, and write the choice into the QA record as a question. Once it is settled, run the "Viability" check. If that finds a real problem, ask again.

Skip this step when the request leaves nothing to choose, and say so in the brief.

### Step 6: Settle the shape

Prefer small increments with clean seams. For several specs, decide the split and the order yourself: each spec is one boundary, and every dependency is stated. A removal of existing behavior is not created by moving parts between specs.

### Step 7: Write the files

For each spec, write `.kiro/specs/<feature>/brief.md` in the user's language, with these sections; `${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` says what stays in English:

```markdown
# Brief: <feature>

## User's Words
- First request, YYYY-MM-DD: "<the sentences exactly as written>"
- <each later instruction, the same way>

## Problem
## Current State
## Desired Outcome
## Approach
<the chosen approach and why>

## Scope
- **In**:
  - <one item per line, ending with its source: (request) or (Q-03)>
- **Out**:
  - <the same>

## Boundary Candidates
- <each place where the responsibility could be split>

## Out of Boundary
- <what this spec does not own, even though it is related>

## Upstream / Downstream
- **Upstream**: <what this depends on>
- **Downstream**: <what will depend on this>

## Existing Spec Touchpoints
- **Adjacent**: <neighboring specs or modules not to overlap with>

## Baseline
- **Changes**: <existing features this changes, and whether they have a baseline>
- **New features**: <features this creates>

## Constraints

## Change Size
- **Size**: small | standard | large
- **Reason**: <the criterion in ${CLAUDE_PLUGIN_ROOT}/rules/change-size.md>

## Lean
- **Target**: yes | no
- **Reason**: <which rule can be stated as formulas and one condition about it, or why there is none (${CLAUDE_PLUGIN_ROOT}/rules/lean.md)>

## QA
- Interview record: `.kiro/specs/<work-name>/qa/` (or: none)
```

An item of the scope that neither the request nor an answer covers is not written; ask instead. An item that removes something says what the user can no longer do.

Write the research to `.kiro/specs/<feature>/research.md`, as `rules/discovery-research.md` says.

For several specs, also write `.kiro/steering/roadmap.md`, or add a phase to it and keep what is there:

```markdown
# Roadmap

## Overview
## Approach Decision
- **Chosen**:
- **Why**:
- **Rejected alternatives**:

## Scope
- **In**:
- **Out**:

## Constraints

## Boundary Strategy
- **Why this split**:
- **Shared seams to watch**:

## Direct Implementation Candidates
- [ ] <item> -- <why it needs no spec>

## Specs (dependency order)
- [ ] feature-a -- <one line>. Dependencies: none
- [ ] feature-b -- <one line>. Dependencies: feature-a

## QA
- Interview record: `.kiro/specs/<work-name>/qa/`
```

Have each `brief.md` and `research.md` reviewed for wording (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`), then commit the files by path.

### Step 8: Hand over

Tell the user in plain words what will be made and in what order, and each spec's change size and whether it is a Lean target, with the reasons. The user can still change both. Then name the next command: `/sdd:kiro-spec-init <feature>` for one spec, or for the first in the order. Mention that `/sdd:kiro-orchestration` can carry all of them to the end.
