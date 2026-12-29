---
name: kiro-spec-init
description: 詳しいプロジェクトの説明から、新しいスペックを開始する
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
argument-hint: <プロジェクトの説明>
---

パス: `rules/…`、`templates/…`、`scripts/…`、`skills/…`、`agents/…` は、このプラグインのフォルダ `${CLAUDE_PLUGIN_ROOT}`(変数のまま表示される場合は、このファイルの2つ上のフォルダ)にある。プラグインのルールとテンプレートのファイルの中でも同じである。`./…` は、このスキルのフォルダを指す。スキルと役割は名前で書く。使用中の製品での呼び出し方と、ユーザーに伝えるコマンドの形は `rules/products.md` にある。

作業場所: スペック専用の git ワークツリーで、ブランチ `spec/<name>` で作業する(`rules/workspace.md`)。どちらも、スペックの最初のファイルを書く前に用意する。

# kiro-spec-init

`spec.json` と、プロジェクトの説明だけの入った `requirements.md` を作る。要件、設計、タスクは、後のスキルが書く。

1. **説明。** `$ARGUMENTS` に当たる `.kiro/specs/{feature-name}/brief.md` があれば読む。それが説明になる。説明には、(a) 誰に問題があるか、(b) 今の状況、(c) 何を変えるべきか、が必要である。足りないものは、必要な数だけユーザーに質問する。抜けを自分の思い込みで埋めない。質問は QA の記録に書き(`rules/qa-record.md`)、確定していないものがある間は、2つのファイルを書かない。
2. **名前。** ケバブケースで、できれば2〜4語。決めにくければ、2〜3個の候補を示して質問する。`spec.json` のまだないフォルダがあれば、それを使う。discovery が作ったものである。別のスペックが同じ名前なら、`-2`、`-3` … を付けて、そう伝える。
3. **ファイル。** `templates/specs/` の `init.json` と `requirements-init.md` を埋め、`spec.json` と `requirements.md` として `.kiro/specs/{feature-name}/` に書く。テンプレートがないか、ファイルを書けなければ、エラーとして停止し、パスと確認すること(プラグインのインストール、権限、ディスクの空き)を伝える。
   - `{{FEATURE_NAME}}`: 名前
   - `{{TIMESTAMP}}`: 今の時刻。ISO 8601(`date -u +"%Y-%m-%dT%H:%M:%SZ"`)
   - `{{LANG_CODE}}`: ユーザーが書いている言語のコード。分からなければ `en`
   - `{{PROJECT_DESCRIPTION}}`: ブリーフから。ブリーフがなければ、ユーザーが書いたとおりの文
4. **`spec.json` に追加するもの:**
   - `baseline_start`: `git rev-parse HEAD` の出力。まだコミットがなければ省略し、既存の動作の最終確認に出発点がないことを伝える。
   - ブリーフに `## Change Size` があるとき: `change_size` と `change_size_reason`
   - ブリーフに `## Lean` があるとき: `lean_target`(`true` か `false`)と `lean_target_reason`

`spec.json` の言語で、250語未満で、Markdown の見出しを付け、コマンドはコードブロックに入れて報告する: 名前と理由、プロジェクトの1文の要約、ファイルとパス、次のコマンドスキル `kiro-spec-requirements <feature-name>`。
