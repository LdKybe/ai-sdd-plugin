# Requirements Document

## Project Description (Input)
{{PROJECT_DESCRIPTION}}

## Introduction
{{INTRODUCTION}}

<!-- "Out of scope" is never empty. When the sources do not say what is out, ask. -->
## Boundary Context
- **In scope**: {{IN_SCOPE_BEHAVIORS}}
- **Out of scope**: {{OUT_OF_SCOPE_BEHAVIORS}}
- **Adjacent expectations**: {{ADJACENT_SYSTEM_OR_SPEC_EXPECTATIONS}}

## Requirements

<!-- Headings carry a numeric ID. The baseline mark goes on the next line, one per requirement. -->
### Requirement 1: {{REQUIREMENT_AREA_1}}
_Baseline: {{FEATURE}} new_
**Objective:** As a {{ROLE}}, I want {{CAPABILITY}}, so that {{BENEFIT}}

#### Acceptance Criteria
<!-- Every criterion ends with its source mark. -->
1. When [event], the [system] shall [response/action] (brief)
2. If [trigger], then the [system] shall [response/action] (Q-01)
3. While [precondition], the [system] shall [response/action] (brief, Q-02)
4. Where [feature is included], the [system] shall [response/action] (Q-03)
5. The [system] shall [response/action] (brief)

### Requirement 2: {{REQUIREMENT_AREA_2}}
_Baseline: {{FEATURE}} R-{{NUMBER}}_
**Objective:** As a {{ROLE}}, I want {{CAPABILITY}}, so that {{BENEFIT}}

#### Acceptance Criteria
1. When [event] and [condition], the [system] shall [response/action] (brief)

<!-- Required. What the user will no longer be able to do, each with its ground. Write "- none" when nothing is removed. -->
## Behavior Removals
- D-1: {{WHAT_THE_USER_CAN_NO_LONGER_DO}} (user "{{QUOTE}}")
- D-2: {{WHAT_THE_USER_CAN_NO_LONGER_DO}} (Q-01)

<!-- Only when the spec removes current requirements. -->
## Baseline Removals
- {{FEATURE}} R-{{NUMBER}}: {{REASON}}
