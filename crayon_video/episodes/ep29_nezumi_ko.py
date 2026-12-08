"""お金の歴史 #29 — ネズミ講は「2人誘うだけ」で33回目に世界人口を超える。ショートのみ。

※1回ごとに人数が2倍：n回目に新しく入る人は 2^n 人。2^33 ≈ 86億 > 世界人口 約82億（国連推計の目安）。
  日本では「無限連鎖講の防止に関する法律」（1978年）で開設・運営・加入・勧誘が禁止されている。
"""

EPISODE = dict(
    slug="ep29_nezumi_ko",
    series="お金の歴史", number=29,
    header_short="2人誘うだけ…",
    thumb=dict(text="2人誘うだけで\n世界人口超え!?", icon=("person", dict(shirt="orange", mood="greedy", arms="up"))),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a=("person", dict(shirt="blue", mood="smile")), bb="question", a_label="友達を2人誘うだけ",
                       b_label="33回目で世界人口超え", a_on="2人", on="33回目"),
             tt=["友達を2人誘うだけ。それを【33回】くり返すと、世界中の人より多くなります。"]),
        dict(layout="people", music="light",
             args=dict(persons=[dict(shirt="orange", mood="greedy", arms="up")],
                       bubble="2人誘えば\nお金が入るよ！", bubble_on="2人"),
             tt=["ネズミ講は、「お金を払って入って、【2人】誘えば、もうかるよ」という仕組みです。"]),
        dict(layout="people", music="build",
             args=dict(persons=[dict(shirt="blue", mood="smile"), dict(shirt="green", mood="smile"),
                                dict(shirt="red", mood="smile"), dict(shirt="purple", mood="smile")],
                       stamp="2・4・8・16…", stamp_on="倍"),
             tt=["誘うたびに、人数は【倍】。2人、4人、8人、16人…。"]),
        dict(layout="counter", music="build",
             args=dict(start=2, end=8600000000, label="33回目に必要な人数", unit="人",
                       icon_=("person", dict(shirt="red", mood="worried")), jp=True),
             tt=["33回目には、約【86億人】が必要。地球の人口は、約82億人です。"]),
        dict(layout="stamp", music="tense",
             args=dict(text="必ず\nどこかで止まる", icon_="chart_down", sub="あとから入った人が損をする", on="止まる"),
             tt=["だから、ネズミ講は【必ず】どこかで止まります。損をするのは、あとから入った、たくさんの人たちです。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="日本では\n法律で禁止", icon_="contract", sub="誘うだけでもダメ", on="禁止"),
             tt=["日本では、法律で【禁止】されていて、誘うだけでもいけません。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="誘われたこと\nある？", sub="コメントで教えて"),
             tt=["「絶対もうかる」って誘われたこと、ある？【コメント】で教えて！"]),
    ],
    meta=dict(
        youtube_title="「友達を2人誘うだけ」が33回目に世界人口を超える理由【5歳でもわかる お金の歴史 #29】",
        shorts_title="2人誘うだけで33回目に世界人口超え!? #shorts #お金の勉強",
        description=("「2人誘えばもうかる」ネズミ講。1回ごとに人数が2倍になるので、33回目には約86億人が必要になり、世界の人口（約82億人）を超えてしまいます。"
                     "必ず破綻する仕組みを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※日本では無限連鎖講の防止に関する法律で、開設・加入・勧誘が禁止されています。人口は推計の目安です。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #ネズミ講 #詐欺 #お金の勉強"),
        tags=["ネズミ講", "詐欺", "お金の勉強", "雑学", "倍々", "わかりやすい"],
        tiktok_caption="2人誘うだけで33回目に世界人口超え!? ネズミ講が必ず破綻する理由 #お金の勉強 #雑学 #ネズミ講 #詐欺対策",
    ),
)
