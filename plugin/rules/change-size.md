# Change Size: Which Documents a Spec Gets

| Size | Documents before implementation |
|---|---|
| `small` | `requirements.md` only; progress is kept in `implementation.md` |
| `standard` | `requirements.md`, `design.md`, `tasks.md`; the design has the four required sections and any other the implementer needs |
| `large` | the same, with every section of the design template |

The four required sections: Boundary Commitments, File Structure Plan, Design Decisions, Testing Strategy.

## Criteria

**`large`** when either holds, however few files it touches:
1. It contains a decision that is hard to reverse: the format or place of stored data another version must read, a contract with someone outside this repository, user authentication, or the deployment mechanism.
2. It defines or changes a seam between this spec's feature and a feature another spec owns: an interface both depend on, or a data shape they share. Using an existing interface as it stands does not count.

**`small`** when neither holds and the change touches at most 5 files, not counting tests and the spec's own folder.

**`standard`** otherwise. When it is unclear whether a change is `large`, it is `large`. When it is unclear whether it is `small`, it is `standard`.

## Deciding and recording

- Discovery decides the size when it writes the brief (`## Change Size`), and the skill `kiro-spec-init` copies it to `spec.json` as `change_size` and `change_size_reason`. Without one, the skill `kiro-spec-design` decides between `standard` and `large`.
- It is a classification by rule. Report the size and its reason; do not ask the user to choose.
- The user may name another size: `small` until the requirements are approved, `standard` or `large` until the tasks are written (for a `small` spec, until its implementation is complete). Record it with the user's instruction as the reason, and keep it. When a criterion contradicts it, say so in the report.

## Raising the size

- The skill `kiro-spec-design` raises `standard` to `large` as soon as a criterion holds.
- The skill `kiro-impl` stops a `small` spec when the change goes over 5 files or a `large` criterion appears. It commits what is verified, sets the new `change_size` and reason, sets `ready_for_implementation` to `false`, notes in `implementation.md` what was found and what is already built, and points to the skill `kiro-spec-design`. The approved requirements stay. The design and tasks then build on the commits already made, and the first review and the final validation include them.
- If the user named `small`, ask before switching.
