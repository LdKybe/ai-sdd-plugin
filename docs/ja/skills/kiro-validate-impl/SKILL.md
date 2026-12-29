---
name: kiro-validate-impl
description: すべてのタスクを実装した後、機能の全体の連携を検証する。タスクをまたぐ一貫性、すべてのテスト、スペック全体を満たしているかを確認する。
allowed-tools: Read, Bash, Grep, Glob, Agent
argument-hint: <feature-name> [task-numbers]
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。

# kiro-validate-impl

スペックの最後のゲート。タスクは1つずつレビューされている。ここでは、合わせて見たときに初めて見えるものを探し、1つのタスクやファイルごとのレビューは繰り返さない。

## 常に守るルール

- `GO` は、すべての確認に合格したときだけにする。具体的な失敗は `NO-GO` である。必要な確認を実行できなければ `MANUAL_VERIFY_REQUIRED` とし、決して `GO` にしない。テストが成功していても、責任が境界をまたいで混ざっていることの埋め合わせにはならない。
- ここでは何も修正しない。何を変える必要があるかを正確に書く。
- エージェント `sdd:kiro-validator` として動いているときは、この文章がユーザーに伝えるように言っている内容を、呼び出し元に返す。判断が必要な質問は `QUESTION:` として返す。
- `small` のスペック(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)には、設計もタスクもない。確認 G を省略し、ブリーフの範囲を責任境界とし、タスクの代わりに `implementation.md` の項目を使う。`standard` の設計が省略したセクションは、指摘にしない。

## 手順

### 1. 読む

- **検証するもの**: 指定された機能、または、そのうち指定されたタスクだけ。名前がなければ、この会話で実装した機能か、タスクが `[x]` になっている機能とし、どれかを伝える。`[x]` のタスクが1つもなければ "No implementations detected" と報告する。
- `spec.json`、`requirements.md`、`design.md`、`tasks.md`。足りないものがあれば停止する。`.kiro/steering/` の `product.md`、`tech.md`、`structure.md`。会話にすでにあるものは再利用する。他のステアリング文書は、検証する責任境界、実行時の前提、連携、ドメインのルール、セキュリティや性能の制約、GO か NO-GO の判断に影響するチームの規約に直接関係するときだけ読む。ユーザーが依頼したスキルと、タスクの分野に合うスキル(デザイン、アクセシビリティ、UX)は、説明を見て選んで使う。小さなタスクでも、文脈が読み込み済みでも同じである。読むのは必要なガイドだけにする。必須の確認と、実行環境とプロジェクトのルールは守る。
- テスト、ビルド、スモークチェックのコマンド。プロジェクトのマニフェスト、タスクランナー、CI のファイル、既存の e2e の設定、README の順に探す。リポジトリの自動化がすでに使っているものを優先する。スモークチェックは、実物の成果物を動かすもののうち最も軽いものにする。

### 2. 確認する

確認は互いに依存しない。大きな機能では、それぞれが指摘の要約を返すサブエージェントに渡す。小さな機能では、自分で行う。決めるのはあなたである。実装のときにレビューを省略していたら、1つのタスクの中の抜けも注意して探し、報告にそう書く。

**機械的な確認**(コマンドの出力で決める)
- **A. テスト**: すべてのテスト。失敗すれば `NO-GO` である。ダッシュボードのエージェントは、`${CLAUDE_PLUGIN_ROOT}/rules/dashboard.md` の「コマンドの時間を計測する」のとおりに実行する。
- **B. 残ったもの**: 機能のファイルに `grep -rn "TBD\|TODO\|FIXME\|HACK\|XXX"` を実行する。この機能が追加したものは警告とする。
- **C. 秘密の値**: 同じファイルに `grep -rni "password\s*=\|api_key\s*=\|secret\s*=\|token\s*="` を実行する。環境変数の参照でないものは重大とする。
- **D. スモークチェック**: 実物を起動し、最初に使える状態まで進める(コンソールのエラーなしでページを開く、アプリを最初のウィンドウまで起動する、CLI を `--help` で実行する、ヘルスエンドポイントを呼び出す、モバイルのシミュレーターや e2e の環境がすでにあれば使う)。クラッシュ、処理されない例外、モジュールの読み込みの失敗、設定の不足は `NO-GO` である。
- **品質ゲート**: `${CLAUDE_PLUGIN_ROOT}/rules/quality.md` を、`.kiro/settings/settings.yaml` の `final` の範囲で行う(カバレッジ、ミューテーションテスト、関数のサイズ)。不合格は `NO-GO` である。「測っていない」も不合格である。
- **Lean**: 対象のスペックでは、`${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「最終検証」を行う。

A か D のコマンドか、必要な環境がなければ、足りないコマンドを書いて `MANUAL_VERIFY_REQUIRED` とする。

**判断の必要な確認**
- **E. 連携**: データがコンポーネントの間を流れ、データの形、契約、名前の付け方、エラーコード、共有する状態(スキーマ、設定、環境)がタスクの間で一致し、意図した境目で接続している。どこからも使われないコードや、矛盾する実装、重複する実装が残っていない。
- **F. 要件**: どの受け入れ条件も、完了したタスクと、それを実装したコードと、それを示すテストか確認に対応させる。どれか1つでもなければ抜けである。複数のタスクがそれぞれ一部だけを満たしているときも同じである。
- **G. 設計**: コンポーネント、連携のパターン、依存の方向、File Structure Plan が `design.md` と一致している。
- **責任境界**: `Boundary Commitments`、`Out of Boundary`、`Allowed Dependencies`、`Revalidation Triggers` と比べる。ある領域が別の領域から取った責任、下流の機能のために上流に置いた回避策、宣言していない依存や共有の所有を探す。再検証の条件に当たっていたら、影響を受けるスペックと連携点を実際に確認し直したかを確かめる。
- **試作**: 要件が試作の画像を挙げているときは、すべての画像を自分で比較する(`${CLAUDE_PLUGIN_ROOT}/rules/prototype.md` の「比較する」)。実装中の比較は数えない。
- **テストのルール**: 機能が追加するか変えたテストは `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md` に従う。ルールを破っていたら `NO-GO` である。
- **既存の動作**: `${CLAUDE_PLUGIN_ROOT}/rules/behavior.md` の「最終検証のとき」にある、前のテストの実行と読み合わせを、`spec.json` の `baseline_start` から `HEAD` まで行う。なくなったのに書かれていない動作があれば `NO-GO` である。この範囲にある、他のスペックのコミットと、どのスペックにも属さないコミットは、指摘にしない。後者は1行で列挙する。
- **H. 完了していないもの**: 終わっていないタスク(1つでもあれば、機能を `GO` にしない)、ブロックされたタスクとその理由と機能への影響、`qa/` の回答の出ていない質問、レビューが必要だったのに `_Reviewed:_` のないメジャータスク、まだ対応の必要な `## Implementation Notes`。

要件と設計は、それぞれの文書のセクション番号で示す。

### 3. 決める

失敗ごとに、誰の担当かを書く: `LOCAL`(このスペック)、`UPSTREAM`(依存先、共有の基盤、前のスペック)、`UNCLEAR`。`UPSTREAM` なら、そのスペックと、修正の後にもう一度検証するスペックの名前を書き、ここでの修正は提案しない。`GO` の前に、機能が完了したという主張に `kiro-verify-completion` を適用する。

### 4. 報告する

`spec.json` の言語で書く:

```
## Validation Report
- DECISION: GO | NO-GO | MANUAL_VERIFY_REQUIRED
- MECHANICAL_RESULTS:
  - Tests: PASS | FAIL (コマンドと終了コード)
  - TBD/TODO grep: CLEAN | <件数> matches
  - Secrets grep: CLEAN | <件数> matches
  - Smoke boot: PASS | FAIL | MANUAL_REQUIRED
- INTEGRATION:
  - Cross-task contracts: <状態>
  - Shared state consistency: <状態>
  - Boundary audit: <状態>
- COVERAGE:
  - Requirements mapped: <満たした受け入れ条件 X/Y>
  - Coverage gaps: <一覧>
- DESIGN:
  - Architecture drift: <指摘>
  - Dependency direction: <違反があれば>
  - File Structure Plan vs actual: <一致か不一致>
- TEST_RULES: <FOLLOWED、またはテストと破ったルールのそれぞれ。または N/A>
- QUALITY: <対象ごとに、コマンド、範囲、カバレッジとミューテーションテストと関数のサイズの数>
- QUALITY_EXCLUSIONS: <新しい除外コメントのそれぞれと理由。または none>
- QUALITY_LOOSENED: <key: old -> new。または none>
- LEAN: <Lean の検査、比較するテスト、証明できていない条件のテスト。または N/A>
- LEAN_CONDITIONS: <条件のそれぞれと意味。または N/A>
- PROTOTYPE: <比較した画像、それぞれの差と種類。または N/A>
- EXISTING_BEHAVIOR: <前のテスト: 実行した数、失敗、実行しなかったものと理由。残っていること、またはなくなったもの。誰が読んだか>
- OWNERSHIP: LOCAL | UPSTREAM | UNCLEAR
- UPSTREAM_SPEC: <feature-name | N/A>
- BLOCKED_TASKS: <一覧と影響の評価>
- REMEDIATION: <NO-GO では必須: 問題ごとに、正確な内容と、何を変えるか>
```

### 5. 次へ

- 機能の全体が **`GO`**(すべてのタスクが `[x]` であることが必要): `spec.json` に `phase: "implementation-complete"` と `updated_at` を入れ、そのファイルを `docs(<feature>): validated` としてコミットし、push する。次は `/sdd:kiro-reflect {feature}`。
- **`NO-GO`**: 修正のために `/sdd:kiro-impl {feature} [tasks]` を行い、もう一度検証する。
- **`MANUAL_VERIFY_REQUIRED`**: 機能は完了していない。足りない手順か環境を正確に示す。
