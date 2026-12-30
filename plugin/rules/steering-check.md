# Checking the Steering After a Spec

Every role reads `.sdd/steering/`, and no step of a spec writes it, except the commands in `tech.md` (`rules/settings.md`). So the reflector checks it once per spec, after the reflection, and changes it only with the user's approval. A full comparison of the steering with the whole codebase stays with the skill `steering`.

## The check

1. If `product.md`, `tech.md`, or `structure.md` is missing in `.sdd/steering/`, do not check. Say in what you return that the project has no core steering and that the skill `steering` creates it.
2. Read every `.sdd/steering/*.md` and `rules/steering-principles.md`.
3. Read what the spec changed outside `.sdd/`, in the spec's folder: `git diff --stat origin/<DEFAULT>...HEAD -- . ':!.sdd'` (`<DEFAULT>` as in `rules/workspace.md`; without a remote, `<DEFAULT>...HEAD`), then the changed files a statement of the steering could be about. In a project that is not a git repository, read the files `tasks.md` or `implementation.md` names.
4. Look only for what this spec made out of date:
   - the steering states something that the spec's changes removed or replaced
   - the spec brought in a pattern, a technology, or a convention that `rules/steering-principles.md` says belongs in the steering, and no file states it
5. Code that follows the patterns already written needs no update. Do not judge steering the spec did not touch.
6. Write nothing in `.sdd/steering/` during the check.

## What the reflector returns

- Nothing found: the line `Steering: no update needed`.
- Otherwise a section `## Steering updates proposed`, numbered. Each proposal has: the file and the heading; the present words, or `new`; the proposed words; and the change of this spec that is the reason (a file or a commit; for a proposal from `rules/process-review.md`, the lines of the process log).

The proposals do not hold up the spec: it is reflected and archived whether or not they are answered.

## Asking the user

Whoever talks with the user (the orchestrator, or a spec manager the user opened directly) shows every proposal in full and asks which ones to apply; applying none is a valid answer. When the user answers, the spec manager starts the reflector again for that spec with the proposals, unchanged, and the user's reply, word for word. Without an answer nothing is written.

A reflector that is an agent of an SDD dashboard asks in a comment on the spec's issue, as `rules/dashboard.md` says, and goes on when the user's comment answers.

## Writing what was approved

- Write only the proposals the user's own words approve, with the changes the user asked for. If the reply does not say clearly which ones, write nothing and return `QUESTION:`.
- Follow "Preservation" in `rules/steering-principles.md`: add, keep the user's sections, and note why.
- Change nothing else in `.sdd/steering/`, and no other file.
- Commit by path as `docs(steering): update after <spec>` and push.
