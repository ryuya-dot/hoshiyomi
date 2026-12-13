// Threadsのカバー写真（雪の草原）を作る：node note/tools/cover.js
const { chromium } = require('playwright');
const path = require('path');

const W = 1600, H = 600;

// 雪のつぶ（毎回同じ配置になるように固定の乱数）
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
let flakes = '';
for (let i = 0; i < 140; i++) {
  const x = rnd() * W, y = rnd() * H * 0.85, r = 1.5 + rnd() * 4.5, o = 0.45 + rnd() * 0.5;
  flakes += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}" fill="#fff" opacity="${o.toFixed(2)}"/>`;
}

// 遠くの木（三角の重なり）
function tree(x, base, h, c) {
  const w = h * 0.42;
  let s = `<rect x="${x - h * 0.03}" y="${base - h * 0.12}" width="${h * 0.06}" height="${h * 0.14}" fill="#8a6a55"/>`;
  for (let k = 0; k < 3; k++) {
    const top = base - h + k * h * 0.22, bw = w * (0.6 + k * 0.22);
    s += `<polygon points="${x},${top} ${x - bw},${top + h * 0.42} ${x + bw},${top + h * 0.42}" fill="${c}"/>`;
    s += `<polygon points="${x},${top} ${x - bw * 0.55},${top + h * 0.2} ${x + bw * 0.55},${top + h * 0.2}" fill="#fff" opacity="0.9"/>`;
  }
  return s;
}
let trees = '';
[[1500, 360, 100], [1180, 352, 130], [1265, 366, 95], [1340, 358, 115], [760, 378, 70], [830, 384, 55]]
  .forEach(([x, b, h]) => (trees += tree(x, b, h, '#7fa6a0')));

// 足あと（左から右へ点々）
let prints = '';
for (let i = 0; i < 9; i++) {
  const x = 330 + i * 62, y = 520 - i * 9 + (i % 2 ? 10 : -6);
  prints += `<ellipse cx="${x}" cy="${y}" rx="9" ry="6" fill="#c9d9e8" opacity="0.8"/>`;
}

const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@700;800&display=swap" rel="stylesheet">
<style>html,body{margin:0}body{width:${W}px;height:${H}px;overflow:hidden}
.t{position:absolute;left:96px;top:120px;font-family:'M PLUS Rounded 1c',sans-serif;color:#5b3a29}
.t .a{font-size:30px;font-weight:700;color:#e8772e;letter-spacing:2px}
.t .b{font-size:64px;font-weight:800;margin-top:6px;text-shadow:0 2px 0 #fff}
.t .c{font-size:28px;font-weight:700;margin-top:10px;color:#6d5446}</style></head><body>
<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" style="position:absolute;inset:0">
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bcd7f0"/><stop offset="0.6" stop-color="#e6f0fa"/><stop offset="1" stop-color="#fdf3e6"/></linearGradient>
<linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4eef8"/></linearGradient>
<radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff6dc"/><stop offset="1" stop-color="#fff6dc" stop-opacity="0"/></radialGradient>
</defs>
<rect width="${W}" height="${H}" fill="url(#sky)"/>
<circle cx="1000" cy="150" r="190" fill="url(#sun)"/>
<path d="M0 330 Q250 250 520 310 T1050 290 T1600 300 V600 H0Z" fill="#dbe7f3"/>
${trees}
<path d="M0 390 Q300 340 640 385 T1250 370 T1600 380 V600 H0Z" fill="url(#g1)"/>
<path d="M0 470 Q420 430 820 470 T1600 455 V600 H0Z" fill="#ffffff"/>
${prints}
${flakes}
</svg>
<div class="t"><div class="a">いっしょに、ゆるく節約</div><div class="b">きつねのコンちゃん</div><div class="c">固定費・家計簿・冬の電気代</div></div>
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(__dirname, '..', 'images', 'threads_cover_snow.png');
  await p.screenshot({ path: out });
  await b.close();
  console.log('saved', out);
})();
