# 「自分で直す手引き」の図：実際の管理画面（当社アカウント @885gcxyx で撮影）から切り抜いて、押す所に赤枠を付ける。描いた図は作らない。
# 元の画面 img/jibunde/src_*.jpg は公開しない（.gitignore）。応答時間の元画面だけはお客様の画面なので、お店の名前が入らない所だけ切り抜く。
from PIL import Image, ImageDraw
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(R, 'img', 'jibunde')
RED = (220, 38, 38)

def cut(src, box, frames=(), name=None, w=5, scale=1.0):
    im = Image.open(os.path.join(O, src)).convert('RGB'); d = ImageDraw.Draw(im)
    for f in frames: d.rounded_rectangle(f, radius=10, outline=RED, width=w)
    im = im.crop(box)
    if scale != 1.0: im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    im.save(os.path.join(O, name), quality=90); print(name, im.size)

# 左の並び（どこを押すか）。章ごとに赤枠の位置だけ変える
side = (0, 70, 180, 600)
cut('src_home.jpg', side, [(28, 246, 172, 267)], 'j_side_auto.jpg', scale=1.4)
cut('src_home.jpg', side, [(28, 533, 172, 553)], 'j_side_greeting.jpg', scale=1.4)
cut('src_home.jpg', side, [(28, 557, 172, 577)], 'j_side_richmenu.jpg', scale=1.4)
cut('src_home.jpg', side, [(28, 377, 172, 397)], 'j_side_card.jpg', scale=1.4)
cut('src_home.jpg', side, [(8, 198, 100, 218)], 'j_side_step.jpg', scale=1.4)
cut('src_home.jpg', side, [(28, 125, 172, 146)], 'j_side_msg.jpg', scale=1.4)
# 応答メッセージの一覧：題名を押すと直せる・右のスイッチでオンオフ・右上の作成
cut('src_auto_list.jpg', (195, 90, 1545, 440), [(670, 370, 722, 398), (1364, 370, 1410, 398)], 'j_auto_list.jpg')
cut('src_auto_list.jpg', (1300, 85, 1545, 140), [(1458, 92, 1542, 124)], 'j_auto_create.jpg', scale=1.4)
# 応答メッセージの中：題名・キーワード
cut('src_auto_edit.jpg', (195, 200, 960, 500), [(310, 395, 704, 425)], 'j_auto_keyword.jpg', scale=1.2)
# 応答メッセージの中：文を書く所・写真のボタン・保存（利用開始）
cut('src_auto_msg.jpg', (195, 215, 960, 580), [(215, 297, 696, 383)], 'j_auto_text.jpg', scale=1.2)
cut('src_auto_msg.jpg', (195, 215, 960, 580), [(248, 252, 276, 280)], 'j_auto_photo.jpg', scale=1.2)
cut('src_auto_msg.jpg', (195, 470, 960, 580), [(815, 532, 928, 570)], 'j_auto_save.jpg', scale=1.2)
# あいさつメッセージ：文・変更を保存
cut('src_greeting.jpg', (195, 90, 1560, 640), [(215, 408, 696, 506), (1470, 177, 1542, 208)], 'j_greeting.jpg')
# リッチメニュー：表示期間・画像・ボタンの動き
cut('src_richmenu.jpg', (195, 20, 960, 640), [(428, 102, 726, 162)], 'j_rich_period.jpg')
cut('src_richmenu.jpg', (195, 20, 960, 640), [(532, 298, 576, 331), (432, 394, 940, 477)], 'j_rich_image.jpg')
# カード：写真をアップロード・タグ
cut('src_card.jpg', (195, 330, 1100, 647), [(571, 571, 680, 647)], 'j_card_photo.jpg', scale=1.2)
# ステップ配信：利用開始
cut('src_step.jpg', (195, 90, 1560, 470), [(1458, 156, 1542, 190), (326, 281, 618, 311)], 'j_step.jpg')
# 応答時間（お店の名前が入らない所だけ）
cut('src_hours.jpg', (195, 200, 820, 550), [(276, 406, 803, 429)], 'j_hours.jpg', scale=1.2)
