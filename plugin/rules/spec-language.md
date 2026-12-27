# Language of Spec Documents

The user reads and approves the spec documents. Everything under `.kiro/` is written in the user's language (`language` in `spec.json`), and one document does not mix languages.

- **Translate** the headings, table headers, labels, and fixed sentences of the templates, and the sentence patterns of the acceptance criteria.
- **Stay as they are**: file and folder names, IDs, code and product names, the keys and fixed values of YAML and JSON, and the annotation lines that begin with `_` (`_Baseline: ..._`, `_Depends: ..._`).
- Quotes from sources may stay in their language, with the meaning next to them. "none" in a list is translated too.
- Leave out guidance text of a template. A template shows the structure, not wording to keep.

Skills and rules name a section by its English heading. In a document, that is the translated heading at the same place. Translate a heading the way earlier documents of the project did; the first spec sets the wording.
