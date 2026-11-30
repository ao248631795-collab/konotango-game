# この単語って？

文字カードで単語を作り、それが**本物の言葉**か**でっち上げた偽物**かを見抜き合う、ブラフ系の言葉遊びゲームです。
このリポジトリは、1台のPCをみんなで囲んで遊ぶための**テスト版アプリ**です（オフラインで動きます）。
山札・タイマー・投票・得点計算・辞書の判定をアプリが担当し、説明と質問は口頭で行います。

## 遊び方の流れ

1. **引く**：親は山札から1枚ずつ引き、好きなところで止める（★ワイルドカード込みで最低3枚）
2. **並べる**：手札を全部使って単語を作り、「本物／偽物」をこっそり宣言する
3. **説明**：親が単語の意味を説明する（偽物ならでっち上げる）
4. **質問**：親以外が1人1回ずつ質問する
5. **投票**：親以外が「辞書にある／ない」を投票する
6. **公開**：宣言を公開し、辞書で判定して得点を計算する

詳しいルールと得点は、アプリの「ルール」ボタンから確認できます。

## 起動方法

### ブラウザで今すぐ遊ぶ
次の URL を開くだけで遊べます（GitHub Pages で公開しています）。

https://ao248631795-collab.github.io/konotango-game/

最初に開いたときに辞書データ（約11MB）を読み込むため、少し時間がかかることがあります。

### ダウンロードして遊ぶ（いちばん簡単な方法）
`index.html` をブラウザで開きます。

### おすすめの方法（ローカルサーバー）
ブラウザによっては、ファイルを直接開くと辞書データ（`dict.js`）が読み込めないことがあります。
その場合は、このフォルダで次のコマンドを実行し、`http://localhost:8765` を開いてください。

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

`--bind 127.0.0.1` を付けると、同じネットワークのほかの端末からは見えなくなります。

## ファイル構成

| ファイル | 内容 |
|---|---|
| `index.html` | ゲーム本体（HTML・CSS・JavaScript を1ファイルにまとめたもの） |
| `dict.js` | 判定用の辞書データ（約22万語）。`tools/make_dict.py` で生成 |
| `tools/make_dict.py` | JMdict と日本語版ウィクショナリーから `dict.js` を作り直すスクリプト |

### 辞書データの作り直し方

1. [JMdict](https://www.edrdg.org/jmdict/j_jmdict.html) の `JMdict_e.gz` を入手して解凍する
2. [kaikki.org](https://kaikki.org/) から日本語版ウィクショナリーの抽出データ `ja-extract.jsonl.gz` を入手する（解凍不要）
3. 次のコマンドを実行する

```bash
python3 -I tools/make_dict.py JMdict_e dict.js ja-extract.jsonl.gz
```

## 安全面について

- インターネットとの通信は一切行いません。ゲームの状態はブラウザの中（localStorage）にだけ保存されます。
- ページには CSP（Content-Security-Policy）を設定し、外部との通信や外部スクリプトの読み込みを禁止しています。
- プレイヤー名などの入力は、すべて文字として表示します（HTML として実行されません）。
- 1台を囲んで遊ぶテスト版のため、ブラウザの開発者ツールを使えば親の宣言を覗くことができます。

## ライセンス

このリポジトリは、**コード**と**辞書データ**でライセンスが異なります。

| 対象 | ライセンス |
|---|---|
| コード（`index.html`、`tools/make_dict.py`） | [MIT License](LICENSE) |
| 辞書データ（`dict.js`） | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)（詳しくは [DATA_LICENSE.md](DATA_LICENSE.md)） |

`dict.js` は次のデータをもとに加工・生成したものです。

- **JMdict** © Electronic Dictionary Research and Development Group（[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）
  https://www.edrdg.org/jmdict/j_jmdict.html
- **日本語版ウィクショナリー**（Wiktionary contributors、CC BY-SA）
  [wiktextract](https://github.com/tatuylonen/wiktextract) / [kaikki.org](https://kaikki.org/) による抽出データを使用
  https://ja.wiktionary.org/

また、`index.html` の山札プリセット「見出し語の頻度」は、JMdict のよく使う語の読みから文字の出現数を集計したものです。
