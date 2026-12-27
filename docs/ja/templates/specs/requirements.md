# Requirements Document(要件の文書)

## Project Description (Input)(プロジェクトの説明。入力)
{{PROJECT_DESCRIPTION}}

## Introduction(はじめに)
{{INTRODUCTION}}

<!-- "Out of scope" は空にしない。範囲外のものが出典に記載されていなければ質問する。 -->
## Boundary Context(境界の説明)
- **In scope**(範囲に入るもの): {{IN_SCOPE_BEHAVIORS}}
- **Out of scope**(範囲の外のもの): {{OUT_OF_SCOPE_BEHAVIORS}}
- **Adjacent expectations**(隣接する範囲への期待): {{ADJACENT_SYSTEM_OR_SPEC_EXPECTATIONS}}

## Requirements(要件)

<!-- 見出しには数字の ID を付ける。次の行に、要件ごとに1つ baseline の注釈を付ける。 -->
### Requirement 1: {{REQUIREMENT_AREA_1}}
_Baseline: {{FEATURE}} new_
**Objective:** As a {{ROLE}}, I want {{CAPABILITY}}, so that {{BENEFIT}}

#### Acceptance Criteria
<!-- すべての受け入れ条件の末尾に出典を付ける。 -->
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

<!-- 必須。ユーザーができなくなることを、それぞれ根拠とともに記載する。何も削除しない場合は "- none" と記載する。 -->
## Behavior Removals
- D-1: {{WHAT_THE_USER_CAN_NO_LONGER_DO}} (user "{{QUOTE}}")
- D-2: {{WHAT_THE_USER_CAN_NO_LONGER_DO}} (Q-01)

<!-- 現在の要件を削除するスペックだけ。 -->
## Baseline Removals(baseline からの削除)
- {{FEATURE}} R-{{NUMBER}}: {{REASON}}
