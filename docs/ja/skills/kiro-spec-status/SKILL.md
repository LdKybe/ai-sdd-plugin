---
name: kiro-spec-status
description: スペックの現在の状態、次の作業、妨げている要因を示す。名前がない場合はすべてのスペックを一覧表示する。
argument-hint: "[feature-name]"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、このプラグインの同じ名前のフォルダを指す。

# kiro-spec-status

読み取り専用とし、何も変更しない。

**名前がない場合**: `.kiro/specs/` のフォルダごとに、名前、フェーズ、タスクの進捗、待機理由を1行で示す。ユーザーを待っているものを先頭に置き、アーカイブ済みのスペックは末尾に件数だけを示す。

**名前がある場合**: スペックのフォルダと `.kiro/steering/roadmap.md` を読み、ユーザーの言語で報告する:

1. **フェーズ**、変更サイズ、Lean の対象かどうかと、それぞれの理由。
2. **ユーザー待ち**: 要件の承認と、未確定の各質問の番号とタイトル。
3. **進捗**: 完了したタスク数と総数、ブロックされたタスクと理由、未実施のレビュー(`_Reviewed:_` のない `[x]`)。`small` のスペックでは `implementation.md` の項目。
4. **境界**: 依存先、依存元、範囲外のもの。
5. **重複**: 同じ機能を変更する、未反映の他のスペック(`_Baseline:_` の注釈)。
6. **Baseline**: 反映済み(機能とリビジョン)、または未反映。
7. **次のコマンド。**

| 状態 | 次 |
|---|---|
| ブリーフのみ | `/sdd:kiro-spec-init` |
| 初期化済み | `/sdd:kiro-spec-requirements` |
| 要件が下書き | `/sdd:kiro-spec-requirements` でレビューを完了する |
| 要件が作成済み | ユーザーの承認 |
| 要件が承認済み | `/sdd:kiro-spec-design`、`small` では `/sdd:kiro-impl` |
| 設計が作成済み | `/sdd:kiro-spec-tasks` |
| タスクが未完了 | `/sdd:kiro-impl` |
| タスクが完了 | `/sdd:kiro-validate-impl` |
| 実装が完了 | `/sdd:kiro-reflect` |

スペックが存在しない場合は、その旨を伝え、存在するものを列挙する。
