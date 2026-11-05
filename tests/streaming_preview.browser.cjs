/* Browser acceptance: Communications shows generated text, never tools. */
'use strict';
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const {setTimeout:delay}=require('node:timers/promises');
const {chromium}=require('playwright');

const URL='http://127.0.0.1:8765';
const server=spawn('python',['-c','from jarvis.dashboard import serve; serve(8765)'],{
  cwd:process.cwd(),stdio:['ignore','pipe','pipe'],
  env:{...process.env,PYTHONUNBUFFERED:'1'}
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
    const errors=[];let streamRequests=0;
    page.on('pageerror',error=>errors.push(error.message));
    page.route('**/api/chat-preview-stream',route=>{
      streamRequests++;
      const req=route.request();
      assert.equal(req.method(),'POST');
      const post=req.postDataJSON();
      assert.equal(post.prompt,'Compare two fictional machines.');
      assert.equal(typeof post.session,'string');
      assert.equal(Object.keys(post).length,2,'No tools, remote provider or privileges');
      assert.equal(new globalThis.URL(req.url()).hostname,'127.0.0.1');
      const result={answer:'First machine works. Second machine works.',
        history:'Recent temporary turns are included. No private memory or tools were accessed.',
        model:'gemma4:e4b-it-q4_K_M',mode:'text_only_preview',
        tools_executed:false,automatic_retry:false,unverified_generated_text:true,
        usage:{input_tokens:20,output_tokens:10}};
      const frames=[
        {type:'delta',text:'First machine works.'},
        {type:'delta',text:' Second machine works.'},
        {type:'complete',result}
      ];
      return route.fulfill({status:200,contentType:'application/x-ndjson',
        body:frames.map(x=>JSON.stringify(x)).join('\n')+'\n'});
    });
    await page.goto(URL,{waitUntil:'domcontentloaded'});
    await page.waitForSelector('html.jarvis-projection-ready',{timeout:15000});
    assert.equal(streamRequests,0,'Opening the app must not start generation');
    await page.locator('[data-quick="comms"]').click();
    const comms=page.locator('.pj-projection[data-key="comms"]');
    await comms.locator('#prompt').fill('Compare two fictional machines.');
    await comms.locator('#send').click();
    await page.waitForFunction(()=>
      document.querySelector('#answer')?.textContent.includes(
        'Generated text is not verified evidence of any external action.'),null,{timeout:15000});
    const answer=await comms.locator('#answer').textContent();
    assert.match(answer,/First machine works. Second machine works./);
    assert.equal(streamRequests,1,'Exactly one explicit text-only generation');
    assert.deepEqual(errors,[],'No client-side exceptions');
    console.log('PASS: streaming conversation UI, explicit opt-in, no tool execution.');
  }finally{
    if(browser)await browser.close();
    server.kill();
  }
}
run().catch(error=>{console.error(error);process.exitCode=1});
