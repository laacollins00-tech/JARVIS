// Simulated browser controls: hardware acceptance is recorded separately.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const source=fs.readFileSync('jarvis/ui/voice.js','utf8');
function fixture(){
 const nodes=new Map(),events={},counts={stops:0,cancels:0,speaks:0,captures:0,posts:0};
 const $=id=>{if(!nodes.has(id))nodes.set(id,{checked:false,disabled:false,textContent:'',pause(){},removeAttribute(){},setPointerCapture(){}});return nodes.get(id);};
 $('voice-audience').checked=true;$('answer').textContent='A local reply.';
 const stream={getTracks:()=>[{stop(){counts.stops++;}}]};
 const synth={getVoices:()=>[{localService:true,lang:'en-US',name:'Test voice'}],cancel(){counts.cancels++;},speak(){counts.speaks++;}};
 const sandbox={$ ,chatToken:'test',chatBusy:false,AbortController,URL:{revokeObjectURL(){}},
  setTimeout:()=>1,clearTimeout(){},btoa:s=>Buffer.from(s,'binary').toString('base64'),
  window:{speechSynthesis:synth,addEventListener:(k,v)=>events[k]=v},document:{hidden:false,addEventListener:(k,v)=>events[k]=v},
  navigator:{mediaDevices:{getUserMedia:async()=>{counts.captures++;return stream;}}},
  AudioContext:class{constructor(){this.sampleRate=16000;}async resume(){}async close(){}createMediaStreamSource(){return {connect(){}};}createScriptProcessor(){return {connect(){},disconnect(){}};}},
  SpeechSynthesisUtterance:class{constructor(text){this.text=text;}},
  post:async()=>{counts.posts++;return {text:'review me',confidence:.6};}};
 const context=vm.createContext(sandbox);vm.runInContext(source,context);
 return {context,run:s=>vm.runInContext(s,context),$,events,counts,sandbox,stream,synth};
}
(async()=>{
 const results=[];
 async function test(name,fn){await fn();results.push(name);}
 await test('permission denial leaves text fallback',async()=>{const f=fixture();f.sandbox.navigator.mediaDevices.getUserMedia=async()=>{throw Error('denied');};await f.run('beginVoice()');assert.match(f.$('voice-status').textContent,/Text chat remains/);assert.equal(f.counts.posts,0);});
 await test('private mode releases microphone and cancels speech',async()=>{const f=fixture();await f.run('beginVoice()');f.$('voice-private').checked=true;f.$('voice-private').onchange();assert.equal(f.counts.stops,1);assert.ok(f.counts.cancels>=2);assert.equal(f.$('voice-hold').disabled,true);});
 await test('hidden tab releases microphone',async()=>{const f=fixture();await f.run('beginVoice()');f.sandbox.document.hidden=true;f.events.visibilitychange();assert.equal(f.counts.stops,1);});
 await test('permission response after Stop cannot restart capture',async()=>{const f=fixture();let resolve;f.sandbox.navigator.mediaDevices.getUserMedia=()=>new Promise(r=>resolve=r);const pending=f.run('beginVoice()');f.run('stopVoice()');resolve(f.stream);await pending;assert.equal(f.counts.stops,1);assert.equal(f.run('voiceContext'),null);});
 await test('audience withdrawal cancels playback',async()=>{const f=fixture();await f.$('voice-speak').onclick();assert.equal(f.counts.speaks,1);const before=f.counts.cancels;f.$('voice-audience').checked=false;f.$('voice-audience').onchange();assert.equal(f.counts.cancels,before+1);});
 await test('remote-only voices fail without fallback',async()=>{const f=fixture();f.synth.getVoices=()=>[{localService:false,lang:'en-US'}];await f.$('voice-speak').onclick();assert.equal(f.counts.speaks,0);assert.match(f.$('voice-status').textContent,/No installed local/);});
 await test('Stop during stalled request suppresses late speech',async()=>{const f=fixture();let resolve;f.sandbox.post=()=>new Promise(r=>resolve=r);const pending=f.$('voice-speak').onclick();f.run('stopVoice()');resolve({text:'late'});await pending;assert.equal(f.counts.speaks,0);});
 await test('recording does not overlap itself or busy reasoning',async()=>{const f=fixture();f.sandbox.chatBusy=true;await f.run('beginVoice()');assert.equal(f.counts.captures,0);f.sandbox.chatBusy=false;await f.run('beginVoice()');await f.run('beginVoice()');assert.equal(f.counts.captures,1);});
 await test('transcript review never auto submits to chat',async()=>{const f=fixture();f.run("voiceTranscript='correct this'");f.$('voice-use').onclick();assert.equal(f.$('prompt').value,'correct this');assert.equal(f.counts.posts,0);});
 console.log(JSON.stringify({passed:results.length,scope:'Simulated browser controls; not acoustic or permission-dialog hardware evidence',checks:results},null,2));
})().catch(e=>{console.error(e);process.exitCode=1;});
