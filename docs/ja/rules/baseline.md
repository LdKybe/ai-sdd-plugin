# baseline: 機能ごとの今の要件と設計

`.kiro/baseline/<feature>/` には、その機能の今の姿がある。スペックは、関係する機能の baseline への変更である。最終検証に合格したら、`/sdd:kiro-reflect` がスペックの差分を baseline に反映する。

機能の名前(ケバブケース)は、ユーザーやプロジェクトにとって何であるかで付ける。最初に作ったスペックの名前では付けない。

| ファイル | 内容 |
|---|---|
| `requirements.md` | 今有効な要件 |
| `design.md` | 今有効な設計。`templates/baseline/design.md` から作る |

`requirements.md` は、先頭に2行の見出し情報があり、その後に要件が1つずつのまとまりで並ぶ。

```markdown
# <feature title>: current requirements

Revision: 3
Next number: 8

## R-1: <title>
_From: <spec> requirement 2_
**Objective:** ...
#### Acceptance Criteria
1. ...

## Change History
| Revision | Spec | Added | Replaced | Removed |
|---|---|---|---|---|
```

- `Revision` は、反映した回数である。`Next number` は、次に追加する要件の番号である。
- 要件の番号は変えない。使い完了した番号も再利用しない。
- 要件のまとまりには、今有効なものだけを置く。履歴は、表と git にある。
- このファイルを変えるのは `/sdd:kiro-reflect` だけである。

## スペックの要件にマークを付ける

どの要件にも、見出しのすぐ次の行に、次のマーカーを1つ付ける。

- `_Baseline: <feature> new_`: その機能に追加する
- `_Baseline: <feature> R-<number>_`: その要件を丸ごと置き換える。だから、新しい要件の全文を書く

スペックが削除する要件は、`## Baseline Removals` の下に `- <feature> R-<number>: <reason>` と書く。なければ、このセクションを作らない。

2つの機能を変える要件は、2つに分ける。1つのスペックが baseline の同じ要件に触れるのは、1回までである。

## `spec.json` の項目

| キー | 意味 |
|---|---|
| `baseline_start` | スペックを開始した時点のコミット |
| `baseline_reflected` | `{"<feature>": <反映後のリビジョン番号>}` |
| `archived_at` | スペックを保管した時刻 |

## まだ baseline のない機能

一度にすべてを移す作業はしない。その機能を最初に変えるスペックが、baseline を作る。その機能を作ったこれまでのスペックから、なければソースコードから、今も有効な要件を収集し、それぞれに `_From:_` の行を付ける。このスペックが置き換えるものは入れない。その後で、このスペックの要件を反映する。

## 他の変更が先に反映されていたとき

各機能の今の `Revision` を、`baseline_start` の時点のリビジョン番号と比較する(`git show <baseline_start>:.kiro/baseline/<feature>/requirements.md`)。違っていたら、間に反映されたスペックが何を変えたかを読む。このスペックの差分が書いたとおりにまだ該当するなら、進む。同じ要件を両方が変えたか、このスペックが置き換える要件がなくなっているなら、停止する。どちらを残すかはユーザーが決める。
