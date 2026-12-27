# プロジェクト構造

## 構成の方針

[方針を説明する: 機能単位、レイヤー構成、ドメイン駆動など]

## ディレクトリのパターン

### [パターン名]
**Location**(場所): `/path/`
**Purpose**(目的): [ここに配置するもの]
**Example**(例): [簡潔な例]

### [パターン名]
**Location**(場所): `/path/`
**Purpose**(目的): [ここに配置するもの]
**Example**(例): [簡潔な例]

## 命名規則

- **ファイル**: [パターン。例: PascalCase、kebab-case]
- **コンポーネント**: [パターン]
- **関数**: [パターン]

## import の構成

```typescript
// Example import patterns
import { Something } from '@/path'  // Absolute
import { Local } from './local'     // Relative
```

**パスエイリアス**:
- `@/`: [対応先]

## コード構成の原則

[主要なアーキテクチャパターンと依存関係のルール]

---
_ファイルツリーではなくパターンを文書化する。パターンに従う新しいファイルでは更新が不要であること_
