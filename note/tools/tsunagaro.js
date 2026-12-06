const { chromium } = require('playwright');
const fs=require('fs'), path=require('path');
const dir=path.join(__dirname,'..','images');
const fox='data:image/png;base64,'+fs.readFileSync(path.join(dir,'fox.png')).toString('base64');
const html=`<!doctype html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;800&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:'M PLUS Rounded 1c','IPAGothic',sans-serif;background:#FFF6E5;color:#4A2E1A;overflow:hidden;position:relative}
.dots{position:absolute;inset:0;background-image:radial-gradient(#F6D9A8 3px,transparent 3px);background-size:40px 40px;opacity:.7}
.card{position:absolute;left:60px;top:60px;right:60px;bottom:60px;background:#fff;border-radius:48px;box-shadow:0 12px 0 #F0C98A;display:flex;flex-direction:column;align-items:center;padding:70px 70px 0}
.fox{width:260px;height:260px;border-radius:50%;box-shadow:0 0 0 12px #FFE2B8}
.kick{margin-top:44px;background:#E8772E;color:#fff;font-weight:800;font-size:40px;padding:10px 34px;border-radius:999px}
h1{margin-top:26px;font-weight:800;font-size:96px;line-height:1.15;text-align:center}h1 em{font-style:normal;color:#E8772E}
.list{margin-top:44px;display:grid;grid-template-columns:1fr 1fr;gap:18px 22px;width:100%}
.list span{border:4px solid #E8772E;color:#C55A11;font-weight:800;font-size:36px;padding:14px 10px;border-radius:20px;text-align:center}
.foot{margin-top:46px;font-weight:500;font-size:38px;color:#7A5536;text-align:center;line-height:1.5}
</style><div class=dots></div><div class=card><img class=fox src="${fox}"><div class=kick>コン｜節約ぎつね</div>
<h1>節約仲間、<br><em>つながろう！</em></h1>
<div class=list><span>家計簿つけてる</span><span>固定費見直し中</span><span>ポイ活好き</span><span>一人暮らし</span><span>貯金がんばり中</span><span>節約はじめたて</span></div>
<div class=foot>ひとつでも当てはまったら<br>コメントで「🦊」ください！</div></div>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
await p.setContent(html,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:path.join(dir,'threads_tsunagaro.png')});await b.close();console.log('ok')})();
