# Technology Stack

## Architecture

[High-level system design approach]

## Core Technologies

- **Language**: [e.g., TypeScript, Python]
- **Framework**: [e.g., React, Next.js, Django]
- **Runtime**: [e.g., Node.js 20+]

## Key Libraries

[Only major libraries that influence development patterns]

## Development Standards

### Type Safety
[e.g., TypeScript strict mode, no `any`]

### Code Quality
[e.g., ESLint, Prettier rules]

### Testing
[e.g., Jest, coverage requirements]

## Development Environment

### Required Tools
[Key tools and version requirements]

### Common Commands
```bash
# Dev: [command]
# Build: [command]
# Test: [command]
```

### Commands for the Skills
<!-- Read by the skills and by a script (rules/settings.md): keep the block's first line and the keys as they are. -->
```yaml
# sdd-commands
# How to measure each group of source files. Without a target, the checker finds the project's own tools,
# or uses the ways in rules/quality.md that need none, and says which it used.
# Mutation testing without a target: Python is measured with the plugin's scripts/sdd_mutate.py; another language is not measured, which fails.
targets: []
# - name: backend                       # shown in the result
#   root: app/backend                   # folder, from the top of the project
#   include: ['app/**/*.py']            # source files, from root
#   exclude: []
#   coverage: [uv, run, pytest, --cov=app]
#   mutation: [uv, run, mutmut, run]
#   function_size: [uv, run, ruff, check, --select, 'C901,PLR0913,PLR0915,PLR1702']
#   # For the times on a dashboard (rules/dashboard.md, "Timing commands"); the gate does not read these.
#   test: [uv, run, pytest, --junitxml=junit.xml]
#   test_seconds: 10                    # how long one test run should take at most
#   junit: junit.xml                    # the report the test command writes, from root
#   coverage_report: coverage.xml       # the report the coverage command writes (LCOV or Cobertura), from root

# How the old versions of rewritten tests are run against the present code (rules/behavior.md).
# Without an entry, the checker uses the project's own test command.
behavior:
  tests: []
  # - name: backend                                  # shown in messages
  #   root: app/backend                              # folder the commands run in
  #   include: ['app/backend/tests/**/test_*.py']    # the test files this entry runs
  #   helpers: ['app/backend/tests/**']              # files that go back to the old version together with the tests
  #   setup: [[uv, sync, -q]]                        # run once in the copy before the tests
  #   command: [uv, run, pytest, -q, '{files}']      # {files} becomes the test files, from root
  #   timeout_seconds: 1800
  # A project that cannot run its tests keeps `tests: []` and gives the reason. The reports then say so.
  # reason: The tests need the test bench.
  # Test files that are not run, each with a reason. Do not exclude a file to make a failure go away.
  exclude: []
  # - include: ['app/backend/tests/manual/**']
  #   reason: They need a device that only the developer has.
```

## Key Technical Decisions

[Important architectural choices and rationale]

---
_Document standards and patterns, not every dependency_
