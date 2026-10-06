'use strict';
(() => {
  const J=window.JarvisUI;
  function createLineage({id,origin=id,parentId=null,representation='node',previousRepresentation=null,returnTarget=null,anchor=J.SpatialAnchor.CENTER,layer='context'}={}){
    if(!id)throw new TypeError('TransformationLineage requires an id.');
    return Object.freeze({id,origin,parentId,representation,previousRepresentation,returnTarget:returnTarget?Object.freeze({...returnTarget}):null,anchor,layer});
  }
  function createSpatialObject(input={}){
    if(!input.id||!input.source)throw new TypeError('SpatialObject requires id and source.');
    return Object.freeze({id:input.id,source:input.source,subject:input.subject||input.id,data:Object.freeze({...input.data}),relationships:Object.freeze((input.relationships||[]).map(x=>Object.freeze({...x}))),resolution:input.resolution||J.InformationResolution.GLANCE,attention:J.normalizeAttention(input.attention),lineage:createLineage({...input.lineage,id:input.id}),position:Object.freeze({relativeTo:input.position?.relativeTo||'viewport',anchor:input.position?.anchor||J.SpatialAnchor.CENTER,x:J.clamp01(input.position?.x??.5),y:J.clamp01(input.position?.y??.5),z:Number(input.position?.z)||0})});
  }
  function withSpatialObject(object,patch={}){return createSpatialObject({...object,...patch,data:{...object.data,...patch.data},attention:{...object.attention,...patch.attention},lineage:{...object.lineage,...patch.lineage},position:{...object.position,...patch.position},relationships:patch.relationships||object.relationships});}
  Object.assign(J,{createLineage,createSpatialObject,withSpatialObject});
})();
