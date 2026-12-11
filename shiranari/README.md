# 白鳴アーカイブ（アナログホラー短編シリーズ）

映像・音・音声をすべてプログラムで生成する、縦型（720×1280）のアナログホラー動画シリーズ。
世界観と10話分の企画は Claude Docs の企画書「「緊急放送」シリーズ 世界観・10話企画案」を参照。

## 必要なもの

- Python 3.10+
- ffmpeg
- 日本語フォント：IPAゴシック（`/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf`）、Unifont JP（`/usr/share/fonts/opentype/unifont/unifont_jp.otf`）
- `pip install -r requirements.txt`（合成音声に pyopenjtalk を使用。初回実行時に辞書をダウンロード）

## 書き出し

```sh
python3 episodes/ep01_kinkyu.py   # → out/ep01_kinkyu.mp4
python3 episodes/ep02_tenko.py    # → out/ep02_tenko.mp4
python3 episodes/ep03_rusuden.py  # → out/ep03_rusuden.mp4
python3 episodes/ep04_teiten.py   # → out/ep04_teiten.mp4
python3 episodes/ep05_tenki.py    # → out/ep05_tenki.mp4
python3 episodes/ep06_heikyoku.py # → out/ep06_heikyoku.mp4
python3 episodes/ep07_mukaebi.py  # → out/ep07_mukaebi.mp4
python3 episodes/ep08_gensui.py   # → out/ep08_gensui.mp4
python3 episodes/ep09_kairanban.py # → out/ep09_kairanban.mp4
python3 episodes/ep10_henji.py    # → out/ep10_henji.mp4
```

第1引数で出力先フォルダを変えられます。1本あたり、4コアのマシンで2〜5分かかります。

## 構成

| ファイル | 内容 |
| --- | --- |
| `lib/ghost.py` | 怪異「ヨビゴエ」の描画：濡れた長い髪と長すぎる腕の全身像、陰影つきの水死体の顔、真下から見上げる顔、レンズの水滴、濡れた足跡 |
| `lib/common.py` | 共通部品：VHS加工、画面表示（PLAY/STOP など）、テープラベル、効果音、合成音声と電話・放送風の加工、ミキサー、書き出し |
| `episodes/ep01_kinkyu.py` | #01「緊急放送」 |
| `episodes/ep02_tenko.py` | #02「点呼」 |
| `episodes/ep03_rusuden.py` | #03「留守番電話」 |
| `episodes/ep04_teiten.py` | #04「定点カメラ」 |
| `episodes/ep05_tenki.py` | #05「天気予報」：深夜の天気予報。地名が呼戸村に変わり、応答確率が出る |
| `episodes/ep06_heikyoku.py` | #06「閉局」：元局員・篠宮へのインタビュー（逆光） |
| `episodes/ep07_mukaebi.py` | #07「迎え火」：1986年の8mmフィルム（セピア・無声） |
| `episodes/ep08_gensui.py` | #08「減水」：2026年のスマホ縦動画（VHSではない） |
| `episodes/ep09_kairanban.py` | #09「回覧板」：スキャナーで読み込む回覧板 |
| `lib/yurei.py` | リアル寄りの幽霊（濡れた白いワンピースの女／`man=True` で濡れたワイシャツの男）：なめらかな形状＋陰影、数百本の髪、本物らしい目 |
| `oneshots/mimamori.py` | 単発「留守中の見守りカメラ」：見守りアプリの画面＋赤外線カメラ映像 |
| `oneshots/intercom.py` | 単発「インターホン」：男の幽霊。真っ暗になったモニターに映り込む（ループ） |
| `oneshots/elevator.py` | 単発「エレベーター」：男の幽霊。止まる階ごとにドアの外にいる（ループ） |
| `oneshots/navi.py` | 単発「深夜のナビ」：ドライブレコーダー（前方＋車内IR）の2画面 |
| `episodes/ep10_henji.py` | #10「返事」：アーカイブ管理人のお知らせ動画（最終話。コメント欄の名前・本文は架空） |

## シリーズ共通の約束事

- 冒頭は「PLAY ▶」→ テープラベル（提供者のイニシャルは K・A・E・S・H・I・T・E の順）
- 2:14、緑の非常口灯、白く光る2つの目をどこかに入れる
- 差し込み映像は1話に1回（2フレーム）
- 激しい点滅は入れない（1秒に3回以上の明滅は避ける）。大音量の場面は1話に1回まで

## 静止画プレビュー

動画を書き出さずに、指定した秒数の静止画だけを確認できます（数秒〜数十秒で終わります）。

```sh
PREVIEW="8,20,36" python3 episodes/ep04_teiten.py /tmp/preview
```

## 全記録（全10話をまとめた横長動画）

10話分を書き出したあと、1920×1080の1本にまとめます。YouTubeのチャプター用タイムスタンプも出力されます。

```sh
python3 compile/zenkiroku.py out/ out/zenkiroku/
```

## ロング「見守りカメラ 7日間の記録」

章ごとに書き出して（並行して実行できます）、最後につなぎます。チャプター用のタイムスタンプも出力されます。

```sh
python3 long/mimamori7.py out/long7 parts     # 章の一覧と長さ
python3 long/mimamori7.py out/long7 3         # 3番目の章だけ書き出す
python3 long/mimamori7.py out/long7 concat    # つないで 1080p の1本にする
```
