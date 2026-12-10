"""お金の歴史 #31 — 1円玉を1枚作るのに約3円かかる!? 身近なお金×数字。ショートのみ。

※財務省・造幣局は製造原価を公表していない。「約3円」はメディアで紹介される推計（諸説）。
  1円玉はアルミニウム製・重さ1g・直径2cm（造幣局）。2025年度の製造計画で1円玉は49万6千枚に減らされた（財務省、令和8年1月改定）。
"""

EPISODE = dict(
    slug="ep31_one_yen_cost",
    series="お金の歴史", number=31,
    header_short="1円玉の作り代",
    thumb=dict(text="1円玉1枚\n作るのに3円!?", icon="one_yen"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="one_yen", bb=("coin", dict(label="3")), a_label="1円玉1枚",
                       b_label="作るのに約3円!?", a_on="1円玉", on="3円"),
             tt=["1円玉を1枚作るのに、約【3円】かかると言われています。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["one_yen"], text="重さはぴったり1グラム", sub="アルミニウムでできている", on="1グラム"),
             tt=["1円玉は、アルミニウムでできていて、重さはぴったり【1グラム】。", "とても軽いので、水にそっと置くと、浮くこともあります。"]),
        dict(layout="list", music="build",
             args=dict(items=[(("text", dict(text="Al", scale=0.6)), "材料"), ("burst", "型でプレス"), ("contract", "運ぶ・数える")],
                       title="お金がかかるところ"),
             tt=["でも、材料、型で押す作業、運ぶ手間。全部あわせると、【1円】より高くなってしまうんです。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="作るほど\n赤字!?", icon_="chart_down", sub="国は作り代を公表していません", on="赤字"),
             tt=["作れば作るほど、【赤字】。ただし、国は本当の作り代を発表していないので、あくまで推計です。"]),
        dict(layout="counter", music="reflect",
             args=dict(start=0, end=496000, label="2025年度の1円玉の製造予定", unit="枚",
                       icon_="one_yen", jp=True, geometric=False),
             tt=["キャッシュレスが広がって、最近の製造予定は、たったの約【50万枚】まで減っています。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="財布に1円玉\n何枚ある？", sub="コメントで教えて"),
             tt=["あなたの財布には、1円玉、何枚ある？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="1円玉を1枚作るのに約3円かかる!? 作るほど赤字のお金【5歳でもわかる お金の歴史 #31】",
        shorts_title="1円玉1枚作るのに約3円!? #shorts #お金の勉強",
        description=("アルミニウムでできた重さ1グラムの1円玉。1枚作るのに約3円かかると言われています。作るほど赤字!? なお金の不思議を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※国は硬貨の製造原価を公表しておらず、「約3円」は推計で諸説あります。製造枚数は財務省の製造計画によります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #1円玉 #雑学 #豆知識"),
        tags=["1円玉", "硬貨", "お金の勉強", "雑学", "豆知識", "わかりやすい"],
        tiktok_caption="1円玉1枚作るのに約3円!? 財布に何枚ある？ #お金の勉強 #雑学 #1円玉 #豆知識",
    ),
)
