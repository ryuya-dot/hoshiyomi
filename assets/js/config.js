/**
 * サイト設定（収益化まわりはすべてここで管理）
 * ------------------------------------------------------------
 * 公開前に以下を書き換えてください:
 *  1. SITE_URL         … 公開URL（シェア文・OGPに使用）
 *  2. ADSENSE_CLIENT   … Google AdSense の ca-pub-XXXX（審査通過後）
 *  3. AFFILIATES       … A8.net / もしもアフィリエイト等で取得したリンク
 */
window.SITE_CONFIG = {
  SITE_NAME: "星読みの小部屋",
  SITE_URL: "https://ryuya-dot.github.io/hoshiyomi/",
  // Threadsアカウント（フォロー導線に使用）
  THREADS_URL: "https://www.threads.com/@hoshiyomi_noir",
  THREADS_NAME: "@hoshiyomi_noir",

  // AdSense 審査通過後に "ca-pub-xxxxxxxxxxxxxxxx" を設定。空なら広告枠はプレースホルダ表示（本番では非表示）
  ADSENSE_CLIENT: "",
  // 広告枠ごとのスロットID（AdSense管理画面で発行）
  AD_SLOTS: { top: "", middle: "", bottom: "" },
  // true にすると未設定の広告枠を点線で表示（レイアウト確認用）
  SHOW_AD_PLACEHOLDERS: false,

  /**
   * アフィリエイト導線。占い結果の直後（最も関心が高いタイミング）に表示されます。
   * url が空のものは表示されません。
   * 例: 電話占い・チャット占いの無料登録案件は1件 数千円の成果報酬が一般的。
   *
   * 【紹介文のルール】景品表示法・ステマ規制・ASP規約対策
   *  - 効果を言い切らない（×「必ず当たる」「運気が上がる」「復縁できる」）
   *  - 「初回無料」「24時間対応」などの条件は、提携案件の公式情報で確認できたものだけ書く
   *  - 不安をあおらない（×「今すぐ相談しないと手遅れ」）
   */
  AFFILIATES: [
    {
      id: "phone",
      label: "PR",
      title: "プロの占い師にじっくり相談してみる",
      text: "恋愛や仕事の悩みを、プロの占い師に電話で相談できるサービスです。",
      cta: "詳しく見てみる",
      url: "",
      tags: ["love", "general", "work"],
    },
    {
      // A8.net：ココナラ占い（メール相談）素材ID 006
      id: "coconala",
      label: "PR",
      title: "電話が苦手なら、メールでじっくり相談",
      text: "ココナラ占いでは、占い師やカウンセラーに恋愛・仕事・人間関係の悩みをメールで相談できます。",
      cta: "ココナラ占いを見てみる",
      url: "https://px.a8.net/svt/ejp?a8mat=4BIO5N+786G4Y+2PEO+1BNYOY",
      // 表示回数計測用の1x1画像（A8.netの素材に含まれるもの）
      pixel: "https://www11.a8.net/0.gif?a8mat=4BIO5N+786G4Y+2PEO+1BNYOY",
      tags: ["love", "general", "work"],
    },
    {
      id: "stone",
      label: "PR",
      title: "今日のラッキーカラーのアクセサリー",
      text: "ラッキーカラーに合わせて選べるアクセサリー。",
      cta: "アクセサリーを見る",
      url: "",
      tags: ["money", "general"],
    },
  ],
};
