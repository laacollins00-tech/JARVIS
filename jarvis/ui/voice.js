'use strict';
let voiceGeneration=0,voiceStream=null,voiceContext=null,voiceNode=null,voiceChunks=[],voiceFrames=0,voiceTimer=null,voiceAbort=null,voiceHeld=false,voiceTranscript='',voiceUrl=null;
const voiceAllowed=()=>!$('voice-private').checked&&$('voice-audience').checked;
function voiceControls(){const blocked=!voiceAllowed();$('voice-hold').disabled=blocked;$('voice-speak').disabled=blocked;if(blocked)stopVoice();}
function stopCapture(){
  clearTimeout(voiceTimer);voiceTimer=null;
  if(voiceStream)voiceStream.getTracks().forEach(t=>t.stop());voiceStream=null;
  if(voiceNode){voiceNode.disconnect();voiceNode.onaudioprocess=null;}voiceNode=null;
  if(voiceContext)voiceContext.close().catch(()=>{});voiceContext=null;
}
function stopVoice(){
  voiceGeneration++;voiceHeld=false;stopCapture();voiceChunks=[];voiceFrames=0;
  if(voiceAbort)voiceAbort.abort();voiceAbort=null;
  if(window.speechSynthesis)window.speechSynthesis.cancel();
  $('voice-audio').pause();$('voice-audio').removeAttribute('src');$('voice-audio').hidden=true;
  if(voiceUrl)URL.revokeObjectURL(voiceUrl);voiceUrl=null;
  $('voice-status').textContent='Voice stopped. Microphone off; playback stopped.';
}
function wavClip(chunks,rate){
  const frames=chunks.reduce((n,c)=>n+c.length,0),input=new Float32Array(frames);let offset=0;
  for(const c of chunks){input.set(c,offset);offset+=c.length;}
  const count=Math.min(240000,Math.floor(frames*16000/rate)),buffer=new ArrayBuffer(44+count*2),v=new DataView(buffer);
  const label=(at,s)=>{for(let i=0;i<s.length;i++)v.setUint8(at+i,s.charCodeAt(i));};
  label(0,'RIFF');v.setUint32(4,36+count*2,true);label(8,'WAVE');label(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);label(36,'data');v.setUint32(40,count*2,true);
  for(let i=0;i<count;i++){const x=Math.max(-1,Math.min(1,input[Math.floor(i*rate/16000)]||0));v.setInt16(44+i*2,Math.round(x*(x<0?32768:32767)),true);}
  let binary='';for(const b of new Uint8Array(buffer))binary+=String.fromCharCode(b);return btoa(binary);
}
async function beginVoice(){
  if(voiceHeld||voiceAbort||!voiceAllowed()||!chatToken||chatBusy)return;
  stopVoice();voiceHeld=true;const generation=voiceGeneration;
  $('voice-status').textContent='Waiting for microphone permission. Keep holding to record.';
  try{
    const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true},video:false});
    if(generation!==voiceGeneration||!voiceHeld||!voiceAllowed()){stream.getTracks().forEach(t=>t.stop());return;}
    voiceStream=stream;voiceContext=new AudioContext({sampleRate:16000});await voiceContext.resume();
    if(generation!==voiceGeneration||!voiceHeld||!voiceAllowed()){stopCapture();return;}
    const source=voiceContext.createMediaStreamSource(stream);voiceNode=voiceContext.createScriptProcessor(4096,1,1);
    voiceChunks=[];voiceFrames=0;
    voiceNode.onaudioprocess=e=>{if(!voiceHeld)return;const samples=e.inputBuffer.getChannelData(0);const count=Math.min(samples.length,voiceContext.sampleRate*15-voiceFrames);voiceChunks.push(samples.slice(0,count));voiceFrames+=count;};
    source.connect(voiceNode);voiceNode.connect(voiceContext.destination);
    $('voice-status').textContent='MICROPHONE ON - release to transcribe, maximum 15 seconds.';
    voiceTimer=setTimeout(endVoice,15000);
  }catch(e){stopVoice();$('voice-status').textContent='Microphone unavailable: '+e.message+'. Text chat remains available.';}
}
async function endVoice(){
  if(!voiceHeld)return;voiceHeld=false;
  if(!voiceContext||!voiceFrames){stopVoice();return;}
  const rate=voiceContext.sampleRate,chunks=voiceChunks;stopCapture();voiceChunks=[];voiceFrames=0;
  const generation=voiceGeneration;voiceAbort=new AbortController();$('voice-status').textContent='Microphone off. Transcribing locally...';
  try{
    const r=await post('/api/voice',{action:'recognize',value:wavClip(chunks,rate),private_mode:false,audience_confirmed:true},voiceAbort.signal);
    if(generation!==voiceGeneration||!voiceAllowed())return;
    voiceTranscript=r.text;$('voice-transcript').textContent=r.text||'No speech recognized.';$('voice-use').disabled=!r.text;
    $('voice-status').textContent='Review required. Engine confidence (not accuracy) '+Math.round(r.confidence*100)+'%. Nothing sent to chat.';
  }catch(e){if(generation===voiceGeneration)$('voice-status').textContent='No transcript: '+e.message;}
  finally{if(generation===voiceGeneration)voiceAbort=null;}
}
$('voice-hold').onpointerdown=e=>{e.preventDefault();$('voice-hold').setPointerCapture(e.pointerId);beginVoice();};
$('voice-hold').onpointerup=endVoice;$('voice-hold').onpointercancel=stopVoice;
$('voice-hold').onkeydown=e=>{if((e.code==='Space'||e.code==='Enter')&&!e.repeat){e.preventDefault();beginVoice();}};
$('voice-hold').onkeyup=e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();endVoice();}};
$('voice-stop').onclick=stopVoice;$('voice-private').onchange=voiceControls;$('voice-audience').onchange=voiceControls;
window.addEventListener('pagehide',stopVoice);document.addEventListener('visibilitychange',()=>{if(document.hidden)stopVoice();});
$('voice-use').onclick=()=>{if(voiceTranscript){$('prompt').value=voiceTranscript;window.pendingInteractionSource='voice';$('voice-status').textContent='Copied to chat input. Review it, then press Send.';}};
$('voice-speak').onclick=async()=>{
  if(!voiceAllowed()||voiceAbort||chatBusy)return;stopVoice();const generation=voiceGeneration;voiceAbort=new AbortController();
  try{
    const text=$('answer').textContent.slice(0,1000);$('voice-status').textContent='Preparing local speech...';
    const r=await post('/api/voice',{action:'synthesize',value:text,private_mode:false,audience_confirmed:true},voiceAbort.signal);
    if(generation!==voiceGeneration||!voiceAllowed())return;
    if(!window.speechSynthesis)throw new Error('Browser speech is unavailable.');
    const voice=window.speechSynthesis.getVoices().find(v=>v.localService&&v.lang.startsWith('en'));
    if(!voice)throw new Error('No installed local English voice. No cloud fallback.');
    const utterance=new SpeechSynthesisUtterance(r.text);utterance.voice=voice;
    utterance.onend=()=>{if(generation===voiceGeneration)$('voice-status').textContent='Speech finished. Confirm you could hear it.';};
    utterance.onerror=()=>{if(generation===voiceGeneration)$('voice-status').textContent='Local speech failed. Text remains available.';};
    window.speechSynthesis.speak(utterance);
    $('voice-status').textContent='Speaking with local voice: '+voice.name+'. Stop voice halts playback.';
  }catch(e){if(generation===voiceGeneration)$('voice-status').textContent='Speech unavailable: '+e.message;}
  finally{if(generation===voiceGeneration)voiceAbort=null;}
};
