# プロジェクトの設定

`.kiro/settings/` には、このプロジェクトの進め方についてユーザーが決めたことを置く。どのファイルも、なくてもよい。`templates/settings/` のテンプレートに、すべてのキーとデフォルト値がある。

| ファイル | 決めること | 使うスキルや役割 |
|---|---|---|
| `impl-flow.yaml` | 誰が実装するか(`implementer`)、いつレビューするか(`review`) | `kiro-impl` |
| `design.yaml` | タスクを書く前に設計を点検するか(`review`) | 仕様作成担当 |
| `quality.yaml` | カバレッジ、ミューテーションテスト、関数のサイズの、範囲と上限 | `kiro-review`、`kiro-validate-impl`(`quality.md`) |
| `lean.yaml` | Lean を使うか(`enabled`) | `kiro-discovery`、`kiro-spec-design`(`lean.md`) |
| `wording.yaml` | 文章レビュー: 回数、対象の文書、避ける言葉 | 文書を書く者の全員(`wording-review.md`) |
| `behavior.yaml` | 書き換えたテストの古いバージョンの実行方法 | `kiro-validate-impl`(`behavior.md`) |
| `rules/qa-style.yaml` | 質問の書き方: 見出し、長さ、言葉 | 質問を書く者の全員(`qa-record.md`) |

- **優先の順番**: この回についてのユーザーの言葉、次にスペックごとの設定、次にファイル、最後にデフォルト値。
- **スペックごとの設定**: `spec.json` の `settings`。そのスペックだけに使う。`review` と `implementer` は `impl-flow.yaml` と同じ値、`lean` は `on` か `off`(`lean.md`)。ないキーは、ファイルに従う。
- **読む場所**: `git fetch origin` を実行し、`origin` のデフォルトのブランチにあるファイルを読む(`git show origin/<DEFAULT>:.kiro/settings/<file>`。`<DEFAULT>` は `workspace.md` のとおり)。ユーザーがダッシュボードで変更している場合があるためである。メインのチェックアウト(`git rev-parse --path-format=absolute --git-common-dir` の親)のファイルに、まだ `origin` にない変更があれば、コミットの有無に関係なく、そちらを使い、そのことを伝える。リモートがないとき、または取得に失敗したときは、メインのチェックアウトを読む。
- **使えない値や、読めないファイルがあるとき**: そのキーはデフォルト値を使い、そのことを伝える。`quality.yaml` だけは、代わりに検査を不合格にする。間違った上限で合格にしないためである。
- **何で決まったかを書く**: 設定で決まったことには、値と出典を書く。例: "review: major (default)"。
- **設定を変える**: ユーザーが「これからはこうして」と依頼したら、ファイルを変え(なければテンプレートから作る)、コミットし、変えた点を伝える。1回だけの依頼しなら、ファイルは変えない。
- **作業の途中**: 設定は、それで決まる手順を始めるたびに、その手順のスキルのとおりに読み直す。完了したことを、新しい値のためにやり直さない。
- 検査に合格するために設定を変えない。
