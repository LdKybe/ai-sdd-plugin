---
name: kiro-spec-batch
description: roadmap.md にあるすべての機能のスペック(要件、設計、タスク)を、依存のウェーブごとにサブエージェントを並行して起動して作る。
allowed-tools: Read, Glob, Grep, Agent
---

パス: `rules/…`、`templates/…`、`scripts/…`、`skills/…`、`agents/…` は、このプラグインのフォルダ `${CLAUDE_PLUGIN_ROOT}`(変数のまま表示される場合は、このファイルの2つ上のフォルダ)にある。プラグインのルールとテンプレートのファイルの中でも同じである。`./…` は、このスキルのフォルダを指す。スキルと役割は名前で書く。使用中の製品での呼び出し方と、ユーザーに伝えるコマンドの形は `rules/products.md` にある。

# kiro-spec-batch

`.kiro/steering/roadmap.md` の `## Specs (dependency order)` にある、完了していないすべての機能の要件、設計、タスクを、機能ごとに1つのサブエージェントで書き、スペックを互いに照らして確認する。ユーザーがすべてのスペックを一度に求めたときだけ使う。1つずつ進めるときはスキル `kiro-orchestration` を使う。

あなたは調整役にとどまる。ロードマップを読み、ファイルがあることを確認する。書くのはサブエージェントである。

## Step 1: ロードマップを読む

1. `roadmap.md` がなければ停止し、スキル `kiro-discovery` を案内する。
2. `## Specs (dependency order)` から、機能ごとの名前、説明、依存先、状態を読む。`[x]` のものと `tasks.md` のあるものは飛ばす。
3. `## Existing Spec Updates` と `## Direct Implementation Candidates` があれば、順番と Step 4 のレビューのための文脈としてだけ読む。ウェーブには入れず、そのまま残す。
4. 完了していない機能に `.kiro/specs/<feature>/brief.md` がなければ停止し、列挙してスキル `kiro-discovery` を案内する。依存関係が循環していれば、それを示し、`roadmap.md` の順番の修正が必要だと伝えて停止する。

## Step 2: ウェーブを作る

機能は、依存するものがすべて終わった後の、最初のウェーブに入れる。計画を示す。ウェーブごとの機能、合計、この一括作成に含まれない項目である。

## Step 3: ウェーブを実行する

前のウェーブが、保留の機能と失敗した機能を除いてすべて終わってから、次のウェーブを開始する。ウェーブのサブエージェントは2回起動する。どちらも機能ごとに1つで、すべてを並行して起動する。プロンプトの `<plugin>` には、このプラグインのフォルダの絶対パスを書く:

**1回目は要件:**

```
Write the specification of feature "{feature-name}" up to its requirements.
Bind the feature argument in each phase to "{feature-name}" (including `$1` or `{feature}` references).

1. Read .kiro/specs/{feature-name}/brief.md and .kiro/steering/roadmap.md.
2. For each phase, read the skill's SKILL.md and follow it completely, with its templates, rules, and review gates:
   a. Initialize: <plugin>/skills/kiro-spec-init/SKILL.md, with the brief as the project description, in the brief's folder. If spec.json already exists, use that spec without initializing it again or renaming it; later phases may update their own files.
   b. Requirements: <plugin>/skills/kiro-spec-requirements/SKILL.md
3. If a review fails or needs a person, stop, report it, and do not set that phase's approval to true. A phase that succeeds records its approvals as its skill says.
4. Return the list of files, the number of requirements, components, and tasks written, the requirement areas, and what the user will no longer be able to do.

(訳: ブリーフとロードマップを読み、初期化と要件のスキルに、レビューゲートも含めて完全に従う。レビューに不合格か、人が必要なら、停止して報告し、承認を true にしない。ファイル、要件の領域、ユーザーができなくなることを返す。) This has priority over what the skills say, because other specs are being written at the same time: change only `.kiro/specs/{feature-name}/`, do not set up a branch or a worktree, and do not commit. If a question for the user is open, stop and return its number. If you need a subagent and cannot launch one, return `HELPER_NEEDED` with its full prompt. The plugin's folder is <plugin>; `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` in the files you read are in it. (訳: 他のスペックも同時に書かれているので、次をスキルの指示より優先する。自分のフォルダだけを変え、ブランチもワークツリーも作らず、コミットしない。未回答の質問があれば停止して番号を返す。サブエージェントを起動できなければ `HELPER_NEEDED` を返す。)
```

**次に、ユーザーに1つのメッセージで質問する**: ウェーブの未回答の質問のすべてと、完了した機能ごとに、要件の領域とユーザーができなくなること。回答と承認を記録する(`rules/qa-record.md`)。ユーザーが `-y` を付けたときは、要件は事前に承認されている。質問はそうではない。

**2回目は、承認された機能の設計とタスク:** 同じプロンプトで、最初の行を "Write the design and the tasks of feature "{feature-name}"; its requirements are approved." にし、a と b の代わりに次を入れる:

```
   a. Design: <plugin>/skills/kiro-spec-design/SKILL.md with the arguments "{feature-name} -y", including the design review
   b. Tasks: <plugin>/skills/kiro-spec-tasks/SKILL.md with the arguments "{feature-name} -y", including the task review
```

- **`HELPER_NEEDED`**: 書かれているサブエージェントを自分で起動し、結果を付けて、その機能のサブエージェントをもう一度起動する。
- **保留**: 未回答の質問があるか、未承認か、失敗した機能は、それに依存するすべてと一緒に待つ。
- **`small` の機能**(`rules/change-size.md`)は、要件で完了である。`design.md` や `tasks.md` がなくてよい。
- **ウェーブごとの終わりに**: どの機能にも `spec.json`、`requirements.md`、`design.md`、`tasks.md` があることを確認し、機能のフォルダを自分で、機能ごとに1つのコミットにし、ウェーブのどの機能が完了し、ファイルを確認したかを伝える。
- **失敗した機能**があっても、同じウェーブの他の機能も、後のウェーブも止めない。報告し、その機能にはスキル `kiro-spec-quick <feature> --auto` を案内する。

## Step 4: スペックをまたぐレビュー

新しいサブエージェントを1つ起動する。1つのスペックのレビューでは見つけられないものを見つける。

```
You are a cross-spec reviewer. Read all generated specs and check that they are consistent with each other. (訳: 生成されたすべてのスペックを読み、互いに一貫しているかを確認する)

Read .kiro/steering/roadmap.md, and of every feature in it: design.md (the main source: interfaces, data models, architecture), requirements.md (headings and acceptance criteria), and tasks.md (only the _Boundary:_ lines).

Check: (以下は訳)
1. データモデル: 複数のスペックが使うエンティティ(テーブル、型、インターフェイス)の、項目、型、関係が同じである。
2. インターフェイス: あるスペックが作り、別のスペックが使うもの(API、イベント、共有する状態)が、リクエストとレスポンスの形、イベントの内容、エラーコードも含めて正確に一致している。
3. 複数のスペックに書かれた機能がない。
4. 依存関係: どの設計も正しい上流のスペックを挙げ、roadmap.md に足りないものがない。
5. コンポーネント、ファイル、API のルート、テーブルの名前が一貫している。
6. 共通の関心事(認証、エラー処理、ログ、設定)を1つのスペックが扱い、他のスペックが参照している。
7. _Boundary:_ の行がコードベースをきれいに分け、複数のスペックが同じファイルを担当していない。
8. ロードマップの Existing Spec Updates や Direct Implementation Candidates にある作業を取り込んだスペックがない。
9. 責任の境目がきれいである: 所有を共有せず、依存の方向が一貫し、下流への影響に気づけるだけの再検証の条件がある。
10. 分けるべき独立した境目を、いくつも持つスペックがない。

Return: (以下は訳)
- CONSISTENT: [よく合っている領域]
- ISSUES: [問題ごとに: どのスペックか、何が一貫していないか、修正の案]
- 何もなければ: "All specs are consistent. Ready for implementation."
```

- **重大か重要な問題**: 影響を受けるスペックごとにサブエージェントを起動して、修正の案を適用し、もう一度レビューする。最大3回とする。分け方が間違っているなら(責任境界が重なる、1つのスペックが独立した境目をいくつも持つ、など)、スペックの中で取り繕わず、停止してスキル `kiro-discovery` に戻る。
- **小さな問題だけのとき**: 報告して進む。

## Step 5: 完了させる

それぞれの `spec.json` のフェーズと承認を確認し、完了した機能をロードマップで `[x]` にし、コミットする。機能ごとに、要件、設計のコンポーネント、タスクの数か、保留または失敗の理由を報告する。合計と、スペックをまたぐレビューの結果(見つけた問題と修正した問題の数)と、ロードマップの他の2つのセクションに残っているものも報告する。次は、スペックを確認してからスキル `kiro-impl <feature>`。
