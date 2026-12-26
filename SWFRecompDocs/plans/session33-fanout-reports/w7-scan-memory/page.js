// page.js URLDIR PAGE EDGES OUT [--frames N] [--cap N] [--ms N] [--step N] [--secs N]: GPU buffers and heap of a page
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [d,pagefile,edges,out,...r]=process.argv.slice(2),o={};for(let i=0;i<r.length;i+=2)o[r[i].slice(2)]=+r[i+1];
const mime={'.html':'text/html','.js':'text/javascript','.wasm':'application/wasm'};
const srv=http.createServer((q,a)=>{const f=path.join(d,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{if(e){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});a.end(b)})});
const INIT=`(()=>{const P=window.__m={live:0,peak:0,n:0,tex:0,big:[],lost:null,frames:0,sub:0};
const cb=GPUDevice.prototype.createBuffer;GPUDevice.prototype.createBuffer=function(x){const b=cb.call(this,x);P.live+=x.size;P.n++;P.peak=Math.max(P.peak,P.live);if((x.label||'')=='vertex_buffer')P.big.push(x.size);b.__s=x.size;return b};
const db=GPUBuffer.prototype.destroy;GPUBuffer.prototype.destroy=function(){if(this.__s){P.live-=this.__s;this.__s=0}return db.call(this)};
const px={'r8unorm':1,'rgba8unorm':4,'bgra8unorm':4,'depth24plus-stencil8':4,'rgba16float':8};
const ct=GPUDevice.prototype.createTexture;GPUDevice.prototype.createTexture=function(x){const s=x.size,w=s.width??s[0],h=(s.height??s[1])||1,l=(s.depthOrArrayLayers??s[2])||1;P.tex+=w*h*l*(x.sampleCount||1)*(px[x.format]||4);return ct.call(this,x)};
const rd=GPUAdapter.prototype.requestDevice;GPUAdapter.prototype.requestDevice=function(x){return rd.call(this,x).then(v=>{v.lost.then(i=>P.lost=i.message);v.addEventListener('uncapturederror',e=>{P.err=(P.err||'')+e.error.message.slice(0,200)+'|'});return v})};
P.shots=[];let cv=null,fresh=0;const pr=GPUCanvasContext.prototype.getCurrentTexture;GPUCanvasContext.prototype.getCurrentTexture=function(){P.frames++;cv=this.canvas;fresh=1;return pr.call(this)};
const sb=GPUQueue.prototype.submit;GPUQueue.prototype.submit=function(x){const r=sb.call(this,x);if(P.want&&fresh&&x.some(c=>(c.__l||'')=='f')){fresh=0;const u=cv.toDataURL('image/png');P.shots.push([u,P.big.length])}return r};
const cc=GPUDevice.prototype.createCommandEncoder;GPUDevice.prototype.createCommandEncoder=function(d){const e=cc.call(this,d);if(d&&d.label=='frame_encoder'){const f=e.finish.bind(e);e.finish=a=>{const c=f(a);c.__l='f';return c}}return e};})()`;
const S=()=>({gpu:__m.live,peak:__m.peak,vb:__m.big,tex:__m.tex,frames:__m.frames,heap:Module.HEAPU8.length,lost:__m.lost,err:__m.err});
const MB=v=>(v/1048576).toFixed(2);
srv.listen(0,'127.0.0.1',async()=>{const b=await chromium.launch({args:["--enable-unsafe-webgpu","--ignore-gpu-blocklist","--enable-unsafe-swiftshader","--no-sandbox","--enable-features=Vulkan","--use-vulkan=swiftshader","--use-angle=swiftshader"]});
const log=[],res={};let g;try{g=await b.newPage();g.on('console',m=>log.push(m.text()));g.on('pageerror',e=>log.push('PAGEERROR '+e));
await g.addInitScript(INIT);await g.goto(`http://127.0.0.1:${srv.address().port}/${pagefile}${edges!='-'?'?edges='+edges:''}`);
const B='#btn-run, #start, button';
await g.waitForFunction(()=>{const b=document.querySelector('#btn-run, #start, button');return window.Module&&Module.HEAPU8&&(!b||!b.disabled)},null,{timeout:60000});
res.load=await g.evaluate(S);if(o.cap)await g.evaluate(()=>{__m.want=1});if(o.nogpu)await g.evaluate(()=>{GPUQueue.prototype.submit=function(){}});if(o.ms)await g.evaluate(ms=>Module.ccall('dbgSetFrameCapMs',null,['number'],[ms]),o.ms||1500);
if(await g.locator(B).count())await g.locator(B).first().click({timeout:5000}).catch(e=>log.push('CLICK '+e.message));
await g.waitForFunction(()=>__m.frames>=1,null,{timeout:60000});res.first=await g.evaluate(S);
if(o.cap){const t=Date.now();while(Date.now()-t<50000&&await g.evaluate(()=>__m.shots.length)<o.cap)await g.waitForTimeout(200);const sh=await g.evaluate(()=>__m.shots);sh.forEach((x,i)=>fs.writeFileSync(`${out}.cap${String(i).padStart(2,'0')}.b${x[1]}.png`,Buffer.from(x[0].split(',')[1],'base64')))}
const t=Date.now();while(o.frames&&Date.now()-t<(o.secs||50)*1000&&await g.evaluate(()=>__m.frames)<o.frames)await g.waitForTimeout(200);
res.end=await g.evaluate(S);await g.screenshot({path:out+'.png',timeout:15000}).catch(()=>{});}catch(e){log.push('DRIVER '+e.message);console.log('ERR',e.message.slice(0,300))}
await b.close();srv.close();fs.writeFileSync(out+'.console',log.join('\n'));fs.writeFileSync(out+'.json',JSON.stringify(res));
console.log(out);for(const k in res){const r=res[k];console.log(`   ${k}: frames ${r.frames} heap ${MB(r.heap)} gpu ${MB(r.gpu)} (peak ${MB(r.peak)}) tex ${MB(r.tex)} vb [${r.vb.map(MB)}] ${r.lost||''} ${r.err||''}`)}process.exit(0)});
