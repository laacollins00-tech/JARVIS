/* Browser acceptance: local diagnostic never starts without explicit click. */
'use strict';
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const {setTimeout:delay}=require('node:timers/promises');
const {chromium}=require('playwright');

const URL='http://127.0.0.1:8765';
const server=spawn('python',['-c','from jarvis.dashboard import serve; serve(8765)'],{
  cwd:process.cwd(),stdio:['ignore','pipe','pipe'],env:{...process.env,PYTHONUNBUFFERED:'1'}
});
let serverError='';
server.stderr.on('data',d=>serverError+=String(d));
async function ready(){
 for(let i=0;i<80;i++){
   try{const r=await fetch(URL);if(r.ok)return}
   catch(_){}
   if(server.exitCode!==null)break;
   await delay(250);
 }
 throw Error('Dashboard start failed: '+serverError.slice(-1200));
}
async function run(){
 let browser;
 try{
   await ready();
   browser=await chromium.launch({headless:true});
   const page=await browser.newPage({viewport:{width:1360,height:900}});
   const errors=[];let started=false,postCount=0,pollCount=0;
   page.on('pageerror',e=>errors.push(e.message));
   await page.route('**/api/brain-diagnostic',route=>{
     const request=route.request(),method=request.method();
     if(method==='POST'){
       const body=request.postDataJSON();
       assert.deepEqual(body,{action:'start'},'Only fixed start action may be sent');
       postCount++;
       started=true;
       return route.fulfill({status:200,contentType:'application/json',
         body:JSON.stringify({state:'running',model:'gemma4:e4b-it-q4_K_M',
           stage:'first_generation',message:'Synthetic generation running',
           generation_tested:false,tools_executed:false,private_data_used:false,
           production_qualified:false})});
     }
     assert.equal(method,'GET','Only read-only polling allowed');
     if(started)pollCount++;
     const passed=started&&pollCount>=2;
     return route.fulfill({status:200,contentType:'application/json',
       body:JSON.stringify(passed?{
         state:'passed',model:'gemma4:e4b-it-q4_K_M',message:'Synthetic probe complete.',
         generation_tested:true,tools_executed:false,private_data_used:false,
         production_qualified:false,first_seconds:10.4,first_output_tokens:14,
         first_tokens_per_second:1.35,followup_seconds:6.8,
         followup_output_tokens:2,followup_tokens_per_second:.29,
         total_seconds:17.2,total_input_tokens:77,total_output_tokens:16,
         continuity_passed:true
       }:{
         state:started?'running':'idle',model:'gemma4:e4b-it-q4_K_M',
         message:started?'Running':'No diagnostic yet.',
         generation_tested:false,tools_executed:false,private_data_used:false,
         production_qualified:false
       })});
   });
   await page.goto(URL,{waitUntil:'domcontentloaded'});
   await page.waitForSelector('html.jarvis-projection-ready',{timeout:15000});
   const comms=page.locator('.pj-projection[data-key="comms"]');
   assert.equal(await comms.locator('#brain-diag-start').count(),1);
   assert.equal(postCount,0,'Page load must not run the model');
   await page.locator('[data-quick="comms"]').click();
   await comms.locator('#brain-diag-start').click();
   await page.waitForFunction(()=>
     document.querySelector('#brain-diag-status')?.textContent.includes('PASSED'),
     {timeout:15000}
   );
   assert.equal(postCount,1,'Exactly one explicit inference request');
   const report=await comms.locator('#brain-diag-results').textContent();
   assert.match(report,/First generation: 10.4 s/);
   assert.match(report,/Follow-up token rate: 0.29 tokens\/s/);
   assert.match(report,/Fictional two-turn continuity: PASS/);
   assert.match(report,/Production qualified: no/);
   assert.equal(await comms.locator('#brain-diag-cancel').isDisabled(),true);
   assert.deepEqual(errors,[]);
   console.log('PASS: explicit diagnostic, read-only polling, two-turn metrics, no implicit generation.');
 }finally{
   if(browser)await browser.close();
   server.kill();
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});
