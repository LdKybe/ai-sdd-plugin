# 製品ごとの操作方法

スキル、役割、ルールには、何をするかを書く。このファイルには、使用中の製品での方法を書く。一覧にない製品では、同じことをその製品の機能で行う。その機能がなければ、スキルや役割のファイルを読む。

| | Claude Code | Codex |
|---|---|---|
| スキル `<skill>` を呼び出す | Skill ツールに `sdd:<skill>` を指定 | `skills/<skill>/SKILL.md` を読み、従う。その中の `$ARGUMENTS` は、名前に続く部分を指す |
| ユーザーに実行方法を伝える | `/sdd:<skill> <arguments>` | `$sdd:<skill> <arguments>` |
| サブエージェントを起動する | Agent ツール。種類の指定がなければ `general-purpose` | `spawn_agent`。あなたの履歴は渡さない |
| 役割 `<role>` をサブエージェントとして起動する | Agent ツールに種類 `sdd:<role>` を指定 | `spawn_agent`。プロンプトは、登録されていない役割について `rules/sessions.md` に書かれているとおりに始める |
| 役割 `<role>` をセッションとして開始する | 下の「Claude Code のセッション」 | できない。`rules/sessions.md` の「セッションを始められないとき」に従う |
| 選択肢をボタンで提示する | `AskUserQuestion` ツール | 使える場合は `request_user_input`。使えない場合は、選択肢を文章で書く |
| Web を検索し、ページを開く | WebSearch、WebFetch | Codex の Web 検索 |

ユーザーには、名前だけではなく、必ず使用中の製品での形で伝える。ユーザーがそのまま入力するためである。サブエージェントは、どのスキルから起動されたかを知らない。プロンプトには絶対パスを書く。

## Claude Code のセッション

- 開始: `claude --agent sdd:<role> --bg --name <session> "<words>"`
- デスクトップアプリでは、セッションの開始、一覧の表示、開く操作に、アプリ自体のツールだけを使う。`claude` コマンドは使わない。渡す言葉は "Your role is defined in `<plugin>/agents/<role>.md`: read it and follow it as your own instructions." で始める。開始には `start_session` を使う。アプリがセッションをすぐに開始するのは、ユーザーがあなたのセッションに入力したターンだけである。このターンでは提案しかできないと返されたら、同じツールで1回だけ提案する。ユーザーには、セッションを開始するボタンが表示される。その後、どの役割が待機しているかと、ボタンがどのセッションにあるかをユーザーに伝え、`rules/sessions.md` の手順3のとおりに待つ。ユーザーと話していない進行管理担当は、その内容をアプリのメッセージ送信ツールで全体管理担当に送り、全体管理担当はすぐにユーザーに伝える。提案も拒否されたら、開始できないセッションとして扱う。
- 既にあるセッションへの送信: `SendMessage` ツールに、セッションの名前を指定する。メッセージが保留されるか拒否されたら、ユーザーに伝える。そのための2つ目のセッションは開始しない。
- 一覧: `claude agents --json --all`
- ユーザーを待っているセッションを開く: `claude attach <id>`
- ログ: `claude logs <id>`
- コマンドが許可待ちになるか、拒否された場合: ユーザーが、自分の設定の `permissions.allow` に `Bash(claude --agent *)` を追加できる。Windows では `PowerShell(claude --agent *)` も追加する。エージェントは追加しない。
- `claude` が見つからない場合: ユーザーが Claude Code の CLI をインストールし、サインインする。
- `Workspace not trusted`: このフォルダでユーザーが一度 `claude` を実行して確認を受け入れれば、次からセッションを使える。
