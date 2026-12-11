# 手引きの動画（作り直し方）

「公式LINE 自分で直す・使いこなす手引き」（`../index.html`）の動画版を作る道具です。

| ファイル | 中身 |
| --- | --- |
| `script.py` | 読み上げの原稿。章立ては手引きの17章と同じ。読み間違いは `{表記\|よみ}` で直す |
| `build.py` | 原稿 → VOICEVOX の音声 → 画面（PNG）→ `out/jibunde.mp4`。説明欄 `out/description.txt` と章の時刻 `chapters.json` も書く |
| `embed.py` | 手引きのページに動画を埋め込み、各章に「この章を動画で見る」を付ける |
| `chapters.json` | 章の始まりの秒（ページのリンクに使う） |

`work/`（音声・画面）と `out/`（書き出した動画）はコミットしない。

## 画面や文が変わったとき

1. `../make_imgs.py` で写真を作り直す（赤枠の位置は `build.py` が自動で見つけて寄る）。
2. `script.py` の該当の行を直す。
3. VOICEVOX を起動して `python3 build.py`。`work/kana.txt` で読みを確かめる。
4. `out/jibunde.mp4` をしっとるのYouTubeチャンネルに**限定公開**で上げる（説明欄は `out/description.txt`）。公開は最終の動画と説明欄を確認してから。
5. `python3 embed.py <新しい動画ID>` → `python3 ../nowrap.py ../index.html` → 375px幅で確認 → push。
   YouTubeの動画は中身だけ差し替えられないので、新しい動画を上げてIDを入れ替える。お客様に渡すのは手引きのURLだけ。

## 声

VOICEVOX「冥鳴ひまり」（商用可・クレジット必須）。説明欄に `VOICEVOX:冥鳴ひまり` を必ず書く。BGMは入れていない。
