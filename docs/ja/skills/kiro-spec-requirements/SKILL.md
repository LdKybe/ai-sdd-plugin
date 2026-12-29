---
name: kiro-spec-requirements
description: プロジェクトの説明とステアリング文書を元に、EARS の形の要件を作る。プロジェクトの説明から要件を作るときに使う。
allowed-tools: Read, Write, Edit, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
metadata:
  shared-rules: "ears-format.md, requirements-review-gate.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。このスキルのルールやテンプレートのファイルが、この文章と違う所では、この文章に従う。

# kiro-spec-requirements

`.kiro/specs/{feature}/requirements.md` を書く。機能が何をしなければならないかを、EARS の受け入れ条件の付いた、番号のある要件にする。どう作るかは設計に書く。

## 常に守るルール

- **どの受け入れ条件にも出典を書く。出典のないものは `requirements.md` に入れない**(`${CLAUDE_PLUGIN_ROOT}/rules/requirement-sources.md`)。受け入れ条件の終わりに、マーカー `(brief)`、`(request)`、`(Q-03)`、`(prototype)`、またはその複数を付ける。調査やコードで見つけたもの、あなた自身の判断は、出典ではない。それは提案であり、ユーザーに質問する。レビューゲートが、足りない所を修正するように言っている所でも同じである。どの出典にもない利用の流れ、エラーの場合、境界の条件は、修正ではなく提案として扱う。
- ユーザーが削除してと依頼していない**既存の動作**は残す(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。置き換える受け入れ条件ごとに、今ユーザーにできて、変えた後にできなくなることは何かを考える。
- **質問**は QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。提案と、下書きについての質問は、必要な数だけ、1回にまとめて質問する。代わりに自分の思い込みを書かない。範囲、動作、境界の条件について、説明が何通りにも読める所は、その要件を書く前に質問する。確定していない質問がある間は、Step 5 を行わず、承認も求めない。
- **言語**: 見出し、ラベル、EARS の定型句は英語のまま残す。内容は `spec.json` の言語で書く(指定がなければ英語。`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`)。

## ここに書くもの

要件には、ユーザーが確認できることを書く。技術の名前を出さずに書ける受け入れ条件は、ここに書く。技術の選択が必要なら、設計に書く。

- **ユーザーに質問するもの**: 含むものと含まないもの。何かが起きたときにユーザーに見えるもの。業務のルール、上限、エラーの条件、特別な場合。ユーザーから見た応答時間、可用性、安全性。ユーザーや運用者に見えるものが変わる場合に限り、機能が依存するものと、持たないもの。
- **質問しないもの**: 技術スタック、アーキテクチャのパターン、API の設計、データモデル、コンポーネントの構造や担当、機能以外の要件の実現方法。

## 手順

### Step 1: 文脈を収集する

- `spec.json`、`brief.md`、QA の記録、プロジェクトの説明のある `requirements.md`。説明がなければ質問する
- `spec.json` の `prototype` が `recorded` のとき: `${CLAUDE_PLUGIN_ROOT}/rules/prototype.md`、`prototype/index.md`、その画像。それに合わせて下書きを改訂する
- `.kiro/steering/` の `product.md`、`tech.md`、`structure.md`。なければ、品質が下がる可能性があると伝える
- `${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`、スペックが変える機能それぞれの `.kiro/baseline/<feature>/requirements.md`、その機能を今のように実行しているソースファイルと、その呼び出し元

会話にすでにあるものは再利用する。他のステアリング文書は、機能の範囲、利用者の像、業務やドメインのルール、コンプライアンスやセキュリティの制約、運用の制約、既存の製品の境界に直接関係するときだけ読む。ユーザーが依頼したスキルと、タスクの分野に合うスキル(デザイン、アクセシビリティ、UX)は、説明を見て選んで使う。小さなタスクでも、文脈が読み込み済みでも同じである。読むのは必要なガイドだけにする。必須の確認と、実行環境とプロジェクトのルールは守る。

### Step 2: ルールを読み、調査する

このスキルのフォルダの `rules/ears-format.md` と `rules/requirements-review-gate.md`、`${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements.md` を読む。テンプレートがなければ、パスと一緒にそう伝え、基本的な構成で書く。

調査をこの会話に入れずに済むときは、サブエージェントに短い要約(150行未満)を返させる。要件が関係する、コードの既存の機能とインターフェイスとパターン。必要なときは、その分野の外部の知識(分野に固有の要件、標準、ベストプラクティス)。多くのステアリング文書やプレイブックのうち、ここで必要な部分。コードの少ない新しいプロジェクトでは使わない。結果は、下書きの前に自分でまとめる。

### Step 3: 下書きする

レビューゲートに合格するまで、下書きは会話の中に置く。

- 要件は、ステアリング文書の内容に合わせる。
- 関連する動作を要件にまとめる。見出しは数字の ID で始め("Requirement 1")、文字の ID は使わない。既存の ID は数字に変え、対応を保つ。
- どの受け入れ条件も、EARS の形で、テストでき、意味が1つに決まり、合う主語を使う(ソフトウェアなら、システムかサービス)。
- 文書には、テンプレートのセクションの他に、次を置く:
  - `## Project Description (Input)`。そのまま、`## Introduction` の前に残す
  - `## Boundary Context` は必ず置き、**Out of scope** を空にしない。出典が、何を範囲の外にするかを言っていなければ、質問する。機能に含むものと、隣の機能に期待するものを書き、どのコンポーネントを誰が持つかは書かない
  - 要件の見出しのすぐ次の行に、baseline のマーカー: `_Baseline: <feature> new_` か `_Baseline: <feature> R-<number>_`
  - 最後に `## Behavior Removals`(何も削除しないなら `- none`)。今の要件を削除するスペックでは `## Baseline Removals` も置く

### Step 4: レビューする

1. Requirements Review Gate を実行する。下書きだけの問題は修正し、もう一度実行する。修正は最大2回とする。実際のあいまいさや矛盾は、ユーザーへの質問にする。
2. レビュー担当が読めるように、下書きを `requirements.md` に書く。`approvals.requirements.generated` は `false` のままにする。次の3つを、それぞれ新しいサブエージェントが行う。出典のレビュー(`requirement-sources.md`)、既存の動作の読み合わせ(`behavior.md` の「要件をユーザーに提示する前」。アプリも baseline も存在しないプロジェクトでは行わない)、文章が固まってからの文章レビュー(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。起動できなければ、`phase: "requirements-drafted"` を入れてコミットし、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。

### Step 5: 完了させる

最終の `requirements.md` を書く。`spec.json` に `phase: "requirements-generated"`、`approvals.requirements` の `generated: true` と `approved: false`、`updated_at` を入れ、`prototype` が `recorded` なら `in-requirements` にする。`requirements.md`、`spec.json`、`qa/` をコミットして push する。

## 出力

`spec.json` の言語で、Markdown の見出しを付けて、削除の一覧を除いて300語未満:
- 3〜5個の箇条書きで要件の領域、書いたファイル、レビューゲートに合格したこと
- `## Behavior Removals` の全項目、または何も削除しないこと
- 分かっていれば、変更サイズとその理由
- 試作があれば、レポートのリンク
- 承認するか、足りないものや変えるものを伝えてほしいという依頼。変更するときは、このスキルをもう一度実行する。画面を変えるスペックで試作がないときは、先に試作できることを1行で加える(`/sdd:kiro-prototype {feature}`)

**承認**: この会話でユーザーが承認したら、`approvals.requirements.approved: true` と `updated_at` を入れ(`small` のスペックでは `ready_for_implementation: true` も)、`docs(<feature>): requirements approved` としてコミットする。`small` のスペックは、そのまま `/sdd:kiro-impl {feature}` へ進む(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)。

他のサイズでは、次は `/sdd:kiro-spec-design {feature}`。`-y` を付けると、要件を承認してそのまま進む。既存のコードでは、先に `/sdd:kiro-validate-gap {feature}` を行うことを勧めるが、任意である。
