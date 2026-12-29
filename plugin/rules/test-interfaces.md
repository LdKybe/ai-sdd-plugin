# Test Interfaces: What Tests Go Through, from the Design to the Implementation

Contents: Design · Tasks · Implementation · Review

The design lists the interfaces tests go through and the boundaries they replace. The first task builds those interfaces with fixed values. Each later task sees its tests fail against the fixed values before it implements the behavior. `test-rules.md` says how a test itself is written.

A test fails against the interface's fixed value (for an interface that already existed, against its present behavior), not with a flag turned off. No flag is added.

## Design

The `## Testing Strategy` of `design.md` starts with the two tables below, as `### Test Interfaces` and `### Test Boundaries`. After them, say what verifies each acceptance criterion: every item names the behavior it checks, the interface it is checked through, the test or check that shows it, and the requirement IDs it covers, and every requirement ID appears on at least one item. A `small` spec has the same two tables in `implementation.md`.

#### Test Interfaces

The interfaces this spec's tests are written against. Tests call these and nothing behind them; tasks, implementation, review, and validation all read this table.

| Interface | Contract | Status | Fixed value | Calls | Requirements |
|-----------|----------|--------|-------------|-------|--------------|
| `report.main` | `main(argv, deps) -> int`; the function the `report` command hands its arguments to; writes the report to stdout | Extended | `"SKELETON report"` on stdout when `--format json` is given | — | 1.1, 1.2, 2.1 |

- **Interface**: the outermost function of the feature, by the name the code uses: the function an HTTP route, a command launch, or a screen event hands the request to (for a feature whose behavior is the screen, the screen's component). Tests call it in their own process. No inner function is listed; a shared module may list its own outermost function (`rules/test-rules.md`, "Entry points").
- **Contract**: inputs, outputs, and errors, as far as a test needs them. When a `large` design states the contract under `Components and Interfaces`, write where it is there instead of repeating it.
- **Status**: `New` (a new entry point), `Extended` (an existing entry point that gets a new input, option, or path), or `Existing` (the shape of the entry point stays; only its behavior changes).
- **Fixed value**: for `New` and `Extended`, the value the skeleton returns before the real implementation exists. An `Extended` interface returns it only when the added input, option, or path is used. An interface that returns what another listed interface (a shared module's) gives it has `passes on <interface>`. `Existing` has `—`.
- **Calls**: the interfaces of this table that this one calls, so that the chain from the feature's function to the shared modules it calls can be followed. `—` when it calls none.
- **Requirements**: the requirement IDs whose behavior is verified through this interface.

A spec that adds or changes no code interface has one line in place of the table: `No test interface: <reason>`.

#### Test Boundaries

The places where the feature's code leaves its process. Tests replace these and nothing else; a few tests cross each one for real (`rules/test-rules.md`, "Boundaries and fakes").

| Boundary | Real check | Fake | Requirements |
|----------|------------|------|--------------|
| Starting a process (`deps.run`) | one test that runs a short real command and reads its output | a `run` that returns a fixed output and exit code | 1.1, 2.1 |
| Clock (`deps.clock`) | none | a fake clock the test advances | 2.1 |

- **Boundary**: one of four kinds (starting another process, writing a file, the network and HTTP ports, the clock), and the parameter, object, or function the code crosses it through.
- **Real check**: the few tests that cross the boundary for real; they carry the mark `boundary`. `none` when no test needs to, for example a clock that is only passed through.
- **Fake**: what every other test puts in place of the boundary.
- **Requirements**: the requirement IDs whose tests use the boundary.

A spec whose code crosses no boundary has one line in place of the table: `No test boundary: <reason>`.

### Writing the interfaces table

- The `### Test Interfaces` table lists, for each behavior, the outermost function of the feature: the function an HTTP route, a command launch, or a screen event hands the request to. Tests call it directly in their own process. The HTTP route, the command run as a process, and the network port are not entry points; they are boundaries in `### Test Boundaries`. For a feature whose behavior is the screen, the entry point is the screen's component, rendered in the test's process.
- No inner entry point is added, for many input combinations or any other reason. A behavior that no listed entry point reaches means an entry point is missing: list the outermost function that reaches it. A module that several features share may list its own outermost function, to test that module's behavior; it is not listed as a way into a feature that uses it. Helper functions that exist for the implementation's convenience stay off the list.
- `Status`: `New` is an entry point that does not exist yet. `Extended` is an existing entry point that gets a new input, option, or path. `Existing` keeps its shape and changes only its behavior.
- `Fixed value`: every `New` and `Extended` interface gets the value its skeleton returns before the real implementation exists. Choose a value of the right type that no Testing Strategy item expects and that a reader recognizes as a skeleton. Do not choose an empty value (an empty list, `0`, an empty string): the "no data" case usually expects it, and a test that expects the fixed value passes before anything is implemented. An `Extended` interface returns the fixed value only when the added input, option, or path is used, and behaves as before otherwise. An interface that returns what another listed interface (a shared module's) gives it has `passes on <interface>`.
- `Calls` names the listed interfaces each one calls, so that the chain from the feature's function to the shared modules it calls has no break.

### Writing the boundaries table

- The `### Test Boundaries` table lists every place where the feature's code leaves its process, of four kinds: starting another process, writing a file, the network and HTTP ports, and the clock. A feature that crosses none writes `No test boundary: <reason>` in place of the table.
- Per boundary: `Boundary` (the kind, and the parameter, object, or function the code crosses it through), `Real check` (the few tests that cross it for real and carry the mark `boundary`, or `none`), `Fake` (what the other tests put in its place), `Requirements`.
- A boundary the code crosses is designed so that a test can replace it (passed in, or reached through one object or function). Only the listed boundaries are replaced; everything inside the process stays real.
- A behavior that waits for time (a timeout, a delay, a retry interval, an expiry, a measured duration) lists the clock, so that its tests advance a fake clock instead of waiting.

### Checks before `design.md` is written

- **Testing Strategy covers the criteria**: the testing strategy names concrete cases, and, when the design has a `### Test Boundaries` table, each boundary in it has the fewest marked real checks that show it behaves as its fake assumes (no list of end-to-end paths through real processes). Every acceptance criterion has an item that says what verifies it.
- **Test interfaces settled**: the Testing Strategy starts with `### Test Interfaces`, holding the table or the line `No test interface: <reason>` with a real reason. With the table: every Testing Strategy item names an interface of the table; every `New` and `Extended` interface has a fixed value (or `passes on <interface>`), and no fixed value equals a value that an item expects; following `Calls` from the outermost interface reaches every `New` and `Extended` interface without a break; every listed interface is the outermost function of the feature or of a shared module, with no inner function listed ("Writing the interfaces table"). After it comes `### Test Boundaries`, holding the table or the line `No test boundary: <reason>` with a real reason. With the table: every boundary is one of the four kinds and names what the code crosses it through, has a `Fake`, and has a `Real check` (or `none` with a reason a reader can see, such as a clock that is only passed through); every place where the design's code starts a process, writes a file, uses the network or an HTTP port, or waits for time is in the table.

## Tasks

Tasks follow this phase order:

1. **Foundation**: environment setup, test infrastructure, shared utilities, database schema, configuration
2. **Skeleton**: the new and extended interfaces of the design, returning fixed values and wired end to end (see "Skeleton task"; only when the design has such interfaces)
3. **Core**: the feature itself, built behind the interfaces the skeleton connected (parallel-capable tasks sit here)
4. **Integration**: connections the skeleton did not make: wiring to other features, external systems, and components outside the interface list
5. **Validation**: tests that cross the finished behaviors through the design's test interfaces, and regression checks (the edge cases of one behavior are tested in the task that builds it)

Setup placed early keeps later tasks from being blocked. The skeleton connects the interfaces before any behavior exists, so each Core task fills in behavior behind an interface that is already reachable from the outside, and no code is left orphaned; integration tasks wire whatever the skeleton does not cover. Tasks respect the boundaries of `design.md`: its Boundary Commitments and File Structure Plan, and the Architecture Pattern & Boundary Map and interface contracts when the design has them.

An executable task stays inside one responsibility boundary. Work that must cross boundaries becomes the skeleton task or an explicit integration task, so cross-boundary coordination is never hidden inside a task that looks local.

```markdown
- [ ] 2. Skeleton: interfaces with fixed values, wired end to end
- [ ] 2.1 Sub-task description
  - The interfaces built, each returning its fixed value; no implementation behind them
  - Observable completion condition: the fixed value is visible from the outermost interface
  - _Boundary: API Layer, AuthService_
  - _Interfaces: POST /auth/login, AuthService.login_
  - _Requirements: Y.Y, Z.Z_

- [ ] 3. Core feature A
- [ ] 3.1 (P) Sub-task description
  - Detail items...
  - Observable completion condition
  - _Boundary: API Layer_
  - _Interfaces: POST /auth/login_
  - _Requirements: Y.Y_
```

### Skeleton task

The skeleton task (a tracer-bullet task) builds every interface whose `Status` is `New` or `Extended` in the design's `### Test Interfaces` table so that it returns its `Fixed value`, and wires them to each other as `Calls` says. Later tasks write their tests against these interfaces and watch them fail on the fixed values before implementing.
- **When**: the table has at least one `New` or `Extended` interface. A design whose interfaces are all `Existing`, or that has no table (`No test interface: <reason>`), gets no skeleton task.
- **Where**: after the Foundation tasks when there are any, and before every Core task. It is the first task only when nothing has to be set up before the interfaces can run.
- **What it contains**: the interfaces in their designed shape, each returning its fixed value (an `Extended` interface only when the added input, option, or path is used; `passes on <interface>` returns what the inner interface gives), and the wiring between them. No real implementation: no rule, calculation, persistence, or validation behind an interface belongs here, and neither do tests. Say in the task description that it builds the interfaces with fixed values and implements nothing behind them.
- **Completion condition**: the fixed value is visible from the outermost interface when it is actually run: on the screen when the feature has one, otherwise in the response or output of the outermost API, command, or function.
- **Size**: normally one sub-task that crosses the boundaries the interfaces live in. When it does not fit in 1–3 hours, split it from the outermost interface inward, so that after each sub-task the outermost interface still runs and shows a fixed value.

### Tests

A test that verifies a behavior is written in the task that builds that behavior, before its implementation; it is not split off into a later task. A task that only writes tests is allowed in two cases: tests in the Validation phase that cross behaviors already built, and optional test tasks (`- [ ]*`).

The real check of a boundary (`Real check` in the design's `### Test Boundaries`) is written in the task that builds the code crossing that boundary, carries the mark `boundary`, and is kept to the fewest the design names. No task adds end-to-end tests that run real processes or ports beyond those. Tests follow `rules/test-rules.md`.

### The annotation `_Interfaces:_`

When the design has a `### Test Interfaces` table, a task that adds or changes behavior carries `_Interfaces: <names>_`: the interfaces of the table that its tests go through. On a skeleton task it lists the interfaces the task builds. Like `_Contracts:_`, it is a reference to a unit of the design, written with the names the table uses; it is not a copy of the contract. The implementer writes the task's tests against these interfaces only, and the reviewer compares the tests in the diff with them.

### Checks before `tasks.md` is written

Every `New` and `Extended` interface is built by a skeleton task that comes before the Core tasks; no skeleton task contains real implementation or tests; every task that adds or changes behavior has `_Interfaces:_` naming interfaces of the table, and writes its own tests.

## Implementation

- **Skeleton**: build the listed interfaces so that they return their fixed values, and wire them end to end. Implement nothing behind them, and write no tests. Run the outermost one and see the fixed value.
- **Behavior**: RED, GREEN, REFACTOR.
  - RED: write the tests first and run them. RED counts only when a test fails at an assertion, on the difference between what it expects and what the interface returns now. A failed import or a missing name does not count. A test that passes at once does not test the new behavior; rewrite it. The exception is a check of something an earlier task already wired: keep it and say so in `Red:`. Keep the output.
  - GREEN: the simplest code that passes and follows the design.
  - REFACTOR: improve the structure. The tests pass unchanged.
- **Tests only**: write them through the listed interfaces. They may pass at once.
- **No behavior** (configuration, refactoring, documents, the look of a screen that a prototype shows): make the change. All tests pass; the look is shown by the comparison (`rules/prototype.md`).

A `small` spec goes through skeleton and then behavior inside its one item.

Tests call only the interfaces in the design's Test Interfaces table and replace only the boundaries in its Test Boundaries table. If a behavior cannot be reached that way, the design lacks an interface; do not test an inner function.

## Review

A skeleton task is reviewed for the reverse of the usual: fixed values and wiring only. The checks of RED evidence, of whether the tests prove the behavior, and of failure handling do not apply to it, and it only has to make the interfaces its requirements will go through reachable. For every other task that changes behavior, the `Red:` line shows an assertion failing for the right reason, and `n/a` rejects. In every other task, no fixed value is left in behavior the task owns.
