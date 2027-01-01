# プロジェクトの設定

このプロジェクトの進め方についてユーザーが決めたことと、スキルが実行するコマンド。どのファイルもキーも、なくてもよい。`templates/settings/` と `templates/steering/tech.md` のテンプレートに、すべてのキーとデフォルト値がある。

| 場所 | キー | 決めること | 使うスキルや役割 |
|---|---|---|---|
| `.sdd/settings/settings.yaml` | `design.review` | タスクを書く前に設計を点検するか | 仕様作成担当 |
| | `implementation.review`、`.implementer` | いつレビューするか、誰が実装するか | `impl` |
| | `lean.enabled` | Lean を使うか | `discovery`、`spec-design`(`lean.md`) |
| | `coverage`、`mutation`、`function_size`、`rules` | 品質ゲートの範囲と上限 | `review`、`validate-impl`(`quality.md`) |
| | `wording.max_reviews` | 1 つの文書または質問の、読み手の最大の回数と、比較の最大の回数 | 文書と質問を書く者の全員(`writing.md`) |
| `.sdd/steering/tech.md` のコマンド | `targets` | ソースファイルのまとまりごとの、測り方とテストの方法 | 品質ゲートと同じ。`dashboard.md` も使う |
| | `behavior` | 書き換えたテストの古いバージョンの実行方法 | `validate-impl`(`behavior.md`) |
| `.sdd/settings/wording.yaml` | `review.documents`、`checks` | 手順の対象の文書、語彙チェックが検索するもの | 文書と質問を書く者の全員(`writing.md`) |

- **コマンド**とは、`tech.md` の `yaml` のブロックのうち、1行目が `# sdd-commands` のものである。スクリプトが読むので、その行とテンプレートの形式を変えない。
- **優先の順番**: この回についてのユーザーの言葉、次にスペックごとの設定、次にファイル、最後にデフォルト値。
- **スペックごとの設定**: `spec.json` の `settings`。そのスペックだけに使う。`review` と `implementer` は `implementation` の下と同じ値、`lean` は `on` か `off`(`lean.md`)。ないキーは、ファイルに従う。
- **読む場所**: `git fetch origin` を実行し、`origin` のデフォルトのブランチにあるファイルを読む(`git show origin/<DEFAULT>:.sdd/settings/<file>`。`<DEFAULT>` は `workspace.md` のとおり)。ユーザーがダッシュボードで変更している場合があるためである。メインのチェックアウト(`git rev-parse --path-format=absolute --git-common-dir` の親)のファイルに、まだ `origin` にない変更があれば、コミットの有無に関係なく、そちらを使い、そのことを伝える。リモートがないとき、または取得に失敗したときは、メインのチェックアウトを読む。
- **使えない値や、読めないファイルがあるとき**: そのキーはデフォルト値を使い、そのことを伝える。品質ゲートのキーと `targets` だけは、代わりに検査を不合格にする。間違った上限で合格にしないためである。
- **何で決まったかを書く**: 設定で決まったことには、値と出典を書く。例: "review: major (default)"。
- **作業の途中**: 設定は、それで決まる手順を始めるたびに、その手順のスキルのとおりに読み直す。完了したことを、新しい値のためにやり直さない。
- 検査に合格するために設定を変えない。

## 設定を変える

ユーザーがチャットかダッシュボード(`dashboard.md` の `answers`)で「これからはこうして」と依頼したら、ファイルを変える。1回だけの依頼なら、ファイルは変えない。プロジェクトの設定は、スペックのブランチにはコミットしない。そのスペックがマージされるまで使われないためである。

1. `git fetch origin` の後、`git worktree add --detach <MAIN>.worktrees/.settings origin/<DEFAULT>`(`<MAIN>` と `<DEFAULT>` は `workspace.md` のとおり)を実行し、そこで作業する。メインのチェックアウトの `settings.yaml` または `wording.yaml` に `origin` にない変更があれば、ユーザーが画面で変えたものなので、それもコミットする(`view.md`)。これらのうちほかのファイルに変更があれば、それをどうするかを先にユーザーに質問する。リモートがなければ、メインのチェックアウトで作業する。
2. 古いファイルの設定があれば、先に移す(下を参照)。
3. 指定された値だけを変える。コメントは残す。ファイルがなければ、`version: 1` と、設定するキーだけを書いて作る。語彙チェックの一覧は、全体をまとめて書く。`python <plugin>/scripts/sdd_wording.py set <そのフォルダ> <一覧を JSON で書いたファイル>` が、`wording.yaml` の `checks` を置き換え、他の部分は残す。`checks` のないファイルに 1 項目を手で追加するときは、先にテンプレートの一覧をコピーする。ファイルに一覧があると、テンプレートの一覧は使われないためである。
4. パスを指定して `chore(settings): <key> <old> -> <new>`(一覧は `chore(settings): vocabulary checks`)とコミットし、`git push origin HEAD:<DEFAULT>` を実行する。その間に他の人が push していたら、取得して `git reset --keep origin/<DEFAULT>` を実行し、その上で変更をやり直す。直接の push ができないブランチなら、コミットを `settings/<日時>` というブランチとして push し、プルリクエストを作り、マージされたら設定が有効になることをユーザーに伝える。
5. `git worktree remove <MAIN>.worktrees/.settings` を実行し、変えた点を伝える。

## 古いファイル

0.22 までは、設定が複数のファイルに分かれていた。`settings.yaml` かコマンドにないキーは、今も古い場所から読み、そこにもなければデフォルト値を使う:

| 古い場所 | 今の場所 |
|---|---|
| `design.yaml`: `review` | `settings.yaml`: `design.review` |
| `impl-flow.yaml`: `review`、`implementer` | `settings.yaml`: `implementation.review`、`implementation.implementer` |
| `lean.yaml`: `enabled` | `settings.yaml`: `lean.enabled` |
| `quality.yaml`: `coverage`、`mutation`、`function_size`、`rules` | `settings.yaml`: 同じキー |
| `quality.yaml`: `targets` | `tech.md` のコマンド: `targets` |
| `behavior.yaml`: `tests`、`reason`、`exclude` | `tech.md` のコマンド: `behavior.tests`、`behavior.reason`、`behavior.exclude` |
| `wording.yaml`: `review.max_reviews` | `settings.yaml`: `wording.max_reviews` |

設定を変える者が、変更の前に、独立したコミット `chore(settings): move to settings.yaml and tech.md` で全部を移す。古いファイルにあるすべてのキーを、値とコメントごと移す。新しい場所に既にあるキーは、新しい場所の値を残す。その後、古いファイルを削除する。`wording.yaml` だけは残し、`max_reviews` だけを削除する。`tech.md` がなければ、コマンドだけを書いて作る。すべての値を移す前と後で比較し、ファイルを移したことをユーザーに伝える。読めないファイルは移さず、ユーザーに伝える。
