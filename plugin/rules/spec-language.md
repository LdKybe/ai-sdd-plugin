# Language of Spec Documents

The user reads and approves the spec documents. What they say is written in the user's language (`language` in `spec.json`); the form they are written in stays that of the templates, in English, so that every spec reads the same way and tools and reviewers find the same places.

- **Stay in English, exactly as the template has them**: the headings, including `### Requirement 1:`; the table headers and the bold labels (`**Objective:**`, `**In scope**`, `**Decision**`); `As a ..., I want ..., so that ...`; and the fixed words of the acceptance criteria (`When`, `If`, `then`, `While`, `Where`, `the ... shall`; `ears-format.md`).
- **Also stay as they are**: file and folder names, IDs, code and product names, the keys and fixed values of YAML and JSON, and the annotation lines that begin with `_` (`_Baseline: ..._`, `_Depends: ..._`).
- **Written in the user's language**: everything put into that form. This covers the title after a requirement's number, the headings a document adds for its own subject (a decision, a flow), the text of every sentence, list, and table cell, and the names that stand for `[system]` and `{{ROLE}}` unless they are product or code names.
- **Translated although a template or rule shows them in English**: the heading `## User's Words` of `brief.md`, `none` in a list, the marks `(request)` and `(user "...")`, and in `.kiro/baseline/` the title and the section headings (a requirement there keeps `**Objective:**`, `#### Acceptance Criteria`, and its criteria as the spec wrote them).
- Quotes from sources may stay in their language, with the meaning next to them.
- Leave out guidance text of a template. It is there for the writer.

A document already written with translated headings and sentence patterns keeps them while it is only corrected. Write a new document, or one written anew, in the form above, whatever earlier documents of the project did.
