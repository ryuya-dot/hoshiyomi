"""お金の歴史 #32 — 世界恐慌（1929〜）：株価が約9分の1に。ショートのみ。

※ダウ平均：1929年9月の高値 約381ドル → 1932年7月 約41ドル（約89%下落、起点の取り方で変わる）。
  アメリカの失業率は1933年に約25%、1933年までに5000以上の銀行が閉鎖（資料により幅あり）。
"""

EPISODE = dict(
    slug="ep32_great_depression",
    series="お金の歴史", number=32,
    header_short="株が9分の1に",
    thumb=dict(text="株の値段が\n9分の1に!?", icon="chart_down"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a=("money_bag", dict(label="$")), bb="chart_down", a_label="381ドル",
                       b_label="3年で41ドルに", a_on="381", on="41"),
             tt=["381ドルあった株の平均の値段が、3年で【41ドル】に。およそ9分の1です。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="blue", mood="greedy", arms="up"), dict(shirt="orange", mood="greedy", arms="up")],
                       bubble="株は上がり\n続けるぞ！", bubble_on="上がり"),
             tt=["1920年代のアメリカ。株は【上がり続ける】と、たくさんの人が、借りたお金まで使って株を買いました。"]),
        dict(layout="chart", music="tense",
             args=dict(kind="crash", label="株の値段", note="大暴落", note_on="暴落"),
             tt=["ところが1929年10月、株が一気に【暴落】。"]),
        dict(layout="counter", music="tense",
             args=dict(start=381, end=41, label="株の平均の値段", unit="ドル", icon_="chart_down", geometric=False),
             tt=["その後も下がり続け、1932年には、ピークの約【1割】になりました。"]),
        dict(layout="list", music="reflect",
             args=dict(items=[("bank", "銀行が5000以上閉まる"), (("person", dict(shirt="green", mood="worried")), "4分の1が仕事を失う")],
                       title="そのあと…"),
             tt=["銀行は5000以上が閉まり、働きたい人の、およそ【4分の1】が、仕事を失いました。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="借金してまで\n株を買う？", sub="コメントで教えて"),
             tt=["みんなが買っていたら、借金してまで株を買う？買わない？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="株の値段が3年で約9分の1に…世界恐慌【5歳でもわかる お金の歴史 #32】",
        shorts_title="株が3年で9分の1に!? 世界恐慌 #shorts #お金の勉強",
        description=("1929年のアメリカ。株の平均の値段（ダウ平均）は約381ドルの高値から、1932年には約41ドルまで下がりました。銀行が次々と閉まり、4人に1人が仕事を失った世界恐慌を、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※数字は資料や起点の取り方によって幅があり、諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #世界恐慌 #株 #お金の勉強"),
        tags=["世界恐慌", "株", "大暴落", "お金の勉強", "歴史", "わかりやすい"],
        tiktok_caption="株が3年で9分の1に!? 世界恐慌で何が起きた？ #お金の勉強 #お金の歴史 #世界恐慌 #株",
    ),
)
