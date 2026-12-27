---
name: kiro-validate-design
description: 技術設計の品質を、対話しながらレビューし、検証する。実装の前に設計をレビューするときに使う。
allowed-tools: Read, Grep, Glob, AskUserQuestion
argument-hint: <feature-name>
metadata:
  shared-rules: "design-review.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。このスキルのルールやテンプレートのファイルが、この文章と違う所では、この文章に従う。

# kiro-validate-design スキル

技術設計をユーザーとレビューし、タスクに進める程度に堅実かを判断する。GO/NO-GO の判定、最大3つの重大な問題、維持すべき長所を示す。任意の手順であり、問題がタスクになる前に検出する。

## 常に適用するルール

- `.kiro/specs/{feature}/design.md` が存在しない場合は、停止して `/sdd:kiro-spec-design {feature}` を案内する。`spec.json` で設計が生成済みになっていない場合は、その旨を伝えてレビューする。
- **質問**: ユーザーにしか決められないことは、QA の記録に入れる(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。
- エージェント `sdd:kiro-designer` として動いているときは、対話を始めず、レビューを返す。
- **既存の動作**: `## Behavior Removals` にないものを削除する設計は、重大な問題である(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。
- **`standard` の設計が省略したセクション**は、指摘にしない(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)。
- GO の後、タスクへの移行はユーザーの承認を待たない。次のコマンドを示す。
- 成功に大きく影響する重大な問題だけを、最大3つとする。レビューの目的は品質保証であり、完璧さの追求ではない。一覧が長いと重要な問題が埋もれるため、許容できるリスクは受け入れる。
- `spec.json` で指定された言語(指定がなければ `en`)でレビューする。

## 手順

### 1. コンテキストを収集する

会話に既にある情報を利用し、不足しているものだけを読み込む:
- `.kiro/specs/{feature}/spec.json`、`requirements.md`、`.kiro/specs/{feature}/design.md`
- ステアリング文書: `product.md`、`tech.md`、`structure.md`(なければ、品質が下がる可能性があると伝える)。その他は、アーキテクチャの境界、連携、ランタイムの前提条件、ドメインルール、セキュリティや性能の制約、実装の準備状況に影響するチームの規約に関係する場合だけ読む
- ユーザーが指定したスキルと、機能のドメイン(デザイン、アクセシビリティ、UX)に関連するローカルのスキルやプレイブック。必要な部分だけを読み、プロジェクトの必須の確認は守る
- このスキルのディレクトリの `rules/design-review.md`(レビューの基準、手順、出力形式)
- コードベース: 設計が適合すべき、既存のアーキテクチャパターン、命名規則、コンポーネントの構造

### 2. レビュー

`rules/design-review.md` の手順に従う: 分析 → 重大な問題 → 長所 → GO/NO-GO。
- 会話の内容を考慮する。以前の要件に関する議論と、ユーザーが示した設計意図が該当する。
- 一方的に判定を伝えるのではなく、ユーザーとレビューする。チャットで指摘を説明し、明確にするための質問をし、代替案を提案する。すべての提案は、実際に実施できるものとする。
- 短所だけでなく長所も示す。

### 3. 判定し、次の手順を示す

理由を付けて明確な GO/NO-GO を示し、その後:
- **GO**: 合意した改善があれば適用し、`/sdd:kiro-spec-tasks {feature}` に進む。開始時に設計が承認済みとして記録される(`-y` が承認するのは要件だけである)。
- **NO-GO**: 重大な問題に対処し、`/sdd:kiro-spec-design {feature}` を再実行した後、`/sdd:kiro-validate-design {feature}` で再検証する。

## 出力

`spec.json` の言語で、`rules/design-review.md` の出力形式に従う。2〜3文のレビュー要約、重大な問題(最大3つ)、設計の長所1〜2個、最終評価と次の手順。
