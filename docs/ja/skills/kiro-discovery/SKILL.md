---
name: kiro-discovery
description: 新しい作業のエントリーポイント。最もよい進み方や作業の分け方(既存のスペックの更新、新しいスペックの作成、両方の混合、スペック不要)を決め、順を追った対話で考えを固める。
allowed-tools: Read, Write, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
argument-hint: <考えや依頼>
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **スペックの必要な依頼には、常に新しいスペックを作る**。既存の機能を変えるときも同じである。Path A の代わりに Path C を使い、Path E の `## Existing Spec Updates` の項目も、それぞれ新しいスペックにする。機能の今の姿がある `.kiro/baseline/<feature>/` を元に書く(`${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`)。完了したスペックを拡張しない。
- **作業場所**: スペックの最初のファイルを書く前に、ブランチ `spec/<name>` とその git ワークツリーを用意し、そこで作業する(`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`)。
- **あなたが決めて、質問せずに報告するもの**: Step 2 の進み方、スペックの数、スペックごとの変更サイズ(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)、Lean の対象かどうか(`${CLAUDE_PLUGIN_ROOT}/rules/lean.md`)。Step 8 で、すべてを理由と一緒にユーザーに伝える。ユーザーは、それを変えられる。
- **聞き取り**(Step 4〜6): Claude Code の Skill ツールで `grilling` スキルを呼び、1問ずつではなく、回に分けて質問する。質問は、先に `.kiro/specs/<feature-name>/qa/` の QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。アプローチの選択も同じである。回の前に、でき上がったものをユーザーが初めて使う所から最後まで順にたどり、まだ決まっていないものを追加する。推奨案の回答にすべて従っても、成功することを確認する。すべての質問が確定したら、最後の確認を求めずに進む。確定していない質問がある間は、Step 7 に進まない。 回答を待つ間は、ユーザーの言葉とそれまでの調査を、`interview.yaml` の `findings` に保存する。依頼に選択の余地がなければ Step 5 を省略し、その旨をブリーフに書く。`roadmap.md` の最後には、`## QA` と、聞き取りの記録のパスを置く。
- **調査**: 似たシステム(Step 4)、技術の選択肢(Step 5)、実現できるか(Step 5)を、いつ、どう調査するかは、このスキルのフォルダの `rules/discovery-research.md` にある。Step 7 で、結果を `.kiro/specs/<feature>/research.md` に書く。
- **ブリーフ**: `## Scope` の項目は、どれも出典 `(request)` か `(Q-03)` で終える。依頼にも回答にもない項目は書かず、代わりに質問する。何かを削除する項目には、ユーザーが何をできなくなるかを書く。`## Constraints` の後に、次のセクションを追加する:

  ```markdown
  ## User's Words(ユーザーの言葉)
  - First request, YYYY-MM-DD: "[ユーザーが書いたとおりの文]"
  - [あとから来た指示も、同じ形で]
  ## Baseline
  - **Changes(変える機能)**: [このスペックが変える既存の機能と、baseline があるかどうか]
  - **New features(新しい機能)**: [このスペックが作る機能]
  ## Change Size
  - **Size(サイズ)**: small | standard | large
  - **Reason(理由)**: [${CLAUDE_PLUGIN_ROOT}/rules/change-size.md のどの基準によるか]
  ## Lean
  - **Target(対象)**: yes | no
  - **Reason(理由)**: [${CLAUDE_PLUGIN_ROOT}/rules/lean.md の基準による]
  ## QA
  - Interview record(聞き取りの記録): `.kiro/specs/<feature-name>/qa/` (なければ none)
  ```
- ユーザーが削除してと依頼していない**既存の動作**は残す(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。スペックの間で部分を移しても、削除したことにはしない。
- **ユーザーに伝える前に**: `${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` のとおりに書き、`brief.md` と `research.md` の点検を受け(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)、パスを指定してコミットし、ブランチを push する。
- **次の手順**: 複数のスペックでは、順番の最初のものに `/sdd:kiro-spec-init`。`/sdd:kiro-spec-batch` は、ユーザーがすべてのスペックを一度に作りたいときだけ使う。スペックを最後まで進める `/sdd:kiro-orchestration` も案内する。
<!-- sdd:end -->

# kiro-discovery スキル

## 主な任務
- **成功の条件**:
  - 今のプロジェクトの状態に基づいて、正しい進み方や作業の分け方が決まっている
  - ユーザーの意図が、思い込みではなく質問で明確になっている
  - 出力が、説明だけでなく、すぐ実行できる次の手順になっている

## 実行の手順

### Step 1: 軽く見渡す

進み方を決めるために、**概要の情報だけ**を収集する。ファイルの全文は、まだ読まない。

- **スペックの一覧**: `.kiro/specs/*/spec.json` を Glob で探し、それぞれの `name`、`phase`、`approvals` の状態を読む。機能の名前と今の状態を記録する。
- **ステアリング文書の有無**: `.kiro/steering/` にどのファイルがあるかを見る(product.md、tech.md、structure.md、roadmap.md)。内容はまだ読まない。
- **ロードマップの確認**: `.kiro/steering/roadmap.md` があれば読む。前の discovery で決めたプロジェクト全体の情報(アプローチ、範囲、制約、スペックの一覧)が入っている。これでプロジェクトの文脈を取り戻す。
- **最上位の構成**: プロジェクトのルートフォルダを一覧し、主なフォルダとファイルを記録する。下のフォルダには入らない。

この手順では、文脈をほとんど使わないようにする。`specs/` が空でステアリング文書もなければ、「まっさらなプロジェクト」と控え、Step 2 に進む。

### Step 2: 進み方を決める

ユーザーの依頼と Step 1 の情報から、どの進み方に当たるかを決める:

**Path A: 既存のスペックに含まれる**
- 依頼が、既存のスペックのドメインの中の拡張、改善、修正である
- 依頼の意味のある部分が、すべてそのスペックの責任境界に収まる
- 残る小さな作業は、新しいスペックを作らずに直接できる
- 残りの手順を省略する

**Path B: スペックは不要な**
- 依頼が、不具合の修正、設定の変更、単純なリファクタリング、ごく小さな追加である
- 依頼の意味のある部分に、新しい、または更新したスペックの責任境界が必要なものがない
- 依頼のために、既存のスペックを更新する必要もない
- 残りの手順を省略する

**Path C: 範囲が1つの新しい機能**
- 依頼が新しく、既存のスペックと重ならず、1つのスペックに収まる

**Path D: 複数の範囲に分ける必要がある**
- 依頼が複数のドメインにまたがるか、1つのスペックでは20個以上のタスクになる

**Path E: 混ざった分け方**
- 依頼に、既存のスペックの拡張、1つ以上の新しいスペックの候補、(あれば)直接実装する作業が混ざっている
- 本当に新しいスペックの責任境界が1つ以上必要なときだけ、この進み方を使う

Path C/D/E では、決めた進み方(または混ざった分け方)をユーザーに示し、確認してから進む。
Path A/B では、次にすることを推奨して停止する。

### Step 3: 文脈を深く読み込む

**Path C、D、E のときだけ。** ここで、discovery に必要な文脈を読み込む。

**メインの文脈で**(ユーザーとの対話に欠かせないもの):
- **ステアリング文書**: product.md と tech.md(あれば)を読み、プロジェクトの目標、制約、技術の構成を知る
- **関係するスペック**: 依頼が既存のスペックの隣にあるなら、そのスペックの requirements.md を読み、責任境界を知って重なりを避ける

**Agent ツールでサブエージェントに任せる**(探索でメインの文脈を埋めないため):
- **コードベースの探索**: サブエージェントを起動し、コードベースを調査させ、整理した要約を返させる。プロンプトの例: "Explore this project's codebase. Summarize: (1) tech stack and frameworks, (2) directory structure and key modules, (3) patterns and conventions used, (4) areas relevant to [user's request]. Return a summary under 200 lines."(このプロジェクトのコードベースを調査し、技術の構成、フォルダの構成と主なモジュール、使われているパターンと規約、ユーザーの依頼に関係する部分を、200行未満の要約で返す)
- サブエージェントは Read/Glob/Grep で調査し、結果を返す。メインの文脈に入るのは要約だけである。
- Path D/E では、自然なドメインの境界、今のモジュールの分かれ方、どこが既存のスペックの拡張に見えてどこが新しい責任境界に見えるかも、サブエージェントに調査させる。
- Step 1 のルートフォルダの一覧で足りる、小さく明らかな依頼なら、サブエージェントの起動を省略する。

**文脈の予算**: メインの文脈に読み込むものを、合計約500行未満にする。重い探索はサブエージェントが行う。

### Step 4: 考えを理解する

明確にするための質問を、**順番に**(一度にすべてではなく)質問する。機能の細部より、責任境界を見つけることを優先する:

1. **誰が、なぜ**: 誰が困っているか。どんな苦労があるか。
2. **望む結果**: 完了したとき、何が成り立っているべきか。
3. **責任境界の候補**: この作業で、責任が自然に分かれる境界はどこか。どこで分ければ、別々に実装を進められるか。
4. **責任境界の外**: 関係があっても、このスペックが担当しないと明言すべきものは何か。
5. **既存のものと新しいもの**: どの部分が既存のスペックの拡張に見え、どの部分が本当に新しい責任境界に見えるか。
6. **上流と下流**: 既存のどのシステム、スペック、コンポーネントに依存するか。これからのどんな作業が、これに依存しそうか。
7. **制約**: 技術、期限、互換性の制約はあるか。

読み込んだ文脈から回答を推測できない質問だけを質問する。ステアリング文書がすでに回答している質問は省略する。ユーザーがすでに明示的に説明しているなら、Step 5 に進む。
目的は、担当を最終的に決めることではない。後でスペック、タスク、レビューの範囲になる、最も明確な責任境界を見つけることである。

### Step 5: アプローチを提案する

**具体的なアプローチを2〜3個**、トレードオフと一緒に提案する:

アプローチごとに:
- **アプローチの名前**: 1行の要約
- **どう動くか**: 技術的なアプローチを2〜3文で
- **良い点**: このアプローチの良いところ
- **悪い点**: リスクや欠点
- **規模の見積もり**: おおよその複雑さ(小 / 中 / 大)

技術の調査が必要なら(なじみのないフレームワーク、ライブラリの評価)、Agent ツールでサブエージェントを起動する。プロンプトの例: "Research [topic]: compare options, check latest versions, note known issues. Return a summary of findings with recommendation."(選択肢を比較し、最新のバージョンを確認し、既知の不具合を記録し、推奨案を添えた要約を返す)。サブエージェントは WebSearch/WebFetch を使い、短い要約を返す。検索結果そのものは、メインの文脈に入らない。

アプローチを1つ推奨し、理由を説明する。

**ユーザーがアプローチを選んだら**、Step 6 に進む前に、サブエージェントを起動して実現できるかを確認する。プロンプトの例: "Verify the viability of this technical approach: [chosen tech stack / key libraries]. Check: (1) Are these technologies still actively maintained? (2) Any license incompatibilities (e.g., GPL contamination)? (3) Do the components actually work together for [use case]? (4) Any known showstoppers (critical bugs, security vulnerabilities, platform limitations)? Return only issues found, or 'No issues found' if everything checks out."(今も保守されているか、ライセンスの衝突がないか、組み合わせて本当に動くか、致命的な問題が知られていないかを確認し、見つかった問題だけを返す)

確認で問題が見つかったら、ユーザーに示し、アプローチの選択をやり直す。問題がなければ Step 6 に進む。

### Step 6: 固めて確認する

- アプローチについてのユーザーの質問や懸念に回答する
- 必要なら範囲を狭める。小さくて届けられる単位と、明確な責任の境界を優先する
- Path D/E では、依存の順番を付けて作業の分け方を提案する
  - 責任境界を持つ価値のある新しい機能1つにつき、スペック1つ
  - 既存のスペックの拡張は、対象のスペックと一緒に明示的に列挙する
  - 本当に小さな、直接実装する項目は、無理にスペックに入れず、分けて列挙する
  - スペックやワークフローの間の依存を、明示的に書く
  - プロジェクトの必要に応じて、縦の切り方(エンドツーエンドの価値)と横のレイヤー(一度に1つのレイヤー)を考える
- 最後の方向を確認する

### Step 7: ファイルに書く

**重要: 次のコマンドを推奨する前に、必ず Write ツールでこれらのファイルを作る。会話の文章は、セッションをまたいで残らない。この手順を省略すると、セッションが完了したときに、discovery の分析がすべて失われる。**

**Path C(スペック1つ)の場合**:

Write ツールで、次の構成の `.kiro/specs/<feature-name>/brief.md` を作る:

```
# Brief: <feature-name>

## Problem
[誰が困っているか、どんな苦労があるか]

## Current State
[既存のもの、足りないもの]

## Desired Outcome
[完了したときに成り立っているべきこと]

## Approach
[選んだアプローチと、その理由]

## Scope
- **In(含む)**: [この機能に含めるもの]
- **Out(含まない)**: [明示的に除くもの]

## Boundary Candidates
- [責任の境界 1]
- [責任の境界 2]

## Out of Boundary
- [このスペックが担当しないと明言する、目標でないもの]

## Upstream / Downstream
- **Upstream(上流)**: [このスペックが依存する、既存のシステムやスペック]
- **Downstream(下流)**: [これを使いそうなものや、続くスペック]

## Existing Spec Touchpoints
- **Extends(拡張)**: [この作業が更新する既存のスペック。あれば]
- **Adjacent(隣)**: [重なりを避けるべき、隣接するスペックやモジュール]

## Constraints
[技術、互換性、その他の制約]
```

**Path D(複数のスペックに分ける)の場合**:

Write ツールで次を作る:
- `.kiro/steering/roadmap.md`
- `## Specs (dependency order)` に列挙した機能ごとの `.kiro/specs/<feature>/brief.md`

ロードマップは次の構成にする:

```
# Roadmap

## Overview(概要)
[プロジェクトの目標と選んだアプローチ。1〜2段落]

## Approach Decision
- **Chosen(選んだもの)**: [アプローチの名前と要約]
- **Why(理由)**: [主な理由]
- **Rejected alternatives(選ばなかった案)**: [検討したものと、選ばなかった理由]

## Scope
- **In(含む)**: [プロジェクト全体に含めるもの]
- **Out(含まない)**: [明示的に除くもの]

## Constraints
[技術、互換性、期限、その他のプロジェクト全体の制約]

## Boundary Strategy
- **Why this split(この分け方の理由)**: [このスペックの責任境界で、独立性が高まる理由]
- **Shared seams to watch(注意が必要な共有の境界)**: [注意深いレビューが必要な、スペックをまたぐ境界]

## Specs (dependency order)
- [ ] feature-a -- [1行の説明]. Dependencies: none
- [ ] feature-b -- [1行の説明]. Dependencies: feature-a
- [ ] feature-c -- [1行の説明]. Dependencies: feature-a, feature-b
```

次に、`## Specs (dependency order)` に列挙した**すべての**機能に、Path C のブリーフの形で `.kiro/specs/<feature>/brief.md` を作る。これで、`/sdd:kiro-spec-batch` でスペックを並行して作れる。

**Path E(混ざった分け方)の場合**:

Path D と同じロードマップの構成に、次のセクションを追加する:

```
## Existing Spec Updates
- [ ] existing-feature-a -- [拡張の1行の説明]. Dependencies: none
- [ ] existing-feature-b -- [拡張の1行の説明]. Dependencies: feature-a

## Direct Implementation Candidates
- [ ] small-item-a -- [直接実装のままにする理由]
- [ ] small-item-b -- [直接実装のままにする理由]

## Specs (dependency order)
- [ ] new-feature-a -- [1行の説明]. Dependencies: none
- [ ] new-feature-b -- [1行の説明]. Dependencies: new-feature-a
```

Path E のルール:
- `## Specs (dependency order)` には**新しいスペックだけ**を入れる。`/sdd:kiro-spec-batch` が、変えずに読み取れるようにするためである
- 既存のスペックの拡張は、`## Existing Spec Updates` に書く
- 本当にスペックの不要な作業は、`## Direct Implementation Candidates` に書く
- `brief.md` は、`## Specs (dependency order)` に列挙した**新しいスペック**にだけ作る

**再度入ったとき(roadmap.md がすでにある)**:
Write ツールで、次の新しいスペックの brief.md を作る。範囲や順番が変わっていたら、Write ツールで roadmap.md を更新し、完了した項目と前のフェーズは残す。

書いた後、読み返してファイルがあることを確認する。

### Step 8: 次の手順を推奨する

次のコマンドを推奨して停止する。このスキルから、続くスペックの作成を自動で実行してはならない。

- Path A: `/sdd:kiro-spec-requirements {feature}` で、既存のスペックを更新する
- Path B: スペックを作らずに直接実装することを推奨する
- Path C: デフォルトでは `/sdd:kiro-spec-init <feature-name>`
  - 早く進む道(任意): ユーザーがすぐ続けたいと明示的に言ったら `/sdd:kiro-spec-quick <feature-name>`
- Path D: デフォルトでは `/sdd:kiro-spec-batch`(roadmap.md の依存の順番に沿って、すべてのスペックを並行して作る)
  - 慎重な道(任意): 残りをまとめて作る前に最初の1つを確認したいときは `/sdd:kiro-spec-init <first-feature-name>`
- Path E: 分けたもののうち、新しいスペックの数で次のコマンドを選ぶ
  - 新しいスペックがちょうど1つ: `/sdd:kiro-spec-init <new-feature-name>`
  - 新しいスペックが複数: `/sdd:kiro-spec-batch`
  - どの既存のスペックを `/sdd:kiro-spec-requirements <feature>` で見直すべきかも書く
- 再度入ったとき: `/sdd:kiro-spec-init <next-feature-name>`。複数のスペックが残っていれば `/sdd:kiro-spec-batch`

分けた結果が、既存のスペックの更新と直接の実装だけなら、Path E を使わない。1つの既存のスペックが明らかに受け皿なら Path A を選ぶ。そうでなければ、ロードマップに項目を作らず、既存のスペックの更新と直接の実装を推奨する。

## 重要な制約
- **続きの元になるのは、ディスクのファイルである**: Path C/D/E では、次のコマンドを推奨する前に、必要な brief.md と roadmap.md を作る。discovery の結果を、会話の文章だけに残してはならない。

## 安全とフォールバック

**ロードマップがすでにある(再度入った)**:
- 質問の前に roadmap.md を読み、プロジェクトの文脈を取り戻す
- 完了したスペックの状態から、次のスペックを決める
- brief.md は次のスペックの分だけ書く(必要になったときに書く)
- 実装して分かったことで範囲や順番が変わったら、roadmap.md を更新する
- 依頼がプロジェクトを拡張するものなら、新しいスペックを新しいフェーズとして追加する。既存の内容を上書きしない
