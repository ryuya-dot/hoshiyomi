"""お金の歴史 #26 — パン1個が2000億マルク!?（1923年 ドイツのハイパーインフレ）。ショートのみ。

※パンの値段：1923年1月 約250マルク → 11月 約2010億マルク（ドイツ連邦議会の解説）。
  1923年11月、1兆マルク＝1レンテンマルク。お札のたき火は「と言われています」。
"""

EPISODE = dict(
    slug="ep26_weimar_bread",
    series="お金の歴史", number=26,
    header_short="パン1個の値段",
    thumb=dict(text="パン1個が\n2000億!?", icon="bread"),
    beats=[
        dict(layout="versus", hook=True,
             args=dict(a="bread", bb=("banknote", dict(label="億")), a_label="パン1個", b_label="2000億マルク!?",
                       a_on="パン", on="2000"),
             tt=["パン1個が、【2000億マルク】。100年ほど前のドイツで、本当にあった話です。"]),
        dict(layout="icon_text", music="light",
             args=dict(icons=[("coin", dict(label="M"))], text="戦争に負けてお金が足りない", sub="第一次世界大戦のあとのドイツ"),
             tt=["第一次世界大戦に負けたドイツは、大きな【賠償金】をかかえ、お金が足りなくなりました。"]),
        dict(layout="icon_text", music="build",
             args=dict(icons=[("printer", dict(label="億"))], text="お札をどんどん刷った", sub="足りないなら作ればいい？"),
             tt=["そこで国は、お札を【どんどん刷った】んです。"]),
        dict(layout="counter", music="tense",
             args=dict(start=250, end=200000000000, label="パン1個の値段（1923年）", unit="マルク", icon_="bread",
                       jp=True),
             tt=["1923年の1月に250マルクだったパンが、11月には、約【2000億マルク】に。"]),
        dict(layout="people", music="tense",
             args=dict(persons=[dict(shirt="green", mood="sad"), dict(shirt="blue", mood="shock")],
                       bubble="お札で\nたき火!?", speaker=1, bubble_on="たき火"),
             tt=["お札は紙くず同然。【たき火】の燃料にする人もいたと言われています。"]),
        dict(layout="stamp", music="reflect",
             args=dict(text="1兆マルクが\n1に", icon_=("banknote", dict(label="1")), sub="新しいお金と交換", on="1兆"),
             tt=["最後は、【1兆マルク】を、新しいお金の1レンテンマルクと交換して、ようやく落ち着きました。"]),
        dict(layout="question", music="reflect", tail=2.5,
             args=dict(text="お金が毎日\n減ったら？", sub="コメントで教えて"),
             tt=["もしお金の価値が、毎日へっていくとしたら、あなたはどうする？【コメント】で！"]),
    ],
    meta=dict(
        youtube_title="パン1個が2000億マルク!? 1923年ドイツのハイパーインフレ【5歳でもわかる お金の歴史 #26】",
        shorts_title="パン1個が2000億マルク!? #shorts #お金の勉強",
        description=("1923年のドイツ。1月に250マルクほどだったパンが、11月には約2000億マルクになりました。"
                     "お札を刷りすぎると何が起きるのかを、クレヨンで5歳でもわかるように解説します。\n\n"
                     "※値段には資料や地域によって幅があり、諸説あります。投資をすすめる動画ではありません。\n\n"
                     "音声：Kokoro（Apache-2.0）\nフォント：Yomogi（SIL OFL 1.1）\n\n#お金の歴史 #インフレ #ドイツ #お金の勉強"),
        tags=["お金の歴史", "ハイパーインフレ", "インフレ", "ドイツ", "お金の勉強", "雑学", "わかりやすい"],
        tiktok_caption="パン1個が2000億マルク!? お金の価値が毎日へったらどうする？ #お金の勉強 #歴史 #インフレ #雑学",
    ),
)
