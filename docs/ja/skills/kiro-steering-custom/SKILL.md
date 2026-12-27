---
name: kiro-steering-custom
description: プロジェクトの専門の文脈のために、独自のステアリング文書を作る。ドメインに固有のステアリング文書を作るときに使う。
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
metadata:
  shared-rules: "steering-principles.md"
---

パス: `${CLAUDE_PLUGIN_ROOT}` は、このプラグインのフォルダを指す。プラグインのルールとテンプレートのファイルの中にある `rules/…`、`templates/…`、`scripts/…` は、プラグインの同じ名前のフォルダを指す。

# kiro-steering-custom スキル

中核ファイル `product.md`、`tech.md`、`structure.md` とは別に、専門ドメイン(API 標準、テスト、セキュリティなど)のステアリング文書を1つ作成する。カスタムファイルは、中核ファイルと同じようにプロジェクトの記憶として読み込まれる。

## 常に適用するルール

- **1ファイルにつき1つのドメイン**とし、すべてのファイルやコンポーネントの一覧ではなく、具体例を付けたパターンとして記述する。100〜200行(2〜3分で読める長さ)を目安とする。
- **シークレットや機密データを含めない。** ステアリング文書はすべての会話に読み込まれる。
- 中核のステアリング文書に記載済みの内容を繰り返さない。
- エージェントツールのディレクトリ(`.cursor/`、`.gemini/`、`.claude/`)は対象外とする。`.kiro/specs/` と `.kiro/steering/` への簡単な言及は可。`.kiro/` の他のディレクトリはプロジェクトの知識ではない。

作成前に `${CLAUDE_PLUGIN_ROOT}/rules/steering-principles.md` を読む。中核のステアリング文書と同じ粒度の原則を適用する。会話にすでにあるファイルは読み直さない。

## 手順

1. 必要な内容を**ユーザーに質問する**。ドメインまたはトピックと、文書化する具体的な要件やパターンを確認する。
2. **テンプレート**: 対象ドメインの `${CLAUDE_PLUGIN_ROOT}/templates/steering-custom/{name}.md` があれば読み、出発点としてプロジェクトに合わせて調整する。テンプレートがなければ、ドメインの知識に基づいて作成する。
3. 対象ドメインのパターンについて、**コードベースを分析する**。テンプレートと原則の読み込みと並行して実施できる。
4. 文書を**作成する**。テンプレートがあればその構造を使用し、内容にはプロジェクトの実際のパターンを記載する。
5. `.kiro/steering/{name}.md` に**ファイルを作成する**。

`${CLAUDE_PLUGIN_ROOT}/templates/steering-custom/` のテンプレート:

- `api-standards.md`: REST/GraphQL の規約、エラー処理
- `testing.md`: テストの構成、モック、カバレッジ。スペックのテストは `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md` に従う。テンプレートの "Test Types" と "Mocking & Data" がこれと違う所では、`test-rules.md` の内容を書く。最も外側の関数を通す動作のテスト、`boundary` のマークを付けた少数の確認、設計が列挙した境界だけのフェイクである。
- `security.md`: 認証パターン、入力検証、シークレット
- `database.md`: スキーマ設計、マイグレーション、クエリパターン
- `error-handling.md`: エラーの種類、ログ、リトライ戦略
- `authentication.md`: 認証フロー、権限、セッション管理
- `deployment.md`: CI/CD、環境、ロールバック手順

## 出力

チャットで要約を示す。ファイル自体は直接作成する。見出しは `Custom Steering Created` とする。`## Created:` に作成場所、`## Based On:` にテンプレートと分析したコードと抽出したパターン、`## Content:` に対象範囲を書き、確認と調整を促す。
