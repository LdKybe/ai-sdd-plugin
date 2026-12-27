---
name: kiro-spec-init
description: ブリーフまたはプロジェクトの説明から、新しいスペックのフォルダと初期ファイルを作成する。
argument-hint: <機能名またはプロジェクトの説明>
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

作業場所: スペックは、`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md` のとおり、専用のブランチ `spec/<name>` と専用の git ワークツリーで書き、作る。スペックの最初のファイルを書く前に用意し、そこで作業する。

# kiro-spec-init

`spec.json` と、プロジェクトの説明だけを含む `requirements.md` を作成する。残りは後続のスキルが作成する。

1. **説明。** 引数が `.kiro/specs/` のフォルダ名を指すか一致する場合は、`brief.md` と確定済みの質問を読む。これを説明とする。説明には、誰が問題を抱えているか、現在の状況、何を変えるべきかが必要である。不足があれば、判断が必要な質問として確認し(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)、停止する。未回答の質問がある間はファイルを作成しない。
2. **名前。** ケバブケース、2〜4語。`spec.json` が存在しない既存フォルダは、そのまま使用する。他のスペックが同じ名前を使用している場合は `-2` を付け、その旨を伝える。
3. **ファイル。** `${CLAUDE_PLUGIN_ROOT}/templates/specs/init.json` と、同じフォルダの `requirements-init.md` を記入する。
   - `{{TIMESTAMP}}`: 現在の UTC 時刻、ISO 8601 形式(`date -u +%Y-%m-%dT%H:%M:%SZ`)。
   - `{{LANGUAGE}}`: ユーザーが使用する言語のコード(`ja`、`en` など)。スペック文書はこの言語で記述する。
   - `{{COMMIT}}`: `git rev-parse HEAD`。まだコミットがない場合はキーを省略し、既存の動作の最終確認に基点がないことを伝える。
   - `{{PROJECT_DESCRIPTION}}`: ブリーフがある場合は1段落の要約、ない場合はユーザーの文を原文のまま記載する。
   - ブリーフに `## Change Size` があれば、`change_size` と `change_size_reason` を追加する。`## Lean` があれば、`lean_target`(`true` または `false`)と `lean_target_reason` を追加する。

名前、ファイル、次のコマンド `/sdd:kiro-spec-requirements <feature>` を報告する。
