---
name: kiro-spec-tasks
description: スペックの要件と設計を、個別に構築、検証、レビューできる順序付きのタスク一覧に変換する。
argument-hint: <feature-name> [-y] [--sequential]
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-spec-tasks

`.kiro/specs/{feature}/tasks.md` を作成する。

## 常に適用するルール

- `requirements.md` と `design.md` が存在し、要件が承認済みであること(`-y` はユーザーの承認である。記録してコミットする)。このスキルを実行すると設計が承認され、手順5で記録する。
- `small` のスペックにはタスクを作成しない。`/sdd:kiro-impl {feature}` を案内する。
- 判断が必要な質問は QA 記録に記載する(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。未確定の質問がある間は `tasks.md` を作成しない。
- 要件や設計の不足は、該当する文書で修正する。穴埋めのタスクで隠さない。
- `## Behavior Removals` にない既存の動作を削除するタスクは作成しない。
- スペックの言語で記述する。英語のまま残すものは `${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` に記載されている。

## 手順

1. スペックのフォルダのすべて、`.kiro/steering/`、このスキルのフォルダの `rules/tasks-generation.md` と `rules/tasks-parallel-analysis.md`、`${CLAUDE_PLUGIN_ROOT}/templates/specs/tasks.md` を**読む**。Lean の対象では `${CLAUDE_PLUGIN_ROOT}/rules/lean.md` の「タスク」も読む。変更の一部が既に構築されている場合は、そこから計画する。
2. 会話内で**下書きを作成する**。実装担当が見るのは1つのタスクとスペックだけなので、記載されていない前提条件や、気付かないうちに境界をまたぐタスクがないかを確認する。`--sequential` の場合は `(P)` を使用しない。
3. **ゲート**: `rules/tasks-generation.md` の Task Plan Review Gate を実行し、下書きを修正する。
4. **独立したレビュー**: 新しいサブエージェントを起動し、要件、設計、2つのルールのパスと、下書きを渡す。前提条件の不足、順序の誤り、重複または不明確な境界、大きすぎるか検証できないタスク、文書との矛盾だけを確認させる。各指摘を `blocking`(誤ったものが構築される、タスクが完了できない、または要件が漏れる)か `non-blocking` に分類し、`PASS`、`NEEDS_FIXES`、`RETURN_TO_DESIGN` のいずれかを返させる。
   - `NEEDS_FIXES`: 修正し、新しいサブエージェントに以前の blocking の指摘一覧を渡して再度レビューさせる。2ラウンド連続で件数が減らなければ、停止してユーザーに質問する。
   - `RETURN_TO_DESIGN`: 停止し、不足している内容を示す。
   - サブエージェントを起動できない場合は、下書きを `tasks.md` に記載し、`spec.json` は変更せず、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。
5. `tasks.md` を**作成し**、文章レビューを受ける(`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`)。`spec.json` を更新する。`phase: "tasks-generated"`、`approvals.design.approved: true`、`approvals.tasks` は `generated: true` と `approved: true`、`ready_for_implementation: true`、`updated_at`。両方のファイルをコミットする。

## 出力

タスク数、すべての要件を網羅していること、レビューの判定とラウンド数、次のコマンド `/sdd:kiro-impl {feature}`。
