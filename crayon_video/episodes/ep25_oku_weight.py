"""お金の歴史 #25 — 1億円を1円玉で持つと100トン!? 身近なお金×数字。ショートのみ。

※1円玉は法定量目1g（財務省）。1万円札は約1g（一般的な目安）なので1億円で約10kg。トラック台数は目安。
"""

EPISODE = dict(
    slug="ep25_oku_weight",
    series="お金の歴史", number=25,
    header_short="1億円の重さ",
    thumb=dict(text="1億円が\n100トン!?", icon="one_yen"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="one_yen", bb="coins",
                       a_label="1円玉で1億円", b_label="100トン!?", a_on="1円玉", on="100"),
             tt=["1億円を、全部1円玉で持ったら、重さは、なんと【100トン】です。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=["one_yen"], text="1円玉は1枚1グラム", sub="ぴったり1グラムで作られている"),
             tt=["1円玉は、1枚がちょうど【1グラム】。だから1億枚で、1億グラムです。"]),
        dict(layout="counter", music="build",
             args=dict(start=1, end=100, label="1円玉1億枚の重さ", unit="トン", icon_="coins", geometric=False),
             tt=["1億グラムは、10万キロ。つまり【100トン】。"]),
        dict(layout="people", music="build",
             args=dict(persons=[dict(shirt="blue", mood="shock", arms="head"), dict(shirt="orange", mood="shock", arms="head")],
                       bubble="重すぎて\n運べない！", speaker=0, bubble_on="トラック"),
             tt=["大きなトラックでも、【10台】くらい必要な重さです。"]),
        dict(layout="versus", music="main",
             args=dict(a=("banknote", dict(label="1万")), bb=("money_bag", dict(label="億")),
                       a_label="1万円札なら", b_label="約10キロ", on="10キロ"),
             tt=["でも1万円札なら、1枚およそ1グラムで、1万枚。",
                 "1億円は約【10キロ】。お米の袋2つ分くらいです。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="重さが\n1万倍ちがう", icon_="coins", sub="同じ1億円なのに", on="1万倍"),
             tt=["同じ1億円でも、重さは【1万倍】ちがう。お札が便利な理由が、よくわかりますね。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="1億円あったら\n何に使う？", sub="コメントで教えて"),
             tt=["もし1億円あったら、何に使う？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="1億円を1円玉で持つと100トン!? お金の重さ【5歳でもわかる お金の歴史 #25】",
        shorts_title="1億円を1円玉で持つと100トン!? #shorts #お金の勉強",
        description=("1円玉は1枚ちょうど1グラム。だから1億円を1円玉で持つと100トン。1万円札なら約10キロ。"
                     "同じ1億円でも重さが1万倍ちがう話を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※1万円札の重さやトラックの台数はおおよその目安で、細かな数字には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #1億円 #雑学 #豆知識"),
        tags=["1億円", "1円玉", "重さ", "お金の勉強", "雑学", "豆知識", "わかりやすい"],
        tiktok_caption="1億円を1円玉で持つと100トン!? 1億円あったら何に使う？ #お金の勉強 #雑学 #1億円 #豆知識",
    ),
)
