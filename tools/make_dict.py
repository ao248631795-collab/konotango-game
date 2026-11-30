"""
JMdict と日本語版ウィクショナリーから、アプリの判定用辞書 dict.js を作るスクリプト。

使い方:
    python3 -I tools/make_dict.py JMdictのファイル dict.js [ウィクショナリーのファイル]

入手先:
    JMdict          … https://www.edrdg.org/jmdict/j_jmdict.html（JMdict_e.gz を解凍したもの）
                      ライセンス: CC BY-SA 4.0（© EDRDG）
    ウィクショナリー … https://kaikki.org/dictionary/downloads/ja/ja-extract.jsonl.gz（解凍しなくてよい）
                      日本語版ウィクショナリーを wiktextract で抽出したもの。ライセンス: CC BY-SA
    ウィクショナリーを省くと JMdict だけで作る（固有名詞・古語・方言・俗語が少なくなる）。

dict.js の中身:
    const DICT = { "ぶたにく": "豚肉", "おだのぶなが": "織田信長#p", "めっちゃ": "滅茶#s", … };
    const ADJ_I = { "いやしい": "卑しい", … };   … 形容詞（〜い）だけの一覧。「形容詞＋さ」の判定用
    const ADJ_NA = { "しずか": "静か", … };      … 形容動詞（〜だ）の語幹の一覧。「形容動詞＋さ」の判定用
    const COMMON_WORDS = "あい|あう|…";           … よく使う語の読み。振り返りの「作れた単語」で選ばれやすくする
    ・キー … ひらがなの読み（カタカナ語もひらがなに直す。伸ばし棒「ー」はそのまま）
    ・値   … その読みの表記を「|」で区切ったもの。
             漢字表記のない語は、元の書き方（カタカナなど）に意味を（ ）で添えて載せる。
    ・表記の後ろの「#」は語の種類。アプリの設定でオン／オフできる。印がなければ普通の語。
             p … 固有名詞（人名・地名など）   a … 古語   d … 方言   s … 俗語
             複数つくこともある（例：「#ds」は方言で俗語）。

入れない語:
    ・JMdict の「言い回し」（品詞が exp だけ、または exp＋動詞で、ことわざ・慣用句・四字熟語の印がないもの）
      例：「いい年をして」「お風呂に入る」「お願いします」。広辞苑などの見出し語にならない種類のため。
      ことわざ・慣用句・四字熟語（「猿も木から落ちる」「一石二鳥」）は残す。
"""
import gzip, json, re, sys

src, out = sys.argv[1], sys.argv[2]
wikt = sys.argv[3] if len(sys.argv) > 3 else None
MAX_FORMS = 6     # 1つの読みに載せる表記の最大数
MAX_GLOSS = 20    # 添える意味の最大文字数

kata2hira = lambda s: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
# ひらがなと伸ばし棒「ー」だけの読みを使う（「ー」は母音のカードで作れる。先頭の「ー」は除く）
HIRA_ONLY = re.compile(r'^[ぁ-ゔ][ぁ-ゔー]*$')
KANA_WORD = re.compile(r'^[ぁ-ゔァ-ヶー]+$')

# dic[読み][表記] = [順位, 種類の集合, 添える意味]。順位 0=よく使う語 1=JMdictのその他 2=ウィクショナリーだけ
# 添える意味は、漢字表記のない語（「ケーキ（cake）」など）にだけつける。同じ表記には最初の1つだけ。
dic = {}
common_readings = set()   # よく使う語（JMdict の頻度の印つき）の読み。「作れた単語」で選ばれやすくする
def add(reading, form, rank, kinds, gloss='', src='jm'):
    if not HIRA_ONLY.match(reading):
        return
    if rank == 0:
        common_readings.add(reading)
    forms = dic.setdefault(reading, {})
    if form in forms:
        e = forms[form]
        # 同じ辞書の中で同じ表記が別の語として載っていたら、印は共通する分だけ残す（どこかで普通の語なら普通の語）。
        # 別の辞書どうしなら、どちらかの印をすべて残す（片方の辞書にしか方言などの印がないことが多いため）
        e[1] = (e[1] | kinds) if src not in e[3] else (e[1] & kinds)
        e[0] = min(e[0], rank)
        e[3].add(src)
        e[2] = e[2] or gloss
    else:
        forms[form] = [rank, set(kinds), gloss, {src}]

# 形容詞（〜い）の一覧。adj[読み] = [表記, 種類の集合]。「卑しい→卑しさ」の判定に使う
adj = {}
# 形容動詞（〜だ）の語幹の一覧。adj_na[読み] = [表記, 種類の集合]。「静か→静かさ」の判定に使う
adj_na = {}
def add_adj_na(reading, form, kinds):
    if not HIRA_ONLY.match(reading) or len(reading) < 2:
        return              # 1文字の語幹は取り違えやすいので除く
    if reading in adj_na:
        adj_na[reading][1] &= kinds
    else:
        adj_na[reading] = [form, set(kinds)]

def add_adj(reading, form, kinds):
    if not HIRA_ONLY.match(reading) or not reading.endswith('い') or reading in ('いい', 'よい'):
        return              # 「いい」は「よさ」になるので除く（「良さ」は見出し語にある）
    if reading in adj:
        adj[reading][1] &= kinds          # どこかで普通の語なら普通の語
    else:
        adj[reading] = [form, set(kinds)]

def sense_kinds(per_sense):
    """語義ごとの種類から、その語の種類を決める（全部の語義に共通する種類だけ残す）"""
    per_sense = [set(k) for k in per_sense] or [set()]
    return set.intersection(*per_sense)

# ---------- JMdict ----------
JM_ARCH = {'arch', 'obs'}
JM_SLANG = {'sl', 'net-sl', 'vulg'}
dropped = 0
text = open(src, encoding='utf-8').read()
for entry in re.finditer(r'<entry>(.*?)</entry>', text, re.S):
    body = entry.group(1)
    pos = set(re.findall(r'<pos>&([^;]+);</pos>', body))
    idiom = re.search(r'&(id|proverb|yoji);', body)
    if 'exp' in pos and not idiom and all(p == 'exp' or p.startswith('v') for p in pos):
        dropped += 1          # 言い回しは入れない
        continue
    per_sense = []
    for s in re.findall(r'<sense>(.*?)</sense>', body, re.S):
        misc = set(re.findall(r'<misc>&([^;]+);</misc>', s))
        k = set()
        if misc & JM_ARCH:  k.add('a')
        if misc & JM_SLANG: k.add('s')
        if '<dial>' in s:   k.add('d')
        per_sense.append(k)
    kinds = sense_kinds(per_sense)
    kebs = re.findall(r'<keb>(.*?)</keb>', body)
    gloss = re.search(r'<gloss>(.*?)</gloss>', body)
    gloss = gloss.group(1)[:MAX_GLOSS] if gloss else '?'
    for r in re.finditer(r'<r_ele>(.*?)</r_ele>', body, re.S):
        reb = re.search(r'<reb>(.*?)</reb>', r.group(1)).group(1)
        # 表記：漢字があれば漢字。なければ元の書き方（カタカナ語ならカタカナ）＋英語の意味
        common = '<re_pri>' in r.group(1) or '<ke_pri>' in body  # よく使う語の印
        if kebs: add(kata2hira(reb), kebs[0], 0 if common else 1, kinds)
        else:    add(kata2hira(reb), reb, 0 if common else 1, kinds, gloss)
        if 'adj-i' in pos and 'exp' not in pos:   # 言い回し（「悪いことは言わない」など）は除く
            add_adj(kata2hira(reb), kebs[0] if kebs else reb, kinds)
        if 'adj-na' in pos and 'exp' not in pos:
            add_adj_na(kata2hira(reb), kebs[0] if kebs else reb, kinds)
jm_words = len(dic)

# ---------- 日本語版ウィクショナリー ----------
W_SKIP_POS = {'character', 'suffix', 'prefix', 'affix', 'symbol', 'counter'}
W_ARCH, W_SLANG = {'archaic', 'obsolete'}, {'slang', 'Internet', 'vulgar'}
def w_sense_kinds(s):
    tags = set(s.get('tags') or [])
    cats = ' '.join(s.get('categories') or [])
    k = set()
    if tags & W_ARCH or '古語' in cats or '廃語' in cats: k.add('a')
    if tags & W_SLANG or '俗語' in cats or 'スラング' in cats: k.add('s')
    if 'dialectal' in tags or '方言' in cats: k.add('d')
    return k

w_added = 0
if wikt:
    for line in gzip.open(wikt, 'rt', encoding='utf-8'):
        d = json.loads(line)
        if d.get('lang_code') not in ('ja', 'ojp') or 'word' not in d or d.get('pos') in W_SKIP_POS:
            continue
        word, cats = d['word'], ' '.join(d.get('categories') or [])
        senses = d.get('senses') or []
        kinds = sense_kinds(w_sense_kinds(s) for s in senses)
        # 方言・俗語の印は、語全体のカテゴリについていることもある
        if '方言' in cats: kinds.add('d')
        if '俗語' in cats or 'スラング' in cats: kinds.add('s')
        if d['lang_code'] == 'ojp' or '古語' in cats: kinds.add('a')       # 古典日本語の語は古語
        if d.get('pos') == 'name' or re.search(r'固有名詞|人名|地名', cats): kinds.add('p')
        forms = d.get('forms') or []
        readings = [f['form'] for f in forms if 'transliteration' in (f.get('tags') or [])]
        if KANA_WORD.match(word):
            readings.append(word)
            kanji = [f['form'] for f in forms if 'kanji' in (f.get('tags') or [])]
            gloss = next((g for s in senses for g in (s.get('glosses') or [])), '')
            form, gloss = (kanji[0], '') if kanji else (word, gloss[:MAX_GLOSS])
        else:
            form, gloss = word, ''
        for r in dict.fromkeys(kata2hira(x) for x in readings):
            before = len(dic)
            add(r, form, 2, kinds, gloss, 'wikt')
            w_added += len(dic) - before
            if d.get('pos') == 'adj' and d['lang_code'] == 'ja':
                add_adj(r, form, kinds)
            if d.get('pos') == 'adj_noun' and d['lang_code'] == 'ja':
                add_adj_na(r, form, kinds)

# よく使う語の表記を先に並べ、多すぎる分は切り捨てる。種類の印を「#」で後ろにつける
def fmt(form, kinds, gloss):
    return form + (f'（{gloss}）' if gloss else '') + ('#' + ''.join(sorted(kinds)) if kinds else '')
data = {k: '|'.join(fmt(f, kd, g) for f, (_, kd, g, _s) in sorted(v.items(), key=lambda x: x[1][0])[:MAX_FORMS])
        for k, v in sorted(dic.items())}
with open(out, 'w', encoding='utf-8') as f:
    f.write('// 判定用の辞書データ（tools/make_dict.py で自動生成。手で編集しない）\n')
    f.write('// 出典: JMdict © Electronic Dictionary Research and Development Group, CC BY-SA 4.0\n')
    f.write('//       https://www.edrdg.org/jmdict/j_jmdict.html\n')
    if wikt:
        f.write('//       ウィクショナリー日本語版（Wiktionary contributors, CC BY-SA）を kaikki.org / wiktextract で抽出したもの\n')
        f.write('//       https://ja.wiktionary.org/  https://kaikki.org/\n')
    f.write('// 表記の後ろの「#」は語の種類：p=固有名詞 a=古語 d=方言 s=俗語\n')
    f.write('const DICT = ')
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
    # 形容詞の一覧：{ "いやしい": "卑しい", "えもい": "エモい#s", … }（印は DICT と同じ）
    f.write('// 形容詞（〜い）の一覧。「形容詞＋さ」（卑しい→卑しさ）の判定に使う\n')
    f.write('const ADJ_I = ')
    json.dump({k: fmt(f_, kd, '') for k, (f_, kd) in sorted(adj.items())}, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
    f.write('// 形容動詞（〜だ）の語幹の一覧。「形容動詞＋さ」（静か→静かさ）の判定に使う\n')
    f.write('const ADJ_NA = ')
    json.dump({k: fmt(f_, kd, '') for k, (f_, kd) in sorted(adj_na.items())}, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
    f.write('// よく使う語の読み（「|」区切り）。振り返りの「作れた単語」で選ばれやすくする\n')
    f.write('const COMMON_WORDS = ')
    json.dump('|'.join(sorted(common_readings)), f, ensure_ascii=False)
    f.write(';\n')
print(f'よく使う語: {len(common_readings)}')
print(f'形容詞: {len(adj)}  形容動詞: {len(adj_na)}')
print(f'言い回しとして除いた JMdict の語: {dropped}')
print(f'JMdict の読み: {jm_words}  ウィクショナリーで増えた読み: {w_added}')
print(f'合計 {len(data)} 語を {out} に書き出しました')
