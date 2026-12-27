---
name: kiro-validate-gap
description: 要件と、既存のコードベースの間の、実装のギャップを調査する。既存のシステムとの連携を計画するときに使う。
allowed-tools: Read, Write, Grep, Glob, WebSearch, WebFetch
argument-hint: <feature-name>
metadata:
  shared-rules: "gap-analysis.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。

# kiro-validate-gap スキル

スペックの要件と既存のコードベースを比較し、結果を `.kiro/specs/{feature}/research.md` に記載する。設計フェーズを実際の状況から開始できるようにする。任意の手順であり、既存コードに機能を追加する場合に特に有用である。

## 常に適用するルール

- `.kiro/specs/{feature}/requirements.md` が存在しない場合は、停止して `/sdd:kiro-spec-requirements {feature}` を案内する。
- 要件が未承認の場合は、その旨を伝えて続行する。ギャップ分析は要件の改訂にも役立つ。
- このスキルは情報を提供し、決定はしない。調査結果と、実現可能な選択肢およびトレードオフを示し、選択は設計フェーズに任せる。調査できなかった点は推測せず、"Research Needed" と記載する。
- 既存の `research.md` には、水平線 `---` の後に追記する。以前の調査(discovery の結果など)は、設計フェーズがすべて読むため、そのまま維持する。
- 分析は `spec.json` で指定された言語(指定がなければ `en`)で、`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` のとおりに記述する。

## 手順

### 1. コンテキストを収集する

会話に既にある情報を利用し、不足しているものだけを読み込む:
- `.kiro/specs/{feature}/spec.json` と `.kiro/specs/{feature}/requirements.md`
- ステアリング文書: `product.md`、`tech.md`、`structure.md`(なければ、品質が下がる可能性があると伝える)。その他は、機能のドメインルール、連携、ランタイムの前提条件、コンプライアンスやセキュリティの制約、既存の製品境界に関係する場合だけ読む
- ユーザーが指定したスキルと、機能のドメイン(デザイン、アクセシビリティ、UX)に関連するローカルのスキルやプレイブック。必要な部分だけを読み、プロジェクトの必須の確認は守る
- スペックが変える機能それぞれの `.kiro/baseline/<feature>/`
- このスキルのディレクトリの `rules/gap-analysis.md`(調査対象と分析の内容)

### 2. 調査する

`rules/gap-analysis.md` に従う:
- **コードベース**: 既存の実装、アーキテクチャパターン、連携点、拡張可能な箇所。
- 機能に**外部の依存関係**がある場合: 互換性、バージョンの制約、既知の連携問題。記憶が古い、または不確かな可能性がある場合は Web を検索する。
- **アプローチ**: 既存コンポーネントの拡張、新規作成、ハイブリッドを比較する。

不明点が残る複雑な連携は、設計フェーズでの調査対象とする。分析は停止しない。

### 3. 分析を記載する

ルールファイルの出力チェックリストの内容を含む分析を、`.kiro/specs/{feature}/research.md` に記載する。読み直して確認し、パスを指定してコミットし、push する。

## 出力

`spec.json` の言語で300語未満とする。3〜5個の箇条書きの要約(範囲、主な課題、設計フェーズへの推奨事項)、分析の保存場所、次の手順を示す。次は `/sdd:kiro-spec-design {feature}`、または要件を承認してそのまま進む `/sdd:kiro-spec-design {feature} -y` である。
