'use strict';
/* JARVIS Projection Field.
   This is a presentation/controller layer around EXISTING dashboard elements.
   It does not impersonate or replace API responses, permissions, confirmations,
   session handling, speech consent, or the persistent Stop control. */
(() => {
  const MODULES = [
    {key:'comms',source:'chat',number:'01',name:'COMMUNICATIONS',description:'Local model conversation and governed command previews'},
    {key:'systems',source:'inventory',number:'02',name:'SYSTEM INVENTORY',description:'Live capability availability, not a fabricated topology'},
    {key:'activity',source:'pj-activity-panel',number:'03',name:'ACTIVITY FIELD',description:'Actual dashboard statuses and active instrument count'},
    {key:'files',source:'files',number:'04',name:'FILE OPERATIONS',description:'Existing preview, exact confirmation, and verification controls'},
    {key:'voice',source:'voice',number:'05',name:'VOICE INTERFACE',description:'Existing private mode, consent, and stop controls'},
    {key:'research',source:'research',number:'06',name:'RESEARCH FIELD',description:'Public research with explicit disclosure and connection'},
    {key:'tasks',source:'tasks',number:'07',name:'TASK CONTROL',description:'Existing reviewed schedules and worker status'},
    {key:'projects',source:'workbench',number:'08',name:'PROJECT STUDIO',description:'Local project boards and writing'},
    {key:'memory',source:'memory',number:'09',name:'MEMORY FIELD',description:'Permission-governed record inspection'},
    {key:'operations',source:'operations',number:'10',name:'SYSTEM CONTROL',description:'Health, backup, recovery, and persistent Stop'},
    {key:'evidence',source:'evidence',number:'11',name:'BUILD EVIDENCE',description:'Recorded test evidence and open decisions'},
    {key:'type',source:'pj-type-panel',number:'12',name:'IDENTITY / TYPE',description:'Original vector glyph study'},
    {key:'build',source:'build',number:'13',name:'BUILD SEQUENCE',description:'Milestone qualification and implementation scope'},
    {key:'comparison',source:'research-review',number:'14',name:'RESEARCH REVIEW',description:'Comparison and review of sourced research'},
    {key:'checkpoint',source:'overview',number:'15',name:'BUILD CHECKPOINT',description:'Current checkpoint and build summary'}
  ];
  const BASE = [
    [.012,.012],[.49,.008],[.964,.008],[.991,.082],
    [.991,.50],[.985,.911],[.947,.987],[.49,.987],
    [.012,.987],[.008,.74],[.008,.35],[.012,.14]
  ];
  const STORAGE = 'jarvis.projection.geometry.v1';
  const SNAPSHOT = 'jarvis.projection.snapshot.v1';
  const byId = id => document.getElementById(id);
  const copy = value => JSON.parse(JSON.stringify(value));
  const clamp = (v,a,b) => Math.max(a,Math.min(v,Math.max(a,b)));
  const moduleByKey = Object.fromEntries(MODULES.map(m=>[m.key,m]));
  const keyForSource = Object.fromEntries(MODULES.map(m=>[m.source,m.key]));
  const shell = document.createElement('div');
  shell.id = 'pj-shell';
  shell.setAttribute('aria-label','JARVIS projected interface');
  let states = {}, windows = {}, selected = null, inspected = null, drag = null;
  let editor = false, editMode = 'move', selectedVertex = null, z = 20;
  let noticeTimeout = 0, lastViewport = null;
  const glyphs = {
    A:'M2 30 L12 2 L22 30 M6 21 H18',B:'M3 2 V30 H15 Q23 30 23 23 Q23 17 15 16 H3 M15 16 Q23 16 23 9 Q23 2 15 2 H3',
    C:'M22 5 L17 2 H9 L3 9 V23 L9 30 H22',D:'M3 2 V30 H12 Q24 30 24 17 V14 Q24 2 12 2 Z',
    E:'M22 2 H3 V30 H22 M3 16 H17',F:'M3 30 V2 H22 M3 16 H17',G:'M22 6 L17 2 H9 L3 9 V23 L9 30 H22 V17 H15',
    H:'M3 2 V30 M22 2 V30 M3 16 H22',I:'M3 2 H22 M12 2 V30 M3 30 H22',
    J:'M22 2 V22 Q22 30 13 30 Q4 30 3 23',K:'M3 2 V30 M22 2 L3 20 M11 14 L23 30',L:'M3 2 V30 H22',
    M:'M2 30 V2 L12 16 L22 2 V30',N:'M3 30 V2 L22 30 V2',O:'M8 2 H17 L23 8 V24 L17 30 H8 L2 24 V8 Z',
    P:'M3 30 V2 H16 Q23 2 23 10 Q23 18 16 18 H3',Q:'M8 2 H17 L23 8 V24 L17 30 H8 L2 24 V8 Z M16 23 L24 32',
    R:'M3 30 V2 H16 Q23 2 23 10 Q23 18 16 18 H3 M14 18 L23 30',
    S:'M22 5 L17 2 H8 L3 8 V13 L9 17 H17 L22 21 V26 L17 30 H7 L2 27',
    T:'M1 2 H24 M12 2 V30',U:'M3 2 V23 L8 30 H18 L23 23 V2',
    V:'M2 2 L12 30 L22 2',W:'M2 2 L6 30 L12 15 L18 30 L23 2',
    X:'M3 2 L22 30 M22 2 L3 30',Y:'M2 2 L12 16 L22 2 M12 16 V30',
    Z:'M3 2 H22 L3 30 H22',
    '0':'M8 2 H17 L23 8 V24 L17 30 H8 L2 24 V8 Z',
    '1':'M7 9 L13 2 V30 M7 30 H20','2':'M3 8 L8 2 H18 L23 8 V13 L3 30 H23',
    '3':'M3 2 H23 L13 16 L23 19 V26 L18 30 H3','4':'M18 30 V2 L3 22 H23',
    '5':'M23 2 H4 V15 H17 L23 20 V25 L18 30 H3',
    '6':'M22 3 L9 3 L3 12 V25 L8 30 H18 L23 24 V20 L17 15 H3',
    '7':'M3 2 H23 L9 30',
    '8':'M8 2 H17 L23 8 V12 L18 16 L23 20 V25 L18 30 H8 L3 25 V20 L8 16 L3 12 V8 Z M8 16 H18',
    '9':'M22 17 H8 L3 12 V7 L8 2 H18 L23 8 V22 L17 30 H3',
    '.':'M10 28 H14','-':'M4 16 H22','/':'M3 32 L23 0',':':'M12 9 V12 M12 23 V26'
  };
  function svgLetters(svg, textValue) {
    const text = String(textValue || 'JARVIS').toUpperCase().slice(0,28);
    const ns = 'http://www.w3.org/2000/svg';
    svg.replaceChildren();
    svg.setAttribute('viewBox','0 0 ' + Math.max(145,text.length*30+5) + ' 39');
    [...text].forEach((char,index) => {
      if (!glyphs[char]) return;
      const g = document.createElementNS(ns,'g');
      const path = document.createElementNS(ns,'path');
      g.setAttribute('transform','translate(' + (index*30+2) + ' 2)');
      path.setAttribute('d',glyphs[char]);
      path.setAttribute('fill','none');
      path.setAttribute('stroke',index%7===6?'#ebbd82':'#daf2f4');
      path.setAttribute('stroke-width','1.75');
      path.setAttribute('stroke-linecap','square');
      path.setAttribute('stroke-linejoin','miter');
      g.append(path);svg.append(g);
    });
  }
  function createShell() {
    shell.innerHTML =
      '<svg class="pj-backdrop" viewBox="0 0 1100 800" preserveAspectRatio="none" aria-hidden="true">' +
        '<g fill="none" stroke="#5db4c8" stroke-opacity=".125" stroke-width=".65">' +
          '<path d="M30 135 H1070 M30 675 H1070 M35 130 V675 M1065 130 V675 M550 110 V680 M30 405 H1070" stroke-dasharray="2 12"/>' +
          '<ellipse cx="550" cy="405" rx="457" ry="237"/><ellipse cx="550" cy="405" rx="342" ry="176"/>' +
          '<path d="M18 118 V63 H91 M1082 118 V63 H1009 M18 651 V729 H91 M1082 651 V729 H1009"/>' +
        '</g></svg>' +
      '<div class="pj-top"><div class="pj-topline">' +
        '<svg class="pj-brand" id="pj-brand" role="img" aria-label="Original JARVIS wordmark"></svg>' +
        '<div class="pj-status">J.A.R.V.I.S. / PROJECTION ENVIRONMENT<div>LOCAL SERVER <strong id="pj-link">CHECKING</strong></div></div>' +
      '</div><div class="pj-toolbar" role="group" aria-label="Workspace commands">' +
        '<span class="pj-kicker">SPATIAL FIELD / USER CONTROLLED</span>' +
        '<button class="pj-btn" id="pj-clear">CLEAR FIELD</button>' +
        '<button class="pj-btn" id="pj-arrange">ARRANGE</button>' +
        '<button class="pj-btn" id="pj-analysis">ANALYSIS SETUP</button>' +
        '<button class="pj-btn" id="pj-build-setup">BUILD SETUP</button>' +
        '<button class="pj-btn" id="pj-operations-setup">OPERATIONS SETUP</button>' +
        '<button class="pj-btn" id="pj-operator-logout">SIGN OUT</button>' +
      '</div></div>' +
      '<div class="pj-label">PROJECTION FIELD / EXPLICIT INSTRUMENT CONTROL</div>' +
      '<div class="pj-idle" id="pj-idle">' +
        '<svg class="pj-idle-mark" viewBox="0 0 300 128" aria-hidden="true"><g fill="none" stroke="#59bbd4" opacity=".45">' +
         '<path d="M15 64 H105 M195 64 H285 M150 3 V43 M150 85 V125" stroke-dasharray="2 8"/>' +
         '<circle cx="150" cy="64" r="41" stroke-dasharray="2 8"/><circle cx="150" cy="64" r="29"/>' +
         '<path d="M123 64 L150 37 L177 64 L150 91 Z" stroke="#dcac76"/>' +
         '<path d="M136 64 L150 50 L164 64 L150 78 Z" stroke="#97e9ef"/></g><circle cx="150" cy="64" r="2" fill="#eabf8c"/></svg>' +
        '<h1 class="pj-idle-title">AWAITING DIRECTIVE</h1>' +
        '<div class="pj-idle-line"></div><p class="pj-idle-detail">NO INSTRUMENTS DEPLOYED<br>SELECT A CAPABILITY OR ADDRESS JARVIS BELOW</p>' +
      '</div>' +
      '<div class="pj-editor" id="pj-editor" hidden role="group" aria-label="Projection geometry tools">' +
        '<strong id="pj-edit-label">SELECTED INSTRUMENT</strong>' +
        '<button class="pj-btn" data-edit-mode="move" aria-pressed="true">MOVE</button>' +
        '<button class="pj-btn" data-edit-mode="resize" aria-pressed="false">RESIZE</button>' +
        '<button class="pj-btn" data-edit-mode="shape" aria-pressed="false">EDIT SHAPE</button>' +
        '<label>W <input type="number" id="pj-edit-width" min="200" aria-label="Width in pixels">PX</label>' +
        '<label>H <input type="number" id="pj-edit-height" min="165" aria-label="Height in pixels">PX</label>' +
        '<button class="pj-btn" id="pj-add-vertex">+ NODE</button>' +
        '<button class="pj-btn" id="pj-remove-vertex">− NODE</button>' +
        '<button class="pj-btn" id="pj-reset-shape">RESET FORM</button>' +
        '<button class="pj-btn" id="pj-edit-done">DONE</button>' +
      '</div>' +
      '<div class="pj-palette" id="pj-palette" hidden role="dialog" aria-label="Capability selection">' +
        '<div class="pj-palette-top"><div><div class="pj-kicker">CAPABILITY INDEX / SUMMON ON REQUEST</div><h2>Available instruments</h2></div>' +
          '<button class="pj-btn" id="pj-palette-close">CLOSE / ×</button></div>' +
        '<div class="pj-palette-grid" id="pj-modules"></div>' +
        '<p style="font-size:11px;color:#81abb9">All backend permissions, consent, and exact-preview confirmations remain inside their original instruments.</p>' +
      '</div>' +
      '<div class="pj-toast" id="pj-toast" role="status" aria-live="polite"></div>' +
      '<div class="pj-bottom"><div class="pj-mintray" id="pj-mintray" aria-label="Minimized instruments"></div>' +
        '<div class="pj-command"><span class="pj-prompt-sign">›</span>' +
          '<input id="pj-command" type="text" maxlength="2000" aria-label="Open an instrument or send a message to JARVIS" ' +
          'placeholder="Open research, or send a message to JARVIS…">' +
          '<button class="pj-btn" id="pj-send">SEND / ENTER</button></div>' +
        '<div class="pj-dock" role="group" aria-label="Projection dock">' +
          '<button class="pj-btn" data-quick="comms">01 / COMMS</button>' +
          '<button class="pj-btn" data-quick="systems">02 / SYSTEMS</button>' +
          '<button class="pj-btn" data-quick="activity">03 / ACTIVITY</button>' +
          '<button class="pj-btn" id="pj-open-palette">+ MODULES</button>' +
          '<button class="pj-btn" id="pj-toggle-editor">EDIT GEOMETRY</button>' +
          '<button class="pj-btn" id="pj-capture">CAPTURE</button>' +
          '<button class="pj-btn" id="pj-recall">RECALL</button>' +
          '<button class="pj-btn" id="pj-system-stop-shortcut">SYSTEM STOP</button>' +
          '<span class="pj-dock-status" id="pj-dock-status">IDLE / 00 INSTRUMENTS</span>' +
        '</div></div>';
    document.body.append(shell);
    svgLetters(byId('pj-brand'),'JARVIS');
  }
  function makeSyntheticPanels() {
    const activity = document.createElement('section');
    activity.id='pj-activity-panel';activity.className='pj-workspace';
    activity.innerHTML='<div class="heading"><h2>Activity field</h2><span>Observed local dashboard signals</span></div>' +
      '<div class="pj-activity-grid">' +
      '<span>SERVER CONNECTION</span><b id="pj-activity-connection">CHECKING</b>' +
      '<span>CHAT STATUS</span><b id="pj-activity-chat">NOT CHECKED</b>' +
      '<span>VOICE STATUS</span><b id="pj-activity-voice">PRIVATE / CHECKING</b>' +
      '<span>WORKER STATUS</span><b id="pj-activity-worker">NOT CHECKED</b>' +
      '<span>DEPLOYED INSTRUMENTS</span><b id="pj-activity-count">00</b></div>' +
      '<p class="muted">These labels reflect existing dashboard controls. This is not CPU or model-performance telemetry.</p>' +
      '<button id="pj-refresh-status" class="pj-btn" type="button">REFRESH ACTUAL STATUS</button>';
    shell.append(activity);
    byId('pj-refresh-status').addEventListener('click',() => {
      byId('refresh')?.click();
      syncSignals();
    });
    const type = document.createElement('section');
    type.id='pj-type-panel';type.className='pj-workspace pj-identity-lab';
    type.innerHTML='<span class="eyebrow">ORIGINAL VECTOR LETTERFORMS / DISPLAY STUDY</span>' +
      '<h2>JARVIS Display</h2>' +
      '<label for="pj-type-input">SPECIMEN TEXT</label>' +
      '<input id="pj-type-input" maxlength="28" value="JARVIS SYSTEM">' +
      '<svg id="pj-type-svg" class="pj-original-word" role="img" aria-label="Original JARVIS glyph specimen"></svg>' +
      '<p>Distinctive angular terminals and uniform technical strokes. The glyphs here are original vectors, not a downloaded font.</p>' +
      '<p class="muted">Font metrics, lowercase, punctuation coverage, and an installable font file are separate qualification work. Long-form text continues to use a readable system font.</p>';
    shell.append(type);
    byId('pj-type-input').addEventListener('input',() => svgLetters(byId('pj-type-svg'),byId('pj-type-input').value));
    svgLetters(byId('pj-type-svg'),'JARVIS SYSTEM');
  }
  function createModule(m) {
    const element = document.createElement('div');
    element.className='pj-projection';
    element.dataset.key=m.key;
    element.dataset.open='false';
    element.setAttribute('aria-label',m.name+' projection');
    element.innerHTML =
      '<div class="pj-plane"></div>' +
      '<svg class="pj-outline" viewBox="0 0 1000 1000" preserveAspectRatio="none" aria-hidden="true"><polygon></polygon></svg>' +
      '<div class="pj-edge-grab" title="Drag the top edge to reposition"></div>' +
      '<div class="pj-head" title="Drag the top edge to reposition">' +
        '<span class="pj-number">'+m.number+' //</span>' +
        '<span class="pj-name">'+m.name+'</span>' +
        '<button data-pj-action="inspect" type="button" aria-label="Inspect '+m.name+'">INSPECT</button>' +
        '<button data-pj-action="min" type="button" aria-label="Minimize '+m.name+'">MIN</button>' +
        '<button data-pj-action="stow" type="button" aria-label="Stow '+m.name+'">STOW</button>' +
      '</div>' +
      '<div class="pj-viewport" tabindex="0" role="region" aria-label="'+m.name+' content"></div>' +
      '<button class="pj-corner" type="button" aria-label="Resize '+m.name+'" title="Resize from corner"></button>' +
      '<div class="pj-size-handles" hidden></div><div class="pj-shape-handles" hidden></div>';
    shell.append(element);
    windows[m.key]=element;
    attachDrag(element.querySelector('.pj-edge-grab'),m.key,'move');
    attachDrag(element.querySelector('.pj-head'),m.key,'move');
    attachDrag(element.querySelector('.pj-corner'),m.key,'resize','se');
    const edges = [['nw',0,0],['n',50,0],['ne',100,0],['e',100,50],['se',100,100],['s',50,100],['sw',0,100],['w',0,50]];
    const sizing = element.querySelector('.pj-size-handles');
    edges.forEach(([dir,x,y]) => {
      const handle = document.createElement('button');
      handle.type='button';handle.dataset.dir=dir;
      handle.style.left=x+'%';handle.style.top=y+'%';
      handle.setAttribute('aria-label','Resize '+m.name+' '+dir);
      sizing.append(handle);attachDrag(handle,m.key,'resize',dir);
    });
    element.querySelector('[data-pj-action=inspect]').addEventListener('click',()=>inspect(m.key));
    element.querySelector('[data-pj-action=min]').addEventListener('click',()=>minimize(m.key));
    element.querySelector('[data-pj-action=stow]').addEventListener('click',()=>stow(m.key));
    element.addEventListener('pointerdown',event=>{
      if(!event.target.closest('button,input,textarea,select,a')&&!inspected)choose(m.key);
    });
    const button=document.createElement('button');
    button.type='button';button.className='pj-module';
    const num=document.createElement('span');num.className='pj-module-num';num.textContent=m.number;
    const caption=document.createElement('span');caption.className='pj-module-name';caption.textContent=m.name;
    const desc=document.createElement('span');desc.className='pj-module-desc';desc.textContent=m.description;
    caption.append(desc);button.append(num,caption);
    button.addEventListener('click',()=>summon(m.key));
    byId('pj-modules').append(button);
  }
  function mountSource(m) {
    const section=byId(m.source),pane=windows[m.key];
    if(!section||!pane)return;
    const viewport=pane.querySelector('.pj-viewport');
    if(section.parentNode===viewport)return;
    section.hidden=false;
    section.classList.add('pj-workspace');
    viewport.append(section);
    const placeholder=viewport.querySelector('.pj-loading');
    if(placeholder)placeholder.remove();
  }
  function dimensions() {
    const w=shell.clientWidth,h=shell.clientHeight,compact=w<760;
    const top=compact?118:140;
    const bottom=compact?156:130;
    return {w,h,compact,top,bottom,gap:14,margin:compact?12:22,minW:Math.min(220,w-28),minH:165};
  }
  function fit(s) {
    const b=dimensions();
    s.w=clamp(s.w,b.minW,b.w-2*b.margin);
    s.h=clamp(s.h,b.minH,b.h-b.top-b.bottom);
    s.x=clamp(s.x,b.margin,b.w-b.margin-s.w);
    s.y=clamp(s.y,b.top,b.h-b.bottom-s.h);
  }
  function polygon(points) {
    return 'polygon('+points.map(p=>(p[0]*100).toFixed(2)+'% '+(p[1]*100).toFixed(2)+'%').join(',')+')';
  }
  function render(key) {
    const s=states[key],pane=windows[key];
    if(!s||!pane)return;
    pane.style.left=s.x+'px';pane.style.top=s.y+'px';
    pane.style.width=s.w+'px';pane.style.height=s.h+'px';pane.style.zIndex=s.z;
    pane.dataset.open=String(s.open&&!s.min);
    pane.dataset.selected=String(selected===key);
    pane.dataset.dim=String(!!inspected&&inspected.key!==key);
    pane.inert=!s.open||s.min||!!inspected&&inspected.key!==key;
    pane.setAttribute('aria-hidden',String(!s.open||s.min));
    pane.querySelector('.pj-plane').style.clipPath=polygon(s.points);
    pane.querySelector('.pj-outline polygon').setAttribute('points',s.points.map(p=>(p[0]*1000).toFixed(1)+','+(p[1]*1000).toFixed(1)).join(' '));
    pane.querySelector('[data-pj-action=inspect]').textContent=inspected?.key===key?'RETURN':'INSPECT';
    pane.querySelector('.pj-size-handles').hidden=!(editor&&editMode==='resize'&&selected===key&&!inspected&&s.open&&!s.min);
    pane.querySelector('.pj-shape-handles').hidden=!(editor&&editMode==='shape'&&selected===key&&!inspected&&s.open&&!s.min);
    pane.querySelectorAll('.pj-shape-handles button').forEach(button=>{
      const p=s.points[Number(button.dataset.index)];
      if(p){button.style.left=(p[0]*100)+'%';button.style.top=(p[1]*100)+'%';}
    });
  }
  function sync() {
    MODULES.forEach(m=>render(m.key));
    const active=MODULES.filter(m=>states[m.key].open&&!states[m.key].min);
    byId('pj-idle').hidden=active.length>0;
    byId('pj-dock-status').textContent=active.length
       ?String(active.length).padStart(2,'0')+' DEPLOYED / '+(selected?moduleByKey[selected].name:'FIELD')
       :'IDLE / 00 INSTRUMENTS';
    byId('pj-activity-count').textContent=String(active.length).padStart(2,'0');
    const tray=byId('pj-mintray');tray.replaceChildren();
    MODULES.filter(m=>states[m.key].open&&states[m.key].min).forEach(m=>{
      const b=document.createElement('button');b.type='button';
      b.textContent=m.number+' / '+m.name+' · RESTORE';
      b.addEventListener('click',()=>restore(m.key));tray.append(b);
    });
    byId('pj-editor').hidden=!editor||!selected;
    byId('pj-toggle-editor').textContent=editor?'CLOSE EDITOR':'EDIT GEOMETRY';
    if(selected){
      const s=states[selected];
      byId('pj-edit-label').textContent=moduleByKey[selected].name+' / GEOMETRY';
      byId('pj-edit-width').value=Math.round(s.w);
      byId('pj-edit-height').value=Math.round(s.h);
      byId('pj-edit-width').disabled=!!inspected||s.min;
      byId('pj-edit-height').disabled=!!inspected||s.min;
    }
    shell.querySelectorAll('[data-edit-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.editMode===editMode)));
    syncSignals();
  }
  function syncSignals() {
    const values=[
      ['pj-activity-connection','connection','Not checked'],
      ['pj-activity-chat','chat-status','Not checked'],
      ['pj-activity-voice','voice-status','Not checked'],
      ['pj-activity-worker','worker-status','Not checked']
    ];
    values.forEach(([target,source,defaultText])=>{
      const element=byId(target),sourceElement=byId(source);
      if(element)element.textContent=(sourceElement?.textContent||defaultText).trim().slice(0,140);
    });
    const connection=(byId('connection')?.textContent||'Checking').trim().toUpperCase();
    byId('pj-link').textContent=connection.includes('DISCONNECTED')?'OFFLINE':
      connection.includes('STALE')?'STALE':connection.includes('CONNECTED')?'CONNECTED':'CHECKING';
  }
  function toast(text) {
    const element=byId('pj-toast');element.textContent=text;element.dataset.show='true';
    window.clearTimeout(noticeTimeout);
    noticeTimeout=window.setTimeout(()=>{element.dataset.show='false';},2900);
  }
  function persist() {
    try{
      const data={version:1,geometry:{}};
      MODULES.forEach(m=>{
        const s=states[m.key];
        data.geometry[m.key]={x:s.x,y:s.y,w:s.w,h:s.h,points:s.points};
      });
      localStorage.setItem(STORAGE,JSON.stringify(data));
    }catch(_){}
  }
  function validPoints(points) {
    return Array.isArray(points)&&points.length>=4&&points.length<=32&&points.every(
      p=>Array.isArray(p)&&p.length===2&&p.every(v=>typeof v==='number'&&Number.isFinite(v)&&v>=0&&v<=1)
    );
  }
  function restoreGeometry() {
    let stored;
    try{stored=JSON.parse(localStorage.getItem(STORAGE)||'null');}catch(_){return}
    if(stored?.version!==1||typeof stored.geometry!=='object')return;
    MODULES.forEach(m=>{
      const saved=stored.geometry[m.key],s=states[m.key];
      if(!saved)return;
      for(const k of ['x','y','w','h'])if(typeof saved[k]==='number'&&Number.isFinite(saved[k]))s[k]=saved[k];
      if(validPoints(saved.points))s.points=copy(saved.points);
      fit(s);
    });
  }
  function choose(key) {
    if(inspected&&inspected.key!==key)return;
    selected=key;states[key].z=++z;selectedVertex=null;sync();
  }
  function visibleKeys() {
    return MODULES.map(m=>m.key).filter(k=>states[k].open&&!states[k].min);
  }
  function capacity() { return dimensions().compact?2:4; }
  function arrange() {
    if(inspected)exitInspect();
    const keys=visibleKeys(),n=keys.length,b=dimensions();
    if(!n){sync();return}
    const width=b.w-2*b.margin,usable=b.h-b.top-b.bottom;
    const slots=[];
    if(n===1){
      slots.push([b.margin+width*.16,b.top+usable*.13,width*.68,usable*.70]);
    }else if(b.compact){
      const height=(usable-b.gap*(n-1))/n;
      for(let i=0;i<n;i++)slots.push([b.margin,b.top+(height+b.gap)*i,width,height]);
    }else if(n===2){
      const item=(width-b.gap)/2;
      slots.push([b.margin,b.top+usable*.12,item,usable*.74]);
      slots.push([b.margin+item+b.gap,b.top+usable*.12,item,usable*.74]);
    }else{
      const item=(width-b.gap)/2,height=(usable-b.gap)/2;
      for(let i=0;i<n;i++)slots.push([b.margin+(i%2)*(item+b.gap),b.top+Math.floor(i/2)*(height+b.gap),item,height]);
    }
    keys.forEach((key,i)=>{
      const s=states[key],rect=slots[i];
      [s.x,s.y,s.w,s.h]=rect;fit(s);
    });
    sync();persist();
  }
  function summon(key) {
    const s=states[key];if(!s)return;
    if(inspected)exitInspect();
    if(s.open&&!s.min){choose(key);byId('pj-palette').hidden=true;return}
    if(visibleKeys().length>=capacity()){toast('FIELD FULL — MINIMIZE OR STOW AN INSTRUMENT');return}
    s.open=true;s.min=false;selected=key;s.z=++z;
    byId('pj-palette').hidden=true;
    arrange();
    toast(moduleByKey[key].name+' / DEPLOYED');
  }
  function stow(key) {
    if(inspected?.key===key)exitInspect();
    const s=states[key];s.open=false;s.min=false;
    if(selected===key)selected=visibleKeys().find(k=>k!==key)||null;
    arrange();toast(moduleByKey[key].name+' / STOWED');
  }
  function minimize(key) {
    if(inspected?.key===key)exitInspect();
    const s=states[key];s.savedMinRect={x:s.x,y:s.y,w:s.w,h:s.h};
    s.open=true;s.min=true;
    if(selected===key)selected=visibleKeys()[0]||null;
    arrange();toast(moduleByKey[key].name+' / MINIMIZED');
  }
  function overlaps(rect,key) {
    const gap=10;
    return visibleKeys().some(k=>{
      if(k===key)return false;
      const s=states[k];
      return rect.x<s.x+s.w+gap&&rect.x+rect.w>s.x-gap&&rect.y<s.y+s.h+gap&&rect.y+rect.h>s.y-gap;
    });
  }
  function restore(key) {
    const s=states[key];if(!s)return;
    if(visibleKeys().length>=capacity()){toast('FIELD FULL — MINIMIZE OR STOW AN INSTRUMENT');return}
    s.open=true;s.min=false;selected=key;s.z=++z;
    const rect=s.savedMinRect;
    if(rect&&!overlaps(rect,key)){
      Object.assign(s,rect);fit(s);sync();persist();
    }else arrange();
    toast(moduleByKey[key].name+' / RESTORED');
  }
  function inspect(key) {
    if(inspected?.key===key){exitInspect();return}
    if(inspected)exitInspect();
    const s=states[key],b=dimensions();
    if(!s.open||s.min)return;
    inspected={key,rect:{x:s.x,y:s.y,w:s.w,h:s.h}};
    s.x=b.margin;s.y=b.top+54;s.w=b.w-2*b.margin;s.h=b.h-b.top-b.bottom-62;
    s.z=++z;selected=key;sync();toast(moduleByKey[key].name+' / INSPECTION');
  }
  function exitInspect() {
    if(!inspected)return;
    const {key,rect}=inspected;
    Object.assign(states[key],rect);inspected=null;
    sync();toast(moduleByKey[key].name+' / RETURNED');
  }
  function clear() {
    if(inspected)exitInspect();
    MODULES.forEach(m=>{states[m.key].open=false;states[m.key].min=false;});
    selected=null;editor=false;byId('pj-palette').hidden=true;
    sync();toast('PROJECTION FIELD / CLEARED');
  }
  function preset(keys,label) {
    if(keys.length>capacity()){toast('TOO MANY INSTRUMENTS FOR THIS DISPLAY');return}
    if(inspected)exitInspect();
    MODULES.forEach(m=>{states[m.key].open=keys.includes(m.key);states[m.key].min=false;});
    selected=keys[0]||null;
    if(selected)states[selected].z=++z;
    arrange();toast(label+' / REQUESTED ARRANGEMENT');
  }
  function beginDrag(target,key,kind,dir,event) {
    if(event.button!==0||inspected)return;
    if(kind==='move'&&event.target.closest('button,input,a'))return;
    const s=states[key];if(!s.open||s.min)return;
    event.preventDefault();event.stopPropagation();
    choose(key);
    drag={key,kind,dir,id:event.pointerId,cx:event.clientX,cy:event.clientY,
      rect:{x:s.x,y:s.y,w:s.w,h:s.h},
      point:kind==='point'?copy(s.points[dir]):null};
    windows[key].classList.add('pj-dragging');
    target.setPointerCapture(event.pointerId);
  }
  function attachDrag(target,key,kind,dir) {
    target.addEventListener('pointerdown',event=>beginDrag(target,key,kind,dir,event));
    target.addEventListener('pointermove',event=>{
      const d=drag;
      if(!d||d.key!==key||d.kind!==kind||d.id!==event.pointerId)return;
      const s=states[key],b=dimensions(),dx=event.clientX-d.cx,dy=event.clientY-d.cy,r=d.rect;
      if(kind==='move'){
        s.x=clamp(r.x+dx,b.margin,b.w-b.margin-s.w);
        s.y=clamp(r.y+dy,b.top,b.h-b.bottom-s.h);
      }else if(kind==='point'){
        const p=s.points[dir];
        p[0]=clamp(d.point[0]+dx/s.w,.006,.994);
        p[1]=clamp(d.point[1]+dy/s.h,.006,.994);
        selectedVertex=dir;
      }else{
        let {x,y,w,h}=r;
        if(dir.includes('w')){x=clamp(r.x+dx,b.margin,r.x+r.w-b.minW);w=r.w+r.x-x}
        if(dir.includes('e'))w=clamp(r.w+dx,b.minW,b.w-b.margin-r.x);
        if(dir.includes('n')){y=clamp(r.y+dy,b.top,r.y+r.h-b.minH);h=r.h+r.y-y}
        if(dir.includes('s'))h=clamp(r.h+dy,b.minH,b.h-b.bottom-r.y);
        Object.assign(s,{x,y,w,h});
      }
      render(key);
      if(editor){byId('pj-edit-width').value=Math.round(s.w);byId('pj-edit-height').value=Math.round(s.h)}
    });
    const end=event=>{
      if(drag?.key===key&&drag.id===event.pointerId){
        drag=null;windows[key].classList.remove('pj-dragging');sync();persist();
      }
    };
    target.addEventListener('pointerup',end);
    target.addEventListener('pointercancel',end);
    target.addEventListener('lostpointercapture',()=>{
      if(drag?.key===key)drag=null;
      windows[key].classList.remove('pj-dragging');
    });
  }
  function buildVertices(key) {
    const holder=windows[key].querySelector('.pj-shape-handles');holder.replaceChildren();
    states[key].points.forEach((p,index)=>{
      const button=document.createElement('button');button.type='button';
      button.dataset.index=index;
      button.setAttribute('aria-label','Move '+moduleByKey[key].name+' outline vertex '+(index+1));
      button.title='Drag vertex, or use arrow keys';
      holder.append(button);attachDrag(button,key,'point',index);
      button.addEventListener('click',()=>{selectedVertex=index;});
      button.addEventListener('keydown',event=>{
        const offsets={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
        const delta=offsets[event.key];if(!delta)return;
        event.preventDefault();selectedVertex=index;
        const s=states[key],step=event.shiftKey?.025:.006;
        s.points[index][0]=clamp(s.points[index][0]+delta[0]*step,.006,.994);
        s.points[index][1]=clamp(s.points[index][1]+delta[1]*step,.006,.994);
        render(key);persist();
      });
    });
  }
  function initializeStates() {
    const b=dimensions();
    MODULES.forEach((m,i)=>{
      states[m.key]={x:b.margin+22+i*3,y:b.top+12+i*3,w:b.w*.52,h:(b.h-b.top-b.bottom)*.65,
        points:copy(BASE),open:false,min:false,z:++z};
      fit(states[m.key]);
    });
    restoreGeometry();
  }
  function showPalette(){byId('pj-palette').hidden=false;byId('pj-palette-close').focus();}
  function relayCommand() {
    const input=byId('pj-command'),text=input.value.trim();if(!text)return;
    input.value='';
    const command=text.match(/^(?:open|show|summon|display)\s+(.+)$/i);
    if(command){
      const phrase=command[1].toLowerCase();
      const aliases=[
        [/^chat$|^communications?$|^conversation$/,'comms'],
        [/^systems?$|^capabilit|^topology$/,'systems'],
        [/^activity$|^telemetry$/,'activity'],[/^files?|^documents?/,'files'],
        [/^voice$|^audio$/,'voice'],[/^research$/,'research'],
        [/^tasks?$|^schedule$/,'tasks'],[/^projects?|^writing$/,'projects'],
        [/^memory$/,'memory'],[/^operations?$|^health$|^control$/,'operations'],
        [/^evidence$/,'evidence'],[/^identity$|^typography$|^font$/,'type'],
        [/^build$|^progress$/,'build'],[/^research review$|^comparison$/,'comparison'],
        [/^checkpoint$|^overview$/,'checkpoint']
      ];
      const found=aliases.find(([re])=>re.test(phrase));
      if(found){summon(found[1]);return}
    }
    // Explicit send uses the EXISTING chat form, including its security policy.
    // If it is unavailable, leave the message in its input for review.
    const originalPrompt=byId('prompt'),form=byId('chat-form');
    if(!originalPrompt||!form){toast('CHAT INTERFACE NOT READY');input.value=text;return}
    summon('comms');
    originalPrompt.value=text;
    originalPrompt.dispatchEvent(new Event('input',{bubbles:true}));
    if(states.comms.open&&!states.comms.min&&typeof form.requestSubmit==='function'){
      window.pendingInteractionSource='text';
      form.requestSubmit();
    }else toast('FIELD FULL — MESSAGE LEFT IN CHAT FOR REVIEW');
  }
  function install() {
    createShell();
    makeSyntheticPanels();
    initializeStates();
    MODULES.forEach(m=>{createModule(m);buildVertices(m.key);});
    MODULES.forEach(m=>mountSource(m));
    // Some legacy workspaces are inserted by deferred extension scripts.
    // In particular, workbench.js inserts relative to #build after this bootstrap.
    new MutationObserver(records=>{
      const hasSection=records.some(record=>[...record.addedNodes].some(n=>
        n.nodeType===1&&(n.tagName==='SECTION'||n.querySelector?.('section'))
      ));
      if(hasSection)MODULES.forEach(m=>mountSource(m));
    }).observe(document.body,{childList:true,subtree:true});
    if(byId('connection')){
      new MutationObserver(syncSignals).observe(byId('connection'),{childList:true,characterData:true,subtree:true});
    }
    if(byId('chat-status')){
      new MutationObserver(syncSignals).observe(byId('chat-status'),{childList:true,characterData:true,subtree:true});
    }
    shell.querySelectorAll('[data-quick]').forEach(b=>b.addEventListener('click',()=>summon(b.dataset.quick)));
    byId('pj-open-palette').addEventListener('click',showPalette);
    byId('pj-palette-close').addEventListener('click',()=>{byId('pj-palette').hidden=true;});
    byId('pj-clear').addEventListener('click',clear);
    byId('pj-arrange').addEventListener('click',()=>{arrange();toast('FIELD / CLEAN ARRANGEMENT');});
    byId('pj-analysis').addEventListener('click',()=>preset(['comms','systems'],'ANALYSIS'));
    byId('pj-build-setup').addEventListener('click',()=>preset(['projects','files'],'BUILD'));
    byId('pj-operations-setup').addEventListener('click',()=>preset(['operations','activity'],'OPERATIONS'));
    byId('pj-send').addEventListener('click',relayCommand);
    byId('pj-command').addEventListener('keydown',e=>{
      if(e.key==='Enter'){e.preventDefault();relayCommand();}
    });
    byId('pj-system-stop-shortcut').addEventListener('click',()=>{
      summon('operations');
      // Never invoke persistent Stop from a shortcut or without confirmation.
      toast('PERSISTENT STOP CONTROL IS IN SYSTEM OPERATIONS');
    });
    byId('pj-toggle-editor').addEventListener('click',()=>{
      if(!selected){toast('SELECT AN INSTRUMENT FIRST');return;}
      editor=!editor;sync();
    });
    byId('pj-edit-done').addEventListener('click',()=>{editor=false;sync();persist();});
    shell.querySelectorAll('[data-edit-mode]').forEach(b=>b.addEventListener('click',()=>{
      editMode=b.dataset.editMode;sync();
    }));
    for(const [id,field] of [['pj-edit-width','w'],['pj-edit-height','h']]){
      byId(id).addEventListener('change',e=>{
        if(!selected||inspected||states[selected].min)return;
        const v=Number(e.target.value);
        if(!Number.isFinite(v))return;
        states[selected][field]=v;fit(states[selected]);sync();persist();
      });
    }
    byId('pj-reset-shape').addEventListener('click',()=>{
      if(!selected)return;
      states[selected].points=copy(BASE);selectedVertex=null;buildVertices(selected);sync();persist();
    });
    byId('pj-add-vertex').addEventListener('click',()=>{
      if(!selected||states[selected].points.length>=32)return;
      const points=states[selected].points;
      let max=-1,index=0;
      points.forEach((p,i)=>{
        const q=points[(i+1)%points.length];
        const distance=(p[0]-q[0])**2+(p[1]-q[1])**2;
        if(distance>max){max=distance;index=i;}
      });
      const a=points[index],b=points[(index+1)%points.length];
      points.splice(index+1,0,[(a[0]+b[0])/2,(a[1]+b[1])/2]);
      selectedVertex=index+1;buildVertices(selected);sync();persist();
    });
    byId('pj-remove-vertex').addEventListener('click',()=>{
      if(!selected)return;
      const points=states[selected].points;
      if(points.length<=4){toast('FOUR VERTICES MINIMUM');return;}
      if(selectedVertex===null){toast('SELECT A SHAPE NODE FIRST');return;}
      points.splice(selectedVertex,1);selectedVertex=null;buildVertices(selected);sync();persist();
    });
    byId('pj-capture').addEventListener('click',()=>{
      try{
        const stateForSave={version:1,states:copy(states),selected};
        localStorage.setItem(SNAPSHOT,JSON.stringify(stateForSave));
        toast('FIELD SNAPSHOT / SAVED LOCALLY');
      }catch(_){toast('FIELD SNAPSHOT / STORAGE UNAVAILABLE');}
    });
    byId('pj-recall').addEventListener('click',()=>{
      let saved;
      try{saved=JSON.parse(localStorage.getItem(SNAPSHOT)||'null');}catch(_){}
      if(saved?.version!==1||!saved.states){toast('NO FIELD SNAPSHOT AVAILABLE');return;}
      if(inspected)exitInspect();
      const keys=MODULES.map(m=>m.key);
      const active=keys.filter(k=>saved.states[k]?.open&&!saved.states[k]?.min);
      if(active.length>capacity()){toast('SNAPSHOT EXCEEDS CURRENT DISPLAY CAPACITY');return;}
      keys.forEach(k=>{
        const s=saved.states[k];if(!s)return;
        if(!validPoints(s.points))return;
        for(const field of ['x','y','w','h'])if(!Number.isFinite(s[field]))return;
        Object.assign(states[k],{x:s.x,y:s.y,w:s.w,h:s.h,open:!!s.open,min:!!s.min,points:copy(s.points)});
        fit(states[k]);buildVertices(k);
      });
      selected=keys.includes(saved.selected)?saved.selected:null;
      sync();persist();toast('FIELD SNAPSHOT / RECALLED');
    });
    shell.addEventListener('click',e=>{
      const a=e.target.closest('a[href^="#"]');
      if(!a||e.defaultPrevented)return;
      const key=keyForSource[a.getAttribute('href').slice(1)];
      if(key){e.preventDefault();summon(key);}
    });
    document.addEventListener('keydown',e=>{
      if(e.key==='Escape'){
        if(inspected)exitInspect();
        else if(!byId('pj-palette').hidden)byId('pj-palette').hidden=true;
        else if(editor){editor=false;sync();}
      }
      if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){
        e.preventDefault();byId('pj-command').focus();
      }
    });
    window.addEventListener('resize',()=>{
      const b=dimensions();
      if(!lastViewport)return;
      if(Math.abs(lastViewport.w-b.w)<1&&Math.abs(lastViewport.h-b.h)<1)return;
      if(inspected)exitInspect();
      const rx=b.w/lastViewport.w,ry=b.h/lastViewport.h;
      MODULES.forEach(m=>{
        const s=states[m.key];s.x*=rx;s.w*=rx;s.y*=ry;s.h*=ry;fit(s);
      });
      lastViewport={w:b.w,h:b.h};sync();
    });
    lastViewport=dimensions();
    // Critical: ALWAYS start with no visible projections, including after refresh.
    // Persist geometry only. Restore visibility solely after explicit Recall.
    MODULES.forEach(m=>{states[m.key].open=false;states[m.key].min=false;});
    selected=null;
    sync();
    document.documentElement.classList.add('jarvis-projection-ready');
  }
  if(document.readyState==='loading'){
    document.addEventListener('DOMContentLoaded',install,{once:true});
  }else install();
})();
