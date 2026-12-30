# EARS の形の指針

## Overview(概要)
EARS(Easy Approach to Requirements Syntax)は、スペック駆動の開発で、受け入れ条件を書く標準の形である。

EARS のパターンは、要件の論理の構造(条件 + 主語 + 応答)を表すもので、特定の言葉には結び付いていない。
受け入れ条件はすべて、スペックに設定された言語で書く(たとえば `spec.json.language`)。
EARS のトリガーの語と定型句(`When`、`If`、`While`、`Where`、`The system shall`、`The [system] shall`)は英語のまま残し、変わる部分(`[event]`、`[precondition]`、`[trigger]`、`[feature is included]`、`[response/action]`)だけを対象の言語にする。トリガーの語や英語の定型句の中に、対象の言語の文を混ぜない。

## 主な EARS のパターン

### 1. 出来事をきっかけにする要件
- **パターン**: When [event], the [system] shall [response/action]
- **使う場面**: 特定の出来事やきっかけへの応答
- **例**: When user clicks checkout button, the Checkout Service shall validate cart contents

### 2. 状態による要件
- **パターン**: While [precondition], the [system] shall [response/action]
- **使う場面**: システムの状態や前提で決まる動作
- **例**: While payment is processing, the Checkout Service shall display loading indicator

### 3. 望ましくない動作の要件
- **パターン**: If [trigger], the [system] shall [response/action]
- **使う場面**: エラー、失敗、望ましくない状況へのシステムの応答
- **例**: If invalid credit card number is entered, then the website shall display error message

### 4. 任意の機能の要件
- **パターン**: Where [feature is included], the [system] shall [response/action]
- **使う場面**: 任意の機能や、条件付きの機能の要件
- **例**: Where the car has a sunroof, the car shall have a sunroof control panel

### 5. 常に成り立つ要件
- **パターン**: The [system] shall [response/action]
- **使う場面**: 常に働く要件と、システムの基本の性質
- **例**: The mobile phone shall have a mass of less than 100 grams

## 組み合わせたパターン
- While [precondition], when [event], the [system] shall [response/action]
- When [event] and [additional condition], the [system] shall [response/action]

## 主語の選び方
- **ソフトウェアのプロジェクト**: 具体的なシステムやサービスの名前を使う(例: "Checkout Service"、"User Auth Module")
- **業務の流れ**: 担当するチームや役割を使う(例: "Support Team"、"Review Process")
- **ソフトウェア以外**: ふさわしい主語を使う(例: "Marketing Campaign"、"Documentation")

## 品質の基準
- 要件は、テストでき、確認でき、1つの動作を書いたものでなければならない。
- 客観的な言葉を使う。必須の動作は "shall"、推奨は "should" とし、曖昧な言葉を避ける。
- EARS の書き方に従う: [condition], the [system] shall [response/action].
