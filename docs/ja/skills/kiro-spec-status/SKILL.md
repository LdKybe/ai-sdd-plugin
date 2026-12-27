---
name: kiro-spec-status
description: スペックの状態と進捗を提示する
allowed-tools: Read, Glob, Grep
argument-hint: <feature-name>
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **報告にも入れるもの**:
  - 変更サイズと、Lean の対象かどうか。それぞれの理由も
  - ユーザーを待っているもの: 要件の承認と、`qa/` の確定していない質問(番号と題名)
  - `small` のスペック(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)では、設計とタスクの代わりに `implementation.md` の項目
  - `.kiro/baseline/` に反映済みか(`spec.json` の `baseline_reflected`)と、同じ機能を変える、まだ反映していない他のスペック(`_Baseline:_` のマーカーで分かる)
- **次のコマンド**: 要件が承認済みなら `/sdd:kiro-spec-design`(`small` のスペックでは `/sdd:kiro-impl`)。設計が書けていれば `/sdd:kiro-spec-tasks`。タスクが完了していれば `/sdd:kiro-validate-impl`。`phase` が `implementation-complete` なら `/sdd:kiro-reflect`。
- **名前がないとき**は、ユーザーを待っているスペックを先頭に置く。保管したスペック(`spec.json` の `archived_at`)は、最後に数だけを書く。
<!-- sdd:end -->

# kiro-spec-status スキル

## 主な任務
- **成功の条件**:
  - 今のフェーズと、どこまで完了したかを提示する
  - 次に行うことと、妨げているものを見つける
  - 進捗が明示的に見えるようにする
  - 分かるときは、責任境界の準備、上流と下流の文脈、検証し直す必要がありそうな所を表に出す

## 実行の手順

### Step 1: スペックの文脈を読み込む
- メタデータとフェーズの状態のために `.kiro/specs/$ARGUMENTS/spec.json` を読む
- あれば `.kiro/specs/$ARGUMENTS/brief.md` を読む
- 既存のファイルを読む: `requirements.md`、`design.md`、`tasks.md`(あれば)
- `.kiro/specs/$ARGUMENTS/` にどのファイルがあるかを調査する
- `.kiro/steering/roadmap.md` があり、このスペックが載っていれば読む

### Step 2: 状態を調査する

**フェーズごとに読み取る**:
- **要件**: 要件と受け入れ条件の数を数える
- **設計**: アーキテクチャ、コンポーネント、図、責任境界のセクションがあるかを確認する
- **タスク**: 完了したタスクと全体の数を数える(`- [x]` と `- [ ]`)
- **承認**: spec.json の承認の状態を確認する
- **責任境界の文脈**:
  - brief.md から: `Boundary Candidates`、`Upstream / Downstream`、`Existing Spec Touchpoints` があれば記録する
  - design.md から: `Boundary Commitments`、`Out of Boundary`、`Allowed Dependencies`、`Revalidation Triggers` があれば記録する
  - roadmap.md から: 上流への依存と、このスペックが `Existing Spec Updates` の隣にあるかを記録する
- **検証し直しの見張り**:
  - このスペックが変わったら検証し直す必要がありそうな、下流のスペック、隣接するスペックの更新、公開に響く設計のメモを見つける
  - 今のスペックの形が広すぎて、中だけで修正するより、ロードマップや設計で分けたほうがよさそうなら、そう書く

### Step 3: 報告を作る

spec.json で指定された言語で、次を扱う報告を作る:
1. **今のフェーズと進捗**: スペックがワークフローのどこにいるか
2. **どこまで完了したか**: フェーズごとの完了の割合
3. **タスクの内訳**: タスクがあれば、完了した数と残りの数
4. **責任境界の文脈**: 分かるときは、上流と下流、責任境界の外、許される依存のメモ
5. **検証し直しの見張り**: このスペックの変更に影響されそうな、下流や隣接する作業
6. **次に行うこと**: 次に何をする必要があるか
7. **妨げているもの**: 進めなくしている問題

**形式**: 明確な、目を通しやすい形にし、状態に絵文字を使う

## 安全とフォールバック

### 問題が発生した場合

**スペックが見つからない**:
- **メッセージ**: "No spec found for `$ARGUMENTS`. Check available specs in `.kiro/specs/`"
- **行うこと**: 使えるスペックのフォルダを列挙する

**スペックが未完成**:
- **警告**: どのファイルが足りないかを示す
- **推奨する行動**: 次のフェーズのコマンドを示す

### すべてのスペックを列挙する

使えるスペックをすべて見るには:
- 引数なしか、ワイルドカードで実行する
- `.kiro/specs/` のすべてのスペックを、状態と一緒に提示する
