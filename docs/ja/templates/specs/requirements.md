# Requirements Document(要件の文書)

## Introduction(はじめに)
{{INTRODUCTION}}

<!-- 任意。範囲を読み違えるおそれがあるか、機能が隣接するシステムやスペックに触れるときに書く -->
## Boundary Context (Optional)(責任境界の説明。任意)
- **In scope**(範囲に入るもの): {{IN_SCOPE_BEHAVIORS}}
- **Out of scope**(範囲の外のもの): {{OUT_OF_SCOPE_BEHAVIORS}}
- **Adjacent expectations**(隣接する範囲への期待): {{ADJACENT_SYSTEM_OR_SPEC_EXPECTATIONS}}

## Requirements(要件)

### Requirement 1: {{REQUIREMENT_AREA_1}}
<!-- 要件の見出しは、数字の ID だけで開始すること(たとえば "Requirement 1: ..."、"1. Overview"、"2 Feature: ...")。"Requirement A" のような文字の ID は使えない。 -->
**Objective:** As a {{ROLE}}, I want {{CAPABILITY}}, so that {{BENEFIT}}

#### Acceptance Criteria
1. When [event], the [system] shall [response/action]
2. If [trigger], then the [system] shall [response/action]
3. While [precondition], the [system] shall [response/action]
4. Where [feature is included], the [system] shall [response/action]
5. The [system] shall [response/action]

### Requirement 2: {{REQUIREMENT_AREA_2}}
**Objective:** As a {{ROLE}}, I want {{CAPABILITY}}, so that {{BENEFIT}}

#### Acceptance Criteria
1. When [event], the [system] shall [response/action]
2. When [event] and [condition], the [system] shall [response/action]

<!-- 他の要件も同じパターンで続ける -->
