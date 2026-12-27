# Implementation Plan(実装の計画)

## タスクの形のテンプレート

作業の分け方に合うパターンを使う:

### メジャータスクだけ
- [ ] {{NUMBER}}.{{PARALLEL_MARK}} {{TASK_DESCRIPTION}}
  - {{DETAIL_ITEM_1}}(詳しい内容は、必要なときだけ入れる。タスクだけで通じるなら、箇条書きを省略する。)
  - _Requirements: {{REQUIREMENT_IDS}}_

### メジャータスクとサブタスクの構成
- [ ] {{MAJOR_NUMBER}}. {{MAJOR_TASK_SUMMARY}}
- [ ] {{MAJOR_NUMBER}}.{{SUB_NUMBER}}{{SUB_PARALLEL_MARK}} {{SUB_TASK_DESCRIPTION}}
  - {{DETAIL_ITEM_1}}
  - {{DETAIL_ITEM_2}}
  - {{OBSERVABLE_COMPLETION_ITEM}}(詳しい内容の1つ以上に、このタスクの、外から見える完了の条件を書く。)
  - _Boundary: {{COMPONENT_NAMES}}_((P) のタスクだけ。範囲が明らかなら省略する。)
  - _Depends: {{TASK_IDS}}_(境界をまたぐ、分かりにくい依存だけ。ほとんどのタスクでは省略する。)
  - _Requirements: {{REQUIREMENT_IDS}}_(ID だけ。説明や括弧を追加しない。)

> **並行のマーカー**: 並行して実行できるタスクでは、タスクの番号のすぐあとに ` (P)` を入れる。`--sequential` で実行するときは付けない。
>
> **任意のテスト**: サブタスクが、受け入れ条件に結び付いた、先送りできるテストの作業なら、チェックボックスを `- [ ]*` にし、参照する要件を詳しい内容の箇条書きで説明する。
