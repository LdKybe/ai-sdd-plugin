---
name: kiro-verify-completion
description: 完了や成功の主張を、新しい証拠で確認する。タスクが完了した、修正が効いた、テストに合格した、機能が GO にできると言う前に使う。
allowed-tools: Read, Bash, Grep, Glob
argument-hint: <claim-type> <claim>
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。

# kiro-verify-completion

偽りの完了の主張を防ぐゲート。タスク、修正、機能が完了したと言えるのは、新しい証拠で支えられているときだけである。今、現在のコードから得た証拠で、主張の範囲の全体を満たす必要がある。何かが完了した、直った、合格したと言う前、次のタスクの前、`GO` の前、他のエージェントの成功の報告を信じる前に使う。計画や途中経過の報告には使わない。

## ゲート

1. 正確な主張を、関係するタスクの ID、要件の ID、設計のセクションと一緒に書き、種類を書く: `TASK`、`FIX`、`TEST_OR_BUILD`、`FEATURE_GO`。
2. それを証明するコマンドか確認項目を書く。
3. 今それを実行するか、同じコードで直前に実行した出力を使い、終了コード、失敗の数、省略された範囲、足りない確認を読む。
4. 証拠と主張を比べる。証拠より広い主張は、確認できていない。
5. その後でだけ主張する。

## 主張ごとに必要なもの

- **`TASK`**: 責任境界の内側で、タスク自身の確認から得た証拠。レビューの、進めなくなる指摘が残っていないこと。
- **`FIX`**: 元の症状がなくなった証拠。周りで前の動作が壊れていないこと。
- **`TEST_OR_BUILD`**: そのコマンドの実際の出力と終了コード。別の確認では何も言えない。lint に合格しても、ビルドは証明されない。
- **`FEATURE_GO`**: 次のすべて。テストの合格や、完了したタスクの一覧だけでは足りない。
  - すべてのテスト
  - ビルドした成果物が最初に使える状態になることを示すスモークチェック。テストとビルドでは、起動することは分からない
  - 要件を満たしているか、タスクをまたぐ連携、設計との一致、ブロックされたタスク
  - 品質ゲートの結果(`${CLAUDE_PLUGIN_ROOT}/rules/quality.md`)、既存の動作の読み合わせの結果(`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`)、Lean の対象なら Lean の検査の結果(`${CLAUDE_PLUGIN_ROOT}/rules/lean.md`)
  - `small` のスペック(`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`)では、タスクと設計の代わりに: どの受け入れ条件も、その実装と、テストか確認に対応している。変えたファイルが、ブリーフの `## Scope` の中にある。`implementation.md` の項目 `small` に完了のマーカーがあり、`_Blocked:_` がない

## 結果

- `VERIFIED`: 証拠が主張を満たしている。
- `NOT_VERIFIED`: コマンドが失敗した、証拠が古いか一部だけ、主張が証拠より広い、または機能に、未解決のブロックされたタスクか満たしていない要件がある。
- `MANUAL_VERIFY_REQUIRED`: コマンドが分からない、環境が使えない、または必須の手動の手順を実行できない。

`spec.json` の言語で書く:

```md
## Verification Result
- STATUS: VERIFIED | NOT_VERIFIED | MANUAL_VERIFY_REQUIRED
- CLAIM_TYPE: TASK | FIX | TEST_OR_BUILD | FEATURE_GO
- CLAIM: <正確な主張>
- EVIDENCE: <コマンドや確認項目と結果>
- GAPS: <範囲と証拠の不一致、足りない検証>
- NOTES: <確認できなかったときの次の行動>
```
