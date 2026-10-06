'use strict';
const studio=document.createElement('section');studio.id='workbench';
$('build').before(studio);
const studioLink=document.createElement('a');studioLink.href='#workbench';studioLink.textContent='Projects / Writing';document.querySelector('nav').append(studioLink);
function studioNode(tag,text){const e=document.createElement(tag);if(text)e.textContent=text;return e;}
function studioField(id,label,tag='input') {const e=studioNode(tag);e.id=id;const l=studioNode('label',label);l.htmlFor=id;studio.append(l,e);return e;}
let studioBusy=false, studioProject=null, studioStory=null, studioPlan=null, studioAbort=null;
const studioOutput=studioNode('pre','No project or story selected.');studioOutput.id='studio-output';studioOutput.setAttribute('aria-live','polite');
const projectErrors={project_dependency_cycle:'These dependencies would create a cycle. Remove the circular dependency.',project_dependencies:'Choose existing tasks other than the selected task, without duplicates.',project_dependencies_unfinished:'Complete the dependencies before making this task active or done.',project_reopen_before_edit:'Reopen this completed task before changing its details.',project_reopen_dependents_first:'Reopen active or completed dependent tasks first.',project_stale_revision:'This project changed since you opened it. Reload the current project before editing.',project_due:'Enter a valid date or leave the due date blank.',project_completion_evidence_required:'Record completion evidence before marking this task done.'};
async function studioRun(fn){if(studioBusy||!chatToken)return;studioBusy=true;try{await fn();}catch(e){studioOutput.textContent='Not completed: '+(projectErrors[e.reason]||e.message)+'\nNo automatic retry. Reopen the record before repeating an uncertain edit.';}finally{studioBusy=false;}}
function studioButton(label,fn){const b=studioNode('button',label);b.type='button';b.onclick=()=>studioRun(fn);studio.append(b);return b;}
function studioShow(data){if(data!==studioPlan){studioPlan=null;studioSave.disabled=true;}studioOutput.textContent=JSON.stringify(data,null,2);}
function studioOptions(select,items,label){select.replaceChildren();for(const item of items){const o=studioNode('option',label(item));o.value=item.id;select.append(o);}}
const studioPost=data=>post('/api/workbench',data);
function studioPreview(plan){studioPlan=plan;studioSave.disabled=false;studioShow(plan);sessionStorage.setItem('jarvis-studio-plan',plan.id);}
studio.append(studioNode('h2','Local projects and writing'),studioNode('p','Non-sensitive work only. Project records do not execute tasks or contact anyone. Writing suggestions use the installed local model, remain drafts, and cannot change canon.'));
const projectSelect=studioField('studio-projects','Stored projects','select');
studioButton('Refresh project list',async()=>{const r=await studioPost({action:'projects'});studioOptions(projectSelect,r.projects,p=>p.title+' / '+p.id.slice(0,8));studioShow(r);});
studioButton('Open project',async()=>{studioSetProject(await studioPost({action:'project_view',id:projectSelect.value}));});
const projectTitle=studioField('studio-project-title','Project title');
const projectObjective=studioField('studio-objective','Project objective','textarea');
studioButton('Create local project',async()=>{studioSetProject(await studioPost({action:'project_create',title:projectTitle.value,objective:projectObjective.value}));});
const projectBoard=studioNode('div');projectBoard.id='studio-project-board';studio.append(projectBoard);
function studioSetProject(project){
  studioProject=project;studioShow(project);
  projectBoard.replaceChildren(studioNode('h3',project.title+' — revision '+project.revision),studioNode('p',project.objective));
  if(project.imported_from)projectBoard.append(studioNode('p',project.imported_from.notice));
  const table=studioNode('table'),head=studioNode('tr');
  for(const label of ['Task','State','Due','Readiness'])head.append(studioNode('th',label));
  table.append(head);
  for(const task of project.tasks){const row=studioNode('tr');for(const value of [task.title,task.state,(task.due||'Unscheduled')+(task.overdue?' — overdue':''),task.ready?'Dependencies complete':'Waiting for dependencies'])row.append(studioNode('td',value));table.append(row);}
  projectBoard.append(table);
  const selected=taskIdentity.value;studioOptions(taskIdentity,project.tasks,t=>t.title+' ('+t.state+')');
  if(project.tasks.some(t=>t.id===selected))taskIdentity.value=selected;
  studioLoadTask();
}
const taskTitle=studioField('studio-task-title','New task title');
const taskDue=studioField('studio-due','Due date (optional)');taskDue.type='date';
const taskDependencies=studioField('studio-dependencies','Dependency task IDs, separated by commas (optional)');
studioButton('Add task to project',async()=>{if(!studioProject)throw new Error('Open or create a project first.');studioSetProject(await studioPost({action:'project_add',id:studioProject.id,revision:studioProject.revision,title:taskTitle.value,due:taskDue.value,depends_on:taskDependencies.value.split(',').map(s=>s.trim()).filter(Boolean)}));});
const taskIdentity=studioField('studio-task-id','Existing task to edit or update','select');
const editTaskTitle=studioField('studio-edit-title','Selected task title');
const editTaskDue=studioField('studio-edit-due','Selected task due date (optional)');editTaskDue.type='date';
const editDependencies=studioNode('fieldset');editDependencies.id='studio-edit-dependencies';studio.append(editDependencies);
function studioLoadTask(){
  const task=studioProject?.tasks.find(t=>t.id===taskIdentity.value);
  editTaskTitle.value=task?.title||'';editTaskDue.value=task?.due||'';
  taskState.value=task?.state||'todo';taskEvidence.value=task?.evidence||'';
  editDependencies.replaceChildren(studioNode('legend','Selected task dependencies'));
  for(const other of studioProject?.tasks||[]){if(other.id===task?.id)continue;const label=studioNode('label'),box=studioNode('input');box.type='checkbox';box.value=other.id;box.checked=Boolean(task?.depends_on.includes(other.id));label.append(box,document.createTextNode(' '+other.title));editDependencies.append(label);}
}
taskIdentity.onchange=studioLoadTask;
studio.append(studioNode('p','Completed tasks must be reopened before editing. Cycle checks protect dependencies. Changes use the opened revision; reload after a stale-edit error.'));
studioButton('Save task details',async()=>{if(!studioProject||!taskIdentity.value)throw new Error('Select a task first.');studioSetProject(await studioPost({action:'project_edit',id:studioProject.id,revision:studioProject.revision,task_id:taskIdentity.value,title:editTaskTitle.value,due:editTaskDue.value,depends_on:Array.from(editDependencies.querySelectorAll('input:checked'),e=>e.value)}));});
studioButton('Reload current project',async()=>{if(!studioProject)throw new Error('Open a project first.');studioSetProject(await studioPost({action:'project_view',id:studioProject.id}));});
const taskState=studioField('studio-task-state','Task state','select');for(const value of ['todo','active','waiting','done']){const o=studioNode('option',value);o.value=value;taskState.append(o);}
const taskEvidence=studioField('studio-task-evidence','Completion evidence or waiting reason','textarea');
studioButton('Update task state',async()=>{if(!studioProject)throw new Error('Open a project first.');studioSetProject(await studioPost({action:'project_update',id:studioProject.id,revision:studioProject.revision,task_id:taskIdentity.value,state:taskState.value,evidence:taskEvidence.value}));});
studioButton('Preview project handoff',async()=>{if(!studioProject)throw new Error('Open a project first.');studioPreview(await studioPost({action:'project_preview',id:studioProject.id}));});
studio.append(studioNode('h3','Portable project copy'),studioNode('p','Export planning data as JSON inside a verified text file. Import creates a new project with fresh IDs; it does not merge, overwrite, restore permissions or execute tasks. Completion claims are not independently verified. Up to 8,000 bytes. Keep the file private if its contents are private.'));
studioButton('Preview portable project file',async()=>{if(!studioProject)throw new Error('Open a project first.');studioPreview(await studioPost({action:'project_export',id:studioProject.id}));});
const projectImport=studioField('studio-import','Portable project JSON to import','textarea');
studioButton('Import as new local project',async()=>{studioSetProject(await studioPost({action:'project_import',content:projectImport.value}));});
studio.append(studioNode('h3','Fiction with preserved canon'));
const storySelect=studioField('studio-stories','Stored stories','select');
studioButton('Refresh story list',async()=>{const r=await studioPost({action:'stories'});studioOptions(storySelect,r.stories,s=>s.title);studioShow(r);});
studioButton('Open story',async()=>{studioStory=await studioPost({action:'story_view',id:storySelect.value});studioShow(studioStory);});
const storyTitle=studioField('studio-story-title','Story title');
const storyCanon=studioField('studio-canon','Fixed canon for this story','textarea');
studioButton('Create story with this canon',async()=>{studioStory=await studioPost({action:'story_create',title:storyTitle.value,canon:storyCanon.value});studioShow(studioStory);});
const storyPrompt=studioField('studio-prompt','Instructions for a short fiction suggestion','textarea');
const strictSentences=studioField('studio-strict-sentences','Require a checked sentence count');strictSentences.type='checkbox';
const sentenceCount=studioField('studio-sentence-count','Sentence count (1–4; simple sentences without abbreviations)');sentenceCount.type='number';sentenceCount.min='1';sentenceCount.max='4';sentenceCount.value='2';
studio.append(studioNode('p','Sentence checking verifies formatting only. Review canon and prose quality. A malformed model reply is withheld without automatic retry.'));
const storyContent=studioField('studio-content','Draft text to review and save','textarea');storyContent.rows=8;
studioButton('Generate local fiction suggestion',async()=>{
  if(!studioStory)throw new Error('Open or create a story first.');
  if(chatBusy)throw new Error('Wait for or cancel the current model request first.');
  chatBusy=true;studioAbort=new AbortController();studioCancel.disabled=false;
  studioOutput.textContent='Generating locally; this may take up to 90 seconds. No draft is saved automatically.';
  try{const data={action:strictSentences.checked?'story_generate_sentences':'story_generate',id:studioStory.id,revision:studioStory.revision,prompt:storyPrompt.value};if(strictSentences.checked)data.count=Number(sentenceCount.value);const result=await post('/api/workbench',data,studioAbort.signal);if(studioAbort.signal.aborted)throw new Error('Suggestion cancelled.');storyContent.value=result.answer;studioShow(result);}
  finally{chatBusy=false;studioAbort=null;studioCancel.disabled=true;}
});
const studioCancel=studioNode('button','Cancel fiction suggestion');studioCancel.disabled=true;studioCancel.onclick=()=>{if(studioAbort)studioAbort.abort();};studio.append(studioCancel);
studioButton('Save reviewed draft revision',async()=>{if(!studioStory)throw new Error('Open a story first.');studioStory=await studioPost({action:'story_draft',id:studioStory.id,revision:studioStory.revision,content:storyContent.value});studioShow(studioStory);});
const draftIdentity=studioField('studio-draft-id','Draft ID to export (blank uses newest)');
studioButton('Preview fiction text export',async()=>{if(!studioStory||!studioStory.drafts.length)throw new Error('Save a draft first.');studioPreview(await studioPost({action:'story_preview',id:studioStory.id,draft_id:draftIdentity.value||studioStory.drafts[studioStory.drafts.length-1].id}));});
studio.append(studioNode('h3','Reviewed file export'));
const studioSave=studioButton('Confirm workbench preview & save',async()=>{if(!studioPlan)throw new Error('Preview a report first.');studioSave.disabled=true;const result=await post('/api/artifact',{action:'commit',id:studioPlan.id});studioShow(result);});studioSave.disabled=true;
studioButton('Check last workbench file',async()=>{const id=sessionStorage.getItem('jarvis-studio-plan');if(!id)throw new Error('No file receipt in this tab.');const result=await post('/api/artifact',{action:'status',id});studioShow(['authorized','attempting','unverified','verified'].includes(result.state)?await post('/api/artifact',{action:'reconcile',id}):result);});
studio.append(studioOutput);
