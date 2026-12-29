---
name: kiro-spec-status
description: スペックの状態と進捗を提示する
allowed-tools: Read, Glob, Grep
argument-hint: <feature-name>
---

パス: `rules/…`、`templates/…`、`scripts/…`、`skills/…`、`agents/…` は、このプラグインのフォルダ `${CLAUDE_PLUGIN_ROOT}`(変数のまま表示される場合は、このファイルの2つ上のフォルダ)にある。プラグインのルールとテンプレートのファイルの中でも同じである。`./…` は、このスキルのフォルダを指す。スキルと役割は名前で書く。使用中の製品での呼び出し方と、ユーザーに伝えるコマンドの形は `rules/products.md` にある。

# kiro-spec-status

スペックの今の状態、次にすること、妨げになっているものを示す。読むだけで、何も変えない。

**名前がないとき**か、ワイルドカードのときは、`.kiro/specs/` のすべてのスペックを状態と一緒に列挙する。ユーザーを待っているものを先頭に置き、アーカイブ済みのもの(`spec.json` に `archived_at` がある)は最後に数だけを書く。

**名前があるとき**は、スペックのフォルダにあるものと、スペックが載っていれば `.kiro/steering/roadmap.md` を読む。そのスペックがなければ、そう伝えて、あるものを列挙する。`spec.json` の言語で、見渡しやすく、状態に絵文字を付けて報告する:

1. **フェーズと進み具合**。承認、変更サイズ、Lean の対象かどうかを、理由と一緒に書く。足りないファイルの名前も書く。
2. **ユーザーを待っているもの**: 要件の承認と、`qa/` の確定していない質問それぞれの番号とタイトル。
3. フェーズごとの**完了の割合**(パーセント): 要件と受け入れ条件の数。設計にアーキテクチャ、コンポーネント、図、責任境界のセクションがあるか。完了したタスクと全体の数(`- [x]`、`- [ ]`)。`small` のスペック(`rules/change-size.md`)では、設計とタスクの代わりに `implementation.md` の項目。
4. **責任境界**: 上流と下流、境界の外、許される依存先、隣のもの。ブリーフ(`Boundary Candidates`、`Upstream / Downstream`、`Existing Spec Touchpoints`)、設計(`Boundary Commitments`、`Out of Boundary`、`Allowed Dependencies`、`Revalidation Triggers`)、ロードマップ(依存関係、`Existing Spec Updates`)から取る。
5. **再検証**: このスペックが変わったときに、もう一度確認が必要になりそうなスペック、隣のもの、公開の手順に影響する設計の注記。スペックが広すぎて、個別の修正を重ねるより、ロードマップか設計で分けたほうがよさそうなら、そう書く。
6. **Baseline**: `.kiro/baseline/` に反映済みか(`spec.json` の `baseline_reflected`)と、同じ機能を変える、まだ反映していない他のスペック(その `_Baseline:_` のマーカー)。
7. **妨げになっているもの**と**次のコマンド**:

| 状態 | 次 |
|---|---|
| ブリーフだけ | `kiro-spec-init` |
| 初期化済みか下書き | `kiro-spec-requirements` |
| `prototype` が `requested` か `accepted` | `kiro-prototype` |
| `prototype` が `shown` | ユーザーが試す |
| `prototype` が `recorded` | `kiro-spec-requirements` |
| 要件が書けた | ユーザーの承認 |
| 要件が承認済み | `kiro-spec-design`。`small` のスペックでは `kiro-impl` |
| 設計が書けた | `kiro-spec-tasks` |
| 完了していないタスクがある | `kiro-impl` |
| タスクが完了した | `kiro-validate-impl` |
| `phase` が `implementation-complete` | `kiro-reflect` |
