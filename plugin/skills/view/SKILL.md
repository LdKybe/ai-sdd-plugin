---
name: view
description: Open the project's specs in the browser of this machine, to read them, answer questions, approve requirements, and change settings.
disable-model-invocation: true
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files.

# View

1. From the project's folder, run `python <plugin>/scripts/sdd_view.py serve` in the background. It prints one line, the address, and runs until it is stopped or this conversation ends.
2. Give the user that address, on a line of its own and outside a code block, and nothing else. When it printed no address, give its error.

What the user does there is written into the project's files (`rules/view.md`).
