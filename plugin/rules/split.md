# Splitting Work into Several Specs

The user approves every split before anything is written for its parts.

## When

- **In discovery**: when the interview is over (every question settled, the approach chosen) and the size can be seen. No `roadmap.md`, no `brief.md` of a part, and no `requirements.md` before the approval.
- **In the design**: when the review finds several independent seams. Stop the design, and propose to split the spec again. The spec goes on with a smaller scope, and the rest becomes new specs.

## The proposal

Why to split, and for each spec: its name, what it covers in one or two sentences, and which ones come before it. Commit the QA record first.

- **Without a dashboard**: show it in the conversation (from a role below: `WAITING` for the approval of the split, with the whole proposal), and ask to approve it or say what to change.
- **As an agent of a dashboard**: write it to a JSON file outside the repository and run `sdd_agent.py --as <id> ticket <ticket> --split-file <file>` on the issue the work belongs to. `ticket --help` shows the format. For an issue that is a part of another one already, one item is that issue itself, with its key in `ticket`. Then wait. The user approves on the issue's page, and the dashboard makes the issues: do not ask for them, and do not take a yes in a comment for the approval; say where the button is.

Only an explicit yes counts. Words the user gave in advance ("go on without waiting for my approval") are such a yes: go on, quote them, and report the split. On a dashboard the button is still needed to make the issues.

When the user wants changes, change the proposal and show it again, whole.

## After the approval

1. Write `roadmap.md` and the `brief.md` of each spec. On a dashboard, name in each brief the issue that was made for that spec; the message that reports the approval lists them.
2. After a split in the design, cut `requirements.md` of the spec that goes on down to its new scope. The user approves it again.
3. Each spec goes on by itself, in the order of what comes before it, and its requirements are approved one by one.
