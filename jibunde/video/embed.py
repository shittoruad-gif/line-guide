# 手引きのページ（../index.html）に動画を埋め込み、各章に「この章を動画で見る」を付ける。何度実行しても同じ結果。
# 使い方： python3 embed.py <YouTubeの動画ID>   （build.py が書いた chapters.json の時刻を使う）
# 動画を作り直してアップロードし直したら、新しいIDでもう一度実行する。最後に ../nowrap.py も実行する。
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PAGE = os.path.join(HERE, '..', 'index.html')
vid = sys.argv[1]
assert re.fullmatch(r'[A-Za-z0-9_-]{11}', vid), '動画IDは11文字'
ch = json.load(open(os.path.join(HERE, 'chapters.json')))['chapters']
s = open(PAGE).read()

def ts(x): x = int(x); return f'{x // 60}:{x % 60:02d}'
def put(start, end, block, anchor, before=True):
    global s
    s = re.sub(re.escape(start) + r'.*?' + re.escape(end) + r'\n?', '', s, flags=re.S)
    i = s.index(anchor); blk = start + block + end + '\n'
    s = s[:i] + blk + s[i:] if before else s[:i + len(anchor)] + '\n' + blk + s[i + len(anchor):]

css = '''
.video { margin:28px 0 8px; } .video .ttl { display:block; font-family:var(--f-display); font-weight:900; font-size:1.15rem; margin-bottom:8px; }
.video .frame { position:relative; width:100%; aspect-ratio:16/9; border-radius:12px; overflow:hidden; background:#000; }
.video iframe { position:absolute; inset:0; width:100%; height:100%; border:0; }
.video p { margin:8px 0 0; font-size:.95rem; color:var(--muted); }
.video .back { display:none; margin-top:10px; font:inherit; font-weight:700; padding:10px 16px; border-radius:10px; border:2px solid var(--accent); background:#fff; color:var(--accent); cursor:pointer; }
.vlink { margin:-4px 0 16px; } .vlink a { display:inline-block; font-weight:700; color:var(--accent); text-decoration:none; border:2px solid var(--accent); border-radius:999px; padding:6px 14px; background:#fff; }
'''
put('/* video:start */', '/* video:end */', css, '</style>')

src = f'https://www.youtube-nocookie.com/embed/{vid}?rel=0'
block = f'''
<section class="video" id="video" aria-label="動画">
<span class="ttl">動画で見る（約{round(json.load(open(os.path.join(HERE, 'chapters.json')))['total'] / 60)}分）</span>
<div class="frame"><iframe id="vplayer" src="{src}" title="公式LINE 自分で直す・使いこなす手引き（動画）" loading="lazy" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>
<p>各章の「この章を動画で見る」を押すと、その場面から始まります。</p>
<button type="button" class="back" id="vback">読んでいた章に戻る</button>
</section>
'''
put('<!-- video:start -->', '<!-- video:end -->', block, '<main>')

s = re.sub(r'<p class="vlink">.*?</p>\n', '', s)
for c in ch:
    m = re.search(rf'<h2 id="s{c["no"]}".*?</h2>\n', s, flags=re.S)
    t = int(c['start'])
    link = f'<p class="vlink"><a href="https://www.youtube.com/watch?v={vid}&amp;t={t}s" data-t="{t}" data-s="s{c["no"]}">▶ この章を動画で見る（{ts(t)}から）</a></p>\n'
    s = s[:m.end()] + link + s[m.end():]

js = f'''
<script>
(function () {{
  var p = document.getElementById('vplayer'), back = document.getElementById('vback'), from = null;
  document.querySelectorAll('.vlink a').forEach(function (a) {{
    a.addEventListener('click', function (e) {{
      e.preventDefault(); from = a.dataset.s;
      p.src = '{src}&start=' + a.dataset.t + '&autoplay=1';
      back.style.display = 'inline-block';
      document.getElementById('video').scrollIntoView({{ behavior: 'smooth', block: 'start' }});
    }});
  }});
  back.addEventListener('click', function () {{ if (from) document.getElementById(from).scrollIntoView(); }});
}})();
</script>
'''
put('<!-- vjs:start -->', '<!-- vjs:end -->', js, '</body>')
open(PAGE, 'w').write(s)
print('埋め込みました:', vid, len(ch), '章')
