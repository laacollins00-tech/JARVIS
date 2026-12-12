/* Browser acceptance contract for the JARVIS Projection Field.
   Run with: node tests/projection_field.browser.cjs
   Requires Playwright Chromium and the Python dashboard server. */
'use strict';
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const {setTimeout:delay}=require('node:timers/promises');
const {chromium}=require('playwright');
const URL='http://127.0.0.1:18765';
// Isolated synthetic runtime; never enroll, reset or log into owner data.
const server=spawn('python',['-c',[
  'from tempfile import TemporaryDirectory',
  'from pathlib import Path',
  'from shutil import copyfile',
  'from jarvis.dashboard import Dashboard, LocalDashboardServer, Handler, ROOT',
  'with TemporaryDirectory() as directory:',
  '    root = Path(directory)',
  '    copyfile(ROOT / "project_status.json", root / "project_status.json")',
  '    server = LocalDashboardServer(("127.0.0.1", 18765), Handler)',
  '    server.app = Dashboard(root, persistent=False)',
  '    server.app.operator_sessions.enroll("synthetic browser fixture passphrase")',
  '    server.serve_forever()'
].join('\n')],{
  cwd:process.cwd(),stdio:['ignore','pipe','pipe'],env:{...process.env,PYTHONUNBUFFERED:'1'}
});
let serverError='';
server.stderr.on('data',d=>{serverError+=String(d)});
server.stdout.on('data',d=>{process.stdout.write(String(d))});
async function serverReady(){
 for(let i=0;i<80;i++){
  try{const r=await fetch(URL);if(r.ok)return}
  catch(_){}
  if(server.exitCode!==null)break;
  await delay(250);
 }
 throw Error('Dashboard did not start: '+serverError.slice(-2000));
}
function noOverlap(a,b){
 const gap=1;
 return a.x+a.width<=b.x+gap||b.x+b.width<=a.x+gap||
        a.y+a.height<=b.y+gap||b.y+b.height<=a.y+gap;
}
async function run(){
 let browser;
 try{
  await serverReady();
  browser=await chromium.launch({headless:true});
  const page=await browser.newPage({viewport:{width:1360,height:900}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(URL+'/login',{waitUntil:'domcontentloaded'});
  await page.locator('#operator-password').fill('synthetic browser fixture passphrase');
  await page.locator('#operator-login button').click();
  await page.waitForURL(URL+'/');
  await page.waitForSelector('html.jarvis-projection-ready',{timeout:15000});
  const comms=page.locator('.pj-projection[data-key="comms"]');
  const systems=page.locator('.pj-projection[data-key="systems"]');
  // Regression for removing the old spatial presentation layer: every live
  // capability must still be mounted in its projection, including workspaces
  // injected asynchronously by the research and project extension scripts.
  await page.waitForSelector('.pj-projection[data-key="projects"] #workbench',{state:'attached',timeout:15000});
  await page.waitForSelector('.pj-projection[data-key="comparison"] #research-review',{state:'attached',timeout:15000});
  const sources={
    comms:'chat',systems:'inventory',activity:'pj-activity-panel',files:'files',
    voice:'voice',research:'research',tasks:'tasks',projects:'workbench',
    memory:'memory',operations:'operations',evidence:'evidence',type:'pj-type-panel',
    build:'build',comparison:'research-review',checkpoint:'overview'
  };
  assert.equal(await page.locator('.pj-projection').count(),Object.keys(sources).length,
    'All 15 modules must remain registered');
  for(const [key,id] of Object.entries(sources)){
    const content=page.locator('.pj-projection[data-key="'+key+'"] .pj-viewport > #'+id);
    assert.equal(await content.count(),1,key+' must own its live control section');
    assert.equal(await content.getAttribute('hidden'),null,key+' source must not be hidden');
  }
  assert.equal(await page.locator('body > main').isVisible(),false,'Legacy main must be visually hidden');
  assert.equal(await page.locator('body > aside').isVisible(),false,'Legacy sidebar must be visually hidden');
  assert.equal(await page.locator('#pj-shell #chat-form').count(),1);
  assert.equal(await page.locator('#pj-shell #voice-private').count(),1);
  assert.equal(await page.locator('#pj-shell #system-stop').count(),1);
  assert.equal(await page.locator('#pj-shell #file-commit').count(),1);
  assert.equal(await page.locator('#pj-shell #research-fetch').count(),1);
  assert.equal(await page.locator('#pj-shell #task-confirm').count(),1);
  assert.equal(await page.locator('.pj-projection[data-open="true"]').count(),0,'Startup must be empty');
  assert.equal(await page.locator('#pj-idle').isVisible(),true,'Idle state must be visible');
  await page.locator('[data-quick="comms"]').click();
  await page.locator('[data-quick="systems"]').click();
  assert.equal(await comms.getAttribute('data-open'),'true');
  assert.equal(await systems.getAttribute('data-open'),'true');
  assert.equal(await page.locator('.pj-projection[data-open="true"]').count(),2);
  assert.equal(await comms.locator('#chat-form').count(),1,'Real chat form must be mounted');
  assert.equal(await systems.locator('#capabilities').count(),1,'Real capability inventory must be mounted');
  await delay(800);
  let a=await comms.boundingBox(),b=await systems.boundingBox();
  assert.ok(noOverlap(a,b),'Summoned instruments must not overlap');
  const original=b;
  await systems.locator('[data-pj-action="inspect"]').click();
  await delay(800);
  const expanded=await systems.boundingBox();
  assert.ok(expanded.width>original.width+50,'Inspect must expand width meaningfully');
  assert.ok(expanded.height>original.height,'Inspect must expand height');
  await systems.locator('[data-pj-action="inspect"]').click();
  await delay(800);
  b=await systems.boundingBox();
  assert.ok(Math.abs(b.width-original.width)<=2,'Return must restore original width');
  assert.ok(Math.abs(b.height-original.height)<=2,'Return must restore original height');
  await comms.locator('[data-pj-action="min"]').click();
  assert.equal(await comms.getAttribute('data-open'),'false','Minimization hides full projection');
  const tray=page.locator('#pj-mintray button');
  assert.equal(await tray.count(),1);
  await tray.first().click();
  assert.equal(await comms.getAttribute('data-open'),'true','Tray restores projection');
  await comms.locator('[data-pj-action="stow"]').click();
  assert.equal(await comms.getAttribute('data-open'),'false','Stow withdraws projection');
  await delay(900); // Reflow transition must finish before measuring a manual drag.
  await systems.locator('.pj-name').hover();
  const grab=await systems.locator('.pj-name').boundingBox();
  const before=await systems.boundingBox();
  await page.mouse.move(grab.x+grab.width/2,grab.y+grab.height/2);
  await page.mouse.down();
  await page.mouse.move(grab.x+grab.width/2+42,grab.y+grab.height/2+30,{steps:8});
  await page.mouse.up();
  await delay(850);
  const after=await systems.boundingBox();
  console.log('Top-edge drag coordinates:',JSON.stringify({before,after}));
  assert.ok(after.x>before.x+18,'Top-heading drag must move the instrument');
  assert.ok(after.y>before.y+12,'Top-heading drag must move vertically');
  await page.locator('#pj-toggle-editor').click();
  await page.locator('[data-edit-mode="shape"]').click();
  assert.equal(await systems.locator('.pj-shape-handles button').count(),12,'Freeform vertices available');
  assert.equal(await systems.locator('.pj-shape-handles').isVisible(),true);
  const scrollbar=await systems.locator('.pj-viewport').evaluate(n=>getComputedStyle(n).scrollbarWidth);
  assert.equal(scrollbar,'none','Scrollbars must be invisible');
  await page.locator('#pj-clear').click();
  assert.equal(await page.locator('.pj-projection[data-open="true"]').count(),0,'Clear restores empty field');
  assert.deepEqual(errors,[],'No browser JavaScript exceptions allowed');
  console.log('PASS: clean startup, real controls, auto-layout, inspect/return, minimize, stow, drag, geometry, invisible scrollbars.');
 }finally{
  if(browser)await browser.close();
  server.kill();
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});
