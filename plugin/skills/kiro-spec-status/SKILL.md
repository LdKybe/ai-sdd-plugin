---
name: kiro-spec-status
description: Show specification status and progress
allowed-tools: Read, Glob, Grep
argument-hint: <feature-name>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-status

Show where a spec stands, what comes next, and what blocks it. Read only; change nothing.

**Without a name**, or with a wildcard, list every spec in `.kiro/specs/` with its status: the ones that wait for the user first, the archived ones (`archived_at` in `spec.json`) only as a count at the end.

**With a name**, read what exists of the spec's folder and `.kiro/steering/roadmap.md` when the spec appears in it. If there is no such spec, say so and list the ones that exist. Report in the language of `spec.json`, easy to scan, with emojis for status:

1. **Phase and progress**, with the approvals, the change size, and whether it is a Lean target, with the reasons. Name files that are missing.
2. **Waiting for the user**: the approval of the requirements, and each question of `qa/` that is not settled, with its number and title.
3. **Completion** per phase, in percent: the number of requirements and criteria; whether the design has its architecture, components, diagrams, and boundary sections; tasks done and total (`- [x]`, `- [ ]`). For a `small` spec (`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`), the item of `implementation.md` in place of design and tasks.
4. **Boundary**: upstream and downstream, out of boundary, allowed dependencies, and neighbors, from the brief (`Boundary Candidates`, `Upstream / Downstream`, `Existing Spec Touchpoints`), the design (`Boundary Commitments`, `Out of Boundary`, `Allowed Dependencies`, `Revalidation Triggers`), and the roadmap (dependencies, `Existing Spec Updates`).
5. **Revalidation**: the specs, neighbors, and design notes that affect the rollout that may have to be checked again when this spec changes. Say so when the spec looks too broad and may need a split in the roadmap or the design instead of more local repair.
6. **Baseline**: whether it is reflected into `.kiro/baseline/` (`baseline_reflected` in `spec.json`), and other specs not reflected yet that change the same features (their `_Baseline:_` marks).
7. **Blockers**, and the **next command**:

| State | Next |
|---|---|
| only a brief | `/sdd:kiro-spec-init` |
| initialized or drafted | `/sdd:kiro-spec-requirements` |
| `prototype` is `requested` or `accepted` | `/sdd:kiro-prototype` |
| `prototype` is `shown` | the user tries it |
| `prototype` is `recorded` | `/sdd:kiro-spec-requirements` |
| requirements written | the user's approval |
| requirements approved | `/sdd:kiro-spec-design`; for a `small` spec `/sdd:kiro-impl` |
| design written | `/sdd:kiro-spec-tasks` |
| tasks unfinished | `/sdd:kiro-impl` |
| tasks finished | `/sdd:kiro-validate-impl` |
| `phase` is `implementation-complete` | `/sdd:kiro-reflect` |
