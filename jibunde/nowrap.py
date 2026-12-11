# 見出し（h2・h3・手順の太字・Q）で、カタカナ・英数字の続きと、最後の4文字を改行させない。何度実行しても同じ結果。
import re, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(p).read()
s = re.sub(r'<span class="tx">(.*?)</span></h2>', r'\1</h2>', s)
s = re.sub(r'<span class="nw">(.*?)</span>', r'\1', s)  # 前回の分を外す
KATA = re.compile(r'([ァ-ヶー・A-Za-z0-9０-９…]{2,})')
def fix_text(t):
    return KATA.sub(r'<span class="nw">\1</span>', t)
def fix_inner(inner):
    parts = re.split(r'(<[^>]+>)', inner); out = []; depth_key = 0
    for x in parts:
        if x.startswith('<'):
            if x.startswith('<span class="key"'): depth_key += 1
            elif x == '</span>' and depth_key: depth_key -= 1
            out.append(x)
        else: out.append(x if depth_key else fix_text(x))
    r = ''.join(out)
    # 最後の4文字（タグを含まない場合だけ）をまとめる
    m = re.search(r'([^<>\s]{2,4})$', r)
    if m and 'nw' not in r[-40:]: r = r[:m.start()] + f'<span class="nw">{m.group(1)}</span>'
    return r
def sub(pat):
    global s
    s = re.sub(pat, lambda m: m.group(1) + fix_inner(m.group(2)) + m.group(3), s, flags=re.S)
sub(r'(<h2[^>]*><span class="no">\d+</span>)(.*?)(</h2>)')
s = re.sub(r'(<h2[^>]*><span class="no">\d+</span>)(.*?)(</h2>)', r'\1<span class="tx">\2</span>\3', s)
sub(r'(<h3>)(.*?)(</h3>)')
sub(r'(<span class="h">)(.*?)(</span></li>|</span>\n|</span><p>|</span>\s*<figure>)')
sub(r'(<span class="q">)(.*?)(</span>)')
if '.nw {' not in s: s = s.replace('</style>', '.nw { white-space:nowrap; }\n</style>', 1)
open(p, 'w').write(s); print('nw', s.count('class="nw"'))
