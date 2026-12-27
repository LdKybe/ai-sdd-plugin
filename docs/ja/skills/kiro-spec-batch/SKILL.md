---
name: kiro-spec-batch
description: roadmap.md にあるすべての機能のスペック(要件、設計、タスク)を、依存のウェーブごとにサブエージェントを並行して起動して作る。
allowed-tools: Read, Glob, Grep, Agent
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **すべてのスペックを一度に作るようユーザーが依頼したときだけ使う。** 1つずつ作るには `/sdd:kiro-orchestration` を使う。
- **ユーザーが、機能ごとの要件を、設計の前に承認する**。だから、1つのウェーブのサブエージェントを2回に分けて起動する。1回目のプロンプトは b で終え、早く進めるモードの文を入れない。その後、1つのメッセージでユーザーに質問する。ウェーブの回答の出ていない質問のすべてと、完了した機能ごとの、要件の分野とユーザーができなくなることである。回答と承認を記録する(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。2回目のプロンプトは、承認された機能について c と d を入れる。ユーザーが `-y` を付けたなら、要件は事前に承認されている。質問はされていない。
- **待たせるもの**: 回答の出ていない質問があるか、承認されていない機能は待たせ、それに依存するものもすべて待たせる。`small` の機能(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)は、要件で終わりである。`design.md` や `tasks.md` を求めない。
- **機能ごとのプロンプトに追加する文**: "Other specs are being written at the same time: change only `.kiro/specs/{feature-name}/`, do not set up a branch or a worktree, and do not commit. Follow the additions at the top of each SKILL.md too. If a question for the user is open, stop and return its number. If you need a subagent and cannot launch one, return `HELPER_NEEDED` with its full prompt. The plugin's folder is `${CLAUDE_PLUGIN_ROOT}`; the files you read write it as the variable `CLAUDE_PLUGIN_ROOT`."(他のスペックも同時に書かれているので、このスペックのフォルダだけを変え、ブランチもワークツリーも作らず、コミットもしない。各 SKILL.md の先頭の追加分にも従う。回答の出ていない質問があれば停止して番号を返す。サブエージェントを起動できなければ、プロンプトの全文を付けて `HELPER_NEEDED` を返す)
- **`HELPER_NEEDED`**: 書かれているサブエージェントをあなたが起動し、結果を渡して、その機能のサブエージェントを再度起動する。
- **コミット**: ウェーブが完了するたびに、機能ごとのフォルダを、機能1つにつき1つのコミットで、あなたがコミットする。最後にロードマップをコミットする。
<!-- sdd:end -->

# kiro-spec-batch スキル

## 主な任務
- **成功の条件**:
  - すべての機能に、スペックのファイルがそろっている(spec.json、requirements.md、design.md、tasks.md)
  - 依存の順番が守られている(下流より先に、上流のスペックが完了している)
  - 互いに依存しない機能が、サブエージェントの起動で並行して進んでいる
  - スペックの間の一貫性が確認できている(データモデル、インターフェイス、名前)
  - 混ざった分け方のロードマップを、`## Specs (dependency order)` の読み取りを壊さずに理解している
  - コントローラーの文脈が軽いままである(重い作業はサブエージェントが行う)

## 実行の手順

### Step 1: ロードマップを読み、確認する

1. `.kiro/steering/roadmap.md` を読む
2. `## Specs (dependency order)` のセクションを読み取り、次を取り出す:
   - 機能の名前
   - 1行の説明
   - 機能ごとの依存
   - 完了したかどうか(`[x]` = 済み、`[ ]` = まだ)
3. あれば、文脈として次も読む:
   - `## Existing Spec Updates`
   - `## Direct Implementation Candidates`
   これらは、依存のウェーブの実行には入れない。順番と一貫性のレビューのために、知っておくだけの入力である。
4. `## Specs (dependency order)` のまだ完了していない機能ごとに、`.kiro/specs/<feature>/brief.md` があることを確認する
5. brief.md が1つでもなければ、停止して報告する: 「brief.md がありません: [一覧]。先に `/sdd:kiro-discovery` を実行してブリーフを作ってください。」

### Step 2: 依存のウェーブを作る

まだ完了していない機能を、依存に基づいてウェーブに分ける:

- **Wave 1**: 依存のない機能(または、依存がすべて `[x]` で完了している機能)
- **Wave 2**: 依存がすべて Wave 1 にあるか、すでに完了している機能
- **Wave N**: 依存がすべて、前のウェーブにあるか、すでに完了している機能

実行の計画を表示する:
```
Spec Batch Plan:
  Wave 1 (parallel): app-foundation
  Wave 2 (parallel): block-editor, page-management
  Wave 3 (parallel): sidebar-navigation, database-views
  Wave 4 (parallel): cli-integration
  Total: 6 specs across 4 waves
```

ロードマップに `## Existing Spec Updates` か `## Direct Implementation Candidates` があれば、まとめて作る対象ではない項目として別に書き、ユーザーが分け方の全体を見られるようにする。

### Step 3: ウェーブを実行する

ウェーブごとに、そのウェーブのすべての機能を、Agent ツールで**並行するサブエージェント**として起動する。

**ウェーブの機能ごとに**、次のプロンプトでサブエージェントを起動する:

```
機能 "{feature-name}" の完全なスペックを作る。
各フェーズの機能の引数を "{feature-name}" にする(`$1` や `{feature}` の参照も含む)。このまとめ作成は、既存の早く進めるモードを使う。設計とタスクには、承認の確認に入る前に `-y` を渡す。各フェーズに決められたレビューゲートは、それでも行う。

1. 機能の文脈として、.kiro/specs/{feature-name}/brief.md のブリーフを読む
2. プロジェクトの文脈として、.kiro/steering/roadmap.md のロードマップを読む
3. スペックのすべてのフェーズを実行する。フェーズごとに、対応するスキルの SKILL.md を読み、指示のすべて(テンプレート、ルール、レビューゲート)に従う:
   a. 準備: spec.json がすでにあれば、作り直しも名前の変更もせず、そのスペックを使う。なければ ${CLAUDE_PLUGIN_ROOT}/skills/kiro-spec-init/SKILL.md を読み、ブリーフをプロジェクトの説明として使い、ブリーフのあるフォルダに spec.json と requirements.md を作る。後のフェーズは、自分の成果物を更新してよい。
   b. 要件を作る: ${CLAUDE_PLUGIN_ROOT}/skills/kiro-spec-requirements/SKILL.md を読み、機能 "{feature-name}" について実行する
   c. 設計を作る: ${CLAUDE_PLUGIN_ROOT}/skills/kiro-spec-design/SKILL.md を読み、引数 "{feature-name} -y" で実行する。必須の設計レビューも行う
   d. タスクを作る: ${CLAUDE_PLUGIN_ROOT}/skills/kiro-spec-tasks/SKILL.md を読み、引数 "{feature-name} -y" で実行する。必須のタスクレビューも行う
4. 成功したフェーズが、書かれている早く進める流れで承認を記録するようにする。フェーズのレビューが不合格か、人の入力が必要なら、この機能を停止して理由を報告する。承認を無理に true にしない
5. 完了したら、ファイルの一覧とタスクの数を報告する
```

**ウェーブのサブエージェントがすべて完了したら**:
1. 機能ごとに spec.json、requirements.md、design.md、tasks.md があることを確認する
2. 失敗した機能があれば、エラーを報告し、成功した機能で続ける
3. ウェーブの終わりを表示する: "Wave N complete: [features]. Files verified."
4. 次のウェーブに進む

### Step 4: スペックをまたぐレビュー

すべてのウェーブが完了したら、**サブエージェントを1つだけ**起動し、スペックの間の一貫性をレビューさせる。スペックごとのレビューゲートでは見つからない問題を見つける、最も価値の高い品質ゲートである。

**サブエージェントのプロンプト**:

```
あなたは、スペックをまたぐレビュー担当である。作られたスペックを**すべて**読み、プロジェクトの全体で一貫しているかを確認する。

ロードマップの機能ごとに、次のファイルを読む:
- .kiro/specs/*/design.md(最も重要。インターフェイス、データモデル、アーキテクチャがある)
- .kiro/specs/*/requirements.md(範囲と受け入れ条件のため)
- .kiro/specs/*/tasks.md(責任境界の注釈のためだけ。_Boundary:_ の行を読み、タスクの説明は省略する)
- .kiro/steering/roadmap.md

読む優先順位: design.md を中心に読む(インターフェイス、データモデル、アーキテクチャがある)。requirements.md はセクションの見出しと受け入れ条件、tasks.md は _Boundary:_ の注釈を中心に読む。

次を確認する:

1. **データモデルの一貫性**: 同じもの(表、型、インターフェイス)を参照するすべてのスペックが、同じように定義しているか。項目の名前、型、関係はそろっているか。

2. **インターフェイスの一致**: スペック A の出力をスペック B が使う所(API、イベント、共有の状態)で、契約が正確に一致するか。要求と応答の形、イベントの内容、エラーコードは一貫しているか。

3. **働きの重複がないこと**: 同じ働きが、2つ以上のスペックに書かれていないか。重なりを指摘する。

4. **依存の漏れがないこと**: どのスペックの design.md も、正しい上流のスペックを参照しているか。roadmap.md に書かれていない、暗黙の依存はないか。

5. **名前の付け方**: コンポーネントの名前、ファイルのパス、API の経路、データベースの表の名前は、すべてのスペックで一貫しているか。

6. **共有の基盤**: 共有の事柄(認証、エラー処理、ログ、設定)が1つのスペックで扱われ、ほかから正しく参照されているか。

7. **タスクの責任境界の一致**: スペックをまたいだタスクの _Boundary:_ の注釈で、コードベースがきれいに分かれているか。複数のスペックが担当すると言うファイルはないか。
8. **ロードマップの境界の一貫性**: ロードマップに `Existing Spec Updates` か `Direct Implementation Candidates` があるとき、新しいスペックが、うっかりその作業まで取り込んでいないか。
9. **アーキテクチャの責任境界の健全さ**: スペックが、明確な責任の境界を保ち、担当の共有を避け、依存方向をそろえ、下流への影響に気づけるだけの再検証のきっかけを持っているか。
10. **変えやすい分け方**: 分けるべき独立した境界を、1つのスペックがいくつも抱えていないか。

出力の形:
- CONSISTENT: [よくそろっている部分を列挙する]
- ISSUES: [問題ごとに、どのスペックか、何が一貫していないか、修正方法の案を列挙する]
- 問題がなければ: "All specs are consistent. Ready for implementation."
```

**レビューのサブエージェントが返したら**:
- **重大な、または重要な問題がある**: 影響を受けるスペックごとに、修正のサブエージェントを起動し、修正方法の案を適用する。問題が本当は分け方の問題なら(たとえば責任境界の重なり、1つのスペックが独立した境界をいくつも抱えている)、その場で取り繕わずに停止し、ロードマップか discovery に戻る。修正した後、スペックをまたぐレビューをやり直す(修正は最大3回)。
- **小さな問題だけ**: ユーザーに通知するために報告し、Step 5 に進む。
- **問題なし**: Step 5 に進む。

### Step 5: 仕上げる

1. `.kiro/specs/*/tasks.md` を Glob で探し、すべてのスペックがあることを確認する
2. 完了したスペックごとに spec.json を読み、フェーズと承認を確認する
3. roadmap.md を更新する: 完了したスペックを `[x]` にする
4. roadmap.md に `Existing Spec Updates` か `Direct Implementation Candidates` があれば、変えずに残す。他の所で完了したと明確になっていない限り、残っている続きの項目として書く

最後の要約を表示する:
```
Spec Batch Complete:
  ✓ app-foundation: X requirements, Y design components, Z tasks
  ✓ block-editor: ...
  ✓ page-management: ...
  ...
  Total: N specs created, M tasks generated
  Cross-spec review: PASSED / N issues found (M fixed)
  Existing spec updates pending: <count or none>
  Direct implementation candidates pending: <count or none>

Next: Review generated specs, then start implementation with /sdd:kiro-impl <feature>
```

## 重要な制約
- **コントローラーは軽いままにする**: メインの文脈では、roadmap.md を読むことと、brief.md があるかの確認だけを行う。スペックを作る作業は、すべてサブエージェントの中で行う。
- **ウェーブの順番は厳密に守る**: 前のウェーブの機能がすべて完了するまで、次のウェーブを開始しない。
- **ウェーブの中は並行する**: 同じウェーブの機能は、順番にではなく、必ず Agent ツールで並行して起動する。
- **ウェーブを途中で切らない**: ウェーブの1つの機能が失敗しても、報告の前に、そのウェーブの他の機能を完了させる。
- **完了したスペックは省略する**: roadmap.md で `[x]` の機能と、tasks.md がすでにある機能は省略する。
- **まとめ作成の対象を決めるのは `## Specs (dependency order)` である**: ロードマップの他のセクションは文脈で、ウェーブの入力ではない。

## 安全とフォールバック

**サブエージェントの失敗**:
- エラーを記録し、失敗した機能を省略する
- ウェーブの残りの機能を続ける
- 要約で、失敗した機能を報告する
- 推奨する文: 「失敗した機能には、手で `/sdd:kiro-spec-quick <feature> --auto` を実行してください。」

**依存の輪**:
- 依存の関係に輪があれば、その輪を報告して停止する
- 推奨する文: 「roadmap.md の依存の順番を修正してください」

**ロードマップがない**:
- 停止して報告する: 「roadmap.md がありません。先に `/sdd:kiro-discovery` を実行してください。」
