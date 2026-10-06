'use strict';
(() => {
 const J=window.JarvisUI;
 class CompositionEngine{
  compose({field,mode='idle',event=null,viewport=field.viewport,activeWorkflow=null}={}){
   const safeEvent=event||{subject:null,focusState:'context',attentionSource:'ambient',initiatedBy:'system',interactionSource:'system'};
   const objects=[...field.objects.values()];
   const activeSubject=safeEvent.subject||field.activeSubject||this.defaultSubject(objects,mode);
   const visible=objects.filter(o=>this.isRelevant(o,activeSubject,safeEvent));
   const placed=visible.map(o=>this.place(o,{activeSubject,event:safeEvent,viewport,activeWorkflow}));
   return Object.freeze({activeSubject,focusTarget:safeEvent.focusState==='focused'?activeSubject:field.focusTarget,objects:Object.freeze(placed),relationships:Object.freeze(this.relationshipsFor(placed,activeSubject)),initiatedBy:safeEvent.initiatedBy,interactionSource:safeEvent.interactionSource,attentionSource:safeEvent.attentionSource});
  }
  defaultSubject(objects,mode){return objects.find(o=>o.data.mode===mode&&o.data.defaultSubject)?.id||'jarvis';}
  isRelevant(object,activeSubject,event){if(object.data.alwaysVisible)return true;if(object.id===activeSubject)return true;if(object.relationships.some(r=>r.targetId===activeSubject||r.sourceId===activeSubject))return true;if(object.attention.urgency>=.7)return true;if(event.attentionSource==='explicit'&&event.subject===object.id)return true;return object.data.mode==='idle';}
  place(object,context){const subject=object.id===context.activeSubject;let resolution=object.resolution;if(subject)resolution=context.event.focusState==='focused'?J.InformationResolution.FOCUSED:J.InformationResolution.ACTIVE;else if(object.attention.relevance>=.6)resolution=J.InformationResolution.SUMMARY;else resolution=J.InformationResolution.GLANCE;return J.withSpatialObject(object,{resolution,position:this.positionFor(object,context,subject)});}
  positionFor(object,context,subject){if(subject)return {relativeTo:'viewport',anchor:'center',x:.5,y:.48,z:24};if(object.data.fixedPosition)return object.position;const seed=[...object.id].reduce((n,c)=>n+c.charCodeAt(0),0);const right=seed%2===0;return {relativeTo:context.activeSubject,anchor:right?'peripheral-right':'peripheral-left',x:right?.82:.18,y:.24+((seed%5)*.13),z:8};}
  relationshipsFor(objects,activeSubject){const visible=new Set(objects.map(o=>o.id));return objects.flatMap(o=>o.relationships.filter(r=>visible.has(r.targetId)&&visible.has(r.sourceId||o.id)&&(o.id===activeSubject||r.targetId===activeSubject||r.priority>=.7)));}
 }
 Object.assign(J,{CompositionEngine});
})();
