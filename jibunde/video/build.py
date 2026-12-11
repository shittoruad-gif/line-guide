# 手引きの動画を作る：script.py の原稿 → VOICEVOX で読み上げ → 画面（PNG）→ ffmpeg で mp4。
# 使い方： VOICEVOX を起動してから  python3 build.py
# 出るもの： out/jibunde.mp4（動画）、out/description.txt（説明欄・チャプター）、chapters.json（ページのリンク用）、work/kana.txt（読みの確認用）
# 音声・画面は work/ に貯めておき、原稿が変わった行だけ作り直す。work/ と out/ はコミットしない。
import hashlib, io, json, os, re, subprocess, sys, urllib.parse, urllib.request, wave
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', '..', 'img', 'jibunde')
WORK = os.path.join(HERE, 'work'); OUT = os.path.join(HERE, 'out')
VV = os.environ.get('VOICEVOX_URL', 'http://127.0.0.1:50021')
SPEAKER = 14            # 冥鳴ひまり（ノーマル）。クレジット「VOICEVOX:冥鳴ひまり」。商用可（クレジット必須）
VOICE_NAME = '冥鳴ひまり'
SPEED = 0.92            # ゆっくりめ
GAP, CH_GAP, FPS = 0.45, 1.0, 30
FRAME_VER = 5          # 画面の描き方を変えたら1つ上げる（作り置きの画面を使わないため）
W, H = 1920, 1080
FONT_B = '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
FONT_R = '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc'
GREEN, DARK, YEL, RED = (6, 120, 70), (34, 34, 34), (255, 214, 0), (220, 38, 38)
PAGE_URL = 'https://shittoruad-gif.github.io/line-guide/jibunde/'

sys.path.insert(0, HERE)
from script import CHAPTERS, TITLE

def font(p, s): return ImageFont.truetype(p, s)
def h(*a): return hashlib.sha1(json.dumps(a, ensure_ascii=False).encode()).hexdigest()[:16]
def split(t):  # {表記|よみ} → (字幕, 読み)
    return re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', t), re.sub(r'\{[^|}]*\|([^}]*)\}', r'\1', t)

# ---------- 読み上げ ----------
def post(path, body=None, **q):
    url = f'{VV}{path}?{urllib.parse.urlencode(q)}'
    req = urllib.request.Request(url, data=body, method='POST', headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r: return r.read()

def tts(read):
    f = os.path.join(WORK, 'voice', h(read, SPEAKER, SPEED) + '.wav')
    k = f[:-4] + '.kana'
    if not os.path.exists(f):
        q = json.loads(post('/audio_query', text=read, speaker=SPEAKER))
        q.update(speedScale=SPEED, prePhonemeLength=0.15, postPhonemeLength=0.15, outputSamplingRate=48000, outputStereo=False)
        open(f, 'wb').write(post('/synthesis', json.dumps(q).encode(), speaker=SPEAKER))
        open(k, 'w').write(q.get('kana', ''))
    with wave.open(f) as w: d = w.getnframes() / w.getframerate()
    return f, d, open(k).read() if os.path.exists(k) else ''

# ---------- 赤枠を探す ----------
_boxes = {}
def red_boxes(name):
    if name in _boxes: return _boxes[name]
    im = Image.open(os.path.join(IMG, name)).convert('RGB'); px = im.load(); w, hh = im.size
    pts = {(x, y) for y in range(hh) for x in range(w) if (lambda c: c[0] > 170 and c[1] < 90 and c[2] < 90)(px[x, y])}
    out = []
    while pts:
        st = [pts.pop()]; xs, ys, n = [st[0][0]], [st[0][1]], 1
        while st:
            cx, cy = st.pop()
            for dx in range(-4, 5):
                for dy in range(-4, 5):
                    p = (cx + dx, cy + dy)
                    if p in pts: pts.remove(p); st.append(p); xs.append(p[0]); ys.append(p[1]); n += 1
        b = (min(xs), min(ys), max(xs), max(ys)); bw, bh = b[2] - b[0], b[3] - b[1]
        if bw > 15 and bh > 15 and n < 0.5 * bw * bh: out.append(b)   # 塗りつぶしの丸（色の見本など）は外す
    _boxes[name] = sorted(out, key=lambda b: (b[1], b[0])); return _boxes[name]

# ---------- 画面を描く ----------
def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=f) > maxw and cur:
            if ch in '、。」）！？・ー':   # 行頭に来てはいけない字は前の行へ
                cur += ch; lines.append(cur); cur = ''; continue
            lines.append(cur); cur = ch
        else: cur += ch
    if cur: lines.append(cur)
    return lines

def base(no, title):
    im = Image.new('RGB', (W, H), (243, 246, 244)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 110), fill=GREEN)
    if no:
        d.rounded_rectangle((40, 22, 170, 88), 14, fill='white')
        d.text((105, 55), f'{no}章', font=font(FONT_B, 44), fill=GREEN, anchor='mm')
    d.text((200 if no else 40, 55), title, font=font(FONT_B, 50), fill='white', anchor='lm')
    return im, d

def subtitle(im, d, text):
    d.rectangle((0, 830, W, H), fill='white'); d.line((0, 830, W, 830), fill=(210, 215, 212), width=3)
    for size in (70, 62, 54):
        f = font(FONT_B, size); ls = wrap(d, text, f, W - 160)
        if len(ls) <= 2: break
    lh = size * 1.35; y0 = 830 + (250 - lh * len(ls)) / 2 + lh / 2
    for i, l in enumerate(ls): d.text((W / 2, y0 + i * lh), l, font=f, fill=DARK, anchor='mm')

AREA = (60, 140, W - 60, 805)   # 写真を置く所

def crop_for(img, box, t=1.0):
    """赤枠が大きく見える切り取り範囲。t=0 は全体、t=1 は寄り。"""
    iw, ih = img.size; aw, ah = AREA[2] - AREA[0], AREA[3] - AREA[1]; asp = aw / ah
    full = (0, 0, iw, ih)
    if box is None: return full
    bw, bh = box[2] - box[0], box[3] - box[1]
    cw, ch = min(max(bw * 2.2, 220), iw), min(max(bh * 3.5, 130), ih)   # 赤枠のまわりを少し含める
    if cw / ch < asp: cw = min(ch * asp, iw, max(cw, bw * 3.2))         # 横長の画面に合わせて広げる（広げすぎない）
    else: ch = min(cw / asp, ih)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    x0 = min(max(cx - cw / 2, 0), iw - cw); y0 = min(max(cy - ch / 2, 0), ih - ch)
    tgt = (x0, y0, x0 + cw, y0 + ch)
    return tuple(a + (b - a) * t for a, b in zip(full, tgt))

def place(im, name, box, t):
    src = Image.open(os.path.join(IMG, name)).convert('RGB')
    c = crop_for(src, box, t); part = src.crop(tuple(int(round(v)) for v in c))
    aw, ah = AREA[2] - AREA[0], AREA[3] - AREA[1]
    s = min(aw / part.width, ah / part.height, 4.0)
    pw, ph = int(part.width * s), int(part.height * s)
    part = part.resize((pw, ph), Image.LANCZOS)
    x, y = AREA[0] + (aw - pw) // 2, AREA[1] + (ah - ph) // 2
    sh = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((0, 0, pw + 19, ph + 19), 16, fill=(0, 0, 0, 40))
    im.paste(sh, (x - 6, y - 2), sh); im.paste(part, (x, y))
    if box is not None and t > 0:
        # 赤枠の外を暗くして、黄色い印で囲む
        bx = [x + (box[0] - c[0]) * s, y + (box[1] - c[1]) * s, x + (box[2] - c[0]) * s, y + (box[3] - c[1]) * s]
        ov = Image.new('RGBA', (pw, ph), (0, 0, 0, int(90 * t)))
        ImageDraw.Draw(ov).rounded_rectangle((bx[0] - x - 10, bx[1] - y - 10, bx[2] - x + 10, bx[3] - y + 10), 14, fill=(0, 0, 0, 0))
        im.paste(Image.alpha_composite(im.crop((x, y, x + pw, y + ph)).convert('RGBA'), ov).convert('RGB'), (x, y))
        if t >= 1:
            ImageDraw.Draw(im).rounded_rectangle((bx[0] - 18, bx[1] - 18, bx[2] + 18, bx[3] + 18), 20, outline=YEL, width=9)

def card(im, d, title, items, hl):
    d.rounded_rectangle((120, 160, W - 120, 800), 28, fill='white', outline=(210, 215, 212), width=3)
    d.text((W / 2, 235), title, font=font(FONT_B, 62), fill=GREEN, anchor='mm')
    n = len(items); fs = 54 if n <= 3 else 46; lh = min(150, 470 / max(n, 1)); y = 330 + (470 - lh * n) / 2 + lh / 2
    for i, it in enumerate(items):
        f = font(FONT_B, fs)
        if hl == i: d.rounded_rectangle((200, y - lh / 2 + 10, W - 200, y + lh / 2 - 10), 18, fill=(255, 243, 176))
        d.text((W / 2, y), it, font=f, fill=DARK if hl in (None, i) else (115, 115, 115), anchor='mm')
        y += lh

def title_card(im, d, no, title, first):
    if no == 1 and first:
        d.text((W / 2, 380), TITLE, font=font(FONT_B, 76), fill=GREEN, anchor='mm')
        d.text((W / 2, 500), '動画で見る', font=font(FONT_R, 48), fill=DARK, anchor='mm')
        d.text((W / 2, 640), '画面は見本のアカウントです', font=font(FONT_R, 36), fill=(110, 110, 110), anchor='mm')
    else:
        d.text((W / 2, 400), f'{no}章', font=font(FONT_B, 96), fill=GREEN, anchor='mm')
        for size in (76, 68, 60):   # 1行に収まる大きさを選ぶ（「ど）」だけが次の行に残らないように）
            ls = wrap(d, title, font(FONT_B, size), W - 240)
            if len(ls) == 1: break
        for i, l in enumerate(ls): d.text((W / 2, 560 + i * size * 1.3), l, font=font(FONT_B, size), fill=DARK, anchor='mm')

def frame(spec):
    f = os.path.join(WORK, 'frames', h(spec, FRAME_VER) + '.png')
    if os.path.exists(f): return f
    im, d = base(spec.get('no'), spec.get('head', ''))
    k = spec['kind']
    if k == 'title': title_card(im, d, spec['no'], spec['head'], spec.get('first'))
    elif k == 'card': card(im, d, spec['title'], spec['items'], spec.get('hl'))
    else:
        bxs = red_boxes(spec['img']); z = spec.get('z')
        place(im, spec['img'], bxs[z] if z is not None and z < len(bxs) else None, spec.get('t', 1.0))
    subtitle(im, d, spec['sub'])
    im.save(f); return f

# ---------- 組み立て ----------
ZOOM_N = 36   # 全体から押す所へ寄っていくコマ数（約1.2秒）

def main():
    for p in ('voice', 'frames'): os.makedirs(os.path.join(WORK, p), exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    try: urllib.request.urlopen(VV + '/version', timeout=5)
    except Exception: sys.exit('VOICEVOX が起動していません（アプリを開いてから実行）')
    pieces, voices, chapters, kana, t = [], [], [], [], 0.0   # pieces: (画面, 秒)  voices: (開始秒, wav)
    def add_line(line, views, no):
        nonlocal t
        sub, read = split(line); wav, dur, kn = tts(read); kana.append(f'[{no}] {sub}\n    {kn}')
        voices.append((t, wav))
        frs = views(sub); fixed = sum(d for _, d in frs[:-1])
        last = max(dur + GAP - fixed, 0.8)
        frs[-1] = (frs[-1][0], last)
        pieces.extend(frs); t += fixed + last
    for ci, ch in enumerate(CHAPTERS):
        chapters.append(dict(no=ch['no'], title=ch['title'], start=round(t, 2)))
        no, head = ch['no'], ch['title']
        for li, line in enumerate(ch['intro']):
            add_line(line, lambda sub: [(frame(dict(kind='title', no=no, head=head, sub=sub, first=(ci == 0 and li < 3))), 0)], no)
        prev = None
        for sc in ch['scenes']:
            for li, line in enumerate(sc['lines']):
                hl = None
                if isinstance(line, tuple): line, hl = line
                if sc['kind'] == 'card':
                    v = lambda sub: [(frame(dict(kind='card', no=no, head=head, title=sc['title'], items=sc['items'], hl=hl, sub=sub)), 0)]
                else:
                    zoom = li == 0 and sc['z'] is not None and prev != (sc['img'], sc['z'])
                    def v(sub, zoom=zoom):
                        sp = lambda tt: frame(dict(kind='screen', no=no, head=head, img=sc['img'], z=sc['z'], t=tt, sub=sub))
                        out = []
                        if zoom:
                            out.append((sp(0), 0.6))
                            for k in range(1, ZOOM_N + 1):
                                x = k / ZOOM_N; out.append((sp(round(x * x * (3 - 2 * x), 3)), 1 / FPS))
                        out.append((sp(1.0), 0)); return out
                    prev = (sc['img'], sc['z'])
                add_line(line, v, no)
        pieces[-1] = (pieces[-1][0], pieces[-1][1] + CH_GAP); t += CH_GAP
    total = t

    # 音声：各行の開始時刻に置く
    rate = 48000; pcm = bytearray(int(round(total * rate)) * 2 + rate * 2)
    for st, wav in voices:
        with wave.open(wav) as w: data = w.readframes(w.getnframes())
        o = int(round(st * rate)) * 2; pcm[o:o + len(data)] = data
    aw = os.path.join(WORK, 'audio.wav')
    with wave.open(aw, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(pcm[:int(round(total * rate)) * 2]))
    lst = os.path.join(WORK, 'frames.txt')
    with open(lst, 'w') as f:
        for fr, dur in pieces: f.write(f"file '{fr}'\nduration {dur:.4f}\n")
        f.write(f"file '{pieces[-1][0]}'\n")
    mp4 = os.path.join(OUT, 'jibunde.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', aw,
                    '-vf', f'fps={FPS},format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-tune', 'stillimage', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{total:.3f}', mp4], check=True)

    # アップロード用の小さい版（ブラウザから送れる10MB未満）。止まった画面が多いので、この設定でも字はくっきり残る
    small = os.path.join(OUT, 'jibunde_upload.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', aw,
                    '-vf', 'fps=10,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'stillimage', '-crf', '35', '-g', '900', '-bf', '4',
                    '-c:a', 'aac_at', '-profile:a', '4', '-b:a', '28k', '-ac', '1', '-movflags', '+faststart', '-t', f'{total:.3f}', small], check=True)
    print('アップロード用:', small, round(os.path.getsize(small) / 1e6, 1), 'MB')
    open(os.path.join(WORK, 'kana.txt'), 'w').write('\n'.join(kana) + '\n')
    json.dump(dict(total=round(total, 2), chapters=chapters), open(os.path.join(HERE, 'chapters.json'), 'w'), ensure_ascii=False, indent=1)
    def ts(s): s = int(s); return f'{s // 60}:{s % 60:02d}' if s < 3600 else f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'
    desc = [f'{TITLE}（動画版）', '',
            '納品した公式LINEの文や画像を、お店の方がご自分で直すための説明です。',
            '見たい章の時刻を押すと、その場面から始まります。', '',
            '■ 目次']
    desc += [f"{ts(c['start'])} {c['no']}. {c['title']}" for c in chapters]
    desc += ['', '■ 文字で読む手引き（画面の写真つき）', PAGE_URL, '',
             '画面は見本のアカウントです。LINEの画面は変わることがあります。', '',
             '株式会社しっとる', '', f'音声：VOICEVOX:{VOICE_NAME}']
    open(os.path.join(OUT, 'description.txt'), 'w').write('\n'.join(desc) + '\n')
    ends = [c['start'] for c in chapters[1:]] + [total]
    short = [c['no'] for c, e in zip(chapters, ends) if e - c['start'] < 10]
    print(f'できあがり: {mp4}  {ts(total)}  チャプター{len(chapters)}  10秒未満の章: {short}')

if __name__ == '__main__': main()
