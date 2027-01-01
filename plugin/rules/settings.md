# Project Settings

What the user decided about how this project is worked on, and the commands the skills run. Every file and key is optional. The templates in `templates/settings/` and `templates/steering/tech.md` show every key and its default.

| Place | Key | Decides | Used by |
|---|---|---|---|
| `.sdd/settings/settings.yaml` | `design.review` | whether the design is reviewed before the tasks are written | the designer |
| | `implementation.review`, `.implementer` | when a reviewer reviews, who implements | `impl` |
| | `lean.enabled` | whether Lean is used | `discovery`, `spec-design` (`lean.md`) |
| | `coverage`, `mutation`, `function_size`, `rules` | the quality gate: scope and limits | `review`, `validate-impl` (`quality.md`) |
| | `wording.max_reviews` | the most readers, and the most comparisons, of one document or question | everyone who writes documents and questions (`writing.md`) |
| `.sdd/steering/tech.md`, the commands | `targets` | how each group of source files is measured and tested | the same as the quality gate, and `dashboard.md` |
| | `behavior` | how old versions of rewritten tests are run | `validate-impl` (`behavior.md`) |
| `.sdd/settings/wording.yaml` | `review.documents`, `checks` | the documents that go through the steps, and what the vocabulary check searches for | everyone who writes documents and questions (`writing.md`) |

- **The commands** are the `yaml` block of `tech.md` whose first line is `# sdd-commands`. A script reads it: keep that line and the form of the template.
- **Order**: what the user says for this run, then the spec's own settings, then the file, then the default.
- **The spec's own settings**: `settings` in its `spec.json`, for that spec alone: `review` and `implementer` with the values under `implementation`, and `lean` (`on` or `off`, `lean.md`). A key that is missing follows the file.
- **Where to read**: run `git fetch origin`, then read the file as the default branch on `origin` has it (`git show origin/<DEFAULT>:.sdd/settings/<file>`; `<DEFAULT>` as in `workspace.md`): the user may have changed it on the dashboard. A change to the file in the main checkout (the parent of `git rev-parse --path-format=absolute --git-common-dir`) that is not on `origin` yet, committed or not, counts instead; say so. Without a remote, or when the fetch fails, read the main checkout.
- **A value that is not allowed, or a file that cannot be read**: use the default for that key and say so. For the keys of the quality gate and for `targets`, the check fails instead: a wrong limit must not pass.
- **Say what decided**: where a setting decided something, give its value and where it came from, such as "review: major (default)".
- **During the work**: read a setting again each time the step it decides begins, as the skill of that step says. What is already done is not done again for a new value.
- Never change a setting to make a check pass.

## Changing one

When the user asks for another way of working from now on, in the chat or on the dashboard (`dashboard.md`, `answers`), the file changes. For one run only, leave it alone. A setting of the project never goes onto a spec's branch: it would count only once the spec is merged.

1. `git fetch origin`, then `git worktree add --detach <MAIN>.worktrees/.settings origin/<DEFAULT>` (`<MAIN>`, `<DEFAULT>` as in `workspace.md`), and work there. When the main checkout holds a change to `settings.yaml` or `wording.yaml` that is not on `origin`, the user made it on their screen: commit it too (`view.md`). For another of these files, ask the user first what becomes of it. Without a remote, work in the main checkout.
2. Move the settings of old files first, if there are any (below).
3. Change the named values and nothing else; comments stay. A missing file gets `version: 1` and only the keys that are set. The vocabulary checks are a list that is written as a whole: `python <plugin>/scripts/sdd_wording.py set <that folder> <a file with the list as JSON>` replaces `checks` in `wording.yaml` and leaves the rest. To add one entry by hand to a file that has no `checks`, copy the list of the template into it first: a file's own list replaces the template's.
4. Commit by path as `chore(settings): <key> <old> -> <new>` (`chore(settings): vocabulary checks` for the list), and `git push origin HEAD:<DEFAULT>`. When somebody else pushed meanwhile, fetch, `git reset --keep origin/<DEFAULT>`, and make the change again on top. When the branch takes no direct push, push the commit as the branch `settings/<date and time>`, open a pull request, and tell the user that the setting counts once it is merged.
5. `git worktree remove <MAIN>.worktrees/.settings`, and say what changed.

## Old files

Until 0.22 the settings were spread over more files. A key that `settings.yaml` or the commands do not have is still read from its old place, and only then from the default:

| Old place | Now |
|---|---|
| `design.yaml`: `review` | `settings.yaml`: `design.review` |
| `impl-flow.yaml`: `review`, `implementer` | `settings.yaml`: `implementation.review`, `implementation.implementer` |
| `lean.yaml`: `enabled` | `settings.yaml`: `lean.enabled` |
| `quality.yaml`: `coverage`, `mutation`, `function_size`, `rules` | `settings.yaml`: the same keys |
| `quality.yaml`: `targets` | the commands in `tech.md`: `targets` |
| `behavior.yaml`: `tests`, `reason`, `exclude` | the commands in `tech.md`: `behavior.tests`, `behavior.reason`, `behavior.exclude` |
| `wording.yaml`: `review.max_reviews` | `settings.yaml`: `wording.max_reviews` |

Whoever changes a setting moves all of them in a commit of its own before the change, `chore(settings): move to settings.yaml and tech.md`: every key an old file sets, with its value and its comments; a key the new place already has keeps the new value. Then delete the old files, except `wording.yaml`, which only loses `max_reviews`. When `tech.md` is missing, create it with the commands alone. Compare every value before and after, and tell the user that the files moved. A file that cannot be read is not moved: tell the user.
