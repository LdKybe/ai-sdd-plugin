---
name: kiro-spec-design
description: 要件(何を)をアーキテクチャ(どうやって)に置き換える、詳しい技術設計を、discovery の手順を踏んで作る。要件からアーキテクチャを作るときに使う。
allowed-tools: Read, Write, Edit, Grep, Glob, WebSearch, WebFetch, Agent
argument-hint: <feature-name> [-y]
metadata:
  shared-rules: "design-principles.md, design-discovery-full.md, design-discovery-light.md, design-synthesis.md, design-review-gate.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。このスキルのルールやテンプレートのファイルが、この文章と違う所では、この文章に従う。

# kiro-spec-design

`.kiro/specs/{feature}/design.md` を書く。承認された要件をどう実現するかを、タスクとレビューを導けるほど明確な責任境界と一緒に書く。元になった調査は `research.md` に置く。

## 常に守るルール

- **承認された要件が先。** 要件がなければ停止し、`/sdd:kiro-spec-requirements {feature}` を案内する。未承認なら停止してそう伝え、`/sdd:kiro-spec-design {feature} -y` を案内する。`-y` はユーザーの承認である。ユーザーが付けたときか、このスキルを実行するスキルが、ユーザーの同意の後でそう書いているときだけ使う。付いていれば、先に進む前に `spec.json` に `approvals.requirements.approved: true` を入れる。質問への回答にはならない。
- **変更サイズ**(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`): `small` のスペックには設計を作らない。停止し、`/sdd:kiro-impl {feature}` を案内する。`spec.json` に `change_size` がなければ、ここで `standard` か `large` かを決める。`large` の基準に1つでも当たったら、すぐにサイズを上げ、残りを埋める。
- **設計が削除するのは、`## Behavior Removals` に列挙したものだけである**(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。`rules/design-synthesis.md` の "Simplify" は、作り方を簡単にすることであり、ユーザーのできることを減らすことではない。
- **試作**: 要件が試作の画像を参照しているときは、画像を開き、`${CLAUDE_PLUGIN_ROOT}/rules/prototype.md` の「要件からコードへ」のとおりに設計する。
- **質問**: 要件の抜けと、ユーザーにしか決められないトレードオフは、QA の記録に入れる(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。確定していない質問がある間は、`design.md` を書かない。要件の抜けは `requirements.md` で修正し、ここでごまかさない。
- **設計は、ユーザーの承認を待たない。** 報告して、次のコマンドを示す。`/sdd:kiro-spec-tasks` が、設計を承認済みと記録する。
- **要件の ID**: `requirements.md` の数字の ID(`1.1`)だけを使う。数字の ID がないか、"Requirement A" のような見出しなら、停止して修正してもらう。
- **言語**: 見出し、表の見出し、項目名は英語のままにし、内容は `spec.json` の言語で書く(`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。

## 手順

### Step 1: 文脈を収集する

- `spec.json`、`requirements.md`、QA の記録、`research.md`、既存の `design.md`(あれば、作り直さずに改訂する)
- `.kiro/steering/` の `product.md`、`tech.md`、`structure.md`(なければ、そう伝えて続ける)と、スペックが変える機能ごとの `.kiro/baseline/<feature>/design.md`
- `${CLAUDE_PLUGIN_ROOT}/templates/specs/design.md` と `${CLAUDE_PLUGIN_ROOT}/templates/specs/research.md`、このスキルのフォルダの `rules/design-principles.md`。テンプレートがなければ、パスと一緒にそう伝え、基本的な構成で続ける

会話にすでにあるものは再利用する。他のステアリング文書は、要件を満たすこと、アーキテクチャの境界、連携、実行時の前提、セキュリティや性能の制約、実装の準備状況に影響するチームの規約に直接関係するときだけ読む。ユーザーが依頼したスキルと、タスクの分野に合うスキル(デザイン、アクセシビリティ、UX)は、説明を見て選んで使う。小さなタスクでも、文脈が読み込み済みでも同じである。読むのは必要なガイドだけにする。必須の確認と、実行環境とプロジェクトのルールは守る。新しいライブラリを使わずに自分で作るときも、その分野のスキルを参照する。

### Step 2: 調査する

機能を分類し、このスキルのフォルダの、合うルールを読む:
- **新しい機能か、複雑な連携**: `rules/design-discovery-full.md`。WebSearch と WebFetch で、最新のやり方、依存先(API、バージョン、互換性)、公式の文書、既知の問題、性能、セキュリティを調べる
- **拡張**: `rules/design-discovery-light.md`。コードの連携点、既存のパターン、コードの規約、互換性を見る
- **簡単な追加**(CRUD、UI): 既存のパターンを短く確認する。サブエージェントは使わない

コードベースの分析と外部の調査は、互いに依存しない。生のデータをこの会話に入れずに済むときは、サブエージェントに渡し、結果の要約を求める。

`research.md` を、テンプレートの構成で作るか更新する。discovery やギャップ分析が書いた内容は残す。書くもの: 範囲と主な結果、調べたことと出典と意味、API の契約と制約、従うか拡張する既存のパターン、アーキテクチャの選択肢、決定と理由、連携点と依存先、リスクとその対策、責任境界の候補、境界の外としたもの、再検証の条件になりそうなもの、参照したスキルと使ったガイド(短く)。

### Step 3: まとめる

`rules/design-synthesis.md` を自分で適用する。全体像が必要だからである。一般化、作るか採用するかの決定、簡単にしたことを `research.md` に記録する。

**Lean**: スペックが Lean の対象かどうかが `spec.json` になければ、ここで決める。対象なら、Step 4 の前にモデルを書いて条件を証明し、`design.md` に `## Lean Model` を追加する(`${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「設計」)。

### Step 4: 下書きする

テンプレートの構成と指示に従う。Step 5 のレビューゲートに合格するまで、下書きは会話の中に置く。

- **セクション**: `standard` の設計には `## Boundary Commitments`、`## File Structure Plan`、`## Design Decisions`、`## Testing Strategy` を置き、テンプレートの他のセクションは、それがないと実装担当が違うものを作ってしまうときだけ追加する。`large` の設計にはすべてを置く。
- **責任境界が先**: 何よりも先に、このスペックが持つもの、持たないもの、許される依存先、他の再検証が必要になる変更を書く。
- **File Structure Plan**: 具体的なパスと、それぞれの明確な1つの責任、作るファイルか変えるファイルか(コードベースで確認する)。タスクの `_Boundary:_` の元になる。あいまいだと、実装もあいまいになる。
- **`## Design Decisions`**(`## File Structure Plan` の前に置く): 読む人がコードからは分からないこと。決定ごとに、**Decision**(決定)、**Why**(理由)、**Not chosen**(選ばなかったもの)。元になった調査は `research.md` に置く。git に残っていないものを壊すか作り替える作業には、それを書いた決定を置く。
- **`## Testing Strategy`** は、`${CLAUDE_PLUGIN_ROOT}/rules/test-interfaces.md` の「設計」の表で開始する。項目は受け入れ条件から作る。「ログインが動くことをテストする」ではなく、コンポーネントと動作、何をなぜ確認するかを書く。テストは `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md` に従う。
- **`## Requirements Traceability` を置かないとき**は、どの要件の ID も、それを実現する File Structure Plan の項目か決定と、それを確認する Testing Strategy の項目に書く。
- **型**: プロジェクトの言語に合ったやり方で、型を厳密にする。静的型付けの言語では、明示的な型を使い、安全でないキャストを避ける。TypeScript では `any` を使わない。動的型付けの言語では、型ヒントを付け、境界で検証する。公開インターフェイスは文書にする。
- 設計は、ステアリング文書の内容と既存のパターンに合わせる。Step 2 と Step 3 の結果を全体で使い、アーキテクチャが複雑な所には図を入れる。

### Step 5: 下書きをレビューする

設計にあるセクションについて `rules/design-review-gate.md` を実行する。サイズによって省略したセクションは、指摘にしない。設計を完成させる前に、要件を満たしていること、アーキテクチャの準備ができていること、そのとおりに実装できることを確認する。下書きだけの問題は修正し、もう一度レビューする。修正は最大2回とする。要件に実際の抜けがあれば、設計を停止する。抜けを示し、`requirements.md` を修正してからこのスキルをもう一度実行するように伝える。

その後、`design.md` と `research.md` を書き、`spec.json` は変えずに、両方のファイルの言葉づかいを新しいサブエージェントに点検させる(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。起動できないときは、コミットし、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。

### Step 6: 記録する

言葉づかいが固まったら、`spec.json` に `phase: "design-generated"`、`approvals.design` の `generated: true` と `approved: false`、`approvals.requirements.approved: true`、`updated_at` を入れる。パスを指定してファイルをコミットし、push する。

## 出力

`spec.json` の言語で200語未満: ファイル、行った調査の種類、設計を決めた2〜3個の結果、レビューゲートに合格したこと、変更サイズと Lean の決定とその理由、次のコマンド `/sdd:kiro-spec-tasks {feature}`。その前に、任意のレビューとして `/sdd:kiro-validate-design {feature}` がある。変更するときは、このスキルをもう一度実行する。
