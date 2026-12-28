# Proposing Improvements From a Spec's Records

After a spec is reflected, the reflector reads what did not go straight during it and proposes how to keep that from happening again. It changes nothing for this rule: the user decides about every proposal.

## What to read

1. `.kiro/specs/<name>/process-log.md` (`rules/process-log.md`). Without the file, or without a line in it, do nothing and return nothing for this rule.
2. For each line, what it points to, and only that: the task's `_Blocked:_` and the `## Implementation Notes` in `tasks.md` or `implementation.md`, the message of the commit, the question in `qa/`.

## Sorting

Take the lines that have one cause together, and ask: would the same have happened in another project, with other code and other people, that follows the same skills?

- **No**: it came from something of this project that no steering file states (a convention, a technology, a rule of the domain, what the user wants of this product). Propose a steering update, if `rules/steering-principles.md` says it belongs in the steering: add it to `## Steering updates proposed` in the form `rules/steering-check.md` gives, with the lines of the process log as the reason. It is asked and written as that rule says.
- **Yes**: a step of a skill, a rule, or a role of this plugin was missing, was unclear, or led the role wrong. Propose a plugin improvement, as below.
- **You cannot tell, or it happened by chance** (a slip, an outage): no proposal.

Never propose from a guess: every proposal names the lines it rests on.

## A plugin improvement

Return a section `## Plugin improvements proposed`, numbered. Each proposal names the lines of the process log it rests on, and holds the draft of an issue for the plugin's repository, in the user's language:

- **Title**: one line.
- **Where**: the file of the skill, rule, or role in the plugin, and the step.
- **What happened**: the kind of event and how often, in general words.
- **Proposed change**: what the file should say.

The draft holds nothing of the project: no name of the project, a repository, a spec, a feature, a person, or a file of the project; no code; no address; no words quoted from the user, the process log, or a document of the project. Read the draft once more for these before you return it.

## Who files the issue

Whoever talks with the user (the orchestrator, or a spec manager the user opened directly) shows every draft in full. The user reads it, changes it, and files it themselves at the plugin's repository (`repository` in the plugin's `.claude-plugin/plugin.json`), or drops it. No role creates an issue, a comment, or a pull request there on its own, and the drafts are not committed to the project's repository.

A reflector that is an agent of an SDD dashboard writes the drafts in a comment on the spec's issue, as `rules/dashboard.md` says.
