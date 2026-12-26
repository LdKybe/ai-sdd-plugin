# 調査と設計上の決定

## 要約
- **機能**: `agent-version-command`
- **調査の範囲**: 要件を書く前の調査
- **主な調査結果**:
  - `sdd_agent.py` に `version` サブコマンドはまだなく、プラグインのバージョンは `plugin/.claude-plugin/plugin.json` の `version`（今は `0.2.0`）に書かれている。
  - join と joined 以外のサブコマンドは、ダッシュボードに接続していないと終了コード 1 で終わる。`version` は接続を必要としない。
  - `sdd_agent.py` は Python の標準ライブラリだけで動き、テストのファイルはまだない。
- 類似の仕組み、技術の選択肢、実現性の 3 つの調査は行っていない。題材でやり方まで決まっていて、比べる案がないため。

## 調査の記録

### 今のコード
- **きっかけ**: 題材のサブコマンドを今のコードのどこに足すことになるかを確かめる。
- **調べたもの**: `plugin/scripts/sdd_agent.py`、`plugin/.claude-plugin/plugin.json`、`plugin/rules/dashboard.md`
- **わかったこと**:
  - サブコマンドは beat、watch、join、joined、say、committed、ticket、tickets の 8 つである。
  - サブコマンドなしで実行すると、使い方が誤っているというエラーになる。
  - joined は接続の有無を終了コードだけで答え、何も出さない。
  - `plugin.json` はスクリプトから見て 1 つ上のフォルダーの `.claude-plugin/` にある。
- **設計への反映**: 追加は `sdd_agent.py` の 1 ファイルで済む。今あるサブコマンドには手を加えない。

## リスクと対策
- なし
