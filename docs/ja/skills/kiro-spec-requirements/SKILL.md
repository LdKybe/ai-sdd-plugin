---
name: kiro-spec-requirements
description: ブリーフ、回答、既存の動作から、EARS 形式でスペックの要件を作成または改訂する。
argument-hint: <feature-name>
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-spec-requirements

`.kiro/specs/{feature}/requirements.md` を作成する。機能が満たすべきことを、受け入れ条件付きの番号付き要件として記載する。構築方法は設計に記載する。

## 常に適用するルール

- すべての受け入れ条件に出典を記載し、出典のないものは含めない(`${CLAUDE_PLUGIN_ROOT}/rules/requirement-sources.md`)。
- ユーザーが削除を依頼していない既存の動作は維持する(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。
- 判断が必要な質問は QA 記録に記載する(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。未確定の質問がある間、`requirements.md` は下書きのままとし、生成済みにせず、承認も求めない。
- 範囲、見える動作、業務ルール、上限、境界条件はユーザーが決定する。技術、アーキテクチャ、データ設計はここで質問せず、設計で扱う。
- 見出しと構文も含め、スペックの言語で記述する(`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。

## 手順

### 1. 読む

- `spec.json`、`brief.md`、現在の `requirements.md`、`research.md`、`qa/` のうち `qa-record.md` の「記録の読み方」で指定されたもの
- `.kiro/steering/`
- このスキルのフォルダの `rules/ears-format.md`、`${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`、`${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements.md`
- 変更する各機能の `.kiro/baseline/<feature>/requirements.md`
- それらの機能の現在の動作を実現しているソースファイルと、その呼び出し元。何が存在するかは、文書ではなくコードで判断する。

サブエージェントは、多数のフォルダからコードを特定する場合や、複数のページから外部の知識を収集する場合だけ使用する。

### 2. 下書きを作成する

プロジェクトの説明を維持したまま、下書きを `requirements.md` に記載する。手順3で生成済みとするまでは下書きである。

- 関連する動作を、数字の ID を持つ要件にまとめる。各受け入れ条件には、観測可能な動作を1つ、EARS 形式で記載し、出典を末尾に付ける。
- 各見出しの直後に baseline の注釈を付け、削除する現在の要件を `## Baseline Removals` に列挙する。
- `Boundary Context` を記入する。`Out of scope` は空にしない。
- 下書きどおりに実装すると失われる既存の動作を確認する。置換する受け入れ条件をすべて比較し、現在ユーザーができて、変更後にできなくなることを確認する。根拠がなければ、維持する要件を記載するか、質問を準備する。ユーザーが削除を依頼したものは `## Behavior Removals` に列挙し、文言どおりには残らない現在の受け入れ条件の移動先を `behavior.md` に記載する。

### 3. 確認してから生成済みにする

1. 下書きに、このスキルのフォルダの `rules/requirements-review-gate.md` を実行し、修正する。
2. 出典のレビュー(`requirement-sources.md`)と、既存の動作の読み合わせ(`behavior.md` の「要件をユーザーに提示する前」)を、それぞれ新しいサブエージェントで実施する。同時に実行できる。プロジェクトにアプリも baseline も存在しない場合は後者を省略し、その旨を伝える。サブエージェントを起動できない場合は、`spec.json` を `phase: "requirements-drafted"` として下書きをコミットし、保留中の質問を末尾に列挙し、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。レビューの指摘を修正する。
3. 提案や質問がある場合は、すべてを1つのラウンドで QA 記録に記載して停止する。確定したら下書きから続行する。
4. 完成した文書の文章レビューを受ける(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。ユーザーの依頼による以降の変更も、再度レビューする。
5. `spec.json` を更新する。`phase: "requirements-generated"`、`approvals.requirements` は `generated: true` と `approved: false`、`updated_at`。両方のファイルをコミットする。

## 出力

ユーザーの言語で簡潔に報告する:
- 要件のドメイン。3〜5個の箇条書き
- **ユーザーができなくなること**: `## Behavior Removals` の全項目、または何も削除しないこと
- 変更サイズが決まっている場合は、その理由。`small` のスペックでは、承認後直ちに実装を開始すること
- 承認、または変更点の指定の依頼

この会話でユーザーが承認したら、`approvals.requirements.approved: true` と `updated_at` を設定し(`small` のスペックでは `ready_for_implementation: true` も)、要件と `qa/` とともに `docs(<feature>): requirements approved` としてコミットする。

次は `/sdd:kiro-spec-design {feature}`、`small` のスペックでは `/sdd:kiro-impl {feature}` である。`/sdd:kiro-validate-gap {feature}` は任意である。
