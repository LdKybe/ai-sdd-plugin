---
name: kiro-spec-batch
description: Create complete specs (requirements, design, tasks) for all features in roadmap.md using parallel subagent dispatch by dependency wave.
allowed-tools: Read, Glob, Grep, Agent
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-spec-batch

Write the requirements, design, and tasks of every pending feature under `## Specs (dependency order)` in `.kiro/steering/roadmap.md`, one subagent per feature, and check the specs against each other. Use it only when the user asked for all specs at once. For one after the other, use the skill `kiro-orchestration`.

Stay the coordinator: read the roadmap and check that files exist; the subagents do the writing.

## Step 1: Read the roadmap

1. Without `roadmap.md`, stop and point to the skill `kiro-discovery`.
2. From `## Specs (dependency order)`, take each feature's name, line, dependencies, and state. Skip what is `[x]` or has a `tasks.md`.
3. `## Existing Spec Updates` and `## Direct Implementation Candidates`, if present, are context only, for the order and the review of Step 4. They are not part of the waves; leave them as they are.
4. When a pending feature has no `.kiro/specs/<feature>/brief.md`, stop, list them, and point to the skill `kiro-discovery`. When the dependencies form a cycle, show it, say that the order in `roadmap.md` has to be fixed, and stop.

## Step 2: Build the waves

A feature belongs to the first wave after everything it depends on. Show the plan: the features per wave, the totals, and the items that are not part of the batch.

## Step 3: Run each wave

Start a wave only when the ones before it are finished, apart from features that are held or have failed. Launch the subagents of a wave twice, each time one per feature and all in parallel. In the prompts, write the absolute path of this plugin's folder for `<plugin>`:

**First, the requirements:**

```
Write the specification of feature "{feature-name}" up to its requirements.
Bind the feature argument in each phase to "{feature-name}" (including `$1` or `{feature}` references).

1. Read .kiro/specs/{feature-name}/brief.md and .kiro/steering/roadmap.md.
2. For each phase, read the skill's SKILL.md and follow it completely, with its templates, rules, and review gates:
   a. Initialize: <plugin>/skills/kiro-spec-init/SKILL.md, with the brief as the project description, in the brief's folder. If spec.json already exists, use that spec without initializing it again or renaming it; later phases may update their own files.
   b. Requirements: <plugin>/skills/kiro-spec-requirements/SKILL.md
3. If a review fails or needs a person, stop, report it, and do not set that phase's approval to true. A phase that succeeds records its approvals as its skill says.
4. Return the list of files, the number of requirements, components, and tasks written, the requirement areas, and what the user will no longer be able to do.

This has priority over what the skills say, because other specs are being written at the same time: change only `.kiro/specs/{feature-name}/`, do not set up a branch or a worktree, and do not commit. If a question for the user is open, stop and return its number. If you need a subagent and cannot launch one, return `HELPER_NEEDED` with its full prompt. The plugin's folder is <plugin>; `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` in the files you read are in it.
```

**Then ask the user** in one message: every open question of the wave, and for each finished feature its requirement areas and what the user will no longer be able to do. Record the answers and the approvals (`rules/qa-record.md`). When the user gave `-y`, the requirements are approved in advance; the questions are not.

**Second, for the approved features, the design and the tasks:** the same prompt, with "Write the design and the tasks of feature "{feature-name}"; its requirements are approved." as its first line, and in place of a and b:

```
   a. Design: <plugin>/skills/kiro-spec-design/SKILL.md with the arguments "{feature-name} -y", including the design review
   b. Tasks: <plugin>/skills/kiro-spec-tasks/SKILL.md with the arguments "{feature-name} -y", including the task review
```

- **`HELPER_NEEDED`**: launch the subagent it describes yourself, then launch the feature's subagent again with the result.
- **Held**: a feature with an open question, without approval, or that failed waits, with everything that depends on it.
- **A `small` feature** (`rules/change-size.md`) is finished with its requirements: do not expect a `design.md` or `tasks.md` of it.
- **After each wave**: check that every feature has `spec.json`, `requirements.md`, `design.md`, and `tasks.md`, commit each feature's folder yourself, one commit per feature, and say which features of the wave are complete and that their files were checked.
- **A feature that fails** stops neither the others of its wave nor later waves. Report it, and suggest the skill `kiro-spec-quick <feature> --auto` for it.

## Step 4: Review across specs

Launch one fresh subagent. This catches what the reviews of single specs cannot.

```
You are a cross-spec reviewer. Read all generated specs and check that they are consistent with each other.

Read .kiro/steering/roadmap.md, and of every feature in it: design.md (the main source: interfaces, data models, architecture), requirements.md (headings and acceptance criteria), and tasks.md (only the _Boundary:_ lines).

Check:
1. Data models: entities (tables, types, interfaces) that several specs use have the same fields, types, and relationships.
2. Interfaces: what one spec produces and another consumes (APIs, events, shared state) matches exactly, with request and response shapes, event payloads, and error codes.
3. No capability is specified in more than one spec.
4. Dependencies: every design names the right upstream specs, and none is missing from roadmap.md.
5. Names of components, files, API routes, and tables are consistent.
6. Shared concerns (authentication, error handling, logging, configuration) are handled in one spec and referenced by the others.
7. The _Boundary:_ lines divide the codebase cleanly; no file is claimed by several specs.
8. No spec absorbed work the roadmap lists under Existing Spec Updates or Direct Implementation Candidates.
9. Responsibility seams are clean: no shared ownership, a coherent dependency direction, and enough revalidation triggers to catch effects downstream.
10. No spec holds several independent seams that should be split.

Return:
- CONSISTENT: [areas that are well aligned]
- ISSUES: [each issue: which specs, what is inconsistent, suggested fix]
- If there are none: "All specs are consistent. Ready for implementation."
```

- **Critical or important issues**: launch a subagent per affected spec to apply the suggested fixes, and review again, at most 3 rounds. When the split itself is wrong (for example, boundaries overlap, or one spec holds several independent seams), do not patch it in the specs: stop and go back to the skill `kiro-discovery`.
- **Minor issues only**: report them and go on.

## Step 5: Finish

Check phase and approvals in each `spec.json`, mark the completed features `[x]` in the roadmap, and commit it. Report per feature the number of requirements, design components, and tasks, or why it is held or failed; the totals; the result of the review across specs, with the issues found and fixed; and what is left under the other two roadmap sections. Next: review the specs, then the skill `kiro-impl <feature>`.
