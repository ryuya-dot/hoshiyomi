"""お金の歴史 #28 — 日本中の1万円札を積むと富士山の約280倍!? 身近なお金×数字。ショートのみ。

※1万円券の流通枚数は約105.7億枚（2026年10月末、日本銀行の統計から金額÷1万円で推計）。
  厚さは約0.1mm（100万円の束で約1cm）の目安。105億枚×0.1mm≒1050km、富士山3776m→約280倍。国際宇宙ステーションは高度約400km。
"""

EPISODE = dict(
    slug="ep28_bill_tower",
    series="お金の歴史", number=28,
    header_short="1万円札を積んだら",
    thumb=dict(text="1万円札が\n富士山の280倍", icon=("banknote", dict(label="1万"))),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a=("banknote", dict(label="1万")), bb="mountain", a_label="日本中の1万円札",
                       b_label="富士山の約280倍!?", a_on="1万円札", on="280"),
             tt=["日本中の1万円札を全部積み上げると、富士山の、約【280倍】の高さになります。"]),
        dict(layout="counter", music="light",
             args=dict(start=1, end=10500000000, label="世の中に出回っている1万円札", unit="枚",
                       icon_=("banknote", dict(label="1万")), jp=True),
             tt=["今、世の中に出回っている1万円札は、およそ【105億枚】。"]),
        dict(layout="icon_text", music="build",
             args=dict(icons=[("banknote", dict(label="1万"))], text="1枚の厚さは約0.1ミリ", sub="100万円の束で約1センチ"),
             tt=["1万円札1枚の厚さは、約【0.1ミリ】。100万円の束で、約1センチです。"]),
        dict(layout="counter", music="build",
             args=dict(start=1, end=1050, label="105億枚を積み上げると", unit="キロ", icon_="chart_up",
                       geometric=False),
             tt=["105億枚を積み上げると、高さは約【1050キロ】。"]),
        dict(layout="versus", music="main",
             args=dict(a="mountain", bb=("banknote", dict(label="1万")), a_label="富士山の", b_label="約280倍",
                       on="280"),
             tt=["富士山は3776メートルなので、約【280倍】。",
                 "宇宙ステーションが飛んでいる高さの、2倍以上です。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="金額は\n約105兆円", icon_=("money_bag", dict(label="兆")), sub="ほとんどが1万円札", on="105兆"),
             tt=["金額にすると、約【105兆円】。家にしまわれているお金も、多いと言われています。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="財布に1万円札\n何枚ある？", sub="コメントで教えて"),
             tt=["あなたの財布には、1万円札、何枚入ってる？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="日本中の1万円札を積むと富士山の約280倍!?【5歳でもわかる お金の歴史 #28】",
        shorts_title="日本中の1万円札を積むと富士山の約280倍!? #shorts #お金の勉強",
        description=("世の中に出回っている1万円札は約105億枚。1枚約0.1ミリとして積み上げると約1050キロ、富士山の約280倍の高さになります。"
                     "身近なお札の「すごい数字」を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※枚数は日本銀行の統計からの推計、厚さはおおよその目安で、細かな数字には諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の勉強 #1万円札 #雑学 #豆知識"),
        tags=["1万円札", "お札", "富士山", "お金の勉強", "雑学", "豆知識", "わかりやすい"],
        tiktok_caption="日本中の1万円札を積むと富士山の約280倍!? 財布に何枚ある？ #お金の勉強 #雑学 #1万円札 #豆知識",
    ),
)
