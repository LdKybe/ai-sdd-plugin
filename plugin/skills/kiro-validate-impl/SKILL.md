---
name: kiro-validate-impl
description: Validate feature-level integration after all tasks are implemented. Checks cross-task consistency, full test suite, and overall spec coverage.
allowed-tools: Read, Bash, Grep, Glob, Agent
argument-hint: <feature-name> [task-numbers]
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-validate-impl

The last gate of a spec. Tasks were reviewed one by one; this looks for what shows only when they are seen together, and does not repeat the review of single tasks and files.

## Rules that always hold

- `GO` only when every check passed. A concrete failure is `NO-GO`. A required check that could not run is `MANUAL_VERIFY_REQUIRED`, never `GO`. Passing tests do not make up for responsibilities smeared across boundaries.
- Fix nothing here. Say exactly what has to change.
- As the role `kiro-validator`, return what this text says to tell the user, and return a judgment question as `QUESTION:`.
- A `small` spec (`rules/change-size.md`) has no design and no tasks: skip check G, take the brief's scope as the boundary, and the item of `implementation.md` in place of the tasks. A section that a `standard` design leaves out is not a finding.

## Steps

### 1. Read

- **What to validate**: the feature given, or only the given tasks of it. Without a name, the features this conversation implemented or whose tasks are `[x]`; say which. Without any `[x]` task, report "No implementations detected".
- `spec.json`, `requirements.md`, `design.md`, and `tasks.md`; stop when one is missing. `product.md`, `tech.md`, and `structure.md` in `.kiro/steering/`. Reuse what the conversation already holds. Read further steering files only when they are directly relevant to the validated boundaries, runtime prerequisites, integrations, domain rules, security or performance constraints, or team conventions that affect the GO/NO-GO call. Use the skills the user asked for and those that fit the task's domain (design, accessibility, UX), chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need. Required checks, host rules, and project rules stay.
- The commands for tests, build, and a smoke check, from the project's manifests, task runners, CI files, existing e2e configs, and README, in that order. Prefer what the repository's automation already runs. For the smoke check, take the cheapest one that still exercises the real built artifact.

### 2. Check

The checks do not depend on each other. For a larger feature, give them to subagents that each return a summary of findings; for a small one, run them yourself. The decision stays with you. When reviews were skipped during the implementation, look harder for gaps inside single tasks and say so in the report.

**Mechanical** (the command's output decides)
- **A. Tests**: the full suite. A failure is `NO-GO`. An agent of a dashboard runs it as "Timing commands" in `rules/dashboard.md` says.
- **B. Leftovers**: `grep -rn "TBD\|TODO\|FIXME\|HACK\|XXX"` over the feature's files. What this feature added is a warning.
- **C. Secrets**: `grep -rni "password\s*=\|api_key\s*=\|secret\s*=\|token\s*="` over the same files. A match that is not a reference to an environment variable is critical.
- **D. Smoke**: start the real thing and reach its first usable state (open the page without console errors, launch the app to its first window, run the CLI with `--help`, call the health endpoint, use a mobile simulator or e2e harness if one already exists). A crash, an unhandled exception, a module that does not load, or missing configuration is `NO-GO`.
- **Quality gate**: `rules/quality.md` with the `final` scopes of `.kiro/settings/settings.yaml` (coverage, mutation testing, function size). A failure, also "not measured", is `NO-GO`.
- **Lean**: for a target, "Final validation" in `rules/lean.md`.

Without a known command for A or D, or the environment it needs: `MANUAL_VERIFY_REQUIRED`, with the missing command.

**Judgment**
- **E. Integration**: data flows between the components, and data shapes, contracts, naming, error codes, and shared state (schemas, config, environment) agree between tasks, and they meet at the intended seams. No orphaned code and no conflicting or duplicate implementations are left.
- **F. Requirements**: map every acceptance criterion to its completed task, to the code that implements it and to a test or check that shows it. One that lacks any of these is a gap, also when several tasks each cover a part.
- **G. Design**: components, integration patterns, dependency direction, and the File Structure Plan match `design.md`.
- **Boundary**: compare with `Boundary Commitments`, `Out of Boundary`, `Allowed Dependencies`, and `Revalidation Triggers`. Look for responsibility one area took from another, workarounds for a downstream feature placed upstream, and undeclared dependencies or shared ownership. When a trigger fired, check that the specs and integration points it affects were really checked again.
- **Prototype**: when the requirements name its pictures, compare every one of them yourself (`rules/prototype.md`, "Comparing"); the comparisons made during the implementation do not count.
- **Test rules**: the tests the feature added or changed follow `rules/test-rules.md`. A broken rule is `NO-GO`.
- **Existing behavior**: the old tests and the reading of "At the final validation" in `rules/behavior.md`, from `baseline_start` in `spec.json` to `HEAD`. Behavior that is gone and not listed is `NO-GO`. Commits in that range that belong to another spec, or to no spec, are not findings; list the latter in one line.
- **H. Open ends**: unfinished tasks (no `GO` for the feature while there are any), blocked tasks with their reasons and what they mean for the feature, open questions in `qa/`, major tasks without `_Reviewed:_` where a review was due, and `## Implementation Notes` that still need action.

Refer to requirements and design by their own section numbers.

### 3. Decide

For each failure, say who owns it: `LOCAL` (this spec), `UPSTREAM` (a dependency, a shared platform, or an earlier spec), or `UNCLEAR`. For `UPSTREAM`, name the spec and the specs to validate again after its fix; do not propose a local repair. Before `GO`, apply `kiro-verify-completion` to the claim that the feature is complete.

### 4. Report

In the language of `spec.json`:

```
## Validation Report
- DECISION: GO | NO-GO | MANUAL_VERIFY_REQUIRED
- MECHANICAL_RESULTS:
  - Tests: PASS | FAIL (command and exit code)
  - TBD/TODO grep: CLEAN | <count> matches
  - Secrets grep: CLEAN | <count> matches
  - Smoke boot: PASS | FAIL | MANUAL_REQUIRED
- INTEGRATION:
  - Cross-task contracts: <status>
  - Shared state consistency: <status>
  - Boundary audit: <status>
- COVERAGE:
  - Requirements mapped: <X/Y criteria covered>
  - Coverage gaps: <list>
- DESIGN:
  - Architecture drift: <findings>
  - Dependency direction: <violations if any>
  - File Structure Plan vs actual: <match/mismatch>
- TEST_RULES: <FOLLOWED, or each test and the rule it breaks; or N/A>
- QUALITY: <per target: the command, the scope, and the numbers of coverage, mutation testing, and function size>
- QUALITY_EXCLUSIONS: <each new exclusion comment with its reason, or none>
- QUALITY_LOOSENED: <key: old -> new, or none>
- LEAN: <the Lean check, comparison tests, tests for unproved conditions; or N/A>
- LEAN_CONDITIONS: <each condition with its meaning; or N/A>
- PROTOTYPE: <pictures compared, each difference and its kind; or N/A>
- EXISTING_BEHAVIOR: <old tests: run, failed, not run and why; kept, or what is gone; who read it>
- OWNERSHIP: LOCAL | UPSTREAM | UNCLEAR
- UPSTREAM_SPEC: <feature-name | N/A>
- BLOCKED_TASKS: <list and impact assessment>
- REMEDIATION: <for NO-GO, mandatory: the exact issue and what to change, for each one>
```

### 5. Next

- **`GO`** for the whole feature, which needs every task `[x]`: set `phase: "implementation-complete"` and `updated_at` in `spec.json`, commit that file as `docs(<feature>): validated`, and push. Next: the skill `kiro-reflect {feature}`.
- **`NO-GO`**: the skill `kiro-impl {feature} [tasks]` for the fixes, then validate again.
- **`MANUAL_VERIFY_REQUIRED`**: the feature is not complete. Give the exact step or environment that is missing.
