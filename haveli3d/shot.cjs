// node shot.cjs name [query] [w] [h] [json camera] : still render for checking
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const [,,name,q='high',w=1344,h=756,...cams]=process.argv;
const s=http.createServer((r,o)=>{const f=path.join(__dirname,decodeURI(r.url.split('?')[0]).replace(/^\/$/,'/index.html'));fs.readFile(f,(e,d)=>{o.writeHead(e?404:200,{'content-type':{'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg'}[path.extname(f)]||'text/plain'});o.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:+w,height:+h}});
p.on('console',m=>['error','warning'].includes(m.type())&&!/GPU stall|swiftshader/i.test(m.text())&&console.log(m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERR',e.stack));
await p.route('https://cdn.jsdelivr.net/npm/three@*/**',r=>r.fulfill({path:path.join(__dirname,'node_modules/three',r.request().url().split(/three@[^/]+/)[1]),contentType:'text/javascript'}));await p.route('https://fonts.*/**',r=>r.abort());
fs.mkdirSync('shots',{recursive:true});let t=Date.now();await p.goto(`http://localhost:${s.address().port}/?capture&${q}`);await p.waitForFunction('window.ready',null,{timeout:240000});console.log('ready',Date.now()-t);
for(const [i,c] of (cams.length?cams:['0']).entries()){t=Date.now();const a=JSON.parse(c);const n=await p.evaluate(a=>window.shot(3+Math.random(),typeof a==='number'?a:null,typeof a==='number'?null:a),a);await p.screenshot({path:`shots/${name}${i}.png`,timeout:240000});console.log(i,'ms',Date.now()-t,n)}
await b.close();s.close()})().catch(e=>{console.log(e);process.exit(1)});
