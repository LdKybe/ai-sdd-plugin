# Baseline: the Current Requirements and Design of Each Feature

`.kiro/baseline/<feature>/` holds what a feature is now. A spec is a change to the baselines of the features it touches. Once its final validation passes, the skill `kiro-reflect` applies its differences to them.

A feature is named (kebab-case) for what it is to the user or the project, not for the spec that first touched it.

| File | Content |
|---|---|
| `requirements.md` | the requirements in force now |
| `design.md` | the design in force now, from `templates/baseline/design.md` |

`requirements.md` starts with the two header lines and then holds one block per requirement:

```markdown
# <feature title>: current requirements

Revision: 3
Next number: 8

## R-1: <title>
_From: <spec> requirement 2_
**Objective:** ...
#### Acceptance Criteria
1. ...

## Change History
| Revision | Spec | Added | Replaced | Removed |
|---|---|---|---|---|
```

- `Revision` counts reflections. `Next number` is the number the next added requirement gets.
- A requirement's number never changes and is never reused.
- The blocks hold only what is in force. History is in the table and in git.
- Only the skill `kiro-reflect` changes these files.

## Marking a spec's requirements

Every requirement carries one mark on the line right after its heading:

- `_Baseline: <feature> new_`: added to the feature
- `_Baseline: <feature> R-<number>_`: replaces that requirement as a whole, so write the whole new requirement

Requirements the spec removes go under `## Baseline Removals`: `- <feature> R-<number>: <reason>`. Leave the section out when there are none.

A requirement that changes two features is split in two. One spec touches one baseline requirement at most once.

## Fields in `spec.json`

| Key | Meaning |
|---|---|
| `baseline_start` | the commit the spec started from |
| `baseline_reflected` | `{"<feature>": <revision after reflecting>}` |
| `archived_at` | when the spec was archived |

## A feature with no baseline yet

There is no one-time migration. The first spec that changes the feature creates its baseline: gather the requirements still in force from the earlier specs that built it, or from the source when there are none, each with a `_From:_` line. Leave out what this spec replaces. Then apply this spec's requirements.

## When another change got there first

Compare each feature's `Revision` now with its revision at `baseline_start` (`git show <baseline_start>:.kiro/baseline/<feature>/requirements.md`). If they differ, read what the specs in between changed. Go on when this spec's differences still apply as written. When both changed the same requirement, or one this spec replaces is gone, stop: which one stays is the user's decision.
