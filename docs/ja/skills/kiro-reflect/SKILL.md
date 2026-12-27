---
name: kiro-reflect
description: 完了したスペックを、変えた機能の今の要件と設計(.kiro/baseline/)に反映し、保管する。最終検証が GO を返した後に使う。
argument-hint: <feature-name>
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-reflect

スペック `$ARGUMENTS` を反映して、`.kiro/baseline/` を最新にする。先に `${CLAUDE_PLUGIN_ROOT}/rules/baseline.md` を読む。ファイル、マーカー、重なりのルールが書いてある。

## 開始する前に

- `spec.json` の `phase` が `implementation-complete` でなければならない。そうでなければ何も書かず、`/sdd:kiro-validate-impl` を案内する。
- `baseline_reflected` と `archived_at` の両方があれば、反映は完了している。前者だけなら、手順4から続ける。
- スペックの文書もコードも変えない。

## 手順

1. **変更を収集する。** `requirements.md` から、機能ごとに、追加するもの(`new`)、置き換えるもの(`R-<n>`)、削除するもの(`## Baseline Removals`)を列挙する。どの要件にもマーカーがちょうど1つあり、どの `R-<n>` も存在し、同じものが2回触れられていないこと。そうでなければ、停止して報告する。
2. ルールのとおりに**重なりを確認し**、ユーザーが決める必要があれば停止する。
3. **機能ごとに `requirements.md` を更新する。** その機能の baseline がなければ、先に作る。
   - 置き換え: ブロックを上書きし、番号を残す。
   - 追加: スペックの順に `Next number` で追加し、`Next number` を増やす。
   - 削除: ブロックを削除する。
   - 書いたブロックごとに、下に `_From: <spec> requirement <n>_` と書く。`Revision` を1つ増やし、`## Change History` に1行追加する。
4. **機能ごとに `design.md` を更新する**(テンプレート: `${CLAUDE_PLUGIN_ROOT}/templates/baseline/design.md`)。責任境界、構成、決定のうち、このスペックが変えたものだけを変え、決定ごとに `_From: <spec>_` と付ける。`small` のスペックでは、要件、`implementation.md`、コードから取る。Lean のモデルがある機能では、今の条件の文を `## Lean Model` のセクションに写す。
5. **差分を確認する。** `git diff -- .kiro/baseline/` を読む。変わった行はすべて、このスペックによるものでなければならない。それ以外は元に戻す。書いたブロックを、スペックの要件と一字一句比較する。
6. **記録してコミットする。** `spec.json` に `baseline_reflected`、`archived_at`、`updated_at` を入れ、baseline と一緒に、パスを指定して `docs(baseline): reflect <spec>` としてコミットする。

## 出力

機能と新しい revision、コミット、スペックを保管したかどうか。停止したなら、その機能と理由。
