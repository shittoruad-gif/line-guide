#!/usr/bin/env python3
"""公式LINE・Keiro 説明書（1枚）を作る。
src.html の {{img:パス|幅}} を、縮めた画像の data URI に置き換えて index.html に書き出す。
使い方: python3 setsumei/build.py   （line-guide/ の中で実行）
"""
import base64, io, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)            # line-guide/
CODE = os.path.dirname(ROOT)            # CODE/


def data_uri(path, width, crop=None):
    if path.startswith("line-guide/"):
        p = os.path.join(ROOT, path[len("line-guide/"):])
        if not os.path.exists(p):  # まだコミットされていない画像は、元の作業フォルダを見る
            p = os.path.join(CODE, path)
    else:
        p = path if os.path.isabs(path) else os.path.join(CODE, path)
    im = Image.open(p).convert("RGB")
    if crop:
        im = im.crop(tuple(crop))
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), im.width, im.height


def main():
    src = open(os.path.join(HERE, "src.html"), encoding="utf-8").read()

    def rep(m):
        crop = [int(v) for v in m.group(3).split(",")] if m.group(3) else None
        uri, w, h = data_uri(m.group(1), int(m.group(2)), crop)
        return f'src="{uri}" width="{w}" height="{h}"'

    # {{img:パス|幅}} または {{img:パス|幅|左,上,右,下}}（切り抜き。元画像の画素）
    out = re.sub(r'src="\{\{img:([^|}]+)\|(\d+)(?:\|([\d,]+))?\}\}"', rep, src)
    left = re.findall(r"\{\{img:[^}]*\}\}", out)
    if left:
        sys.exit(f"置き換え残り: {left}")
    dst = os.path.join(HERE, "index.html")
    open(dst, "w", encoding="utf-8").write(out)
    print(dst, f"{len(out.encode()) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
