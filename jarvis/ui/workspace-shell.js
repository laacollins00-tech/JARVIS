'use strict';
(() => {
 const J=window.JarvisUI;
 const ITEMS=[
  ['01','Chat','Ask JARVIS or use an explicit supported command.','chat',.88,.24,.28],
  ['02','Files','Create and verify local text deliverables.','files',.72,.79,.31],
  ['03','Voice','Push to talk and read a displayed reply.','voice',.82,.78,.62],
  ['04','Research','Use public sources and local evidence.','research',.76,.19,.67],
  ['05','Tasks','Review finite scheduled file work.','tasks',.58,.13,.47],
  ['06','Projects','Plan projects and review writing drafts.','workbench',.68,.86,.48],
  ['07','Memory','Inspect and manage saved local context.','memory',.64,.31,.78],
  ['08','System','Check health, recovery, and Stop controls.','operations',.92,.69,.76]
 ];
 const field=J.createSpatialField();const engine=new J.CompositionEngine();
 function makeObject([index,title,description,target,relevance,x,y]){return J.createSpatialObject({id:'capability:'+target,source:'launcherItems',data:{index,title,description,target,mode:'idle',alwaysVisible:true,fixedPosition:true},resolution:J.InformationResolution.GLANCE,attention:{priority:relevance,relevance,urgency:0,activity:'idle',focusState:'peripheral'},lineage:{origin:'home',representation:'node',previousRepresentation:'indicator',returnTarget:{id:'home',representation:'node'},anchor:x>.5?'peripheral-right':'peripheral-left',layer:'context'},position:{relativeTo:'viewport',anchor:x>.5?'peripheral-right':'peripheral-left',x,y,z:8}});}
 ITEMS.map(makeObject).forEach(o=>J.registerSpatialObject(field,o));
 function build(){
  const old=document.getElementById('home-shortcuts');if(!old)return;
  const shell=document.createElement('section');shell.id='home-shortcuts';shell.className='home-spatial';
  const intro=document.createElement('div');intro.className='jarvis-presence';intro.innerHTML='<span class="presence-kicker">JARVIS / LOCAL ENVIRONMENT</span><h1>Ready.</h1><p>Capabilities surface as context. Select one to expand its existing verified workspace.</p><div class="presence-line" aria-hidden="true"></div>';
  const context=document.createElement('nav');context.id='spatial-context';context.className='spatial-field';context.setAttribute('aria-label','JARVIS capabilities');
  const event=J.createUiEvent({type:'workspace.changed',mode:'idle',source:'location.hash',phase:'result',subject:null,priority:.2,relevance:.4,activity:'idle',focusState:'context',resolution:J.InformationResolution.GLANCE,initiatedBy:'system',interactionSource:'system',attentionSource:'ambient'});
  const plan=engine.compose({field,mode:'idle',event,viewport:{width:innerWidth,height:innerHeight}});
  for(const object of plan.objects){const node=J.contextNode(object);node.addEventListener('click',ev=>{const input=ev.detail===0?'keyboard':'mouse';J.emitUiEvent({type:'workspace.changed',mode:object.data.target,source:'home',phase:'received',subject:object.id,priority:object.attention.priority,relevance:1,activity:'active',focusState:'active',resolution:J.InformationResolution.ACTIVE,initiatedBy:'user',interactionSource:input,attentionSource:'explicit'});});context.append(node);}
  shell.append(intro,context);old.replaceWith(shell);
  const overview=document.getElementById('overview');if(overview)overview.dataset.legacyHome='true';
  const metrics=document.getElementById('home-metrics');if(metrics)metrics.dataset.legacyHome='true';
  document.body.classList.add('spatial-ui-ready');
 }
 function resize(){J.updateViewport(field,{width:innerWidth,height:innerHeight});const spatial=document.getElementById('spatial-context');if(spatial)spatial.dataset.fallback=innerWidth<=760?'linear':'spatial';}
 addEventListener('resize',resize,{passive:true});
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>{build();resize();},{once:true});else{build();resize();}
 Object.assign(J,{spatialField:field,compositionEngine:engine});
})();
