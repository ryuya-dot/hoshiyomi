"""お金の歴史 #30 — 日本のバブル：土地の値段の合計が4年で約2倍、その後半分に。ショートのみ。

※内閣府（ESRI）資料：土地の時価総額 1986年末 1327兆円 → 1990年末 2452兆円 → 2003年までに約1300兆円。
  「東京の土地でアメリカ全土が買える」は当時よく言われた話で、厳密な計算ではない（諸説）。
"""

EPISODE = dict(
    slug="ep30_land_bubble",
    series="お金の歴史", number=30,
    header_short="土地が4年で2倍",
    thumb=dict(text="日本の土地\n2452兆円!?", icon="house"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="house", bb=("money_bag", dict(label="兆")), a_label="日本中の土地",
                       b_label="4年で約2倍に", a_on="土地", on="2倍"),
             tt=["日本中の土地の値段が、たった4年で、約【2倍】になった時代がありました。"]),
        dict(layout="counter", music="build",
             args=dict(start=1327 * 10**12, end=2452 * 10**12, label="日本の土地の値段の合計", unit="円",
                       icon_="house", geometric=False, jp=True),
             tt=["1986年に約1300兆円だった土地の値段の合計が、1990年には約【2450兆円】に。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="blue", mood="greedy", arms="up"), dict(shirt="orange", mood="greedy", arms="up")],
                       bubble="土地は絶対に\n下がらない！", bubble_on="絶対"),
             tt=["「東京の土地で、アメリカ全土が買える」と言われたほど。みんな、土地は【絶対】下がらないと信じました。"]),
        dict(layout="chart", music="tense",
             args=dict(kind="crash", label="土地の値段", note="約半分に", note_on="半分"),
             tt=["でも、金利が上がると、値段は下がり始め、2003年のころには、約【半分】に。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="「絶対」は\nない", icon_="chart_down", sub="みんなが信じた時ほど注意", on="絶対"),
             tt=["お金の世界に、【絶対】はありません。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="あなたなら\n買う？買わない？", sub="コメントで教えて"),
             tt=["みんなが「絶対上がる」と言っていたら、あなたは買う？買わない？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="日本中の土地の値段が4年で約2倍に…バブルの結末【5歳でもわかる お金の歴史 #30】",
        shorts_title="日本中の土地が4年で2倍!? バブルの結末 #shorts #お金の勉強",
        description=("1986年に約1300兆円だった日本の土地の値段の合計は、1990年には約2450兆円に。「土地は絶対に下がらない」と信じられたバブル時代と、その後の下落を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※数字は内閣府の資料による推計で、「東京の土地でアメリカ全土が買える」は当時言われた話です。諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #バブル #土地 #お金の勉強"),
        tags=["バブル", "土地", "地価", "お金の勉強", "雑学", "わかりやすい"],
        tiktok_caption="日本中の土地が4年で2倍!? 「絶対下がらない」の結末 #お金の勉強 #雑学 #バブル #お金の歴史",
    ),
)
