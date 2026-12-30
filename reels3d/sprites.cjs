// node sprites.cjs jobs.json outdir : draws each subtitle state (words, which one is being spoken, style) as a transparent 1080 px wide PNG
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const J=JSON.parse(fs.readFileSync(process.argv[2])),O=process.argv[3],b64=f=>fs.readFileSync(path.join(__dirname,'fonts',f)).toString('base64');
const face=(n,f,w,r)=>`@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${b64(f)});${r?`unicode-range:${r}`:''}}`;
const css=face('B','baloo-2-devanagari-800-normal.woff2',800,'U+0900-097F,U+200C-200D,U+25CC')+face('B','baloo-2-latin-800-normal.woff2',800,'U+0000-00FF,U+2013-2026')+face('P','poppins-latin-900-normal.woff2',900)+`
*{margin:0;box-sizing:border-box}body{background:transparent}#c{width:1080px;height:520px;display:flex;align-items:center;justify-content:center;text-align:center}
p{max-width:960px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center}span{white-space:nowrap;paint-order:stroke fill;color:#fff}
.a p{font:800 92px/1.18 B;gap:4px 10px}.a span{padding:8px 18px 0;border-radius:22px;-webkit-text-stroke:16px #000;filter:drop-shadow(0 7px 0 rgba(0,0,0,.55))}.a .on{background:#ffd400;color:#111;-webkit-text-stroke:0}
.b p{font:800 118px/1.12 B;gap:0 26px;transform:rotate(-2deg)}.b span{-webkit-text-stroke:24px #000;filter:drop-shadow(0 10px 0 #000)}.b .key{font-size:178px;color:#ffe100}.b .red{font-size:178px;color:#ff3b30}
.c p{font:900 84px/1.2 P;gap:2px 22px;text-transform:uppercase}.c span{-webkit-text-stroke:18px #000;filter:drop-shadow(0 6px 0 rgba(0,0,0,.6))}.c .on{color:#35ff6b;transform:scale(1.12)}`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:520}});await p.setContent(`<style>${css}</style><div id=c></div>`);fs.mkdirSync(O,{recursive:true});
await p.evaluate(()=>Promise.all(['800 90px B','900 90px P'].map(f=>document.fonts.load(f,'दर्द A'))));
for(const j of J){await p.evaluate(j=>{const c=document.getElementById('c');c.className=j.st;const q=document.createElement('p');j.w.forEach((w,i)=>{const s=document.createElement('span');s.textContent=w.replace(/^[*!]/,'');s.className=(i===j.on?'on ':'')+(w[0]==='*'?'key':w[0]==='!'?'red':'');q.append(s)});c.replaceChildren(q)},j);await p.screenshot({path:`${O}/${j.id}.png`,omitBackground:true})}
await b.close()})();
