---
name: kiro-spec-quick
description: 対話か自動のどちらかで、スペックを素早く作る
allowed-tools: Read, Skill, Bash, Write, Glob, Agent
argument-hint: <プロジェクトの説明> [--auto]
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。

作業場所: スペック専用の git ワークツリーで、ブランチ `spec/<name>` で作業する(`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`)。どちらも、スペックの最初のファイルを書く前に用意する。

# kiro-spec-quick

1つの説明から、スペックの全体を書く。最初に、どちらのモード(対話か `--auto`)で実行するかと、ギャップ分析と設計の検証を省略すること、`--auto` では承認も省略すること、レビューは行うことを伝える。その後、フェーズを順に実行する。最初のフェーズは自分で行い、残りは Claude Code の Skill ツールで実行する。どのフェーズも、そのスキルにレビューも含めて従う。フェーズが示す「次の手順」は無視し、フェーズごとに、終わったら進み具合を1行で書いて("Phase 1/4 complete: spec initialized at .kiro/specs/{feature}/")、質問せずに進む。

`--auto` がないとき、停止するのは、ユーザーに要件を承認してもらう所だけである。`--auto` は、その事前の承認である。根拠のない既存の動作の削除は承認しない(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。

1. **初期化**(直接行う): `${CLAUDE_PLUGIN_ROOT}/skills/kiro-spec-init/SKILL.md` を読み、スキルを呼び出さずに、フラグを除いた説明を使ってここで実行する。ブリーフがあれば、それを説明の代わりにする。そこで決まった機能の名前を、この後で使う。
2. **要件**: `/sdd:kiro-spec-requirements {feature}`。その後、ユーザーに承認を求め、承認されるまで停止する。`--auto` なら、承認を記録してコミットする。`small` のスペック(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)はここで終わり、次のコマンドは `/sdd:kiro-impl {feature}` である。
3. **設計**: `/sdd:kiro-spec-design {feature} -y`。
4. **タスク**: `/sdd:kiro-spec-tasks {feature} -y`。
5. **最後のサニティレビュー**: `--auto` でも行う。新しいサブエージェントが行い、起動できなければ `${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。`requirements.md`、`design.md`、`tasks.md` と、文脈としての `brief.md` のパスだけを渡し、次を質問する。3つの文書は一貫した1つの話になっているか。矛盾、足りない前提、タスクのない設計の作業はないか。`_Depends:_`、`_Boundary:_`、`(P)` は妥当か。
   - タスクの計画だけの問題: `tasks.md` を1回修正し、コミットし、もう一度レビューさせる。
   - 要件か設計の実際の抜け、または修正の後に残った指摘: 停止し、正確な指摘と、修正の方法(`/sdd:kiro-spec-design {feature}`、`/sdd:kiro-spec-tasks {feature}`、手での編集のどれか)を伝える。スペックが実装できる状態だとは言わない。

QA の記録の未回答の質問(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)、レビューの不合格、エラー、ユーザーの中止で**フェーズが停止したとき**は、`--auto` でも、実行をそこで終える。どのフェーズがなぜ停止したか(エラーの内容も)、完了したもの、残っているもの、続けるためのコマンドを伝える。

## 出力

`spec.json` の言語で: ファイルと、要件、コンポーネント、エンドポイント、タスクの数。`## Behavior Removals` の全項目、または何も削除しないこと。サニティレビューの結果(`PASSED` か `FOLLOW-UP REQUIRED`)。ギャップ分析と設計の検証を省略したことと、そのコマンド(`/sdd:kiro-validate-gap {feature}`、`/sdd:kiro-validate-design {feature}`)。次にすること: スペック、特に `design.md` を確認してから `/sdd:kiro-impl {feature}`。
