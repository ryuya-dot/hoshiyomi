/* 共通ユーティリティ: 日付シード乱数・シェア・広告枠・アフィリエイト枠 */
(function () {
  const C = window.SITE_CONFIG || {};

  /** 文字列 → 32bitハッシュ */
  function hash(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  /** シード付き乱数（同じシード → 同じ結果。「今日の運勢」が1日中ブレない） */
  function rng(seed) {
    let a = typeof seed === "number" ? seed : hash(String(seed));
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /** 日本時間の YYYY-MM-DD */
  function todayKey(offsetDays = 0) {
    const d = new Date(Date.now() + 9 * 3600 * 1000 + offsetDays * 86400000);
    return d.toISOString().slice(0, 10);
  }

  function todayLabel() {
    const [y, m, d] = todayKey().split("-").map(Number);
    const w = "日月火水木金土"[new Date(Date.UTC(y, m - 1, d)).getUTCDay()];
    return `${y}年${m}月${d}日(${w})`;
  }

  function pick(arr, r) {
    return arr[Math.floor(r() * arr.length)];
  }

  function shuffle(arr, r) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(r() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function stars(n) {
    return "★".repeat(n) + "☆".repeat(5 - n);
  }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  }

  /** シェアボタン（拡散＝集客の要） */
  function shareButtons(text, path) {
    const url = (C.SITE_URL || location.href).replace(/\/$/, "/") + (path || "");
    const full = `${text}\n${url}`;
    const enc = encodeURIComponent;
    return `
      <div class="share">
        <span class="share-label">結果をシェア</span>
        <a class="btn-share x" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text=${enc(full)}">X</a>
        <a class="btn-share threads" target="_blank" rel="noopener" href="https://www.threads.net/intent/post?text=${enc(full)}">Threads</a>
        <a class="btn-share line" target="_blank" rel="noopener" href="https://social-plugins.line.me/lineit/share?url=${enc(url)}&text=${enc(text)}">LINE</a>
      </div>`;
  }

  /** アフィリエイト枠（url未設定のものは出さない） */
  function affiliateBox(tag) {
    const list = (C.AFFILIATES || []).filter((a) => a.url && (!tag || a.tags.includes(tag)));
    if (!list.length) return "";
    return list
      .slice(0, 2)
      .map(
        (a) => `
        <aside class="aff">
          <span class="aff-label">${esc(a.label)}</span>
          <p class="aff-title">${esc(a.title)}</p>
          <p class="aff-text">${esc(a.text)}</p>
          <a class="btn aff-cta" href="${esc(a.url)}" target="_blank" rel="nofollow sponsored noopener" data-aff="${esc(a.id)}">${esc(a.cta)}</a>
          ${a.pixel ? `<img border="0" width="1" height="1" src="${esc(a.pixel)}" alt="" style="position:absolute;opacity:0">` : ""}
        </aside>`
      )
      .join("");
  }

  /** Threadsフォロー枠（ノワール） */
  function followBox(text) {
    if (!C.THREADS_URL) return "";
    return `
      <aside class="card follow">
        <p style="margin:0">🐈‍⬛ <b>${esc(text || "明日のランキングは、朝7時にThreadsで届けるよ")}</b></p>
        <p style="margin:4px 0 12px;color:var(--muted);font-size:0.9rem">星を読む黒猫ノワールが、毎朝ランキング・毎晩タロットを投稿中（${esc(C.THREADS_NAME || "")}）。</p>
        <a class="btn secondary" style="width:100%" href="${esc(C.THREADS_URL)}" target="_blank" rel="noopener">Threadsでフォローする</a>
      </aside>`;
  }

  /** AdSense 読み込み & 広告枠描画 */
  function initAds() {
    const slots = document.querySelectorAll(".ad-slot");
    if (C.ADSENSE_CLIENT) {
      const s = document.createElement("script");
      s.async = true;
      s.crossOrigin = "anonymous";
      s.src = `https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${C.ADSENSE_CLIENT}`;
      document.head.appendChild(s);
      slots.forEach((el) => {
        const slot = (C.AD_SLOTS || {})[el.dataset.slot] || "";
        el.innerHTML = `<ins class="adsbygoogle" style="display:block" data-ad-client="${C.ADSENSE_CLIENT}" ${
          slot ? `data-ad-slot="${slot}"` : ""
        } data-ad-format="auto" data-full-width-responsive="true"></ins>`;
        (window.adsbygoogle = window.adsbygoogle || []).push({});
      });
    } else if (C.SHOW_AD_PLACEHOLDERS) {
      slots.forEach((el) => (el.innerHTML = `<div class="ad-placeholder">広告枠 (${el.dataset.slot})</div>`));
    } else {
      slots.forEach((el) => el.remove());
    }
  }

  /** ヘッダー/フッター共通 */
  function initLayout() {
    document.querySelectorAll("[data-site-name]").forEach((el) => (el.textContent = C.SITE_NAME));
    const y = document.getElementById("year");
    if (y) y.textContent = new Date().getFullYear();
    const here = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav a").forEach((a) => {
      if (a.getAttribute("href") === here) a.classList.add("active");
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initLayout();
    initAds();
  });

  window.Fortune = { hash, rng, todayKey, todayLabel, pick, shuffle, stars, esc, shareButtons, affiliateBox, followBox };
})();
