# Where a Spec Is Worked On

One spec, one branch, one folder. Every spec is written and built on its own branch `spec/<name>`, in its own git worktree. Nobody commits a spec's work on the default branch, and two specs never share a folder: the main checkout stays on the default branch for the user and for whoever the user talks to.

This holds for every role and for a skill the user runs directly. A project that is not a git repository has no branches: work in its folder and skip this rule.

## Setting it up

Whoever is about to write the spec's first file sets it up: the spec manager, or the skill the user ran (`kiro-discovery`, `kiro-spec-init`, `kiro-spec-quick`). Do it once the spec's name is known.

1. `MAIN` = the parent of `git rev-parse --path-format=absolute --git-common-dir` (the main checkout, also when you already are in a worktree). `DEFAULT` = `git symbolic-ref --short refs/remotes/origin/HEAD` without its `origin/`; with no remote, the branch `MAIN` is on.
2. `git fetch origin` (skip without a remote).
3. The folder is `<MAIN>.worktrees/<name>`, beside the main checkout.
   - It exists already: use it.
   - The branch exists (locally or as `origin/spec/<name>`): `git worktree add <folder> spec/<name>`.
   - Otherwise: `git worktree add <folder> -b spec/<name> origin/<DEFAULT>` (without a remote: `<DEFAULT>`).
4. Work there from now on, by absolute paths or after `cd <folder>`. Give the folder's absolute path to every subagent and session you start for this spec, as the first line of its prompt: "Work in `<folder>` (branch `spec/<name>`)." A role that is given such a line works there and nowhere else.

What git does not track is not in a new worktree: installed dependencies, `.env` files, build output. Install or copy what the tests need, and say what you did in your report. Settings are read as `rules/settings.md` says, not from the spec's folder, and the dashboard's connection from the main checkout.

## Pushing

The dashboard and other people see only what is pushed.

- Push after every commit that changes `.kiro/specs/<name>/` and at the end of every task: `git push -u origin spec/<name>`.
- A question, or requirements that wait for approval, are not visible until they are pushed. Push before you tell the user that you wait.
- A push that is refused for the credentials is the user's to fix: report git's message once and go on working locally. Do not change git's configuration or credentials.
- Never rebase or force-push a branch that was pushed.

## Keeping up with the default branch

Before the final validation, and again before the reflection: `git fetch origin`, then `git merge origin/<DEFAULT>` on the spec's branch. Resolve what conflicts, run the tests again, commit, push. When the merged changes touch what the requirements or the design assume, say so in your report before going on.

## Finishing

After the reflection is committed and pushed, the spec's branch goes into the default branch by a pull request (`gh pr create`, when `gh` is there) or by the user. Do not merge into the default branch yourself unless the user said to. Once it is merged: `git worktree remove <folder>`, and delete the branch locally and on the remote, which also tells the dashboard that the default branch now holds the spec.
