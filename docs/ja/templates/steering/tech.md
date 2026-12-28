# 技術の構成(Technology Stack)

## Architecture(アーキテクチャ)

[システム設計の全体方針]

## 中核技術

- **言語**: [例: TypeScript、Python]
- **フレームワーク**: [例: React、Next.js、Django]
- **ランタイム**: [例: Node.js 20+]

## 主要なライブラリ

[開発のパターンに影響する主要なライブラリのみ]

## 開発標準

### 型安全性
[例: TypeScript の strict モード、`any` 禁止]

### コード品質
[例: ESLint、Prettier のルール]

### テスト
[例: Jest、カバレッジの要件]

## 開発環境

### 必須ツール
[主要なツールとバージョン要件]

### よく使用するコマンド
```bash
# 開発: [コマンド]
# ビルド: [コマンド]
# テスト: [コマンド]
```

### スキルが使うコマンド
<!-- スキルとスクリプトが読む(rules/settings.md)。ブロックの1行目とキーは変えない。 -->
```yaml
# sdd-commands
# ソースファイルのまとまりごとの測り方。対象を書かなければ、確認する者がプロジェクト自身のツールを探すか、
# rules/quality.md にある、ツールの不要な方法を使い、どちらを使ったかを書く。
# 対象を書かないときのミューテーションテスト: Python はプラグインの scripts/sdd_mutate.py で測る。他の言語は「測っていない」となり、不合格になる。
targets: []
# - name: backend                       # 結果に出る名前
#   root: app/backend                   # プロジェクトの最上位から見たフォルダ
#   include: ['app/**/*.py']            # root から見たソースファイル
#   exclude: []
#   coverage: [uv, run, pytest, --cov=app]
#   mutation: [uv, run, mutmut, run]
#   function_size: [uv, run, ruff, check, --select, 'C901,PLR0913,PLR0915,PLR1702']
#   # ダッシュボードに時間を表示するための項目(rules/dashboard.md の「コマンドの時間を計測する」)。品質ゲートは読まない。
#   test: [uv, run, pytest, --junitxml=junit.xml]
#   test_seconds: 10                    # テスト1回の時間の目安(秒)
#   junit: junit.xml                    # テストのコマンドが出力する報告。root から見た場所
#   coverage_report: coverage.xml       # カバレッジのコマンドが出力する報告(LCOV か Cobertura)。root から見た場所

# 書き換えたテストの前のバージョンを、今のコードに対してどう実行するか(rules/behavior.md)。
# 項目がなければ、確認する者がプロジェクト自身のテストのコマンドを使う。
behavior:
  tests: []
  # - name: backend                                  # メッセージに出る名前
  #   root: app/backend                              # コマンドを実行するフォルダ
  #   include: ['app/backend/tests/**/test_*.py']    # この項目が実行するテストのファイル
  #   helpers: ['app/backend/tests/**']              # テストと一緒に前のバージョンへ戻すファイル
  #   setup: [[uv, sync, -q]]                        # テストの前に、コピーの中で1回実行する
  #   command: [uv, run, pytest, -q, '{files}']      # {files} は、root から見たテストのファイルになる
  #   timeout_seconds: 1800
  # テストを実行できないプロジェクトでは、`tests: []` のままにして理由を書く。報告にはそのことが書かれる。
  # reason: The tests need the test bench.
  # 実行しないテストのファイル。それぞれに理由を書く。失敗をなくすためにファイルを外さない。
  exclude: []
  # - include: ['app/backend/tests/manual/**']
  #   reason: They need a device that only the developer has.
```

## 主要な技術的決定

[重要なアーキテクチャの選択と理由]

---
_すべての依存関係ではなく、標準とパターンを文書化する_
