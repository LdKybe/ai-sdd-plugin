# Requirement Sources

Every acceptance criterion names its source, and nothing without a source enters `requirements.md`. An author who reviews their own draft finds only part of what they added, so a reader who did not write it checks the marks.

## Sources

- **The request**: `brief.md`, or the Project Description when there is no brief.
- **An answer**: a `settled` question of the spec's QA record, or of the record the brief points to.
- **The prototype** the user accepted, as far as `rules/prototype.md` says.

Steering, existing code, other specs, common practice, and your own judgment are not sources. They may show that something is missing; that becomes a proposal. A removal of existing behavior needs the user's own words or an answer (`rules/behavior.md`).

## Marks

End every criterion with its source: `(brief)`, `(request)` when there is no brief, `(Q-03)`, `(prototype)`, or several, `(brief, Q-03)`. A criterion that goes further than its source is split: keep the part the source says, and treat the rest as a proposal.

## Proposals

A proposal is a requirement you would add that no source covers. Keep it out of the draft. Drop the ones you cannot recommend for the aim of this request. Ask for the rest together, in one QA question with `select: multiple` and one choice per proposal (more than four: several questions in the same round). Under `background`, say that the user did not ask for these, and give one concrete example each. Chosen ones enter the draft with that question's number as their mark. The others appear nowhere in `requirements.md`.

## Source review

Before `requirements.md` is marked generated, launch one fresh subagent. Give it only the source paths (with a prototype also its `index.md`, its pictures, and `rules/prototype.md`), the draft, and this file. Ask it to return, for each criterion, exactly one of:

- `TRACEABLE`, with the source words quoted
- `NOT_TRACEABLE`, with the part no source says
- `WRONG_MARK`, with the right one

Move what is `NOT_TRACEABLE` to the proposals without arguing, and correct the wrong marks. The review runs once per draft.
