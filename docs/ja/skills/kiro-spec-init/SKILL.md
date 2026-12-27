---
name: kiro-spec-init
description: 詳しいプロジェクトの説明から、新しいスペックを開始する
allowed-tools: Bash, Read, Write, Glob, AskUserQuestion
argument-hint: <プロジェクトの説明>
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **作業場所**: スペックの最初のファイルを書く前に、ブランチ `spec/<name>` と git のワークツリーを用意し、そこで作業する(`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`)。
- **質問**: 手順2で明確にする必要のあることは、QA の記録に書く(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)。確定していない質問がある間は、`spec.json` と `requirements.md` を書かない。
- **`spec.json`** には、次のキーも入れる:
  - `baseline_start`: `git rev-parse HEAD` の出力。まだコミットがなければ入れず、既存の動作の最終確認に基点がないことを伝える。
  - ブリーフに `## Change Size` があるとき: `change_size` と `change_size_reason`
  - ブリーフに `## Lean` があるとき: `lean_target`(`true` か `false`)と `lean_target_reason`
- ブリーフがないときの **Project Description**: ユーザーの文を、書かれたとおりにそのまま入れる。
<!-- sdd:end -->

# スペックを開始する

<instructions>
## 中心の仕事
プロジェクトの説明($ARGUMENTS)から、重ならない機能名を作り、スペックの構成を用意する。

## 実行の手順
1. **ブリーフを確認する**: `.kiro/specs/{feature-name}/brief.md` があれば(`/sdd:kiro-discovery` が作ったもの)読む。ブリーフには、discovery の会話で決まった問題、アプローチ、範囲、制約がある。これでプロジェクトの説明を埋め、ブリーフがすでに回答している確認の質問を省略する。
2. **意図を明確にする**: requirements.md の Project Description には、3つの要素が必要である。(a) 誰がその問題を抱えているか、(b) 今の状況、(c) 何が変わるべきか。brief.md があって、これらを満たしているなら、手順3へ進む。そうでなければ、進む前にユーザーに質問する。必要なだけ質問し、足りない所を自分の思い込みで埋めない。
3. **重ならないことを確認する**: `.kiro/specs/` に名前の衝突がないかを見る。フォルダがすでにあり、`brief.md` だけがある(`spec.json` がない)なら、そのフォルダを使う(discovery が作ったもの)。
4. **フォルダを作る**: `.kiro/specs/[feature-name]/`(discovery がすでに作っていれば省略する)
5. **テンプレートからファイルを作る**:
   - `${CLAUDE_PLUGIN_ROOT}/templates/specs/init.json` を読む
   - `${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements-init.md` を読む
   - プレースホルダーを置き換える:
     - `{{FEATURE_NAME}}` → 作った機能名
     - `{{TIMESTAMP}}` → 今の時刻(ISO 8601)
     - `{{PROJECT_DESCRIPTION}}` → brief.md があればその内容、なければ $ARGUMENTS
     - `{{LANG_CODE}}` → 言語コード(ユーザーの入力の言語から判断する。デフォルトは `en`)
   - `spec.json` と `requirements.md` をスペックのフォルダに書く

## 重要な制約
- 要件、設計、タスクを作らない。このスキルが作るのは、spec.json と requirements.md だけである。
</instructions>

## 出力の説明
`spec.json` で指定された言語で、次の構成で出力する:

1. **作った機能名**: `feature-name` の形で、1〜2文の理由を付ける
2. **プロジェクトの要約**: 短い要約(1文)
3. **作ったファイル**: 全体のパスを付けた箇条書き
4. **次の手順**: `/sdd:kiro-spec-requirements <feature-name>` を示すコマンドのブロック

**形の要件**:
- Markdown の見出し(##、###)を使う
- コマンドはコードブロックに入れる
- 出力全体を簡潔にする(250語未満)
- `spec.json.language` の言語で、明確な専門的な言葉を使う

## 安全とフォールバック
- **機能名が不明確な**: 機能名を決めきれないときは、2〜3個の案を出し、ユーザーに選んでもらう
- **テンプレートがない**: `${CLAUDE_PLUGIN_ROOT}/templates/specs/` にテンプレートのファイルがなければ、足りないファイルのパスを書いたエラーを報告し、リポジトリの用意を確認するよう推奨する
- **フォルダの衝突**: 機能名がすでにあれば、数字を後ろに付け(例: `feature-name-2`)、衝突を自動で解決したことをユーザーに通知する
- **書き込みの失敗**: パスを書いたエラーを報告し、権限かディスクの空きを確認するよう推奨する
