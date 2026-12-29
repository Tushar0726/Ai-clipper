// node video.cjs shard shards : renders the vertical tour into frames/
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const FPS=24,N=FPS*18,[,,k,n]=process.argv.map(Number);
(async()=>{fs.mkdirSync('frames',{recursive:true});
const s=http.createServer((r,o)=>{const f=path.join(__dirname,r.url.split('?')[0].replace(/^\/$/,'/index.html'));fs.readFile(f,(e,d)=>{o.writeHead(e?404:200,{'content-type':{'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg'}[path.extname(f)]||'text/plain'});o.end(d)})}).listen(0);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.route('https://cdn.jsdelivr.net/npm/three@*/**',r=>r.fulfill({path:path.join(__dirname,'node_modules/three',r.request().url().split(/three@[^/]+/)[1]),contentType:'text/javascript'}));await p.route('https://fonts.*/**',r=>r.abort());
await p.goto(`http://localhost:${s.address().port}/?capture&high`);await p.waitForFunction('window.ready',null,{timeout:240000});
for(let i=k;i<N;i+=n){const f=`frames/${String(i).padStart(4,'0')}.jpg`;if(fs.existsSync(f))continue;const t=i/FPS,e=Math.min(1,t/3.5),z=e*e*(3-2*e);
const d=await p.evaluate(([t,u,fov])=>{window.shot(t+5,u,null,fov);return document.getElementById('c').toDataURL('image/jpeg',.95)},[t,Math.max(0,(t-1)/17),39.4+8*z]);fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'))}
await b.close();s.close()})().catch(e=>{console.log(e);process.exit(1)});
