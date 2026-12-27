---
name: kiro-spec-status
description: Show where a spec stands, what comes next, and what blocks it. Without a name, list every spec.
argument-hint: "[feature-name]"
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-status

Read only; change nothing.

**Without a name**: one line per folder in `.kiro/specs/`: name, phase, progress of its tasks, and what it waits for. Put the ones that wait for the user first, and leave archived specs to a count at the end.

**With a name**, read the spec's folder and `.kiro/steering/roadmap.md`, and report in the user's language:

1. **Phase**, change size, and whether it is a Lean target, with the reasons.
2. **Waiting for the user**: the requirements approval, and each unsettled question with its number and title.
3. **Progress**: tasks done and total, blocked ones with their reasons, and reviews still pending (`[x]` without `_Reviewed:_`). For a `small` spec, the item in `implementation.md`.
4. **Boundary**: what it depends on, what depends on it, and what is out of scope.
5. **Overlap**: other specs not reflected yet that change the same features (their `_Baseline:_` marks).
6. **Baseline**: reflected (feature and revision), or not yet.
7. **Next command.**

| State | Next |
|---|---|
| only a brief | `/sdd:kiro-spec-init` |
| initialized | `/sdd:kiro-spec-requirements` |
| requirements drafted | `/sdd:kiro-spec-requirements`, to finish the reviews |
| requirements written | the user's approval |
| requirements approved | `/sdd:kiro-spec-design`; for `small`, `/sdd:kiro-impl` |
| design written | `/sdd:kiro-spec-tasks` |
| tasks unfinished | `/sdd:kiro-impl` |
| tasks finished | `/sdd:kiro-validate-impl` |
| implementation complete | `/sdd:kiro-reflect` |

If the spec does not exist, say so and list the ones that do.
