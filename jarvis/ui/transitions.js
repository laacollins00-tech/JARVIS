'use strict';
(() => {
 const J=window.JarvisUI,DURATIONS={enter:420,exit:250,focus:420,defocus:320,expand:840,collapse:700,transfer:840,alert:250,resolve:420,reorganize:840};
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');const active=new Map();
 async function transformSpatialObject({object,source,destination,operation='expand',focus=true}){
  if(!object?.lineage?.id||object.lineage.id!==object.id)throw new TypeError('A stable SpatialObject lineage is required.');
  active.get(object.id)?.cancel();active.delete(object.id);
  destination.dataset.spatialId=object.id;destination.dataset.representation=object.lineage.representation;destination.dataset.previousRepresentation=object.lineage.previousRepresentation||'';destination.dataset.returnTarget=object.lineage.returnTarget?.id||'';destination.dataset.resolution=object.resolution;
  if(reduced.matches||!source?.isConnected){destination.hidden=false;if(source)source.hidden=true;if(focus&&destination.focus)destination.focus({preventScroll:true});return true;}
  const first=source.getBoundingClientRect();destination.hidden=false;const last=destination.getBoundingClientRect();
  const dx=first.left+first.width/2-last.left-last.width/2,dy=first.top+first.height/2-last.top-last.height/2;
  const animation=destination.animate([{transformOrigin:'center',transform:`translate(${dx}px,${dy}px) scale(${first.width/Math.max(last.width,1)},${first.height/Math.max(last.height,1)})`,opacity:.25},{transformOrigin:'center',transform:'none',opacity:1}],{duration:DURATIONS[operation]||DURATIONS.expand,easing:'cubic-bezier(.16,1,.3,1)',fill:'both'});
  active.set(object.id,animation);try{await animation.finished;if(active.get(object.id)!==animation)return false;source.hidden=true;animation.cancel();active.delete(object.id);if(focus&&destination.focus)destination.focus({preventScroll:true});return true;}catch{if(active.get(object.id)===animation)active.delete(object.id);return false;}
 }
 function collapseTarget(object,field){const t=object.lineage.returnTarget;if(!t)return null;const o=field.objects.get(t.id);return o?Object.freeze({object:o,representation:t.representation||o.lineage.previousRepresentation||'node'}):null;}
 Object.assign(J,{DURATIONS,transformSpatialObject,collapseTarget});
})();
