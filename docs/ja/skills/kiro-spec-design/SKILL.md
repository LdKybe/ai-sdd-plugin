---
name: kiro-spec-design
description: 承認済みの要件から、必要に応じて調査を行い、スペックの技術設計を作成または改訂する。
argument-hint: <feature-name> [-y]
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-spec-design

`.kiro/specs/{feature}/design.md` を作成する。承認済みの要件をどのように実現するかを、責任境界を最初に確定して記載する。根拠となる調査は `research.md` に記載する。

## 常に適用するルール

- **要件の承認が先である。** `approvals.requirements.approved: true` でなければ停止する。`-y` はユーザーの承認である。記録してコミットし(`docs(<feature>): requirements approved`)、続行する。
- **`small` のスペックには設計を作成しない。** 停止して `/sdd:kiro-impl {feature}` を案内する。ただし、ユーザーがここで `standard` または `large` を指定した場合を除く(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)。
- **ここで削除を決定しない。** 設計は `## Behavior Removals` に記載されたものだけを削除する(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。
- **判断が必要な質問**は QA 記録に記載する(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。要件の不足や、ユーザーだけが判断できるトレードオフが該当する。未確定の質問がある間は `design.md` を作成しない。要件の不足は、先に要件で修正する。
- 設計は承認を待たない。`/sdd:kiro-spec-tasks` が承認済みとして記録する。
- 要件は ID(`1.1`)で参照する。スペックの言語で記述する(`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。

## 手順

### 1. 読む

- スペックのフォルダのすべて。以前 `small` だった場合は、既存のコミットも含む
- `.kiro/steering/` と、変更する各機能の `.kiro/baseline/<feature>/design.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/specs/design.md`、このスキルのフォルダの `rules/design-principles.md`、`${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md`

`spec.json` に `change_size` がない場合は、ここで `standard` または `large` を決定する。

### 2. 調査

このスキルのフォルダから、該当するルールを読む。新機能や複雑な連携では `rules/design-discovery-full.md`、拡張では `rules/design-discovery-light.md` を使用する。単純な追加ではどちらも不要である。`research.md` で既に回答が得られている内容は再調査しない。

場所が分かっているコードは自分で読む。多数のフォルダの探索や、複数の外部ページの読み取りにはサブエージェントを使用し、出典付きの要約を求める。結果を `research.md` に記録する(テンプレート: `${CLAUDE_PLUGIN_ROOT}/templates/specs/research.md`)。

### 3. 統合する

`rules/design-synthesis.md` を自分で適用する。全体像が必要なためである。

### 4. 下書きを作成する

- **境界を最初に**: このスペックが所有するもの、範囲外のもの、依存してよいもの、他のスペックに再確認を求める条件。
- **File Structure Plan**: 実際のパス。それぞれに1つの責任と、対応する要件 ID を付ける。
- **Design Decisions**: コードからは分からないこと、その理由、採用しなかった案。git に保存されていないものを破壊または変換する作業を明記する。
- **Testing Strategy**: Test Interfaces と Test Boundaries の表、続いて各受け入れ条件の検証方法。
- サイズに応じて、他のセクションを追加する。
- **Lean**: `${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「設計」に従う。`spec.json` に記載がなければ対象かどうかを決定する。対象の場合は、先にモデルを作成して証明する。

### 5. 確認してから作成する

1. 下書きに `rules/design-review-gate.md` を実行し、修正する。`large` の基準に該当した場合は、サイズを上げ、残りのセクションを記入する。
2. `design.md` と `research.md` を作成し、文章レビューを受ける(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。
3. `spec.json` を更新する。`phase: "design-generated"`、`approvals.design` は `generated: true` と `approved: false`、ここで決定した場合はサイズと Lean の判断、`updated_at`。これらのファイルをコミットする。

## 出力

変更サイズと Lean の対象かどうかを、それぞれ理由とともに報告する。対象の場合は、条件、未証明の条件、前提も含める。設計に影響した2〜3個の調査結果、主要な決定、次のコマンド `/sdd:kiro-spec-tasks {feature}` も示す。その前に `/sdd:kiro-validate-design {feature}` による任意のレビューが可能である。
