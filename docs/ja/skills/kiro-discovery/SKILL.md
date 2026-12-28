---
name: kiro-discovery
description: 新しい作業のエントリーポイント。最もよい進み方や作業の分け方(新しいスペック1つ、複数のスペック、スペック不要)を決め、順を追った対話で考えを固める。
allowed-tools: Read, Write, Glob, Grep, Agent, WebSearch, WebFetch, AskUserQuestion
argument-hint: <考えや依頼>
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。このスキルのルールやテンプレートのファイルが、この文章と違う所では、この文章に従う。

作業場所: スペック専用の git ワークツリーで、ブランチ `spec/<name>` で作業する(`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`)。どちらも、スペックの最初のファイルを書く前に用意する。

# kiro-discovery

依頼を、スペックのスキルが続きを進められる形にする。スペックごとの `brief.md` と、複数のスペックがあるときか、スペック1つと小さな項目があるときの `roadmap.md` である。

## 常に守るルール

- **スペックの必要な依頼には、常に新しいスペックを作る**。既存の機能を変えるときも同じである。機能の今の姿がある `.kiro/baseline/<feature>/` を元に書く(`${CLAUDE_PLUGIN_ROOT}/rules/baseline.md`)。完了したスペックを拡張しない。
- **あなたが決めて、質問せずに報告するもの**: スペックが必要かどうか、それぞれの変更サイズ(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)、Lean の対象かどうか(`${CLAUDE_PLUGIN_ROOT}/rules/lean.md`)。Step 8 で、理由と一緒にユーザーに伝える。ユーザーは、それを変えられる。
- **複数のスペックには、ユーザーの承認が必要**である。Step 7 の前に承認をもらう(`${CLAUDE_PLUGIN_ROOT}/rules/split.md`)。
- **質問**は、先に `.kiro/specs/<feature-name>/qa/` の QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。アプローチの選択も同じである。確定していない質問がある間は、Step 7 に進まない。待っている間は、ユーザーの言葉とそれまでの調査を、`interview.yaml` の `findings` に入れておく。
- ユーザーが削除してと依頼していない**既存の動作**は残す(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。スペックの間で部分を移しても、削除したことにはしない。

## 手順

### Step 1: 全体を見る

概要だけを読む。`.kiro/specs/*/spec.json` それぞれの名前、フェーズ、承認、`.kiro/steering/` にあるファイルの名前、あれば `roadmap.md`、最上位のフォルダの直下にあるもの。スペックもステアリング文書もなければ、新しいプロジェクトである。既存の `roadmap.md` からは、プロジェクトの文脈が分かる。何かを質問する前に読み、完了したスペックの状態から、次のスペックを決める。

### Step 2: 進み方を決める

- **スペックなし**: バグの修正、設定の変更、簡単なリファクタリング、ごく小さな追加で、スペックの必要な部分がないもの。直接行うことを勧めて、停止する。
- **スペック1つ**: 依頼が1つのスペックに収まる。既存の機能を変えるときも、中に境目がいくつあるときも同じである。一緒に依頼された、スペックの必要ない小さな項目は、スペックに入れず、`roadmap.md` の `## Direct Implementation Candidates` に列挙する。
- **複数のスペック**: 依頼が複数の領域(ドメイン)にまたがるか、1つのスペックでは20以上のタスクが必要になる。スペックの必要ない小さな項目は、別に列挙する。

### Step 3: 聞き取りに必要なものを読む

`product.md`、`tech.md`、隣のスペックの要件、変える機能ごとの `.kiro/baseline/<feature>/requirements.md` を読む。依頼が小さいか明らかで、Step 1 の一覧で足りるときを除き、サブエージェントにコードを調べさせ、200行未満の要約を返させる。技術スタックとフレームワーク、構成と主なモジュール、パターンと規約、依頼が関係する領域、複数のスペックなら自然な境界、既存のモジュールの分かれ方、既存の機能の拡張か新しいものかである。自分で読み込む量は、約500行未満に抑える。

### Step 4: 聞き取り

Step 4 から Step 6 までが1つの聞き取りである。Claude Code の Skill ツールで `grilling` スキルを呼び、1問ずつではなく、回に分けて質問する。回の前に、でき上がったものをユーザーが初めて使う所から最後まで順にたどり、まだ決まっていないものを追加する。推奨案の回答にすべて従っても、成功することを確認する。すべての質問が確定したら、最後の確認を求めずに進む。

細部より境界を先にして、明らかにすること: 誰に問題があり、どんな負担になっているか。完了したときに何が実現しているべきか。それぞれを独立して実装できるように、作業をどこで分けられるか(境目を探すだけで、担当はまだ決めない)。関係があっても、何を範囲の外にするか。既存の機能の拡張は何で、新しいものは何か。何に依存し、何がこれに依存するか。制約(技術、期限、互換性)。読み込んだものから推測できないことだけを質問し、ステアリング文書がすでに答えている質問は省略する。ユーザーの意図は、思い込みではなく質問で明らかにする。ユーザーの説明がすでに明確なら、Step 5 に進む。

このスキルのフォルダの `rules/discovery-research.md` に、似たシステム(ここ)、技術の選択肢と実現できるか(Step 5)を、いつ、どう調査するかがある。

### Step 5: アプローチ

具体的なアプローチを2〜3個提案する。それぞれに、1行の要約、仕組み(2〜3文)、長所、短所とリスク、おおよその作業量(小、中、大)を書く。1つを勧め、理由を書く。アプローチについてのユーザーの質問に答える。ユーザーが選んだら、実現できるかを確認する。問題が見つかれば、それを示して選び直してもらう。

依頼に選ぶ余地がなければ、この手順を省略し、ブリーフにそう書く。

### Step 6: 形を決める

必要なら範囲を狭める。提供できる、より小さな単位と、よりきれいな境目を優先する。複数のスペックでは、それぞれを1つの責任境界とし、すべての依存関係を書き、スペックの必要ない項目はスペックに入れず、縦に切る分け方(最初から最後まで通る価値)と横の層で切る分け方を比べる。そのあと `${CLAUDE_PLUGIN_ROOT}/rules/split.md` のとおりに分割を提案し、承認を待つ。

### Step 7: ファイルを書く

次のコマンドを示す前に、Claude Code の Write ツールで書き、読み直して確認する。会話の中にしかないものは、会話が終わると失われる。`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` のとおりに書く。

スペックごとに `.kiro/specs/<feature-name>/brief.md`:

```markdown
# Brief: <feature-name>

## Problem
[誰に問題があり、どんな困りごとになっているか]
## Current State
[今あるものと、足りないもの]
## Desired Outcome
[完了したときに実現しているべきこと]
## Approach
[選んだアプローチと理由]
## Scope
- **In**: [含むもの。1行に1項目で、それぞれを出典 (request) か (Q-03) で終える]
- **Out**: [含まないもの。同じ形で]
## Boundary Candidates
- [責任の境目]
## Out of Boundary
- [このスペックが持たないと明示するもの]
## Upstream / Downstream
- **Upstream**: [これが依存する既存のシステムやスペック]
- **Downstream**: [これを使いそうなもの、後に続くスペック]
## Existing Spec Touchpoints
- **Extends**: [この作業が変える既存の機能。あれば]
- **Adjacent**: [重ならないようにする、隣のスペックやモジュール]
## Constraints
[技術、互換性、その他の制約]
## User's Words
- First request, YYYY-MM-DD: "[ユーザーが書いたとおりの文]"
- [あとから来た指示も、同じ形で]
## Baseline
- **Changes**: [このスペックが変える既存の機能と、baseline があるかどうか]
- **New features**: [このスペックが作る機能]
## Change Size
- **Size**: small | standard | large
- **Reason**: [${CLAUDE_PLUGIN_ROOT}/rules/change-size.md のどの基準によるか]
## Lean
- **Target**: yes | no
- **Reason**: [${CLAUDE_PLUGIN_ROOT}/rules/lean.md の基準による]
## QA
- Interview record: `.kiro/specs/<feature-name>/qa/` (なければ none)
```

依頼にも回答にもない範囲の項目は書かず、代わりに質問する。何かを削除する項目には、ユーザーが何をできなくなるかを書く。

調査は `.kiro/specs/<feature>/research.md` に書く。

複数のスペックか、そのような小さな項目が一緒にあるスペック1つでは、すべてのブリーフと `.kiro/steering/roadmap.md` を書く。ロードマップがすでにあるときは、スペックが1つでも、今の内容と完了した項目を残し、新しいスペックを新しいフェーズとして追加し、範囲や順番は変わった所だけを変え、次のスペックのブリーフだけを書く。

```markdown
# Roadmap

## Overview
[プロジェクトの目標と選んだアプローチ。1〜2段落]
## Approach Decision
- **Chosen**: [アプローチの名前と要約]
- **Why**: [主な理由]
- **Rejected alternatives**: [検討したものと、選ばなかった理由]
## Scope
- **In**: [プロジェクト全体に含むもの]
- **Out**: [明示的に含まないもの]
## Constraints
[技術、互換性、期限、その他のプロジェクト全体の制約]
## Boundary Strategy
- **Why this split**: [この境界で独立性が高まる理由]
- **Shared seams to watch**: [注意してレビューする、スペックをまたぐ境界]
## Direct Implementation Candidates
- [ ] small-item-a -- [スペックの必要ない理由]
## Specs (dependency order)
- [ ] feature-a -- [1行の説明]. Dependencies: none
- [ ] feature-b -- [1行の説明]. Dependencies: feature-a
- [ ] feature-c -- [1行の説明]. Dependencies: feature-a, feature-b
## QA
- [聞き取りの記録のパス]
```

それぞれの `brief.md` と `research.md` の点検を受け(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)、パスを指定してコミットし、ブランチを push する。

### Step 8: 引き渡す

何をどの順番で作るかを、上の決定と一緒にユーザーに伝える。次のコマンドを示して停止する。自分では実行しない。`/sdd:kiro-spec-init <feature>`(複数のスペックでは、順番の最初のもの)。ユーザーが、すぐ続けたいとはっきり言ったときは `/sdd:kiro-spec-quick <feature>`。`/sdd:kiro-spec-batch` は、ユーザーがすべてのスペックを一度に作りたいときだけ使う。スペックを最後まで進める `/sdd:kiro-orchestration` も案内する。
