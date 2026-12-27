---
name: kiro-spec-tasks
description: 要件と設計から実装のタスクを作る。実行できるタスクの一覧を作るときに使う。
allowed-tools: Read, Write, Edit, Glob, Grep, Agent
argument-hint: <feature-name> [-y] [--sequential]
metadata:
  shared-rules: "tasks-generation.md, tasks-parallel-analysis.md"
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **`small` のスペックにはタスクを作らない**(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)。`/sdd:kiro-impl {feature}` を案内する。
- **承認**: ユーザーが承認するのは要件だけである。要件が未承認なら停止する。`-y` は、要件へのユーザーの承認である。このスキルを実行すると設計を承認済みと記録し、Step 4 で、質問せずにタスクを承認済みと記録する(`approvals.tasks.approved: true`、`ready_for_implementation: true`)。
- **テスト**: フェーズ、スケルトンのタスク、テストをどこで書くか、`_Interfaces:_` は、`${CLAUDE_PLUGIN_ROOT}/rules/test-interfaces.md` の「タスク」に従う。
- **コンポーネントのセクションがないときの確認**(`standard` の設計): File Structure Plan のすべてのファイル、実装を縛るすべての決定、Testing Strategy のすべての項目と照らす。このとき `_Boundary:_` には、File Structure Plan のファイルかフォルダを書く。サイズによって省略したセクションのために、設計を差し戻さない。
- **`## Release`**: 公開か、実物の端末での確認でしか満たせない要件があるとき、タスクの後にこのセクションを置き、手順を書く。手順ごとに、誰が行うかと、結果を書く行を付ける。実装担当は、これを行わない。最後のレビューの後に、オーケストレーターとユーザーが行う。設計が挙げる README は、それが説明する作業のタスクに入れる。
- **言語**: 見出しと、`_` で始まる注釈の行は英語のまま残す。内容は `spec.json` の言語で書く(`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。
- **質問**は QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。確定していない質問がある間は `tasks.md` を書かない。
- **既存の動作**: `## Behavior Removals` にないものを削除するタスクは作らない。git に残っていないものを壊す作業は、それだけで1つのタスクにする(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md` の「git で元に戻せない作業」)。
- **Lean**: 対象のスペックでは、`${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「タスク」にあるタスクを追加する。
- **レビュー**(Step 3.5 と、Step 4 の前のタスクの文章レビュー。`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`): どちらも新しいサブエージェントが行い、自分では行わない。起動できなければ、下書きを `tasks.md` に書き、`spec.json` はそのままにしてコミットし、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。
- **Step 4 の後に**: 両方のファイルをコミットして push する。
<!-- sdd:end -->

# kiro-spec-tasks スキル

## 主な任務
- **成功の条件**:
  - すべての要件が、具体的なタスクに割り当てられている
  - タスクのサイズがちょうどよい(1つ1〜3時間)
  - タスクの進む順が明確になり、階層が正しい
  - できるようになることに焦点を当てた、普通の言葉の説明
  - `tasks.md` を書く前に、タスクの計画の軽いサニティレビューで、タスクグラフが実行できることを確認してある

## 実行の手順

### Step 1: 文脈を収集する

会話ですでに使えるステアリング文書とスペックの文脈は、再利用する。足りないものを次から読み込む。
ステアリング文書とスペックの文脈がすでにあっても、今のタスクに合うスキルを選ぶ:
- `.kiro/specs/{feature}/spec.json`, `requirements.md`, `design.md`
- `.kiro/specs/{feature}/tasks.md`(あれば。まとめ直すモードのため)
- 基本のステアリング文書: `product.md`、`tech.md`、`structure.md`
- その他のステアリング文書は、要件を満たすこと、設計の責任境界、実行時の前提、タスクの実行に響くチームの規約に直接関係するときだけ読む
- 明示的に依頼されたスキルと、タスクに関係するローカルのスキルやプレイブックを使う(デザイン、アクセシビリティ、UX を含む)。説明を見て選び、サブタスクでも必要なガイドだけを読む。必須の確認と、環境やプロジェクトのルールは守る。

- 実行のモードを決める:
  - `sequential = (sequential flag is true)`

**承認を確認する**:
- 自動承認の指定(`-y`)があれば: spec.json の要件と設計を自動で承認する。タスクの承認も、Step 4 で自動で扱う。
- なければ: 両方が承認済みであることを確認する(未承認なら停止する。安全とフォールバックを参照)

### Step 2: 実装のタスクを作る

- 原則のために、このスキルのフォルダの `rules/tasks-generation.md` を読む
- 並行できるかの判断の基準のために、このスキルのフォルダの `rules/tasks-parallel-analysis.md` を読む
- 形のために `${CLAUDE_PLUGIN_ROOT}/templates/specs/tasks.md` を読む(`(P)` のマーカーに対応)

#### 並行した調査

次の調査の分野は独立していて、並行して行える:
1. **文脈の読み込み**: スペックの文書(requirements.md、design.md)、ステアリング文書
2. **ルールの読み込み**: tasks-generation.md、tasks-parallel-analysis.md、タスクのテンプレート

並行した調査がすべて完了したら、タスクを作る前に発見をまとめる。

**すべてのルールに従ってタスクの一覧を作る**:
- spec.json に指定された言語を使う
- すべての要件をタスクに割り当て、数字の要件 ID だけをカンマで区切って列挙する。説明の語尾、括弧、訳、自由なラベルは付けない
- 設計のコンポーネントがすべて入っていることを確認する
- タスクの進み方が筋が通っていて、少しずつ積み上がることを確認する
- 実行するサブタスクのどれにも、「完了した」がどう見えるかを外から見える言葉で書いた、詳しい内容の箇条書きが1つ以上あるようにする
- 普通の実装のタスクは、1つの責任境界の中に収める。境界をまたぐ作業は、明確な連携のタスクにする
- `!sequential` のとき、並行の基準を満たすタスクに `(P)` を付ける
- 並行できそうに見えて安全でないときは、`(P)` を付けられない理由となる依存を明示的に書く
- 順次のモードなら、`(P)` をまったく付けない
- 既存の tasks.md があれば、新しい内容とまとめる

### Step 3: タスクの計画をレビューする

- タスクの計画の下書きは、作業中の記憶に置く。まだ `tasks.md` を書かない
- `rules/tasks-generation.md` の `Task Plan Review Gate` を行う
- 足りない所をレビューする:
  - どの要件 ID も、1つ以上のタスクに現れる
  - 設計のどのコンポーネント、契約、連携点、実行時の前提、検証の問題も、タスクに現れている
- 実行できるかをレビューする:
  - サブタスクのどれもが、1〜3時間の実行できる作業の単位である
  - サブタスクのどれにも、確認できる成果物がある
  - 実行するサブタスクのどれにも、外から見える完了の箇条書きがある
  - 暗黙の前提が暗黙のまま残っていない
  - `_Depends:_`、`_Boundary:_`、`(P)` のマーカーが、依存関係グラフとアーキテクチャの境界に、まだ合っている
- 問題がタスクの計画の中だけのものなら、下書きを修正し、書く前にレビューゲートを再度行う
- 修正は最大2回までにする
- 要件や設計の本当の漏れや矛盾が見つかったら、穴埋めのタスクを作らず、停止してユーザーを要件や設計に戻す

### Step 3.5: タスクグラフのサニティレビューを行う

`tasks.md` を書く前に、タスクグラフの、軽い独立したサニティレビューを1回行う。

- 新しいサブエージェントを起動できるなら、この手順のために1つ起動し、レビューのモードを `independent` と記録する。そうでなければ、同じレビューを今の文脈で行い、`inline` と記録する。
- 渡すのは、ファイルのパス、タスクの計画の下書き、そして既存の `tasks.md` を更新するときはまとめ直しの文脈だけにする。レビュー担当は、親がまとめた要約に依存せず、`requirements.md`、`design.md`、タスクの作り方のルールを直接読む。
- 確認するのは次だけにする:
  - 暗黙の前提、足りない準備のタスク
  - 依存や順番の間違い
  - タスクの間の、責任境界の重なりや、曖昧な担当
  - 大きすぎる、曖昧すぎる、明確な連携のタスクではないのに境界をまたぐ、または確認できる成果物のないタスク
  - 要件、設計、タスクグラフの間に生まれた矛盾
- 判定を1つ返す:
  - `PASS`(合格)
  - `NEEDS_FIXES`(修正が必要である)
  - `RETURN_TO_DESIGN`(設計に戻す)
- `NEEDS_FIXES` なら、下書きを1回だけ直し、サニティレビューをもう1回だけ行う。
- 2回目の判定が `PASS` でなければ、`tasks.md` を書かず、タスクの計画も承認せずに停止する。残った指摘を報告する。再度試したり、確定の手順へ進んだりしない。
- `RETURN_TO_DESIGN` なら、`tasks.md` を書かずに停止し、要件か設計のどこが足りないかを正確に示す。
- 範囲を絞る。計画づくりの2周目にしない。

### Step 4: 確定する

Task Plan Review Gate を満たし、タスクグラフの最新の健全性の判定が `PASS` のときだけ進む。`-y` は、これらのレビューゲートを決して省略しない。

**tasks.md を書く**:
- `.kiro/specs/{feature}/tasks.md` を作るか、更新する
- spec.json のメタデータを更新する:
  - `phase: "tasks-generated"` を入れる
  - `approvals.tasks.generated: true, approved: false` を入れる
  - `approvals.requirements.approved: true` にする
  - `approvals.design.approved: true` を入れる
  - `updated_at` の時刻を更新する

**承認**:
- 自動承認の指定(`-y`)があれば:
  - spec.json に `approvals.tasks.approved: true` を入れる
  - タスクの要約を示す(タスクの数、大きなまとまり、並行のマーカー)
  - 返す文: "Tasks generated and auto-approved. Start implementation with `/sdd:kiro-impl {feature}`"
- なければ(対話):
  - 作ったタスクの要約を示す(タスクの数、大きなまとまり、並行のマーカー)
  - ユーザーに質問する: "Tasks generated. Approve and proceed to implementation?"
  - ユーザーが承認したら:
    - spec.json に `approvals.tasks.approved: true` を入れる
    - 返す文: "Tasks approved. Start implementation with `/sdd:kiro-impl {feature}`"
  - ユーザーが修正を求めたら:
    - `approvals.tasks.approved: false` のままにする
    - 何を修正して再実行するかを案内する

## 重要な制約
- **タスクグラフ**: どのタスクもシステムに接続すること(行き場のない作業を作らない)
- **責任境界の注釈**: `(P)` のタスクには必須、すべてのタスクに推奨する(`_Boundary: ComponentName_`)
- **明確な依存**: 境界をまたぐ、分かりにくい依存を `_Depends: X.X_` で書く
- **実行できる成果物の細かさ**: どのタスクも、確認できる成果物を作ること(ファイル、エンドポイント、UI のコンポーネント、設定)。基盤のタスク(プロジェクトのスケルトン、マニフェスト、ホストへの組み込み、ビルドの設定)は、明示的に書く。すでにあると決めつけない
- **外から見える完了の状態**: 実行するサブタスクのどれにも、新しい記録の欄を追加せずに、完了した状態が見える詳しい内容の箇条書きを1つ以上入れる
- **暗黙の前提を作らない**: タスクに、実行環境、SDK、フレームワークの準備、設定ファイルが必要なら、その準備を、前に置いた別のタスクにする

## 出力の説明

spec.json に指定された言語で、短い要約を書く:

1. **状態**: `.kiro/specs/{feature}/tasks.md` にタスクを作ったことを確認する
2. **タスクの要約**:
   - 合計: メジャータスク X 個、サブタスク Y 個
   - すべてで Z 個の要件を満たしている
   - タスクの平均のサイズ: サブタスク1つにつき1〜3時間
3. **品質の確認**:
   - すべての要件をタスクに割り当てた
   - 設計を満たしていることと、実行時の前提をレビューした
   - タスクの依存を確認した
   - タスクの計画のレビューゲートに合格した
   - タスクグラフのサニティレビュー: `PASS`。実際のモード(`independent` か `inline`)を報告する
   - テストのタスクが入っている
4. **次に行うこと**: タスクを読み、よければ進む

**形式**: 簡潔に(200語未満)

## 安全とフォールバック

### 問題が発生した場合

**要件か設計が未承認**:
- **実行を停止する**: 承認された要件と設計がなければ進めない
- **ユーザーへのメッセージ**: "Requirements and design must be approved before task generation"
- **推奨する行動**: "Run `/sdd:kiro-spec-tasks {feature} -y` to auto-approve all (requirements, design, and tasks) and proceed"

**要件か設計がない**:
- **実行を停止する**: 両方の文書が必要である
- **ユーザーへのメッセージ**: "Missing requirements.md or design.md at `.kiro/specs/{feature}/`"
- **推奨する行動**: "Complete requirements and design phases first"

**要件を満たしきれていない**:
- **警告**: "Not all requirements mapped to tasks. Review coverage."
- **ユーザーの行動が必要**: 意図した抜けだと確認してもらうか、タスクを作り直す

**タスクのレビューで見つかったスペックの抜け**:
- **実行を停止する**: 取りつくろった `tasks.md` を書かない
- **ユーザーへのメッセージ**: "Requirements/design do not provide enough clear coverage to generate an executable task plan"
- **推奨する行動**: "Refine requirements.md or design.md, then re-run `/sdd:kiro-spec-tasks {feature}`"

**テンプレートやルールがない**:
- **ユーザーへのメッセージ**: "Template or rules files missing in `${CLAUDE_PLUGIN_ROOT}/`"
- **フォールバック**: 警告を付けて、その場の基本の構成を使う
- **推奨する行動**: "Check repository setup or restore template files"
- **数字の要件 ID がない**:
  - **実行を停止する**: requirements.md のすべての要件に、数字の ID が必要である。数字の ID がない要件があれば停止し、タスクを作る前に requirements.md を修正するよう求める。

### 次のフェーズ: 実装

タスクは、Step 4 でユーザーの確認によって承認される。承認されたら:
- 自律して実装する: `/sdd:kiro-impl {feature}`
- 特定のタスクだけ: `/sdd:kiro-impl {feature} 1.1,1.2`
