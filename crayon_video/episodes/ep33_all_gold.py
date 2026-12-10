"""お金の歴史 #33 — 人類が掘った金を全部集めると、プール約4〜5杯分。ショートのみ。

※World Gold Council：地上にある金の総量 約21.6万トン（2024年末）〜約22万トン（2025年末）。推計で毎年増える。
  金の密度 約19.3t/m³ → 約1.1万m³ → 一辺約22mの立方体。50mの公式プール（約2500m³）で約4.5杯分（自前の概算）。
"""

POOL = ("text", dict(text="プール", scale=0.45, color="blue"))

EPISODE = dict(
    slug="ep33_all_gold",
    series="お金の歴史", number=33,
    header_short="世界中の金を集めたら",
    thumb=dict(text="世界中の金\nプール4杯分!?", icon="gold"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="gold", bb=POOL, a_label="人類が掘った金 全部",
                       b_label="プール約4〜5杯分", a_on="金", on="プール"),
             tt=["人類が今までに掘った【きん】を、全部集めると、競泳用のプール、約4杯から5杯分しかありません。"]),
        dict(layout="counter", music="build",
             args=dict(start=10000, end=220000, label="今までに掘られた金", unit="トン", icon_="gold", geometric=True, jp=True),
             tt=["何千年もかけて掘り出したきんは、全部で約【22万トン】と言われています。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["gold"], text="とっても重い", sub="同じ大きさの水の約19倍", on="19倍"),
             tt=["金は、とっても重くて、同じ大きさの水の、約【19倍】。だから、量のわりに、場所をとらないんです。"]),
        dict(layout="stamp", music="main",
             args=dict(text="一辺約22メートル\nのサイコロ", icon_="gold", sub="7階建てのビルくらい", on="22"),
             tt=["全部を四角く固めると、一辺が約【22メートル】のサイコロ。7階建てのビルくらいです。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="少ないから\n価値がある", icon_="question", sub="簡単に増やせない", on="少ない"),
             tt=["世界中で欲しがられているのに、これだけしかない。【少ない】から、金は高いんです。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="思ったより\n多い？少ない？", sub="コメントで教えて"),
             tt=["思ったより、多かった？少なかった？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="人類が掘った金を全部集めるとプール約4〜5杯分!?【5歳でもわかる お金の歴史 #33】",
        shorts_title="世界中の金を全部集めてもプール4杯分!? #shorts #お金の勉強",
        description=("人類が何千年もかけて掘った金は、全部で約22万トンと言われています。金はとても重いので、全部集めても一辺約22メートルのサイコロ、競泳用のプール約4〜5杯分。"
                     "金が高い理由を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※量はワールド・ゴールド・カウンシルなどの推計で、毎年増えます。プールの杯数は概算で、諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #金 #雑学 #豆知識"),
        tags=["金", "ゴールド", "お金の勉強", "雑学", "豆知識", "わかりやすい"],
        tiktok_caption="世界中の金を全部集めてもプール4杯分!? 思ったより多い？少ない？ #お金の勉強 #雑学 #金 #豆知識",
    ),
)
