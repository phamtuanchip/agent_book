// Node 22+, Chromium DevTools pipe, no network or npm dependencies.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {spawn} = require('node:child_process');
const dir = path.resolve(__dirname,'../docs');
const chrome = [process.env.CHROME_PATH,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(x=>x && fs.existsSync(x));
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'agent-book-qa-'));
const browser=spawn(chrome,['--headless=new','--disable-gpu','--remote-debugging-pipe','--user-data-dir='+profile],{stdio:['ignore','ignore','ignore','pipe','pipe']});
let id=0, buffer='';
const pending=new Map();
browser.stdio[4].on('data',data=>{
  buffer+=data.toString();
  let n;
  while((n=buffer.indexOf('\0'))>=0){
    const m=JSON.parse(buffer.slice(0,n));buffer=buffer.slice(n+1);
    const p=pending.get(m.id);
    if(p){pending.delete(m.id);m.error?p.reject(Error(m.error.message)):p.resolve(m.result);}
  }
});
function send(method,params={},sessionId){
  const req={id:++id,method,params,sessionId};
  return new Promise((resolve,reject)=>{
    pending.set(req.id,{resolve,reject});browser.stdio[3].write(JSON.stringify(req)+'\0');
  });
}
async function run(){
  const {targetId}=await send('Target.createTarget',{url:'about:blank'});
  const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
  const call=(m,p)=>send(m,p,sessionId);
  for(const width of [360,1280]){
    await call('Emulation.setDeviceMetricsOverride',{width,height:850,deviceScaleFactor:1,mobile:false});
    for(const file of fs.readdirSync(dir).filter(x=>x.endsWith('.html'))){
      const url=pathToFileURL(path.join(dir,file)).href;
      await call('Page.navigate',{url});
      let ready=false;
      for(let i=0;i<80 && !ready;i++){
        await new Promise(r=>setTimeout(r,30));
        const r=await call('Runtime.evaluate',{expression:'document.readyState==="complete" && location.href==='+JSON.stringify(url)});
        ready=r.result.value;
      }
      if(!ready)throw Error('Load failed '+file);
      const {result}=await call('Runtime.evaluate',{expression:`({
        overflow:document.documentElement.scrollWidth>innerWidth,
        broken:[...document.images].filter(i=>!i.naturalWidth).length,
        overlap:(()=>{const c=document.querySelector('.cover');return c && document.querySelector('.cover-text').getBoundingClientRect().bottom>c.getBoundingClientRect().top+c.clientHeight*.32})()
      })`,returnByValue:true});
      const v=result.value;
      if(v.overflow||v.broken||v.overlap)throw Error(file+' @'+width+' '+JSON.stringify(v));
    }
    console.log('Layout and images OK at '+width+'px');
  }
}
const timeout=setTimeout(()=>{console.error('QA timeout');browser.kill();process.exit(1)},60000);
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{clearTimeout(timeout);await send('Browser.close');});
