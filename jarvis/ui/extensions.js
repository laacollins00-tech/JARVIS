'use strict';
const researchWorkbenchScript=document.createElement('script');researchWorkbenchScript.src='/research-workbench.js';document.head.append(researchWorkbenchScript);
const studioScript=document.createElement('script');studioScript.src='/workbench.js';document.head.append(studioScript);
const reviewScript=document.createElement('script');reviewScript.src='/research-review.js';document.head.append(reviewScript);
let researchId=sessionStorage.getItem('jarvis-research')||'', researchPlan=null, researchBusy=false;
async function researchStatus(){
  try {const s=await get('/api/research');$('research-connection').textContent=(s.enabled?'Enabled':'Disconnected')+' / '+s.account;}
  catch(e){$('research-connection').textContent='Unavailable: '+e.message;}
}
async function researchAction(action){
  if(researchBusy||!chatToken)return;
  researchBusy=true;
  $('research-fetch').disabled=true;$('research-save').disabled=true;$('research-report').disabled=true;
  try {
    let result;
    if(action==='enable'||action==='disable')result=await post('/api/research',{action:'configure',enabled:action==='enable'});
    else if(action==='preview')result=await post('/api/research',{action,query:$('research-query').value});
    else if(action==='compare'){const first=sessionStorage.getItem('jarvis-research-first');if(!first||!researchId)throw new Error('Select a first set and fetch another search.');result=await post('/api/research',{action,first,second:researchId});}
    else if(action==='save')result=await post('/api/artifact',{action:'commit',id:researchPlan.id});
    else {if(!researchId)throw new Error('Preview a search first.');result=await post('/api/research',{action,id:researchId});}
    if(action==='preview'){researchId=result.id;sessionStorage.setItem('jarvis-research',researchId);}
    if(action==='report'||action==='compare'){researchPlan=result;sessionStorage.setItem('jarvis-research-plan',result.id);$('research-save').disabled=false;}
    else if(action!=='save'){
      $('research-fetch').disabled=result.state!=='preview';
      $('research-report').disabled=result.state!=='ready';
    }
    if(action==='save')sessionStorage.setItem('jarvis-last-artifact',result.id);
    $('research-output').textContent=JSON.stringify(result,null,2);
    await researchStatus();
  }catch(e){$('research-output').textContent='No result delivered: '+e.message+'\nNo automatic retry. Check the last receipt before repeating an action.';}
  finally{researchBusy=false;}
}
for(const [id,action] of [['enable','enable'],['disable','disable'],['preview','preview'],['fetch','fetch'],['check','result'],['report','report'],['save','save']])$('research-'+id).onclick=()=>researchAction(action);
$('research-query').addEventListener('input',()=>{$('research-fetch').disabled=true;});
researchStatus();

async function healthStatus(){try{$('health-output').textContent=JSON.stringify(await get('/api/health'),null,2);}catch(e){$('health-output').textContent='Health unavailable: '+e.message;}}
async function backupList(){try{const result=await get('/api/backups');$('backup-list').replaceChildren(...result.backups.map(b=>{const row=node('div');row.append(node('p',b.id+' / '+new Date(b.created*1000).toLocaleString()));const button=node('button','Restore eligible content from this backup');button.onclick=async()=>{button.disabled=true;try{$('backup-output').textContent=JSON.stringify(await post('/api/maintenance',{action:'restore',id:b.id}),null,2);}catch(e){$('backup-output').textContent=e.message;}};row.append(button);return row;}));}catch(e){$('backup-list').textContent='Backup listing unavailable: '+e.message;}}
$('health-refresh').onclick=healthStatus;$('backup-refresh').onclick=backupList;
$('backup-create').onclick=async()=>{try{$('backup-output').textContent=JSON.stringify(await post('/api/maintenance',{action:'backup'}),null,2);await backupList();}catch(e){$('backup-output').textContent='Backup unavailable: '+e.message;}};
$('stop-confirm').onchange=()=>{$('system-stop').disabled=!$('stop-confirm').checked;};
$('system-stop').onclick=async()=>{if(!$('stop-confirm').checked)return;stopVoice();$('system-stop').disabled=true;try{$('health-output').textContent=JSON.stringify(await post('/api/maintenance',{action:'stop'}),null,2);}catch(e){$('health-output').textContent='Stop outcome uncertain: '+e.message+'. Run Stop Jarvis.cmd independently.';}};
healthStatus();

$('research-file-check').onclick=async()=>{const id=sessionStorage.getItem('jarvis-research-plan');if(!id){$('research-output').textContent='No report receipt in this tab.';return;}try{const p=await post('/api/artifact',{action:'status',id});const r=['authorized','attempting','unverified','verified'].includes(p.state)?await post('/api/artifact',{action:'reconcile',id}):p;$('research-output').textContent=JSON.stringify(r,null,2);}catch(e){$('research-output').textContent=e.message;}};

$('research-select-first').onclick=async()=>{if(researchBusy||!researchId)return;researchBusy=true;try{const r=await post('/api/research',{action:'result',id:researchId});if(r.state!=='ready')throw new Error('Fetch this search first.');sessionStorage.setItem('jarvis-research-first',r.id);$('research-first').textContent='First set: '+r.query;}catch(e){$('research-output').textContent=e.message;}finally{researchBusy=false;}};
$('research-compare').onclick=()=>researchAction('compare');

let documentId=sessionStorage.getItem('jarvis-document')||'';
$('document-selected').textContent=documentId?'Selected snapshot: '+documentId:'No document selected.';
for(const action of ['import','exclude','brief'])$('document-'+action).onclick=async()=>{
  if(researchBusy||!chatToken)return;
  researchBusy=true;$('research-save').disabled=true;researchPlan=null;
  try{
    let result;
    if(action==='import'){
      result=await post('/api/research',{action:'import_text',title:$('document-title').value,content:$('document-content').value});
      documentId=result.id;sessionStorage.setItem('jarvis-document',documentId);
      $('document-selected').textContent='Selected snapshot: '+result.title+' / '+documentId;
    }else{
      if(!documentId)throw new Error('Import a document first.');
      if(action==='exclude'){
        result=await post('/api/research',{action:'exclude_document',id:documentId});
        documentId='';sessionStorage.removeItem('jarvis-document');$('document-selected').textContent='Snapshot excluded.';
      }else{
        if($('document-public').checked&&!researchId)throw new Error('Fetch public research first, or uncheck Include.');
        result=await post('/api/research',{action:'document_brief',id:documentId,question:$('document-question').value,research_id:$('document-public').checked?researchId:null});
        researchPlan=result;sessionStorage.setItem('jarvis-research-plan',result.id);$('research-save').disabled=false;
      }
    }
    $('research-output').textContent=JSON.stringify(result,null,2);
  }catch(e){$('research-output').textContent='No result delivered: '+e.message+'\nNo automatic retry.';}
  finally{researchBusy=false;}
};
