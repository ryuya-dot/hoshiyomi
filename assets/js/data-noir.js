/* Threads投稿文ジェネレーター（キャラクター：黒猫のノワール）
 * 順位・カードはサイトと同じ計算を使うので、投稿とサイトの結果が必ず一致する。
 * 口調ルールは threads/NOIR.md を参照。 */
(function () {
  const SITE = (window.SITE_CONFIG || {}).SITE_URL || "";

  const INTRO = [
    "…今日の星、読んでおいたよ🐈‍⬛",
    "おはよう。夜のうちに星を読んでおいた🌙",
    "…起きた？今日の星の並び、置いておくね🐈‍⬛",
    "今日の運勢、こっそり先に見ちゃった🔮",
    "朝のうちに伝えておくよ。今日の星はこう🐈‍⬛",
  ];
  const TOP = [
    "{s}のキミ、今日は追い風。迷ってたことに手を伸ばしていい日だよ。",
    "1位は{s}。キミの直感、今日はよく当たるはず。",
    "{s}のキミは今日、何をしてもうまく転がりそう。…ちょっと羨ましい。",
    "{s}が1位。待ってた知らせ、届くかもね。",
    "今日の主役は{s}。遠慮しないで前に出ておいで。",
  ];
  const LAST = [
    "{s}のキミも大丈夫。今日は“守り”が正解の日。早めに休もう。",
    "{s}のキミは、今日は無理しないこと。それだけで十分。",
    "{s}のキミへ。うまくいかない日は、温かい飲み物でひと休み。",
    "{s}のキミ、焦らなくていい。明日には流れが変わるよ。",
    "{s}のキミは今日、確認をひとつ多めに。それでうまくいく。",
  ];
  const ASK = [
    "キミの星座は何位だった？",
    "キミは何位？コメントで教えて🐈‍⬛",
    "当たってたら、こっそり教えてね。",
    "キミの星座、何位だった？",
  ];
  const REPLY = [
    "恋愛運・仕事運・金運とラッキーカラーは、ここに全部置いてあるよ🐈‍⬛\n{url}",
    "キミの星座の詳しい運勢はこっち。ラッキーアイテムもあるよ🔮\n{url}",
    "明日のランキングも先に見られるよ。…内緒ね🐈‍⬛\n{url}",
  ];
  const TAROT_INTRO = [
    "今夜のカード、1枚引いておいたよ🐈‍⬛",
    "…眠る前に、今夜の1枚🌙",
    "今日おつかれさま。カードからのひとこと🔮",
  ];
  const TAROT_ASK = [
    "このカード、心当たりある？",
    "キミには、どう響いた？",
    "思い当たること、あったかな。",
  ];
  const TAROT_REPLY = [
    "このカードの恋愛・仕事・お金の意味は、ここに書いておいたよ🐈‍⬛\n{url}",
    "「{name}」の詳しい意味はこっち。自分でカードを引くこともできるよ🔮\n{url}",
  ];

  function fill(t, s) {
    return t.replace("{s}", s);
  }

  function dateLabel(key) {
    const [y, m, d] = key.split("-").map(Number);
    const w = "日月火水木金土"[new Date(Date.UTC(y, m - 1, d)).getUTCDay()];
    return `${m}/${d}(${w})`;
  }

  /** 朝：12星座ランキング投稿 + リンク用の返信 */
  function morning(key) {
    const r = Fortune.rng("noir-m-" + key);
    const rank = window.dailyRanking(key);
    const P = (a) => Fortune.pick(a, r);
    const lines = rank.map((z, i) => `${i === 0 ? "👑" : ""}${i + 1}位 ${z.sym}${z.name}`);
    const top = rank[0], last = rank[11];
    const post = [
      `【${dateLabel(key)} 12星座ランキング】`,
      P(INTRO),
      "",
      lines.join("\n"),
      "",
      fill(P(TOP), top.name),
      fill(P(LAST), last.name),
      "",
      P(ASK),
      "#星座占い",
    ].join("\n");
    const reply = P(REPLY).replace("{url}", SITE + "horoscope.html");
    return { post, reply };
  }

  /** 夜：今夜のタロット1枚（日付ごとに固定） */
  function night(key) {
    const r = Fortune.rng("noir-n-" + key);
    const P = (a) => Fortune.pick(a, r);
    const c = Fortune.pick(window.TAROT, r);
    const rev = r() < 0.3;
    const post = [
      `【${dateLabel(key)} 今夜のタロット】`,
      P(TAROT_INTRO),
      "",
      `${c.sym}「${c.name}」${rev ? "逆位置" : "正位置"}`,
      `キーワードは、${(rev ? c.rev : c.up).split("・").join("、")}。`,
      "",
      "カードはこう言ってる。",
      "「" + (rev ? c.revText : c.upText) + "」",
      "",
      P(TAROT_ASK),
      "#タロット占い",
    ].join("\n");
    const reply = P(TAROT_REPLY).replace("{name}", c.name).replace("{url}", SITE + "tarot-" + window.TAROT_SLUG[c.n] + ".html");
    return { post, reply };
  }

  window.Noir = { morning, night, dateLabel };
})();
