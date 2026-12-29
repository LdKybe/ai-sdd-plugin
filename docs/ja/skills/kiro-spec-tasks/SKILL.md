---
name: kiro-spec-tasks
description: 要件と設計から実装のタスクを作る。実行できるタスクの一覧を作るときに使う。
allowed-tools: Read, Write, Edit, Glob, Grep, Agent
argument-hint: <feature-name> [-y] [--sequential]
metadata:
  shared-rules: "tasks-generation.md, tasks-parallel-analysis.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。このスキルのルールやテンプレートのファイルが、この文章と違う所では、この文章に従う。

# kiro-spec-tasks

`.kiro/specs/{feature}/tasks.md` を書く。要件と設計を、それぞれ作り、確認し、レビューできるタスクにする。

## 常に守るルール

- **承認**: ユーザーが承認するのは要件だけである。要件が未承認なら停止し、`/sdd:kiro-spec-tasks {feature} -y` を案内する。`-y` は、要件へのユーザーの承認である。付いていれば、先に進む前に、要件と設計を承認済みと `spec.json` に記録する。`requirements.md` か `design.md` がなければ停止し、それを書くスキルを案内する。このスキルを実行すると設計を承認済みと記録し、Step 4 で、質問せずにタスクを承認済みと記録する。`-y` でレビューを省略することはない。
- **`small` のスペックにはタスクを作らない**(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)。`/sdd:kiro-impl {feature}` を案内する。
- **質問**は QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。確定していない質問がある間は `tasks.md` を書かない。
- **要件か設計に抜けや矛盾があれば**、計画を停止する。それを示してユーザーをその文書に戻す。埋め合わせのタスクを作らない。
- **既存の動作**: `## Behavior Removals` にないものを削除するタスクは作らない。git に残っていないものを壊す作業は、それだけで1つのタスクにする(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md` の「git で元に戻せない作業」)。
- **言語**: 見出しと、`_` で始まる注釈の行は英語のまま残す。内容は `spec.json` の言語で書く(`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。

## 手順

### Step 1: 文脈を収集する

`spec.json`、`requirements.md`、`design.md`、既存の `tasks.md`(あれば、新しい内容と統合する)。`.kiro/steering/` の `product.md`、`tech.md`、`structure.md`。このスキルのフォルダの `rules/tasks-generation.md` と `rules/tasks-parallel-analysis.md`。`${CLAUDE_PLUGIN_ROOT}/rules/test-interfaces.md` の「タスク」。形式は `${CLAUDE_PLUGIN_ROOT}/templates/specs/tasks.md`。テンプレートかルールのファイルがなければ、パスと一緒にそう伝え、基本的な構成で続ける。会話にすでにあるものは再利用する。他のステアリング文書は、要件を満たすこと、設計の境界、実行時の前提、タスクを実行できるかに影響するチームの規約に直接関係するときだけ読む。ユーザーが依頼したスキルと、タスクの分野に合うスキル(デザイン、アクセシビリティ、UX)は、説明を見て選んで使う。小さなタスクでも、文脈が読み込み済みでも同じである。読むのは必要なガイドだけにする。必須の確認と、実行環境とプロジェクトのルールは守る。

### Step 2: 下書きする

文書とルールは並行して読める。分かったことを、下書きの前にまとめる。`rules/tasks-generation.md` に従う。下書きは会話の中に置き、独立したレビューが `PASS` を返すまで `tasks.md` を書かない。

- **フェーズ、スケルトンのタスク、テストをどこで書くか、`_Interfaces:_`** は、`test-interfaces.md` の「タスク」に従う。
- **試作のある画面**: スケルトンと、ユーザーに最初に見せる時点は、`${CLAUDE_PLUGIN_ROOT}/rules/prototype.md` のとおりにする。その画面を作るタスクには、画像を挙げている要件を書く。
- **`_Boundary:_`** は、`(P)` のタスクでは必須、すべてのタスクで推奨する。
- **サイズ**: サブタスクは、1つの責任境界の中の1〜3時間の作業で、確認できる成果物と、「完了」がどんな状態かを書いた箇条書きを1つ以上持つ。境界をまたぐ作業は、明示的な連携のタスクにする。
- **何もすでにあるとは考えない**: タスクに必要なひな形、マニフェスト、実行環境、SDK、フレームワークの準備、ビルドの設定やその他の設定ファイル、ホストとの連携は、その前のタスクにする。
- **要件の ID** は数字だけを、カンマで区切って列挙する。数字の ID のない要件があれば停止し、`requirements.md` を修正してもらう。
- **依存関係**のうち、境界をまたぎ、順番からは分からないものは `_Depends: X.X_` で宣言する。`(P)` は、並行できる基準を満たすタスクに付ける。並行できそうに見えるだけのタスクには、できない理由を書く。`--sequential` のときは `(P)` を使わない。
- **コンポーネントのセクションがないときの確認**(`standard` の設計): File Structure Plan のすべてのファイル、実装を縛るすべての決定、Testing Strategy のすべての項目と照らす。このとき `_Boundary:_` には、File Structure Plan のファイルかフォルダを書く。サイズによって省略したセクションのために、設計を差し戻さない。
- **`## Release`**: 公開か、実物の端末での確認でしか満たせない要件があるとき、タスクの後にこのセクションを置き、手順を書く。手順ごとに、誰が行うかと、結果を書く行を付ける。実装担当は、これを行わない。最後のレビューの後に、全体管理担当とユーザーが行う。設計が挙げる README は、それが説明する作業のタスクに入れる。
- **Lean**: 対象のスペックでは、`${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「タスク」にあるタスクを追加する。

### Step 3: 計画をレビューする

`rules/tasks-generation.md` の Task Plan Review Gate を実行する。すべての要件の ID と、設計のすべてのコンポーネント、契約、連携点、実行時の前提、検証の項目がタスクに含まれ、どのタスクも書かれたとおりに実行でき、マーカーが依存関係と一致していることを確認する。修正してもう一度実行する。修正は最大2回とする。それでも対応するタスクのない要件があれば、ユーザーに警告し、意図した不足かを確認してもらうか、タスクを作り直す。

### Step 3.5: 独立したレビュー

タスクグラフは、新しいサブエージェントにレビューさせる。自分では行わない。`requirements.md`、`design.md`、タスクのルールのパス、下書き、既存の `tasks.md` だけを渡し、自分の要約は渡さない。確認するのは次だけである:
- 隠れた前提や、足りない準備のタスク
- 依存関係や順番の間違い
- 重なる責任境界や、タスクの間であいまいな担当
- 大きすぎる、あいまいすぎる、連携のタスクでないのに境界をまたぐ、確認できる成果物がないタスク
- 要件、設計、タスクの間の矛盾

`PASS`、`NEEDS_FIXES`、`RETURN_TO_DESIGN` のどれかを返す。
- `NEEDS_FIXES`: 下書きを1回修正し、もう1回レビューさせる。2回目の判定が `PASS` でなければ、`tasks.md` を書かず、承認もせずに停止し、指摘を報告する。
- `RETURN_TO_DESIGN`: `tasks.md` を書かずに停止し、正確な抜けを示す。

`PASS` の後、`tasks.md` を書き、`spec.json` は変えずに、そのファイルの言葉づかいを、これも新しいサブエージェントに点検させる(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。どちらかのレビューのサブエージェントを起動できなければ、下書きを `tasks.md` に書き、`spec.json` はそのままにしてコミットし、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。

### Step 4: 記録する

`PASS` の後、言葉づかいが固まってからだけ、`spec.json` に `phase: "tasks-generated"`、`approvals.requirements.approved: true`、`approvals.design.approved: true`、`approvals.tasks` の `generated: true` と `approved: true`、`ready_for_implementation: true`、`updated_at` を入れる。両方のファイルをコミットして push する。

## 出力

`spec.json` の言語で200語未満: パス、メジャータスクとサブタスクの数、メジャータスクの一覧、`(P)` のタスク、サブタスクの平均の大きさ、すべての要件と設計を満たしていること、依存関係と実行時の前提を確認したこと、テストがどこにあるか、レビューの判定、次のコマンド `/sdd:kiro-impl {feature}`、または一部のタスクだけなら `/sdd:kiro-impl {feature} 1.1,1.2`。変更するときは、このスキルをもう一度実行する。
