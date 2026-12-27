---
name: kiro-validate-impl
description: 完成した機能全体(テスト、スモークテスト、要件の網羅性、連携、既存の動作)を検証し、GO または NO-GO を判定する。
argument-hint: <feature-name> [task-numbers]
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-validate-impl

スペックの最後のゲート。タスクは個別にレビュー済みであり、ここでは全体を通して初めて分かる問題を確認する。

## 常に適用するルール

- `GO` は、すべての確認に合格した場合だけとする。不合格は `NO-GO` とする。必須の確認を実行できなかった場合は `MANUAL_VERIFY_REQUIRED` とし、`GO` にはしない。
- 証拠は新しいものを使用する。ここで実行し、出力を読む。
- ここでは何も修正しない。変更が必要な内容を正確に示す。
- 判断が必要な質問は QA 記録に記載する。エージェント `sdd:kiro-validator` の場合は `QUESTION:` として返す。

## 手順

### 1. 読む

スペックのフォルダ、`.kiro/steering/`、機能のコミット(`git log -E --grep '^(feat|fix)\(<feature>\): '`。small で開始したスペックの `Task: small` のコミットを含む)。機能名がない場合は、全タスクが完了し、未検証のスペックを探す。テスト、ビルド、スモークテストのコマンドを、プロジェクトのマニフェスト、タスクランナー、CI のファイル、README で確認する。

### 2. 確認する

各確認は互いに独立している。大きな機能では、パス、範囲、返却内容を指定し、サブエージェントで並行して実施する。小さな機能では自分で実行する。既存の動作の読み合わせは新しいサブエージェントに任せる。Agent ツールがない場合、自分が作業を実装していなければ自分で実施し、その旨を記載する。判定は自分で行う。

**機械的な確認**
- **A. テスト**: テストスイート全体。テストコマンドが不明な場合は `MANUAL_VERIFY_REQUIRED`。
- **B. ビルドと静的検査**: プロジェクトのもの。
- **C. スモークテスト**: 実際に起動し、最初の利用可能な状態に到達する(コンソールエラーなしでページを開く、CLI を実行する、ヘルスチェックのエンドポイントを呼び出す)。クラッシュは `NO-GO`。実行手段がない場合は `MANUAL_VERIFY_REQUIRED`。
- **D. 残存物**: 機能のファイル内の `TODO`、`FIXME`、ハードコードされたシークレット。
- **L. 品質ゲート**: `.kiro/settings/quality.yaml` の `final` の範囲で `${CLAUDE_PLUGIN_ROOT}/rules/quality.md` を実行する。「未測定」を含め、不合格は `NO-GO`。
- **M. Lean**: 対象のスペックでは `${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「最終検証」を実施する。

**判断による確認**
- **E. 要件**: すべての受け入れ条件を、実装したコードと、それを示すテストまたは確認に対応付ける。どちらかがなければ不足とする。
- **F. 連携**: データ形式、契約、エラーコード、共有状態がタスク間で一致している。
- **G. 設計**: ファイル、決定、依存方向、Testing Strategy の各項目が `design.md` に一致している。設計にないセクションは指摘としない。`small` のスペックには適用しない。
- **H. 境界**: `Boundary Commitments`(`small` のスペックではブリーフの範囲)の外にあるものがなく、別の機能に回避策を置いていない。
- **I. テストルール**: 機能が追加・変更したテストが `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md` に従っている。
- **J. 既存の動作**: `baseline_start` から `HEAD` まで、以前のテストの実行と、`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md` の「最終検証のとき」の読み合わせを実施する。この範囲内の、他のスペックのコミットや、どのスペックにも属さないコミットは指摘としない。後者は1行で列挙する。
- **K. 未完了の項目**: ブロックされたタスク、`_Reviewed:_` のないタスク、未確定の質問、対応が必要な `## Implementation Notes`。

### 3. 判定する

不合格ごとに、担当を示す。このスペック(`LOCAL`)、別のスペック(`UPSTREAM`。名前を付ける)、または `UNCLEAR`。`GO` の前に、機能が完了したという主張に `kiro-verify-completion` を適用する。

### 4. 記録する

`GO` であり、すべてのタスクが `[x]` の場合だけ、`spec.json` に `phase: "implementation-complete"` と `updated_at` を設定し、`docs(<feature>): validated` としてコミットする。

## 出力

```md
## 検証の報告(Validation Report)
- DECISION: GO | NO-GO | MANUAL_VERIFY_REQUIRED
- TESTS: <コマンド、終了コード、件数>
- BUILD_AND_STATIC: <結果>
- SMOKE: <実行した内容と確認結果>
- LEFTOVERS: <指摘、または none>
- QUALITY: <対象ごとのツール、範囲、カバレッジ・ミューテーション・関数サイズの数値>
- QUALITY_EXCLUSIONS: <新しい除外コメントのそれぞれと理由。または none>
- QUALITY_LOOSENED: <key: old -> new。または none>
- LEAN: <Lean の検査、比較テスト、未証明の条件のテスト。N/A>
- LEAN_CONDITIONS: <各条件、意味、参照場所。N/A>
- REQUIREMENTS: <y 件中 x 件の受け入れ条件を網羅。不足>
- INTEGRATION: <結果>
- DESIGN: <結果、または N/A>
- BOUNDARY: <結果>
- TEST_RULES: <結果、または N/A>
- EXISTING_BEHAVIOR: <前のテスト: 実行した数、失敗、実行しなかったものと理由。残っていること、またはなくなったもの。誰が読んだか>
- OPEN_ENDS: <一覧、または none>
- OWNERSHIP: LOCAL | UPSTREAM <spec> | UNCLEAR
- REMEDIATION: <NO-GO の場合: 修正内容と箇所。MANUAL_VERIFY_REQUIRED の場合: 人が実施または確認する手順>
```

次は、`GO` なら `/sdd:kiro-reflect {feature}`、`NO-GO` なら `/sdd:kiro-impl {feature}` の後に再検証である。
