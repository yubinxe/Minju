const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1700,height:1200}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
for(const f of process.argv.slice(2)){await p.goto('http://127.0.0.1:8765/view.html?f='+f);await p.waitForFunction(()=>window.done,null,{timeout:30000}).catch(()=>{});
console.log(f,await p.title(),errs.join(' | ')||'no errors');await p.screenshot({path:f+'.png',fullPage:true});}
await b.close();})();
