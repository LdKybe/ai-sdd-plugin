# Language of Spec Documents

The user reads and approves the spec documents. What they say is written in the user's language (`language` in `spec.json`); the form they are written in stays that of the templates, in English, so that every agent takes each part of a document in exactly one sense, whatever the language around it. `design.md` and `tasks.md` are written in English throughout, for the agents that build from them; what follows holds for their copy in the user's language (`rules/writing.md`) and for every other document.

- **Stay in English, exactly as the template has them**: the headings, including `### Requirement 1:`, `## User's Words` in `brief.md`, and the section headings in `.sdd/baseline/`; the table headers and the bold labels (`**Objective:**`, `**In scope**`, `**Decision**`); `As a ..., I want ..., so that ...`; and the fixed words of the acceptance criteria (`When`, `If`, `then`, `While`, `Where`, `the ... shall`; `ears-format.md`).
- **Also stay as they are**: the fixed words a rule reads: `- none` in a list of removals, and the grounds of a removal, `(Q-03)` and `(user "...")` with the quote in the user's own words; file and folder names, IDs, code and product names, the keys and fixed values of YAML and JSON, and the annotation lines that begin with `_` (`_Baseline: ..._`, `_Depends: ..._`).
- **Written in the user's language**: everything put into that form. This covers the title after a requirement's number, the headings a document adds for its own subject (a decision, a flow), the text of every sentence, list, and table cell, and the names that stand for `[system]` and `{{ROLE}}` unless they are product or code names.
- Quotes from sources may stay in their language, with the meaning next to them.
- Leave out guidance text of a template. It is there for the writer.

A document already written with translated headings and sentence patterns keeps them while it is only corrected. Write a new document, or one written anew, in the form above, whatever earlier documents of the project did.
