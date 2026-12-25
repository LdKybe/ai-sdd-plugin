# Project Settings

`.kiro/settings/` holds what the user decided about how this project is worked on. Every file is optional. The templates in `templates/settings/` show every key and its default.

| File | Decides | Used by |
|---|---|---|
| `impl-flow.yaml` | who implements (`implementer`), when a reviewer reviews (`review`) | `kiro-impl` |
| `quality.yaml` | coverage, mutation testing, function size: scope and limits | `kiro-review`, `kiro-validate-impl` (`quality.md`) |
| `lean.yaml` | whether Lean is used (`enabled`) | `kiro-discovery`, `kiro-spec-design` (`lean.md`) |
| `wording.yaml` | the wording review: rounds, documents, words to avoid | everyone who writes documents (`wording-review.md`) |
| `behavior.yaml` | how old versions of rewritten tests are run | `kiro-validate-impl` (`behavior.md`) |
| `rules/qa-style.yaml` | how questions are written: headings, lengths, words | everyone who writes questions (`qa-record.md`) |

- **Order**: what the user says for this run, then the file, then the default.
- **Where to read**: the project folder of the main checkout, also when you work in a git worktree (the parent of `git rev-parse --path-format=absolute --git-common-dir`). The value there counts, committed or not.
- **A value that is not allowed, or a file that cannot be read**: use the default for that key and say so. For `quality.yaml`, the check fails instead: a wrong limit must not pass.
- **Say what decided**: where a setting decided something, give its value and where it came from, such as "review: major (default)".
- **Changing one**: when the user asks for another way of working from now on, change the file, creating it from the template if needed, commit it, and say what changed. For one run only, leave the file alone.
- Never change a setting to make a check pass.
