# Design Review Gate

Checks to run on the draft before `design.md` is written. Repair what is local to the draft. A check that cannot pass because the requirements are ambiguous, contradictory, or underspecified is not repaired by inventing design detail: write the point as a judgment question into the QA record (`rules/qa-record.md`), stop, and return to the requirements phase.

The checks come in two groups. The first applies to every design. The second applies to the sections a design contains: a `large` design contains every template section, so all of it applies there, and a `standard` design is checked on the sections it includes; a section it left out is not a finding (`rules/change-size.md`).

## Every design

### Mechanical checks

These break task generation and validation when they fail, so verify each one by scanning the draft:
- **Requirements traceability**: list every numeric requirement ID in `requirements.md` and find each one in the draft. In a design with a Requirements Traceability table, each ID is in the traceability mapping, backed by a concrete component, contract, flow, data model, or operational decision. In a design without the table, each ID is on the File Structure Plan entry or Design Decision that realizes it and on the Testing Strategy item that verifies it.
- **Boundary section populated**: `Boundary Commitments`, `Out of Boundary`, `Allowed Dependencies`, and `Revalidation Triggers` hold real content, not placeholders.
- **File Structure Plan populated**: concrete file paths, no "TBD".
- **Boundary and file structure agree**: the files do not imply broader ownership than the boundary section claims.
- **Design Decisions populated**: each entry states what was decided, why, and what was not chosen, and can be understood without `research.md`. In a `large` design, the decision that made the change large is among them. Build-vs-adopt decisions that shape the design are in `design.md`.
- **Testing Strategy covers the criteria**: the testing strategy names concrete cases, and, when the design has a `### Test Boundaries` table, each boundary in it has the fewest marked real checks that show it behaves as its fake assumes (no list of end-to-end paths through real processes). Every acceptance criterion has an item that says what verifies it.
- **Test interfaces settled**: the Testing Strategy starts with `### Test Interfaces`, holding the table or the line `No test interface: <reason>` with a real reason. With the table: every Testing Strategy item names an interface of the table; every `New` and `Extended` interface has a fixed value (or `passes on <interface>`), and no fixed value equals a value that an item expects; following `Calls` from the outermost interface reaches every `New` and `Extended` interface without a break; every listed interface is the outermost function of the feature or of a shared module, with no inner function listed (`rules/design-principles.md`, Test interfaces). After it comes `### Test Boundaries`, holding the table or the line `No test boundary: <reason>` with a real reason. With the table: every boundary is one of the four kinds and names what the code crosses it through, has a `Fake`, and has a `Real check` (or `none` with a reason a reader can see, such as a clock that is only passed through); every place where the design's code starts a process, writes a file, uses the network or an HTTP port, or waits for time is in the table.

### Readiness

- **Boundary**: what the spec owns and does not own can be said in a few direct bullets, and the allowed dependencies are concrete enough that a reviewer can spot a violation later. Responsibility that looks shared between two areas without a clear seam, or a downstream assumption placed in an upstream component for convenience: stop and repair the draft before going on. Several independent seams that could move separately: stop without writing `design.md` and return the spec for splitting or roadmap discovery (as a judgment question when the split is the user's decision); forcing them into one design hides the seam from every later phase.
- **Existing behavior stays**: list what the draft removes, replaces, or no longer calls, from the File Structure Plan and the decisions, and find the item of the requirements' `## Behavior Removals` for whatever a user can see of it. Without one, change the draft so that the behavior stays; when it cannot, it is a judgment question. "Simpler", "replaced by", and "no longer needed" are not grounds (`rules/behavior.md`). Work that destroys or converts something git does not hold has a Design Decision that names what cannot be brought back.
- **Prerequisites**: requirements that bring an external dependency, runtime prerequisite, migration, observability need, security constraint, or performance target show up explicitly, with their rollout constraints, validation hooks, and failure modes.
- **Executability**: the design can be built as a sequence of bounded tasks without hidden prerequisites; boundaries meant for parallel work are visible; nothing exists only for hypothetical future scope; every section is specific enough for a task to reference.
- **Size still holds**: a `standard` draft meets neither criterion of `change-size.md`: it contains no hard-to-reverse decision, and it neither defines nor changes a seam with another spec's feature. If it meets one, raise the size to `large` (step 5 of the skill) and run the gate again. A `standard` the user named is kept instead: the finding goes into the message that reports the design.

## The sections the design contains

- **No orphan components**: every component named in the design has a file in the File Structure Plan.
- **Architecture**: interfaces, contracts, state transitions, and integration boundaries are concrete enough that tasks can be assigned without guessing ownership.
