---
name: kiro-spec-batch
description: Write the specs of every pending feature in the roadmap, in dependency order, with one subagent per feature. Use only when the user asks for all specs at once.
argument-hint: "[-y]"
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-batch

Write the requirements, design, and tasks of every pending feature under `## Specs (dependency order)` in `.kiro/steering/roadmap.md`, and then check the specs against each other. To also build them, use `/sdd:kiro-orchestration`.

## Prepare

1. Read the roadmap. Skip features that are `[x]` or already have tasks. Stop if a pending one has no `brief.md`, or if the dependencies form a cycle.
2. Group the features into waves: a feature belongs to the first wave after everything it depends on. Show the plan.

## Run each wave

1. **Requirements.** Launch one `sdd:kiro-designer` subagent per feature, all in one message: "Write the spec `<feature>` up to its requirements, from its brief. Other specs are being written at the same time, so change only `.kiro/specs/<feature>/` and do not commit." When one returns `HELPER_NEEDED`, launch its helpers yourself and call the designer again with the results.
2. **Commit** each feature's folder yourself, one commit per feature.
3. **Ask the user** in one message: every open question, and for each finished feature its requirement areas and what the user will no longer be able to do. With `-y`, the requirements are approved in advance; the questions are not.
4. Record the answers and approvals (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). A feature with an open question or without approval is held, with everything that depends on it.
5. **Design and tasks.** Launch the designers again for the approved features, with the same limits, and commit their folders. A `small` feature is finished with its requirements.

Start a wave only when the features it depends on are finished. If one fails, let the others finish and report it.

## Review across specs

Launch one fresh subagent with the paths of all requirements, designs, tasks, and the roadmap. Ask it for contradictions only: the same data defined differently, interfaces that do not match, a capability in two specs, undeclared dependencies, a file claimed by two specs, and a spec that should be split. Have the designer of each affected spec fix what it finds and review again, at most three times. A wrong split goes back to `/sdd:kiro-discovery`.

## Finish

Mark finished features `[x]` in the roadmap and commit it. Report per feature: size, number of requirements and tasks, and what is held or failed and why. Next: `/sdd:kiro-impl <feature>`.
