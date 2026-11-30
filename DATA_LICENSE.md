# 辞書データ（dict.js）のライセンス

`dict.js` は、以下のデータを加工して生成した派生データです。
元データのライセンス（CC BY-SA）の条件に従い、`dict.js` も
**クリエイティブ・コモンズ 表示 - 継承 4.0 国際（CC BY-SA 4.0）** で提供します。

ライセンス全文：https://creativecommons.org/licenses/by-sa/4.0/legalcode.ja

## 元データ

### JMdict
- 著作権者：© Electronic Dictionary Research and Development Group（EDRDG）
- ライセンス：CC BY-SA 4.0
- 入手先：https://www.edrdg.org/jmdict/j_jmdict.html
- 利用条件：https://www.edrdg.org/edrdg/licence.html

### 日本語版ウィクショナリー
- 著作者：Wiktionary contributors
- ライセンス：CC BY-SA（ウィクショナリーの利用規約に従う）
- 入手先：https://ja.wiktionary.org/
- 抽出：wiktextract（https://github.com/tatuylonen/wiktextract）により kaikki.org（https://kaikki.org/）が抽出したデータを使用

## 加工の内容

`tools/make_dict.py` で、次の加工を行っています。

- 読み（ひらがな）から表記を引ける形に変換
- 「いい年をして」のような言い回しを除外
- 固有名詞・古語・方言・俗語の印（`#p` `#a` `#d` `#s`）を付与
- 形容詞・形容動詞の一覧と、よく使う語の一覧を追加
- 1つの読みに載せる表記を最大6件に制限し、漢字表記のない語には短い意味を添付

`dict.js` を再配布・改変する場合は、上記の出典表示と CC BY-SA 4.0 の条件（表示・継承）を守ってください。
