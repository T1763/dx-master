---
title: Python基本ライブラリ１
aliases:
  - pathlib復習
  - tempfile復習
  - TemporaryDirectory復習
tags:
  - Python
  - Python/標準ライブラリ
  - インプット
  - DX-Master/その他
created: 2026-12-02
python: "3.15.2"
libraries:
  - pathlib
  - tempfile
related-task: その他 No.5 ファイル操作
source:
  - https://docs.python.org/ja/3.15/library/pathlib.html
  - https://docs.python.org/ja/3.15/library/tempfile.html
---

# Python基本ライブラリ１

> [!abstract] pathlib の要点
> 経路（`Path`）は、パスを**文字列ではなく実体（オブジェクト）**として扱う。`/` で連結し、`.name` `.stem` `.suffix` で分解し、`.glob()` で検索する。

> [!abstract] tempfile の要点
> 仮部屋（`TemporaryDirectory`）は、**使い捨てのフォルダー**。`with` に入ると作られ、出ると**中身ごと自動で始末**（削除）される。`as` で受け取る `d` は**文字列**で、pathlib を使うなら `Path(d)` で包む。

> [!note] 造語について
> 「造語案」は、用語の働きをつかむための**私の案**で、公式の訳語ではない。試験や公式ドキュメントでは、元の用語（英語）が使われる。造語を見たら元の用語を言えるか、元の用語を見たら造語の意味を言えるか、を見直しの目安にする。

**目次**: [[#共通の基礎用語]] ・ [[#pathlib]] ・ [[#tempfile]] ・ [[#2つの組み合わせ]] ・ [[#備考]]

---

## 共通の基礎用語

| 用語 | 造語案 | 意味 | ここでの例 |
|---|---|---|---|
| クラス | 型枠 | 実体を作る**設計図** | `Path`、`TemporaryDirectory` |
| オブジェクト | 実体 | 型枠から作った**実物** | `p = Path('study')` の `p` |
| メソッド | 作法 | 実体に付いた**動作**。`()` を付けて呼ぶ | `p.exists()`、`p.mkdir()` |
| 属性（プロパティ） | 持値 | 実体が持つ値。`()` なしで読む | `p.name`、`p.suffix`、`d.name` |
| 演算子オーバーロード | 記号転用 | 演算子の意味を型枠ごとに決められる仕組み | `/` が割り算でなく**パスの連結**になる |
| with 文 | 入退文 | 入るとき準備し、出るとき**後始末を必ず実行**する書き方 | `with TemporaryDirectory() as d:` |
| コンテキストマネージャ | 始末役 | `with` の入退で準備と後始末をする実体 | `TemporaryDirectory` |
| 例外 | 異常通知 | 異常を知らせる仕組み | `FileNotFoundError`、`FileExistsError`、`ValueError` |
| ガベージコレクション | 塵回収 | 使われなくなった実体を Python が自動で片付ける | 〔始末が起きる場面の1つ〕 |

---

## pathlib

### pathlib の用語

| 用語 | 造語案 | 意味 |
|---|---|---|
| Path | 経路 | パスを表す実体 |
| PurePath（純粋パス） | 計算経路 | 文字列上の計算だけをする経路 |
| Path（具象パス） | 実触経路 | ファイルシステムにも触れる経路 |
| parent | 上道 | 一つ上のパス |
| name | 名札 | 末尾の要素の名前 |
| stem | 幹名 | 名札から最後の拡張子を除いたもの |
| suffix | 尾辞 | 最後の拡張子 |
| suffixes | 尾辞列 | すべての拡張子 |
| iterdir | 直下列挙 | 直下を全部並べる |
| glob | 型探索 | 名前の型（`*.txt` など）に合うものを探す |
| rglob | 深型探索 | 下位のすべてを含めた型探索 |
| シンボリックリンク | 別名道 | 別の場所を指す、ファイルシステム上の道 |

### Path の基本

```mermaid
flowchart TD
    P["PurePath<br/>計算経路: 文字列上の計算だけ"] --> C["Path<br/>実触経路: ファイルシステムにも触る"]
    C --> W["WindowsPath<br/>Windows ではこれが作られる"]
    C --> X["PosixPath<br/>Linux / Mac ではこれ"]
    classDef gray fill:#2b2b29,stroke:#888780,color:#e6e4dc
    classDef purple fill:#2a2850,stroke:#7F77DD,color:#e0defa
    classDef teal fill:#143a31,stroke:#1D9E75,color:#d5f2e8
    class P gray
    class C purple
    class W,X teal
```

- 純粋パス（計算経路 `PurePath`）は **I/O をしない**。具象パス（実触経路 `Path`）は、それに加えてファイルシステムにアクセスするメソッドを持つ[^1]。（○）
- `Path(...)` は、実行環境に合うクラスを返す。普段は **`Path` だけ使えばよい**。（○）
- `/` は `os.path.join()` と同様に子パスを作る。（○）
- `.`（現在位置）は正規化されるが、`..` は**正規化されない**。`Path('dir/')` は `dir` になる。（○）

> [!warning] `/` の落とし穴
> **右辺が絶対パスなら、左辺は捨てられる。**（○）
> ```python
> Path('study') / 'data'    # study/data
> Path('study') / '/tmp'    # /tmp だけになる
> ```

### パスの分解

`study/data/grail.tar.gz` の場合:

| 属性（持値） | 造語案 | 値 | 意味 | 備考 |
|---|---|---|---|---|
| `parent` | 上道 | `study/data` | 上位のパス | ○ |
| `name` | 名札 | `grail.tar.gz` | 末尾の要素 | ○ |
| `stem` | 幹名 | `grail.tar` | `name` から**最後の**拡張子を除いたもの | ○ |
| `suffix` | 尾辞 | `.gz` | **最後の**拡張子だけ | ○ |
| `suffixes` | 尾辞列 | `['.tar', '.gz']` | すべての拡張子 | ○ |
| `parts` | 構成列 | `('study', 'data', 'grail.tar.gz')` | 構成要素のタプル | ○ |

> [!tip] 覚え方
> `suffix`（尾辞）は**単数＝最後の1つ**、`suffixes`（尾辞列）は**複数＝全部**。二重拡張子（`.tar.gz`）で差が出る。

- `Path('study') / 'data' / 'sample.txt'` で、`.name`=`sample.txt`、`.stem`=`sample`、`.suffix`=`.txt`、`.parent`=`study\data`。Windows では区切りが `\` で表示された。（◎）
- `parent`（上道）は文字列上の操作だけ。`foo/..` の `parent` は `foo`。**実在する**親が必要なら、先に `resolve()` を呼ぶ。（○）
- `a.tar.gz` での `.stem` と `.suffix` の実行結果。（△）

### 加工

元の経路は変えず、**新しい経路を返す**。

| やりたいこと | 作法（メソッド） | 例 | 注意 | 備考 |
|---|---|---|---|---|
| 名札を差し替える | `with_name('b.txt')` | `a/x.txt` → `a/b.txt` | 名札が無いパス（`c:/` など）は `ValueError` | ○ |
| 尾辞を差し替える | `with_suffix('.csv')` | `x.txt` → `x.csv` | `''` を渡すと尾辞を削除 | ○ |
| 複数を連結 | `joinpath('a', 'b')` | `/` と同じ働き | | ○ |
| 基準からの相対にする | `relative_to(基準)` | `/etc/passwd` と `/etc` → `passwd` | 基準が前置でなければ `ValueError`。文字列上の操作 | ○ |

### ファイルシステムに触る

> [!info] 実触経路（具象パス `Path`）だけが持つ作法（メソッド）

| 目的 | 作法（メソッド） | 注意 | 備考 |
|---|---|---|---|
| 存在確認 | `exists()` `is_file()` `is_dir()` | 3.14 から、`exists()` は `OSError` でも `False` を返す | ○ |
| フォルダー作成 | `mkdir(parents=False, exist_ok=False)` | `parents=True` で中間も作る | ○ |
| 読み書き | `read_text()` `write_text(data)` | `write_text` は**上書き**。`encoding='utf-8'` を明示すると安全 | ○ |
| ファイル削除 | `unlink(missing_ok=False)` | ディレクトリには使えない | ○ |
| 空フォルダー削除 | `rmdir()` | **空**のフォルダーだけ | ○ |
| 名前変更 | `rename(target)` | Windows は既存があると `FileExistsError` | ○ |
| 絶対パス化 | `resolve()` / `absolute()` | `..` を除去するのは `resolve()` だけ | ○ |

> [!warning] 間違えやすい点
> - `mkdir(exist_ok=True)` でも、**同名のファイル**があれば `FileExistsError`。（○）
> - `rename()` の相対パスは、経路のあるフォルダーではなく**カレントディレクトリ**基準で解釈される。（○）
> - Unix の `rename()` は既存ファイルを**黙って置き換える**（Windows はエラー）。（○）

### 一覧と検索

| 作法（メソッド） | 造語案 | 対象 | 順序 | 備考 |
|---|---|---|---|---|
| `iterdir()` | 直下列挙 | **直下の**ファイルとフォルダーすべて | 任意（`.` と `..` は含まない） | ○◎ |
| `glob('*.txt')` | 型探索 | 直下のうち、名前が型に合うもの | 決まっていない | ○◎ |
| `glob('**/*.txt')` | 型探索（再帰） | 自分と、**すべての下位**フォルダー | 決まっていない | ○◎ |
| `rglob('*.txt')` | 深型探索 | `glob('**/' + パターン)` と同じ | 決まっていない | ○ |

- `**` は**0個以上**のフォルダーにマッチする。だから、直下の `a.txt` も `sub/d.txt` も見つかる。（○）
- 並び順は保証されない。必要なら `sorted()` を使う。（○）
- ドット始まりの名前（隠しファイル）を特別扱いしない。（○）
- 大文字小文字の区別は、既定ではプラットフォーム依存（Windows は区別しない）。（○）
- `**` は、既定では別名道（シンボリックリンク）をたどらない。（○）

> [!success]- 実行で確認したこと（クリックで開く）◎
> 一時フォルダーに `a.txt`、`b.txt`、`c.csv`、`sub/d.txt` を作った結果。
> - `iterdir()` → `['a.txt', 'b.txt', 'c.csv', 'sub']`（フォルダー `sub` も入る）
> - `glob('*.txt')` → `['a.txt', 'b.txt']`
> - `glob('**/*.txt')` → `['a.txt', 'b.txt', 'd.txt']`（`sub` の中まで）
>
> 並び順は公式では保証されないので、**この並びを当てにしない**。

- `glob('*')` にフォルダーが含まれるか。（△）
- `A.TXT` に `*.txt` が合うか（Windows の既定）。（△）
- 隠しファイル（ドット始まり）の扱い。（△）

---

## tempfile

### tempfile の用語

| 用語 | 造語案 | 意味 |
|---|---|---|
| TemporaryDirectory | 仮部屋 | 使い捨てのフォルダー |
| cleanup | 始末 | 仮部屋を削除すること |
| mkdtemp | 手動仮部屋 | 手動で後始末する低水準の関数 |

### TemporaryDirectory の仕組み

> [!abstract] 役割
> 仮部屋（`TemporaryDirectory`）は、`mkdtemp()` と同じルールで**安全に一時フォルダーを作る**クラス[^2]。始末役（コンテキストマネージャ）として使うと、終了時にフォルダーと中身を削除する。（○）

```mermaid
flowchart LR
    A["with に入る<br/>仮部屋を作る"] --> B["ブロックの中<br/>d は文字列のパス"]
    B --> C["with を抜ける<br/>中身ごと自動で始末"]
    classDef teal fill:#143a31,stroke:#1D9E75,color:#d5f2e8
    classDef purple fill:#2a2850,stroke:#7F77DD,color:#e0defa
    classDef coral fill:#40241b,stroke:#D85A30,color:#f8dcd2
    class A teal
    class B purple
    class C coral
```

> [!warning] `as` で受け取るのは**文字列**（○）
> ```python
> with TemporaryDirectory() as d:
>     type(d)        # str（TemporaryDirectory オブジェクトではない）
>     Path(d)        # pathlib を使うなら、これで包む
> ```
> 実体のまま受け取った場合は、`.name`（名札）でパスが取れる。

### 引数

| 引数 | 既定値 | 働き | 備考 |
|---|---|---|---|
| `suffix` / `prefix` | `None` | フォルダー名の末尾 / 先頭 | ○ |
| `dir` | `None` | 作る場所の親（`None` なら一時フォルダーの標準の場所） | ○ |
| `ignore_cleanup_errors` | `False` | `True` なら、始末中のエラーを無視して消せるものを消す（3.10〜） | ○ |
| `delete` | `True` | `False` なら、`with` を抜けても**始末しない**。キーワード専用（3.12〜） | ○ |

### 始末が起きる4つの場面

`delete=True` のとき。（○）

```mermaid
flowchart LR
    A["cleanup() を呼ぶ"] --> X(["フォルダーと中身を始末"])
    B["with を出る"] --> X
    C["塵回収<br/>ガベージコレクション"] --> X
    D["インタープリタの終了"] --> X
    classDef gray fill:#2b2b29,stroke:#888780,color:#e6e4dc
    classDef coral fill:#40241b,stroke:#D85A30,color:#f8dcd2
    class A,B,C,D gray
    class X coral
```

### 安全性と注意

- 名前に**ランダムな文字列**が入る。作成したユーザーだけが読み書きできる権限で作られる。（○）
- `cleanup()` で、`ignore_cleanup_errors=False`（既定）なら、始末中のエラーが送出される。Windows で**開いたままのファイル**があると `PermissionError` になる、というのが公式の例。（○）
- 始末の最中にフォルダーの木が書き換えられると、安全性は保証されない。（○）
- 仲間: `TemporaryFile` `NamedTemporaryFile` `SpooledTemporaryFile`（一時**ファイル**）、`mkdtemp()`（手動で後始末する低水準）。`mktemp()` は非推奨。（○）
- コマンド版と `.py` ファイル版の両方で、`with` を抜けたあとに仮部屋が存在しない（`exists()` が `False`）ことを確認。（◎）
- `delete=False` の動き。（△）
- `ignore_cleanup_errors` の効果。（△）
- `with` の中で例外が起きたときの扱い（公式ページに詳しい記載なし）。（△）

---

## 2つの組み合わせ

pathlib の経路と、tempfile の仮部屋を組み合わせる形。

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory(prefix='work_') as d:   # d は文字列のパス
    root = Path(d)                               # Path で包むと pathlib の作法が使える
    (root / 'a.txt').write_text('こんにちは', encoding='utf-8')
    print(sorted(p.name for p in root.iterdir()))
# ここを抜けると root 以下は消えている
```

（○ 各部品は公式の記述。この形そのものの実行は ◎ コマンド版と `.py` 版で確認）

---

## 備考

> [!info] 印の見方
> ○ = 公式ドキュメントで確認　／　◎ = 実際に実行して確認（2026-12-02、訓練施設 の PC）　／　△ = まだ確認していない
> 各項目の**末尾**に付けている。表では、右端の「備考」列に入れている。

[^1]: Python 公式ドキュメント（日本語版 3.15）pathlib https://docs.python.org/ja/3.15/library/pathlib.html
[^2]: Python 公式ドキュメント（日本語版 3.15）tempfile https://docs.python.org/ja/3.15/library/tempfile.html
