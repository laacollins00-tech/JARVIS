'use strict';
const $=id=>document.getElementById(id);
let lastSuccess=0,busy=false,chatBusy=false,chatToken="";window.pendingInteractionSource='text';
const node=(tag,text,cls)=>{const n=document.createElement(tag);n.textContent=text;if(cls)n.className=cls;return n;};

// Keep the stable inventory section ID for the projection engine; the old
// home-card launcher and hash-driven workspace selector are retired.
const inventorySection=$('capabilities').closest('section');
inventorySection.id='inventory';
async function get(path){const r=await fetch(path,{cache:'no-store',signal:AbortSignal.timeout(5000)});const data=await r.json();if(!r.ok)throw new Error(data.error||'Request failed');return data;}
async function inspect(id){$('detail').textContent='Checking permission…';try{$('detail').textContent=JSON.stringify(await get('/api/inspect?id='+encodeURIComponent(id)),null,2);}catch(e){$('detail').textContent='Inspection unavailable: '+e.message;}}
async function refresh(){if(busy||chatBusy)return;busy=true;$('refresh').disabled=true;try{const s=await get('/api/state'),c=s.checkpoint;chatToken=s.chat.csrf;$('file-folder').textContent=s.files.directory;$('file-preview').disabled=!s.files.enabled;$('send').disabled=false;$('chat-status').textContent=s.chat.configured?'Configured: '+s.chat.model+' · availability checked when sending':'Model is not configured';
$('current').textContent='CURRENT CHECKPOINT / '+c.current+' · '+c.scope;
$('completed').textContent=c.milestones.filter(m=>m.state==='complete').length+' / '+c.milestones.length;
$('tests').textContent=c.tests.passed+' passed';$('test-time').textContent=(c.tests.recorded_at||'Time not recorded')+' · '+c.tests.notice;
$('capabilities').replaceChildren(...c.capabilities.map(x=>{const d=node('div',x.name,'cap');d.append(node('small',x.state));return d;}));
$('milestones').replaceChildren(...c.milestones.map(m=>{const d=node('div','','milestone');d.append(node('b',m.id));const text=node('div',m.title);text.append(node('small',m.outcome));d.append(text,node('span',m.state.replaceAll('_',' '),'badge '+m.state));return d;}));
if(c.feature_tracks){let tracks=$('feature-tracks');if(!tracks){tracks=node('div');tracks.id='feature-tracks';$('build').append(node('h3','Section 15 feature tracks'),tracks);}tracks.replaceChildren(...c.feature_tracks.map(m=>{const d=node('div','','milestone');d.append(node('b',m.id));const detail=node('div',m.title);detail.append(node('small',m.detail||'Implementation and qualification remain open.'));d.append(detail,node('span',m.state.replaceAll('_',' '),'badge '+m.state));return d;}));}
$('blockers').replaceChildren(...c.blockers.map(b=>node('li',b)));
$('evidence-links').replaceChildren(...c.evidence.map(e=>{const a=node('a',e);const generated='evidence/';const implementation='docs/implementation/';if(e.startsWith(generated))a.href='/evidence/'+encodeURIComponent(e.slice(generated.length));else if(e.startsWith(implementation))a.href='/implementation/'+encodeURIComponent(e.slice(implementation.length));else a.removeAttribute('href');a.target='_blank';a.rel='noopener';return a;}));
$('observed').textContent='Server observed: '+new Date(s.observed_at).toLocaleString();lastSuccess=Date.now();$('connection').textContent='● Connected';$('error').hidden=true;
if(s.orchestration)window.dispatchEvent(new CustomEvent('jarvis:orchestration-state',{detail:s.orchestration}));
try{const mem=await get('/api/memory');$('records').replaceChildren(...mem.records.map((r,i)=>{const b=node('button','Example '+(i+1)+' · '+r.lifecycle+' · revision '+r.version);b.append(node('small',r.id));b.onclick=()=>inspect(r.id);return b;}));}catch(e){$('records').textContent='Memory unavailable: '+e.message;$('detail').textContent='Inspection unavailable. No cached memory content is shown.';}
}catch(e){$('connection').textContent='○ Disconnected';$('error').hidden=false;$('error').textContent='Live refresh failed. Any checkpoint below is stale. '+e.message;$('detail').textContent='Disconnected. Refresh before inspecting memory.';$('records').replaceChildren();}finally{busy=false;$('refresh').disabled=false;}}
$('refresh').onclick=refresh;refresh();setInterval(refresh,15000);setInterval(()=>{if(!chatBusy&&lastSuccess&&Date.now()-lastSuccess>30000){$('connection').textContent='○ Stale';$('error').hidden=false;$('error').textContent='No successful refresh for over 30 seconds. Displayed checkpoint may be outdated.';}},1000);


let chatAbort=null;
let sessionToken=sessionStorage.getItem('jarvis-session')||localStorage.getItem('jarvis-saved-session')||'';
let previewToken='';
const isConversation=()=>$('chat-mode').value==='conversation';
async function post(path,data,signal=AbortSignal.timeout(265000)){
  const response=await fetch(path,{
    method:'POST',
    headers:{'Content-Type':'application/json','X-Jarvis-Token':chatToken},
    body:JSON.stringify(data),signal
  });
  const result=await response.json();
  if(!response.ok){
    const error=new Error(result.message||result.error||'Request failed');
    error.code=result.error;error.reason=result.reason;throw error;
  }
  return result;
}
async function postPreviewStream(data,signal){
  const response=await fetch('/api/chat-preview-stream',{
    method:'POST',
    headers:{'Content-Type':'application/json','X-Jarvis-Token':chatToken},
    body:JSON.stringify(data),signal
  });
  if(!response.ok){
    const failure=await response.json();
    throw new Error(failure.message||failure.error||'Streaming request rejected');
  }
  if(!response.body)throw new Error('Streaming response is unavailable');
  const reader=response.body.getReader(),decoder=new TextDecoder('utf-8',{fatal:true});
  let pending='',draft='',result=null,finished=false;
  function frame(line){
    if(!line.trim())return;
    const event=JSON.parse(line);
    if(event.type==='delta'){
      if(finished||typeof event.text!=='string')throw new Error('Invalid stream fragment');
      draft+=event.text;
      if(draft.length>3500)throw new Error('Response exceeded display limit');
      $('answer').textContent=draft+'\n\nGenerating locally · unverified text until complete…';
    }else if(event.type==='complete'){
      if(finished||!event.result||typeof event.result.answer!=='string'||
         event.result.answer!==draft)throw new Error('Stream completion mismatch');
      result=event.result;finished=true;
    }else if(event.type==='error'){
      throw new Error(event.message||event.error||'Streaming generation failed');
    }else throw new Error('Unsupported local stream event');
  }
  try{
    while(true){
      const {done,value}=await reader.read();
      if(done)break;
      pending+=decoder.decode(value,{stream:true});
      if(pending.length>16000)throw new Error('Oversized stream frame');
      let index;
      while((index=pending.indexOf('\n'))>=0){
        const line=pending.slice(0,index);pending=pending.slice(index+1);
        frame(line);
      }
    }
    pending+=decoder.decode();
    if(pending.trim())frame(pending);
    if(!finished||!result)throw new Error('Local generation ended before completion');
    return result;
  }finally{
    reader.releaseLock();
  }
}

async function showHistory(){
  const preview=isConversation();
  const token=preview?previewToken:sessionToken;
  if(!token){
    $('transcript').textContent='No conversation yet.';
    $('session-status').textContent=preview?
      'Temporary text-only conversation · cleared when JARVIS restarts. No private memory or tools.':
      'Governed command history is separate. Existing access rules still apply.';
    return;
  }
  try{
    const view=await post(preview?'/api/chat-preview':'/api/session',{
      action:'view',session:token
    });
    if(preview !== isConversation())return;
    if(view.reset_for_context_change)$('answer').textContent='Conversation context changed. Old replies were cleared.';
    $('transcript').textContent=view.turns.map(t=>'YOU: '+t.user+'\nJARVIS: '+t.assistant).join('\n\n')||'No eligible previous turns.';
    $('session-status').textContent=preview?
      'Temporary text-only conversation · up to six recent turns · not saved to disk.':
      (view.saved?(view.expires===null?'Saved on this PC until cleared':'Saved locally until '+new Date(view.expires*1000).toLocaleString()):
       'Temporary: lost when the server stops')+' · Recent turns only.';
  }catch(e){
    if(e.code==='session_unavailable'){
      if(preview)previewToken='';
      else {
        sessionToken='';
        sessionStorage.removeItem('jarvis-session');
        localStorage.removeItem('jarvis-saved-session');
      }
      $('session-status').textContent='Session unavailable. Send a new message to create a fresh chat.';
    }
    $('transcript').textContent='Conversation unavailable: '+e.message;
  }
}
$('chat-mode').onchange=()=>{
  if(chatBusy)return;
  const preview=isConversation();
  $('save-chat').disabled=preview;
  if(preview)$('save-chat').checked=false;
  $('chat-mode-hint').textContent=preview?
    'Natural local conversation only. No tools, private memory, or verified action claims. Temporary chat is not saved.':
    'Existing command mode: explicit previews and tool receipts. Requires current governed access.';
  $('answer').textContent=preview?'Ready for a temporary text-only conversation.':'Ready for a governed command.';
  $('transcript').textContent='Loading selected conversation…';
  void showHistory();
};
$('chat-mode').onchange();
$('new-chat').onclick=async()=>{
  if(chatBusy||busy)return;
  const preview=isConversation();
  try{
    const token=preview?previewToken:sessionToken;
    if(token)await post(preview?'/api/chat-preview':'/api/session',{action:'clear',session:token});
    if(preview)previewToken='';
    else{
      sessionToken='';
      sessionStorage.removeItem('jarvis-session');
      localStorage.removeItem('jarvis-saved-session');
    }
    $('transcript').textContent='No conversation yet.';
    $('answer').textContent='Ready for a new conversation.';
    $('session-status').textContent=preview?
      'New temporary chat: no private memory, no tools.':
      'New governed chat will use the selected save setting.';
  }catch(e){$('session-status').textContent='Could not clear conversation: '+e.message;}
};
$('chat-health-check').onclick=async()=>{
  if(chatBusy)return;
  $('chat-health-check').disabled=true;
  $('chat-health-result').textContent='Checking the dedicated local Ollama service…';
  try{
    const r=await fetch('/api/chat-status',{
      cache:'no-store',signal:AbortSignal.timeout(12000)
    });
    if(!r.ok)throw new Error('Diagnostic endpoint unavailable');
    const status=await r.json();
    $('chat-health-result').textContent='Model: '+status.model+
      ' · Port: '+status.port+' · State: '+status.state+'. '+status.next_step+
      (status.generation_tested?'':' This check does not run inference.');
  }catch(e){
    $('chat-health-result').textContent='Health check unavailable: '+e.message+
      '. Run tools/diagnose_local_chat.py from the JARVIS checkout.';
  }finally{$('chat-health-check').disabled=false;}
};
// Opt-in diagnostic: only the explicit Start button sends a POST.
 // GET status on page load is read-only and never starts inference.
let brainDiagnosticPoll=null;
function renderBrainDiagnostic(status){
  const running=status.state==='running';
  $('brain-diag-start').disabled=running;
  $('brain-diag-cancel').disabled=!running||Boolean(status.cancellation_requested);
  const stage=status.stage?(' / '+status.stage.replaceAll('_',' ')):'';
  $('brain-diag-status').textContent=(status.state||'unavailable').replaceAll('_',' ').toUpperCase()+
    stage+' — '+(status.message||'No diagnostic result available.');
  const metrics=[
    'Model: '+(status.model||'unknown'),
    'Local generation attempted: '+(status.generation_tested?'yes':'no'),
    'Executed tools: no',
    'Personal data used: no',
    'Production qualified: no'
  ];
  for(const [field,label,unit] of [
    ['first_seconds','First generation',' s'],
    ['first_output_tokens','First output tokens',''],
    ['first_tokens_per_second','First token rate',' tokens/s'],
    ['followup_seconds','Follow-up generation',' s'],
    ['followup_output_tokens','Follow-up output tokens',''],
    ['followup_tokens_per_second','Follow-up token rate',' tokens/s'],
    ['total_seconds','Total elapsed',' s'],
    ['total_input_tokens','Total input tokens',''],
    ['total_output_tokens','Total output tokens','']
  ])if(typeof status[field]==='number')metrics.push(label+': '+status[field]+unit);
  if(typeof status.continuity_passed==='boolean'){
    metrics.push('Fictional two-turn continuity: '+(status.continuity_passed?'PASS':'FAIL'));
  }
  if(status.health_state)metrics.push('Pinned model health: '+status.health_state);
  $('brain-diag-results').textContent=metrics.join('\n');
  if(running&&!brainDiagnosticPoll){
    brainDiagnosticPoll=setInterval(refreshBrainDiagnostic,2500);
  }else if(!running&&brainDiagnosticPoll){
    clearInterval(brainDiagnosticPoll);brainDiagnosticPoll=null;
  }
}
async function refreshBrainDiagnostic(){
  try{
    const r=await fetch('/api/brain-diagnostic',{
      cache:'no-store',signal:AbortSignal.timeout(8000)
    });
    if(!r.ok)throw new Error('Status endpoint unavailable');
    renderBrainDiagnostic(await r.json());
  }catch(e){
    $('brain-diag-status').textContent='Diagnostic status unavailable: '+e.message;
    if(brainDiagnosticPoll){clearInterval(brainDiagnosticPoll);brainDiagnosticPoll=null;}
  }
}
$('brain-diag-start').onclick=async()=>{
  if(chatBusy)return;
  if(!chatToken){
    $('brain-diag-status').textContent='Dashboard connection is not ready. Refresh JARVIS first.';
    return;
  }
  $('brain-diag-start').disabled=true;
  $('brain-diag-status').textContent='Requesting two local synthetic generations…';
  try{
    renderBrainDiagnostic(await post(
      '/api/brain-diagnostic',{action:'start'},AbortSignal.timeout(12000)
    ));
  }catch(e){
    $('brain-diag-status').textContent='Could not start local diagnostic: '+e.message;
    $('brain-diag-start').disabled=false;
  }
};
$('brain-diag-cancel').onclick=async()=>{
  if(!chatToken)return;
  $('brain-diag-cancel').disabled=true;
  try{
    renderBrainDiagnostic(await post(
      '/api/brain-diagnostic',{action:'cancel'},AbortSignal.timeout(12000)
    ));
  }catch(e){
    $('brain-diag-status').textContent='Cancellation request failed: '+e.message;
    $('brain-diag-cancel').disabled=false;
  }
};
refreshBrainDiagnostic();

$('chat-form').onsubmit=async event=>{
  event.preventDefault();
  if(chatBusy||busy||!chatToken)return;
  chatBusy=true;chatAbort=new AbortController();
  const preview=isConversation();
  $('chat-mode').disabled=true;
  $('cancel-chat').disabled=false;$('send').disabled=true;
  $('refresh').disabled=true;$('new-chat').disabled=true;
  showChatTool(null);
  $('answer').textContent='Processing your request…';
  $('chat-status').textContent=preview?'Local Gemma conversation · up to 4 minutes':
    'Governed command processing · up to 4 minutes';
  const interactionSource=window.pendingInteractionSource||'text';
  window.pendingInteractionSource='text';
  const prompt=$('prompt').value;
  try{
    const signal=AbortSignal.any([chatAbort.signal,AbortSignal.timeout(265000)]);
    if(preview){
      const prepared=await post('/api/chat-preview',{action:'prepare',session:previewToken||null},signal);
      previewToken=prepared.session;
      if(prepared.reset)$('transcript').textContent='Old temporary conversation expired. A new session started.';
      if(signal.aborted)throw new DOMException('Cancelled','AbortError');
      const result=await postPreviewStream({
        session:previewToken,prompt
      },signal);
      $('answer').textContent=result.answer+'\n\n'+result.history+
        '\nGenerated text is not verified evidence of any external action.';
      await showHistory();
    }else{
      const prepared=await post('/api/session',{
        action:'prepare',session:sessionToken||null,saved:$('save-chat').checked
      },signal);
      sessionToken=prepared.session;
      sessionStorage.setItem('jarvis-session',sessionToken);
      if(prepared.saved)localStorage.setItem('jarvis-saved-session',sessionToken);
      if(prepared.reset)$('transcript').textContent='Previous session expired; started a fresh governed chat.';
      if(signal.aborted)throw new DOMException('Cancelled','AbortError');
      const result=await post('/api/chat',{
        prompt,session:sessionToken,
        endpoint_id:interactionSource==='voice'?'voice-desktop':'desktop-main',
        interaction_source:interactionSource
      },signal);
      $('answer').textContent=result.answer+'\n\n'+result.history;
      showChatTool(result.tool);
      if(!result.tool)await showHistory();
    }
  }catch(error){
    $('answer').textContent=error.name==='AbortError'?
      'Reply cancelled. Local inference may still finish; no automatic retry.':
      'No answer delivered: '+error.message+'\nNo automatic retry. Check local model health if necessary.';
  }finally{
    chatBusy=false;chatAbort=null;
    $('chat-mode').disabled=false;
    $('cancel-chat').disabled=true;$('new-chat').disabled=false;
    await refresh();
  }
};
setInterval(()=>{if(!chatBusy&&!busy&&chatToken)showHistory();},15000);
$('cancel-chat').onclick=()=>{if(chatAbort)chatAbort.abort();};

let filePlan=null,lastArtifact=sessionStorage.getItem('jarvis-last-artifact')||null,fileBusy=false;
try{filePlan=JSON.parse(sessionStorage.getItem('jarvis-file-plan')||'null');}catch{}
$('file-check').disabled=!filePlan;$('file-revise').disabled=!lastArtifact;
if(filePlan)$('file-receipt').textContent='A previous receipt is available. Check the receipt before taking another action.';
async function fileAction(action){if(fileBusy||!chatToken)return;fileBusy=true;try{let data;if(action==='preview'||action==='revise'){data={action:'preview',name:$('file-name').value,content:$('file-content').value,previous:action==='revise'?lastArtifact:null};}else{if(!filePlan)return;data={action,id:filePlan.id};}const result=await post('/api/artifact',data);filePlan=result;sessionStorage.setItem('jarvis-file-plan',JSON.stringify({id:result.id,state:result.state}));$('file-receipt').textContent=JSON.stringify(result,null,2);if(result.state==='verified'){lastArtifact=result.id;sessionStorage.setItem('jarvis-last-artifact',lastArtifact);}$('file-commit').disabled=result.state!=='preview';$('file-cancel').disabled=result.state!=='preview';$('file-revise').disabled=!lastArtifact;$('file-check').disabled=false;}catch(e){$('file-receipt').textContent='Action failed or outcome is uncertain: '+e.message+'\nDo not repeat a save. Check the receipt first.';$('file-commit').disabled=true;}finally{fileBusy=false;}}
$('file-preview').onclick=()=>fileAction('preview');$('file-revise').onclick=()=>fileAction('revise');$('file-commit').onclick=()=>fileAction('commit');$('file-cancel').onclick=()=>fileAction('cancel');$('file-check').onclick=()=>fileAction(filePlan&&['authorized','attempting','unverified','verified'].includes(filePlan.state)?'reconcile':'status');
for(const id of ['file-name','file-content'])$(id).addEventListener('input',()=>{$('file-commit').disabled=true;$('file-cancel').disabled=true;});

let taskPreview=null,taskBusy=false;
async function refreshTasks(){try{const data=await get('/api/schedules');$('worker-status').textContent=data.workers.some(w=>data.observed_at-w.last_seen<10)?'Worker heartbeat received within 10 seconds.':'No recent worker heartbeat. Launch Start Worker.cmd.';$('task-list').replaceChildren(...data.tasks.map(t=>{const d=node('article');d.append(node('p',t.name+' / '+t.state+' / '+t.id),node('pre',t.occurrences.map(o=>new Date(o.due*1000).toLocaleString()+' / '+o.state+' / '+o.filename).join('\n')));if(['active','paused'].includes(t.state))for(const action of [t.state==='paused'?'resume':'pause','cancel']){const b=node('button',action);b.onclick=async()=>{b.disabled=true;try{await post('/api/schedule',{action,id:t.id});await refreshTasks();}catch(e){$('worker-status').textContent=e.message;}};d.append(b);}for(const o of t.occurrences){const b=node('button','Inspect file '+(o.index+1));b.onclick=async()=>{try{const plan=await post('/api/artifact',{action:'status',id:o.plan});const result=['authorized','attempting','unverified','verified'].includes(plan.state)?await post('/api/artifact',{action:'reconcile',id:o.plan}):plan;$('task-preview-result').textContent=JSON.stringify(result,null,2);}catch(e){$('task-preview-result').textContent=e.message;}};d.append(b);}return d;}));}catch(e){$('worker-status').textContent='Task status unavailable: '+e.message;$('task-list').replaceChildren();}}
$('task-preview').onclick=async()=>{if(taskBusy||!chatToken)return;taskBusy=true;$('task-confirm').disabled=true;try{taskPreview=await post('/api/schedule',{action:'preview',name:$('file-name').value,content:$('file-content').value,delay:Number($('task-delay').value),interval:Number($('task-interval').value),count:Number($('task-count').value)});$('task-preview-result').textContent=JSON.stringify(taskPreview,null,2);$('task-confirm').disabled=false;}catch(e){$('task-preview-result').textContent=e.message;}finally{taskBusy=false;}};
$('task-confirm').onclick=async()=>{if(taskBusy||!taskPreview)return;taskBusy=true;$('task-confirm').disabled=true;try{const result=await post('/api/schedule',{action:'confirm',id:taskPreview.id});$('task-preview-result').textContent=JSON.stringify(result,null,2);await refreshTasks();}catch(e){$('task-preview-result').textContent='Confirmation failed or response uncertain: '+e.message+'. Refresh tasks before acting again.';}finally{taskBusy=false;}};
for(const id of ['file-name','file-content','task-delay','task-interval','task-count'])$(id).addEventListener('input',()=>{$('task-confirm').disabled=true;});
$('task-refresh').onclick=refreshTasks;refreshTasks();setInterval(()=>{if(!chatBusy)refreshTasks();},5000);

// Tool receipts are rendered as text, never executable markup or model commands.
const chatToolPanel=node('section');chatToolPanel.id='chat-tool-panel';$('answer').after(chatToolPanel);
function showChatTool(tool){
  chatToolPanel.replaceChildren();if(!tool)return;
  chatToolPanel.append(node('h3','Tool preview / receipt'),node('pre',JSON.stringify(tool.receipt||tool,null,2)));
  if(!tool.id)return;
  for(const [label,command] of (tool.state==='preview'?
    [['Confirm this exact action','Confirm '],['Cancel this action','Cancel action '],['Check receipt','Check action ']]:
    [['Check receipt','Check action ']])){
    const button=node('button',label);button.type='button';
    button.onclick=()=>{if(chatBusy)return;$('prompt').value=command+tool.id;$('chat-form').requestSubmit();};
    chatToolPanel.append(button);
  }
}

const personalPanel=node('section');personalPanel.id='personal-memory-panel';
personalPanel.append(node('h3','Personal and project memory'),node('p','Save only information you explicitly want remembered. Stored on this PC until deleted, under your Windows account. Relevant notes may be sent to the configured local model. Corrections and deletion clear old conversation history.'));
function memoryField(id,label,tag){const l=node('label',label);l.htmlFor=id;const f=node(tag);f.id=id;personalPanel.append(l,f);return f;}
const noteScope=memoryField('note-scope','Scope: personal or project:name','input');noteScope.value='personal';
const noteContent=memoryField('note-content','Exact information to remember','textarea');noteContent.maxLength=2000;
const noteStatus=node('p');noteStatus.id='note-status';const noteList=node('div');noteList.id='note-list';let selectedNote=null,noteBusy=false;
async function memoryAction(action){
 if(noteBusy||!chatToken)return;noteBusy=true;
 try{
  let data={action};
  if(action==='save'||action==='correct')Object.assign(data,{scope:noteScope.value,content:noteContent.value});
  if(action==='correct'||action==='delete'){if(!selectedNote)throw new Error('Select a current memory first.');Object.assign(data,{id:selectedNote.id,version:selectedNote.version});}
  const result=await post('/api/personal-memory',data);noteStatus.textContent=action==='list'?result.notice:'Memory '+(action==='delete'?'deleted':action==='correct'?'corrected':'saved')+'.';
  if(action!=='list'){selectedNote=null;noteContent.value='';if(action!=='save'){$('answer').textContent='Memory changed. Old conversation context cleared.';$('transcript').textContent='';showChatTool(null);}}
  const view=action==='list'?result:await post('/api/personal-memory',{action:'list'});
  noteList.replaceChildren(...view.records.map(r=>{const row=node('article');row.append(node('p',r.scope+' / revision '+r.version),node('pre',r.content));const b=node('button','Select memory');b.onclick=()=>{selectedNote=r;noteScope.value=r.scope;noteContent.value=r.content;noteStatus.textContent='Selected '+r.id+' / revision '+r.version;};row.append(b);return row;}));
 }catch(e){noteStatus.textContent='Memory action unavailable: '+e.message;}finally{noteBusy=false;}
}
for(const [label,action] of [['Save new memory','save'],['Refresh memories','list'],['Correct selected memory','correct'],['Delete selected memory','delete']]){const b=node('button',label);b.type='button';b.onclick=()=>memoryAction(action);personalPanel.append(b);}
personalPanel.append(noteStatus,noteList);$('memory').prepend(personalPanel);
