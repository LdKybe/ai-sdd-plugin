---
name: kiro-spec-quick
description: 対話か自動のどちらかで、スペックを素早く作る
allowed-tools: Read, Skill, Bash, Write, Glob, Agent
argument-hint: <プロジェクトの説明> [--auto]
---

<!-- sdd:begin -->
## sdd プラグインの追加分

このマーカーの外の文章は cc-sdd 3.1.0 のもので、名前とパスだけを合わせてある。マーカーの外の文章と追加分が違うときは、追加分に従う。`${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

- **作業場所**: Phase 1 がスペックの最初のファイルを書く前に、ブランチ `spec/<name>` と git のワークツリーを用意し、そこで作業する(`${CLAUDE_PLUGIN_ROOT}/rules/workspace.md`)。
- **Phase 1** は、`kiro-spec-init` に、追加したルールも含めて従う。
- **どこで停止するか**: Interactive Mode で停止するのは、Phase 2 の後だけである。ユーザーに要件を承認してもらう。他のフェーズの間では、進捗を1行書き、質問せずに進む。
- **`small` のスペック**(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)は Phase 2 で完了する。次のコマンドは `/sdd:kiro-impl` である。
- **質問**: QA の記録(`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`)に回答の出ていない質問が残ってフェーズが停止したら、`--auto` のときも、そこで完了する。どのフェーズが停止したか、何が残っているか、続けるためのコマンドを書く。
- **`--auto` は、要件へのユーザーの事前にの承認である**。記録してコミットする。根拠のない、既存の動作の削除は承認しない(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)。
- **最後のサニティレビュー**: 新しいサブエージェントが行う。使えなければ、`${CLAUDE_PLUGIN_ROOT}/rules/roles.md` の「補助サブエージェント」に従う。
- **報告にも入れるもの**: `## Behavior Removals` のすべての項目、または何も削除しないこと。
<!-- sdd:end -->

# スペックを素早く作る

<instructions>
## 重要: 自動モードの実行のルール

**`$ARGUMENTS` に `--auto` があれば、あなたは自動モードで動いている。**

自動モードでは:
- 4つのフェーズをすべて、停止せずに続けて実行する
- フェーズが完了するたびに進捗を示す(例: "Phase 1/4 complete: spec initialized")
- Phase 2〜4 が出す「次の手順」のメッセージは無視する(単独で使うときのためのものである)
- Phase 4 の後、完了する前に最後のサニティレビューを行う
- 停止するのは、サニティレビューが完了したときか、エラーが起きたときだけにする

---

## 中心の仕事
スペックの4つのフェーズを順に実行する。自動モードでは、停止せずにすべてを実行する。対話モードでは、フェーズの間でユーザーに承認を求める。

素早い生成が完了したと言う前に、作った要件、設計、タスクに、軽いサニティレビューを1回行う。新しいサブエージェントを使える環境なら使う。そうでなければ、その場でサニティレビューを行う。

## 実行の手順

### Step 1: 引数を読み取り、準備する

`$ARGUMENTS` を読み取る:
- `--auto` があれば: **自動モード**(4つのフェーズをすべて実行する)
- なければ: **対話モード**(フェーズごとに確認する)
- 説明を取り出す(`--auto` があれば取り除く)

例:
```
"User profile with avatar upload --auto" → mode=automatic, description="User profile with avatar upload"
"User profile feature" → mode=interactive, description="User profile feature"
```

モードの表示を出し、Step 2 へ進む。

### Step 2: フェーズを順に実行する

次の4つのフェーズを、この順に実行する:

---

#### Phase 1: スペックを開始する(直接行う)

**中心の処理**:

1. **ブリーフを確認する**:
   - `.kiro/specs/{feature-name}/brief.md` があれば(`/sdd:kiro-discovery` が作ったもの)、discovery の内容(問題、アプローチ、範囲、制約)として読む
   - `$ARGUMENTS` の代わりに、ブリーフの内容をプロジェクトの説明として使う

2. **機能名を作る**:
   - 説明をケバブケースにする
   - 例: "User profile with avatar upload" → "user-profile-avatar-upload"
   - 名前は短くする(できれば2〜4語)

3. **重ならないことを確認する**:
   - Glob で `.kiro/specs/*/` を調査する
   - フォルダに `brief.md` だけがある(`spec.json` がない)なら、そのフォルダを使う(discovery が作ったもの)
   - そうでなく、機能名がすでにあれば、`-2`、`-3` などを付ける

4. **フォルダを作る**:
   - Bash で `mkdir -p .kiro/specs/{feature-name}` を実行する(discovery がすでに作っていれば省略する)

5. **テンプレートからファイルを作る**:

   a. テンプレートを読む:
   ```
   - ${CLAUDE_PLUGIN_ROOT}/templates/specs/init.json
   - ${CLAUDE_PLUGIN_ROOT}/templates/specs/requirements-init.md
   ```

   b. プレースホルダーを置き換える:
   ```
   {{FEATURE_NAME}} → feature-name
   {{TIMESTAMP}} → 今の時刻(ISO 8601。`date -u +"%Y-%m-%dT%H:%M:%SZ"` を使う)
   {{PROJECT_DESCRIPTION}} → 説明
   {{LANG_CODE}} → 言語コード(ユーザーの入力の言語から判断する。デフォルトは `en`)
   ```

   c. Write でファイルを書く:
   ```
   - .kiro/specs/{feature-name}/spec.json
   - .kiro/specs/{feature-name}/requirements.md
   ```

6. **進捗の出力**: "Phase 1/4 complete: Spec initialized at .kiro/specs/{feature-name}/"

**自動モード**: 直ちに Phase 2 へ進む。

**対話モード**: "Continue to requirements generation? (yes/no)" と質問する
- "no" なら: 停止し、今の状態を示す
- "yes" なら: Phase 2 へ進む

---

#### Phase 2: 要件を作る

Skill ツールで `/sdd:kiro-spec-requirements {feature-name}` を呼ぶ。

完了するのを待つ。「次の手順」のメッセージは無視する(単独で使うときのためのものである)。

**進捗の出力**: "Phase 2/4 complete: Requirements generated"

**自動モード**: 直ちに Phase 3 へ進む。

**対話モード**: "Continue to design generation? (yes/no)" と質問する
- "no" なら: 停止し、今の状態を示す
- "yes" なら: Phase 3 へ進む

---

#### Phase 3: 設計を作る

Skill ツールで `/sdd:kiro-spec-design {feature-name} -y` を呼ぶ。`-y` は要件を自動で承認する。

完了するのを待つ。「次の手順」のメッセージは無視する。

**進捗の出力**: "Phase 3/4 complete: Design generated"

**自動モード**: 直ちに Phase 4 へ進む。

**対話モード**: "Continue to tasks generation? (yes/no)" と質問する
- "no" なら: 停止し、今の状態を示す
- "yes" なら: Phase 4 へ進む

---

#### Phase 4: タスクを作る

Skill ツールで `/sdd:kiro-spec-tasks {feature-name} -y` を呼ぶ。

注: `-y` は、要件、設計、タスクを自動で承認する。

完了するのを待つ。

**進捗の出力**: "Phase 4/4 complete: Tasks generated"

#### 最後のサニティレビュー

Phase 4 の後、完了したと言う前に、軽いサニティレビューを行う。

- `requirements.md`、`design.md`、`tasks.md` を、ディスクから直接読んでレビューする。`brief.md` があれば、補助の文脈としてだけ使う。
- 使える環境なら、新しいレビューのサブエージェントを優先する。渡すのは、ファイルのパスとレビューの目的だけにする。作られたファイルは、レビュー担当が自分で読む。
- レビューの重点:
  - 要件、設計、タスクの話の筋が通っているか。
  - 明らかな矛盾、足りない前提、必要な設計の作業に対するタスクの漏れはないか。
  - `_Depends:_`、`_Boundary:_`、`(P)` のマーカーは、実装にとって無理がないか。
- タスクの計画の中だけの問題なら、作った `tasks.md` を1回だけ直すか更新し、サニティレビューを再度行う。
- 要件や設計の本当の漏れや矛盾が見つかったら、すぐ実装できるとは言わず、停止して、続きの対応が必要なことを報告する。

**4つのフェーズとサニティレビューが、すべて完了した。**

終わりの要約を出力し(出力の説明のセクションを参照)、完了する。

---

## 重要な制約

### エラーの扱い
- どのフェーズが失敗しても、ワークフローを停止する
- エラーと今の状態を表示する
- 手動で復旧するためのコマンドを推奨する

</instructions>

## 出力の説明

### モードの表示

**対話モード**:
```
スペックを素早く作る(対話モード)

フェーズごとに確認します。
注: ギャップの分析と、設計の検証は省略します。
```

**自動モード**:
```
スペックを素早く作る(自動モード)

すべてのフェーズを、確認なしに自動で実行します。
注: 任意の検証(ギャップの分析、設計のレビュー)と、ユーザーへの承認の確認は省略します。内部のレビューゲートは行います。
最後のサニティレビューも行います。
```

### 途中の出力

フェーズが完了するたびに、短く進捗を示す:
```
スペックを .kiro/specs/{feature}/ に用意しました
要件を作りました → 設計に進みます...
設計を作りました → タスクに進みます...
```

### 終わりの要約

`spec.json` で指定された言語で出力する:

```
スペックの素早い生成が終わりました。

作ったファイル:
- specs/{feature}/spec.json
- specs/{feature}/requirements.md(要件 {X} 個)
- specs/{feature}/design.md(コンポーネント {Y} 個、エンドポイント {Z} 個)
- specs/{feature}/tasks.md(タスク {N} 個)

省略したもの: /sdd:kiro-validate-gap、/sdd:kiro-validate-design

Sanity review: PASSED | FOLLOW-UP REQUIRED

次の手順:
1. 作られたスペックを読む(特に design.md)
2. 任意: `/sdd:kiro-validate-gap {feature}`、`/sdd:kiro-validate-design {feature}`
3. 実装を開始する: `/sdd:kiro-impl {feature}`
```

## 安全とフォールバック

### 問題が発生した場合

**テンプレートがない**:
- `${CLAUDE_PLUGIN_ROOT}/templates/specs/` があることを確認する
- 足りないファイルを報告する
- エラーで完了する

**フォルダを作れない**:
- 権限を確認する
- パスを書いたエラーを報告する
- エラーで完了する

**フェーズの失敗**(Phase 2〜4):
- ワークフローを停止する
- 今の状態と、完了したフェーズを示す
- 推奨する文: "Continue manually from `/sdd:kiro-spec-{next-phase} {feature}`"

**サニティレビューの不合格**:
- ワークフローを停止する
- 矛盾、足りない前提、タスクの計画の問題を、正確に報告する
- 指摘に応じて、`/sdd:kiro-spec-design {feature}`、`/sdd:kiro-spec-tasks {feature}`、手での修正のどれかを、絞った続きの対応として推奨する

**ユーザーが取りやめた**(対話モード):
- 穏やかに停止する
- 完了したフェーズを示す
- 手で続ける方法を推奨する
