'use strict';
// Source text is rendered with textContent only; never interpreted as markup.
const workbench=document.createElement('div');
$('research').append(workbench);
function wbElement(tag,text){const element=document.createElement(tag);if(text)element.textContent=text;return element;}
function wbField(id,label,tag='input'){
  const element=wbElement(tag);element.id=id;
  const caption=wbElement('label',label);caption.htmlFor=id;
  workbench.append(caption,element);return element;
}
function wbButton(label,action){const button=wbElement('button',label);button.type='button';button.onclick=()=>wbRun(action);workbench.append(button);return button;}
let wbBook=null;
const wbOutput=wbElement('pre','No evidence notebook opened.');wbOutput.setAttribute('aria-live','polite');
async function wbRun(action){
  if(researchBusy||!chatToken)return;
  researchBusy=true;
  try{await action();}catch(e){wbOutput.textContent='Action not completed: '+e.message+'\nNo automatic retry. Refresh the notebook before repeating an uncertain edit.';}
  finally{researchBusy=false;}
}
function wbShow(value){wbOutput.textContent=JSON.stringify(value,null,2);}
function wbPlan(plan){researchPlan=plan;sessionStorage.setItem('jarvis-research-plan',plan.id);$('research-save').disabled=false;$('research-output').textContent=JSON.stringify(plan,null,2);wbShow({state:'preview',notice:'Review the report above, then use Confirm report & save.',id:plan.id});}
function wbSelectOptions(select,items,label){select.replaceChildren();for(const item of items){const option=wbElement('option',label(item));option.value=item.id;select.append(option);}}
workbench.append(wbElement('h3','Evidence library and notebooks'),wbElement('p','Reopen local snapshots, link exact quotations to claims, and record uncertainty. Notebooks retain up to three reviewed passages. Relation labels are your assessment, not automatic fact checking.'));
const wbDocs=wbField('wb-documents','Stored document snapshots','select');
wbButton('Refresh document library',async()=>{const data=await post('/api/research',{action:'documents'});wbSelectOptions(wbDocs,data.documents,d=>d.title+' / '+d.state);wbShow(data);});
wbButton('Use stored document',async()=>{const doc=await post('/api/research',{action:'document',id:wbDocs.value});documentId=doc.id;sessionStorage.setItem('jarvis-document',doc.id);$('document-selected').textContent='Selected snapshot: '+doc.title+' / '+doc.id;$('document-title').value=doc.title;$('document-content').value=doc.content;wbShow(doc);});
const wbBooks=wbField('wb-notebooks','Stored research notebooks','select');
wbButton('Replace selected snapshot with edited text',async()=>{
  if(!documentId)throw new Error('Select the snapshot to replace first.');
  const old=await post('/api/research',{action:'document',id:documentId});
  const result=await post('/api/research',{action:'replace_document',id:old.id,expected_sha256:old.sha256,title:$('document-title').value,content:$('document-content').value});
  documentId=result.id;sessionStorage.setItem('jarvis-document',result.id);$('document-selected').textContent='Selected replacement: '+result.title+' / '+result.id;
  researchPlan=null;$('research-save').disabled=true;wbShow(result);
});
wbButton('Refresh notebooks',async()=>{const data=await post('/api/research',{action:'notebooks'});wbSelectOptions(wbBooks,data.notebooks,b=>b.question+' / revision '+b.revision);wbShow(data);});
wbButton('Open notebook',async()=>{wbBook=await post('/api/research',{action:'notebook_view',id:wbBooks.value});wbShow(wbBook);});
const wbScope=wbField('wb-scope','Research scope, exclusions and date range','textarea');wbScope.maxLength=800;
wbButton('Create notebook from research question',async()=>{wbBook=await post('/api/research',{action:'notebook_create',question:$('document-question').value,scope:wbScope.value});wbShow(wbBook);});
const wbClaim=wbField('wb-claim','Claim being assessed','textarea');wbClaim.maxLength=400;
const wbQuote=wbField('wb-quote','Exact quotation from selected document','textarea');wbQuote.maxLength=800;
const wbRelation=wbField('wb-relation','How the quotation relates to the claim','select');
for(const value of ['supports','challenges','context']){const option=wbElement('option',value);option.value=value;wbRelation.append(option);}
const wbLimit=wbField('wb-limitation','Limitations or evidence still needed','textarea');wbLimit.maxLength=400;
wbButton('Add reviewed claim and quotation',async()=>{
  if(!wbBook||!documentId)throw new Error('Open or create a notebook and select a document first.');
  wbBook=await post('/api/research',{action:'claim_add',id:wbBook.id,revision:wbBook.revision,document:documentId,quote:wbQuote.value,claim:wbClaim.value,relation:wbRelation.value,limitation:wbLimit.value});wbShow(wbBook);
});
const wbRemove=wbField('wb-remove','Claim ID to remove (shown in notebook)');
wbButton('Remove claim from notebook',async()=>{if(!wbBook)throw new Error('Open a notebook first.');wbBook=await post('/api/research',{action:'claim_remove',id:wbBook.id,revision:wbBook.revision,claim_id:wbRemove.value});wbShow(wbBook);});
wbButton('Preview evidence map report',async()=>{if(!wbBook)throw new Error('Open a notebook first.');wbPlan(await post('/api/research',{action:'notebook_preview',id:wbBook.id}));});
const wbAge=wbField('wb-age','Review snapshots older than this many days');wbAge.type='number';wbAge.min='1';wbAge.max='3650';wbAge.value='30';
wbButton('Review evidence balance and source age',async()=>{if(!wbBook)throw new Error('Open a notebook first.');wbShow(await post('/api/research',{action:'notebook_assess',id:wbBook.id,max_age_days:Number(wbAge.value)}));});
workbench.append(wbElement('h3','Local research synthesis'),wbElement('p','Generate an unreviewed answer using only this notebook’s selected quotations, claims and limitations. These are sent to the installed local model, not an external service. Citation IDs are checked; factual support, completeness and source independence still require review.'));
let wbSynthesis=sessionStorage.getItem('jarvis-synthesis')||'', wbSynthesisAbort=null;
wbButton('Generate local research proposal',async()=>{
  if(!wbBook)throw new Error('Open a notebook first.');
  if(chatBusy)throw new Error('Wait for or cancel the current model request.');
  chatBusy=true;wbSynthesisAbort=new AbortController();wbSynthesisCancel.disabled=false;
  wbOutput.textContent='Generating an unreviewed local proposal; up to 90 seconds. No report file is saved automatically.';
  try{const result=await post('/api/workbench',{action:'synthesis_generate',id:wbBook.id,revision:wbBook.revision},wbSynthesisAbort.signal);
    if(wbSynthesisAbort.signal.aborted)throw new Error('Proposal cancelled.');
    wbSynthesis=result.id;sessionStorage.setItem('jarvis-synthesis',result.id);wbShow(result);
  }finally{chatBusy=false;wbSynthesisAbort=null;wbSynthesisCancel.disabled=true;}
});
const wbSynthesisCancel=wbElement('button','Cancel research proposal');wbSynthesisCancel.type='button';wbSynthesisCancel.disabled=true;wbSynthesisCancel.onclick=()=>{if(wbSynthesisAbort)wbSynthesisAbort.abort();};workbench.append(wbSynthesisCancel);
wbButton('Reopen last research proposal',async()=>{if(!wbSynthesis)throw new Error('No proposal in this tab.');wbShow(await post('/api/workbench',{action:'synthesis_view',id:wbSynthesis}));});
wbButton('Preview research proposal export',async()=>{if(!wbSynthesis)throw new Error('Generate a proposal first.');wbPlan(await post('/api/workbench',{action:'synthesis_preview',id:wbSynthesis}));});
workbench.append(wbElement('h3','CSV column summary'),wbElement('p','Import CSV as a local text snapshot first. Up to 200 rows and 20 columns. Missing and invalid values are listed; formulas are never executed.'));
const wbColumn=wbField('wb-column','Exact numeric column header');
const wbUnit=wbField('wb-unit','Units for this column');
wbButton('Preview CSV summary',async()=>{if(!documentId)throw new Error('Select a CSV document first.');wbPlan(await post('/api/research',{action:'dataset_preview',id:documentId,column:wbColumn.value,unit:wbUnit.value}));});
workbench.append(wbElement('h3','Technical snapshot review'),wbElement('p','Select a local source snapshot above. Python inspection parses syntax without executing code. Diff review compares two stored snapshots without modifying either.'));
wbButton('Preview Python syntax inspection',async()=>{if(!documentId)throw new Error('Select a document first.');wbPlan(await post('/api/workbench',{action:'python_preview',id:documentId}));});
const wbDiffFirst=wbField('wb-diff-first','Original snapshot ID for diff');
wbButton('Preview diff against selected document',async()=>{if(!documentId)throw new Error('Select the updated document first.');wbPlan(await post('/api/workbench',{action:'diff_preview',first:wbDiffFirst.value,second:documentId}));});
workbench.append(wbElement('h3','Scholarly discovery / Crossref'),wbElement('p','Free public metadata search. Only the confirmed query goes to Crossref. Results identify papers; JARVIS has not read their full text. This connection is separate from Wikipedia.'));
let literatureId=sessionStorage.getItem('jarvis-literature')||'';
const literatureQuery=wbField('wb-literature-query','Public scholarly search terms');literatureQuery.maxLength=120;
wbButton('Enable Crossref metadata search',async()=>wbShow(await post('/api/workbench',{action:'literature_configure',enabled:true})));
wbButton('Disconnect Crossref',async()=>wbShow(await post('/api/workbench',{action:'literature_configure',enabled:false})));
wbButton('Preview Crossref disclosure',async()=>{const run=await post('/api/workbench',{action:'literature_preview',query:literatureQuery.value});literatureId=run.id;sessionStorage.setItem('jarvis-literature',run.id);wbShow(run);});
wbButton('Confirm Crossref query & fetch',async()=>{if(!literatureId)throw new Error('Preview a query first.');wbShow(await post('/api/workbench',{action:'literature_fetch',id:literatureId}));});
wbButton('Check Crossref receipt',async()=>{if(!literatureId)throw new Error('No query in this tab.');wbShow(await post('/api/workbench',{action:'literature_result',id:literatureId}));});
wbButton('Preview literature discovery report',async()=>{if(!literatureId)throw new Error('Fetch a query first.');wbPlan(await post('/api/workbench',{action:'literature_report',id:literatureId}));});
workbench.append(wbOutput);
