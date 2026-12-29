# Prototype: Agreeing on the Result Before the Requirements Are Approved

Optional, for a spec that changes what a screen shows. Between the draft of the requirements and their approval, a working version of what was asked for is built, tried by the user, changed until they accept it, and recorded as pictures. From then on the pictures, not a description of them, say how the result looks.

**A prototype is software that runs**, made with the technology of the product: the user goes through the task from beginning to end, and what they enter is kept, changed, and shown again. A page that only looks like the product is not one. The pictures and the report are the record of a prototype, never a stand-in for it.

Nothing here applies to a spec without `prototype` in its `spec.json`.

## When

- The user asks for one, at any time before the requirements are approved, or chooses it when the requirements wait for approval. Whoever asks for that approval offers it in one line when the spec changes a screen. No answer to the offer is needed.
- The requirements are drafted first (`phase: "requirements-generated"`), so that the prototype has a scope.
- The user can drop it at any time: set `dropped`, and the requirements wait for approval as they are.

## State

`prototype` in `spec.json`:

| Value | Means | Next | Set by |
|---|---|---|---|
| `requested` | to be built, or to be changed | the implementer builds it | spec manager, when the user asks |
| `shown` | the user has the link | the user tries it | implementer |
| `accepted` | the user said, in their own words, that this is it | the implementer records it | whoever the user told |
| `recorded` | pictures, record, and report are committed | the designer takes it into the requirements | implementer |
| `in-requirements` | the requirements point to it | the approval, as usual | designer |
| `dropped` | not used | the approval, as usual | spec manager |

Someone who runs the skills directly, without the roles, does each step in turn.

## Branch

The code is on `prototype/<name>`, made from `spec/<name>`, in the worktree `<MAIN>.worktrees/<name>.prototype` (`git worktree add <folder> -b prototype/<name> spec/<name>`; `workspace.md` says what `<MAIN>` is and what a new worktree lacks). **It is never merged**, neither into the spec's branch nor into the default branch, and no commit is taken over from it. The record goes into the spec's folder on `spec/<name>`. The branch stays after the spec is done; the worktree goes once the prototype is recorded, or, while the link runs from it, once it is taken down. Push both branches after each commit.

## Record

`.kiro/specs/<name>/prototype/`:

- `index.md`, from `templates/specs/prototype.md`: what the agents read
- one picture per screen, state, and width: `<screen>-<state>-<width>.png`
- `data/`: the sample data the pictures were taken with
- `report.html`: the same content for the user to look at

## From the prototype to the requirements

- **Look**: one criterion per screen, which names its pictures by their path from the top of the repository, each with its state, and does not describe them: `The app shall show <the screen> as in <path> (<state>), <path> (<state>) (prototype)`. A description of a picture loses what nobody thought of describing.
- **Behavior** the user confirmed is written as a criterion of its own.
- **`(prototype)` is a source** (`requirement-sources.md`) for how a screen looks in an accepted picture, and for the user's words quoted in `index.md`. A behavior, a state, or a function that goes beyond the draft and that the user did not speak about is a proposal, asked as such, also when a picture shows it. The pictures of a state the user turns down are not named. What `index.md` lists as undecided is asked too where it changes what the user will see.
- **What the prototype does not show is not decided by it.** Missing behavior, states, and existing functions follow the requirements and `behavior.md`. Something the app has today and the prototype lacks is not a removal: ask, when the prototype leaves no place for it.
- When the prototype changed the scope, decide the change size again (`change-size.md`).

## From the requirements to the code

- **Whoever designs, plans, builds, reviews, or validates a screen opens its pictures**, and does not work from a summary of them.
- **The result looks and behaves like the prototype unless something else was agreed.** What is designed anew is how it is built: structure, state, data access, error handling, tests. Being different from the prototype is not an aim.
- Wording, values (colors, sizes, spacing), arrangement, and markup may be taken over as they are (`git show prototype/<name>:<file>`). What is taken over is new code: it fits the design and goes through tests and review like any other. A plain mistake in it is not taken over: follow the requirement, and report it.
- A departure the designer finds necessary is asked in the QA record, all of them in one round, with the reason and what the user will see instead.
- The skeleton shows the screens in the arrangement of the pictures, with the data in `data/` as fixed values; the tests use other data, so that they fail against it. When the first screen can be seen, show it to the user next to its picture and go on without waiting: on a dashboard by a comment on the issue, otherwise in what you return.

## Comparing

After a task that changes a screen with a picture, in its review, and at the final validation: open the screen with the data in `data/`, in the same state and at the same width, take a picture, open both, and go through them part by part. Each difference is one of these:

| Difference | Result |
|---|---|
| agreed: a requirement, a settled question | none |
| not shown in the prototype | none; the requirements and `behavior.md` decide |
| small: spacing, size, or shade slightly off, with the same parts in the same places | reported |
| large: a part, wording, state, or step missing, added, or changed; another arrangement or style | fixed. In a review it rejects; at the final validation it is `NO-GO` |

Whoever wrote the screen fixes a small difference too when that is quick. Where no picture can be taken, say so: the comparison is then not passed, and at the final validation it is `MANUAL_VERIFY_REQUIRED`.
