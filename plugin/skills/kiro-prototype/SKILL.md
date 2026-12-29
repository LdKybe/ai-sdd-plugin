---
name: kiro-prototype
description: Build a working, throwaway prototype of a spec's screens on a branch of its own, show it to the user until they accept it, and record it as pictures and a report that the requirements point to. Optional, before the requirements are approved.
argument-hint: <feature-name>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-prototype

Give the user something to open and try, as early as possible, so that both mean the same thing before the requirements are approved. Read `rules/prototype.md` first: it holds the states, the branch, the record, and how the later phases use it.

## Rules that always hold

- **Never merged.** The code stays on `prototype/<name>`. In `spec/<name>`, write only `.kiro/specs/<name>/prototype/` and `prototype` in `spec.json`.
- **No tests, no reviews, no quality gate, no Lean.** Speed counts, and nobody builds on this code.
- **It works.** The user can do what the draft requirements describe, not only look at it. What cannot be real yet (an outside service, a sign-in) is replaced by something that answers, and named as not real.
- **Apart from the real thing.** Sample data only, also when the real data is at hand. No keys in the code, no real accounts, and nothing that reaches the data or services of the running product. When the question is how a server or a database behaves, use a separate environment the project can make, or run it locally.
- **The user accepts it, in their own words.** Silence, or a wish for a change, is not an acceptance.

## Build and show (`requested`)

1. Read `spec.json`, `brief.md`, the draft `requirements.md`, `.kiro/steering/`, and the present screens in the code. Set up the branch and its worktree.
2. Pick the screens and states the user has to see to judge the result, and build only those. In an existing app, build them inside it, with its components and style. In a new one, use the technology `tech.md` or the brief names; without any, take the most likely one, and list it as undecided.
3. Use the skills that fit the work (design, accessibility, UX), chosen by their description. When the direction itself is open, offer two or three versions that differ in arrangement, not in color.
4. Make every state you picked reachable in the running prototype, and hold what changes by itself (today's date, random values) still, so that the same picture can be taken again later. Controls that exist only for the prototype look different from it and can be hidden.
5. Go through the task yourself in the running prototype, from beginning to end. Look at each screen at the widths the requirements name (without any: a phone and a desktop), and fix what does not work or looks wrong.
6. Make it reachable by a link the user can open on the device they use: the way the project already publishes previews (`tech.md`, CI, README), or else the Artifact tool when you have it. Mark it as a prototype in the browser's title. Another service needs the user's word first. When there is no such link, give the pictures, with the command that starts it on their machine.
7. Commit as `prototype(<name>): <what>` and push. On the spec's branch, set `prototype: "shown"` and commit it as `docs(<name>): prototype shown`. Give the user the link, what to try, what is not real, and what goes beyond the draft or is missing.

For a change, make it and go on from step 4; keep the link. While the user talks with you directly, change and show again until they accept it; otherwise return it as `roles.md` says. What they say about it goes into `index.md` at once, word for word, under "User's Words", and what they turn down under "Rejected": the session that records the prototype may be another one.

## Record (`accepted`)

1. Take a picture of the whole page of each screen that is new or changed: its main state at every width, its other states at the width the user mostly uses, without the prototype's own controls.
2. Complete `index.md` from `templates/specs/prototype.md`, and copy the sample data to `data/`. Compare the prototype with the draft requirements and, in an existing app, with the present screens, so that "Beyond the Draft" and "Missing Existing Behavior" are complete.
3. Write `report.html` from `index.md`: the link first, the pictures by screen, then the user's decisions and the lists of `index.md`. It says nothing `index.md` does not say, works on a phone, and refers to the pictures as files beside it. Publish it next to the prototype.
4. Look at every picture and at the report once more. Set `prototype: "recorded"`, commit `spec.json` and the folder by path as `docs(<name>): prototype recorded`, and push.

Next: the skill `kiro-spec-requirements <name>`, which takes it into the requirements.

## Output

In the language of `spec.json`, short: what step 7 gives the user; once it is recorded, the link of the report.
