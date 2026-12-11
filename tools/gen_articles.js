// 解説ページ（タロット22枚・誕生数12・12星座）と sitemap.xml を生成する
// 使い方: node tools/gen_articles.js && python3 tools/build.py pages/*.html
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.join(__dirname, "..");
const PAGES = path.join(ROOT, "pages");
const SITE = "https://ryuya-dot.github.io/hoshiyomi/";

// サイトのデータファイルをそのまま読み込む（占い結果と解説の内容をそろえるため）
const ctx = { window: {} };
vm.createContext(ctx);
for (const f of ["data-tarot.js", "data-numerology.js", "data-horoscope.js"]) {
  vm.runInContext(fs.readFileSync(path.join(ROOT, "assets/js", f), "utf8"), ctx);
}
const { TAROT, TAROT_SLUG, NUMEROLOGY, ZODIAC, compatScore } = ctx.window;
const T = require("./content/tarot");
const N = require("./content/numbers");
const Z = require("./content/zodiac");

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const written = [];

function page(out, title, desc, body) {
  const src = `title: ${title}\ndesc: ${desc}\nout: ${out}\nscripts:\n---\n${body.trim()}\n`;
  fs.writeFileSync(path.join(PAGES, out), src);
  written.push(out);
}

const crumbs = (...items) =>
  `<p class="crumbs">${[["index.html", "トップ"], ...items].map(([h, t], i, a) => (i < a.length - 1 ? `<a href="${h}">${esc(t)}</a>` : esc(t))).join(" › ")}</p>`;
const follow = (text) => `<div class="js-follow" data-text="${esc(text)}"></div>`;
const aff = (tag) => `<div class="js-aff" data-tag="${tag}"></div>`;
const followScript = `<script>document.querySelectorAll(".js-follow").forEach((el) => (el.innerHTML = Fortune.followBox(el.dataset.text)));
document.querySelectorAll(".js-aff").forEach((el) => (el.innerHTML = Fortune.affiliateBox(el.dataset.tag)));</script>`;
const list = (items) => `<ul>${items.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>`;
const pn = (prev, next) =>
  `<div class="row pn">${prev ? `<a class="btn secondary" href="${prev[0]}">← ${esc(prev[1])}</a>` : "<span></span>"}${next ? `<a class="btn secondary" href="${next[0]}">${esc(next[1])} →</a>` : "<span></span>"}</div>`;

/* ---------- タロット ---------- */
const tarotHref = (c) => `tarot-${TAROT_SLUG[c.n]}.html`;
const tarotGrid = () =>
  `<div class="grid">${TAROT.map((c) => `<a class="card menu-card" href="${tarotHref(c)}"><div class="icon">${c.sym}</div><strong>${c.n}. ${esc(c.name)}</strong><span>${esc(c.up.split("・")[0])}</span></a>`).join("")}</div>`;

TAROT.forEach((c, i) => {
  const x = T[c.n];
  if (x.slug !== TAROT_SLUG[c.n]) throw new Error("slug mismatch " + c.n);
  const prev = i > 0 ? [tarotHref(TAROT[i - 1]), TAROT[i - 1].name] : null;
  const next = i < TAROT.length - 1 ? [tarotHref(TAROT[i + 1]), TAROT[i + 1].name] : null;
  page(
    tarotHref(c),
    `タロット「${c.name}」の意味｜正位置・逆位置、恋愛・仕事・お金｜星読みの小部屋`,
    `タロットカード「${c.name}（${x.en}）」の意味をわかりやすく解説。正位置は「${c.up}」、逆位置は「${c.rev}」。恋愛・仕事・お金の読み方とアドバイスも。`,
    `
${crumbs(["tarot-cards.html", "タロットカードの意味一覧"], ["", c.name])}
<h1>${c.sym} タロット「${esc(c.name)}」の意味</h1>
<p class="lead">大アルカナ ${c.n}番／${esc(x.en)}</p>
<div class="card prose">
  <p>${esc(x.about)}</p>
  <p><b>正位置</b>：${esc(c.up)}<br><b>逆位置</b>：${esc(c.rev)}</p>
</div>

<h2>正位置の意味</h2>
<div class="card prose">
  <p>${esc(c.upText)}</p>
  <p>💗 <b>恋愛</b>：${esc(x.up.love)}</p>
  <p>💼 <b>仕事</b>：${esc(x.up.work)}</p>
  <p>💰 <b>お金</b>：${esc(x.up.money)}</p>
</div>

<div class="ad-slot" data-slot="middle"></div>

<h2>逆位置の意味</h2>
<div class="card prose">
  <p>${esc(c.revText)}</p>
  <p>💗 <b>恋愛</b>：${esc(x.rev.love)}</p>
  <p>💼 <b>仕事</b>：${esc(x.rev.work)}</p>
  <p>💰 <b>お金</b>：${esc(x.rev.money)}</p>
</div>

<h2>「${esc(c.name)}」が出たときのアドバイス</h2>
<div class="card"><p style="margin:0">🔮 ${esc(x.advice)}</p></div>
${aff("love")}

<p class="center"><a class="btn" href="tarot.html">タロットを引いてみる（無料）</a></p>
${follow("今夜のタロットは、毎晩Threadsで引いてるよ")}
${pn(prev, next)}

<div class="ad-slot" data-slot="bottom"></div>

<h2>ほかのカードの意味</h2>
${tarotGrid()}
${followScript}`
  );
});

page(
  "tarot-cards.html",
  "タロットカードの意味一覧（大アルカナ22枚）｜星読みの小部屋",
  "タロット大アルカナ22枚の意味を一覧で紹介。愚者から世界まで、正位置・逆位置の意味と恋愛・仕事・お金の読み方を1枚ずつ解説しています。",
  `
${crumbs(["", "タロットカードの意味一覧"])}
<h1>タロットカードの意味一覧</h1>
<p class="lead">大アルカナ22枚の意味を、1枚ずつわかりやすく解説しています。カードをタップすると、正位置・逆位置や恋愛・仕事・お金の読み方が見られます。</p>
${tarotGrid()}
<div class="ad-slot" data-slot="middle"></div>
<h2>タロットの読み方の基本</h2>
<div class="prose">
  <p>タロットは78枚のカードで占いますが、中でも「大アルカナ」と呼ばれる22枚は、人生の大きなテーマや心の状態を表しています。0番の「愚者」から21番の「世界」までは、ひとりの旅人が経験を重ねて成長していく物語として読むこともできます。</p>
  <p>カードには「正位置」と「逆位置」があります。逆位置は必ずしも悪い意味ではなく、正位置のエネルギーが弱まっている、うまく流れていない状態を表すことが多いです。</p>
</div>
<p class="center"><a class="btn" href="tarot.html">タロットを引いてみる（無料）</a></p>
${follow("今夜のタロットは、毎晩Threadsで引いてるよ")}
${followScript}`
);

/* ---------- 数秘術 ---------- */
const NUMS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33];
const numHref = (n) => `number-${n}.html`;
const numGrid = () =>
  `<div class="grid">${NUMS.map((n) => `<a class="card menu-card" href="${numHref(n)}"><div class="icon">${n}</div><strong>誕生数${n}</strong><span>${esc(NUMEROLOGY[n].title)}</span></a>`).join("")}</div>`;

NUMS.forEach((n, i) => {
  const d = NUMEROLOGY[n], x = N[n];
  const best = NUMS.filter((m) => m !== n).map((m) => [m, compatScore(n, m)]).sort((a, b) => b[1] - a[1]).slice(0, 3);
  const prev = i > 0 ? [numHref(NUMS[i - 1]), "誕生数" + NUMS[i - 1]] : null;
  const next = i < NUMS.length - 1 ? [numHref(NUMS[i + 1]), "誕生数" + NUMS[i + 1]] : null;
  page(
    numHref(n),
    `数秘術 誕生数${n}「${d.title}」の性格・恋愛・仕事・相性｜星読みの小部屋`,
    `数秘術で誕生数（ライフパスナンバー）が${n}の人は「${d.title}」タイプ。${d.key}。性格の長所と短所、恋愛傾向、向いている仕事、相性の良い数字を解説します。`,
    `
${crumbs(["numbers.html", "数秘術 誕生数の意味一覧"], ["", "誕生数" + n])}
<h1>数秘術 誕生数${n}「${esc(d.title)}」</h1>
<p class="lead">キーワード：${esc(d.key)}${n > 9 ? "（マスターナンバー）" : ""}</p>
<div class="card prose"><p>${esc(d.text)}</p></div>

<h2>長所と短所</h2>
<div class="card prose">
  <p><b>👍 長所</b></p>${list(x.strong)}
  <p><b>⚠️ 気をつけたいところ</b></p>${list(x.weak)}
</div>

<h2>恋愛傾向</h2>
<div class="card"><p style="margin:0">💗 ${esc(d.love)}</p></div>

<div class="ad-slot" data-slot="middle"></div>

<h2>向いている仕事</h2>
<div class="card"><p style="margin:0">💼 ${esc(x.work)}</p></div>

<h2>相性の良い誕生数</h2>
<div class="card">
  ${best.map(([m, s]) => `<p style="margin:0 0 8px"><a href="${numHref(m)}"><b>誕生数${m}「${esc(NUMEROLOGY[m].title)}」</b></a> <span class="tag">${s}%</span></p>`).join("")}
  <p style="margin:8px 0 0;color:var(--muted);font-size:0.9rem">2人の生年月日を入れると、相性を詳しく占えます。</p>
</div>

<h2>誕生数${n}の人へのアドバイス</h2>
<div class="card"><p style="margin:0">🔮 ${esc(x.tip)}</p></div>
${aff("general")}

<p class="center"><a class="btn" href="numerology.html">自分の誕生数を調べる（無料）</a></p>
<p class="center"><a class="btn secondary" href="numerology.html#compat">気になる人との相性を占う</a></p>
${follow("数秘術や星座の話も、Threadsでしてるよ")}
${pn(prev, next)}

<div class="ad-slot" data-slot="bottom"></div>

<h2>ほかの誕生数</h2>
${numGrid()}
${followScript}`
  );
});

page(
  "numbers.html",
  "数秘術 誕生数（ライフパスナンバー）の意味一覧｜星読みの小部屋",
  "数秘術の誕生数1〜9とマスターナンバー11・22・33の意味を一覧で紹介。計算方法と、性格・恋愛・仕事・相性の解説ページへのリンクをまとめています。",
  `
${crumbs(["", "数秘術 誕生数の意味一覧"])}
<h1>数秘術 誕生数の意味一覧</h1>
<p class="lead">生年月日から導く「誕生数（ライフパスナンバー）」で、あなたの本質がわかります。</p>
<h2>誕生数の出し方</h2>
<div class="card prose">
  <p>生年月日の数字をすべて1桁ずつ足し、合計が1桁になるまで足し続けます。途中で11・22・33になった場合は、特別な「マスターナンバー」としてそのまま扱います。</p>
  <p>例）1995年8月21日 → 1+9+9+5+8+2+1 = 35 → 3+5 = <b>8</b></p>
  <p class="center" style="margin:0"><a class="btn" href="numerology.html">生年月日を入れて自動で計算する</a></p>
</div>
<div class="ad-slot" data-slot="middle"></div>
<h2>誕生数ごとの意味</h2>
${numGrid()}
${follow("数秘術や星座の話も、Threadsでしてるよ")}
${followScript}`
);

/* ---------- 12星座 ---------- */
const EL = { fire: "火", earth: "地", air: "風", water: "水" };
const PAIR = { fire: "air", air: "fire", earth: "water", water: "earth" };
const zHref = (z) => `zodiac-${z.id}.html`;
const zGrid = () =>
  `<div class="grid">${ZODIAC.map((z) => `<a class="card menu-card" href="${zHref(z)}"><div class="icon">${z.sym}</div><strong>${esc(z.name)}</strong><span>${esc(z.range)}</span></a>`).join("")}</div>`;

ZODIAC.forEach((z, i) => {
  const x = Z[z.id];
  const same = ZODIAC.filter((o) => o.el === z.el && o.id !== z.id);
  const pair = ZODIAC.filter((o) => o.el === PAIR[z.el]);
  const prev = i > 0 ? [zHref(ZODIAC[i - 1]), ZODIAC[i - 1].name] : null;
  const next = i < ZODIAC.length - 1 ? [zHref(ZODIAC[i + 1]), ZODIAC[i + 1].name] : null;
  const zl = (arr) => arr.map((o) => `<a href="${zHref(o)}">${o.sym}${esc(o.name)}</a>`).join("・");
  page(
    zHref(z),
    `${z.name}（${z.range}）の性格・恋愛・仕事・相性｜星読みの小部屋`,
    `${z.name}（${z.range}生まれ）の性格を解説。キーワードは「${x.word}」。長所と短所、恋愛傾向、向いている仕事、相性の良い星座まで。今日の運勢ランキングも毎日更新。`,
    `
${crumbs(["zodiac-signs.html", "12星座の性格一覧"], ["", z.name])}
<h1>${z.sym} ${esc(z.name)}の性格・恋愛・相性</h1>
<p class="lead">${esc(z.range)}生まれ／${EL[z.el]}のエレメント／守護星：${esc(x.planet)}</p>
<div class="card prose">
  <p>キーワード：<b>${esc(x.word)}</b></p>
  <p>${esc(x.about)}</p>
</div>

<h2>長所と短所</h2>
<div class="card prose">
  <p><b>👍 長所</b></p>${list(x.strong)}
  <p><b>⚠️ 気をつけたいところ</b></p>${list(x.weak)}
</div>

<h2>恋愛傾向</h2>
<div class="card"><p style="margin:0">💗 ${esc(x.love)}</p></div>

<div class="ad-slot" data-slot="middle"></div>

<h2>仕事・適職</h2>
<div class="card"><p style="margin:0">💼 ${esc(x.work)}</p></div>

<h2>相性の良い星座</h2>
<div class="card prose">
  <p>◎ <b>同じ${EL[z.el]}のエレメント</b>：${zl(same)}<br><span style="color:var(--muted);font-size:0.9rem">感覚が近く、言葉にしなくても通じ合える相性。</span></p>
  <p style="margin:0">○ <b>${EL[PAIR[z.el]]}のエレメント</b>：${zl(pair)}<br><span style="color:var(--muted);font-size:0.9rem">お互いの足りないところを補い合える相性。</span></p>
</div>

${aff("love")}
<p class="center"><a class="btn" href="horoscope.html#${z.id}">${esc(z.name)}の今日の運勢を見る</a></p>
<p class="center"><a class="btn secondary" href="numerology.html#compat">生年月日で相性を占う</a></p>
${follow("毎朝の12星座ランキングは、Threadsでも届けてるよ")}
${pn(prev, next)}

<div class="ad-slot" data-slot="bottom"></div>

<h2>ほかの星座</h2>
${zGrid()}
${followScript}`
  );
});

page(
  "zodiac-signs.html",
  "12星座の性格一覧｜誕生日でわかる星座と相性｜星読みの小部屋",
  "おひつじ座からうお座まで、12星座それぞれの期間・性格・恋愛傾向・相性を一覧で紹介。誕生日から自分の星座がすぐにわかります。",
  `
${crumbs(["", "12星座の性格一覧"])}
<h1>12星座の性格一覧</h1>
<p class="lead">誕生日から自分の星座を探して、性格や恋愛傾向、相性をチェックしてみましょう。</p>
${zGrid()}
<div class="ad-slot" data-slot="middle"></div>
<h2>4つのエレメント</h2>
<div class="card prose">
  <p>12星座は「火・地・風・水」の4つのエレメントに分けられ、同じエレメント同士は感覚が近く、火と風、地と水の組み合わせは補い合う関係といわれます。</p>
  ${Object.keys(EL).map((e) => `<p style="margin:0 0 6px"><b>${EL[e]}</b>：${ZODIAC.filter((z) => z.el === e).map((z) => `<a href="${zHref(z)}">${z.sym}${esc(z.name)}</a>`).join("・")}</p>`).join("")}
</div>
<p class="center"><a class="btn" href="horoscope.html">今日の12星座ランキングを見る</a></p>
${follow("毎朝の12星座ランキングは、Threadsでも届けてるよ")}
${followScript}`
);

/* ---------- 読みもの ハブ ---------- */
page(
  "learn.html",
  "占いの読みもの｜タロットの意味・12星座の性格・数秘術｜星読みの小部屋",
  "タロットカード22枚の意味、12星座の性格と相性、数秘術の誕生数の意味など、占いをもっと楽しむための解説をまとめています。",
  `
${crumbs(["", "占いの読みもの"])}
<h1>占いの読みもの</h1>
<p class="lead">占い結果の意味をもっと深く知りたい人へ。</p>
<div class="grid">
  <a class="card menu-card" href="tarot-cards.html"><div class="icon">🃏</div><strong>タロットカードの意味</strong><span>大アルカナ22枚を解説</span></a>
  <a class="card menu-card" href="zodiac-signs.html"><div class="icon">♈</div><strong>12星座の性格</strong><span>恋愛・仕事・相性</span></a>
  <a class="card menu-card" href="numbers.html"><div class="icon">🔢</div><strong>数秘術の誕生数</strong><span>1〜9と11・22・33</span></a>
</div>
${follow("毎朝のランキング・毎晩のタロットは、Threadsで届けてるよ")}
${followScript}`
);

/* ---------- sitemap.xml ---------- */
const base = ["", "horoscope.html", "tarot.html", "numerology.html", "privacy.html"];
const daily = new Set(["", "horoscope.html"]);
const urls = [...base, ...written]
  .map((u) => `  <url><loc>${SITE}${u}</loc>${daily.has(u) ? "<changefreq>daily</changefreq>" : ""}</url>`)
  .join("\n");
fs.writeFileSync(path.join(ROOT, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`);
console.log(`generated ${written.length} pages + sitemap.xml (${base.length + written.length} urls)`);
