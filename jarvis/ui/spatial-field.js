'use strict';
(() => {
 const J=window.JarvisUI;
 function createSpatialField(viewport={width:innerWidth,height:innerHeight}){return {viewport:{...viewport},activeSubject:null,focusTarget:null,objects:new Map(),visibleRelationships:new Set(),previousComposition:null};}
 function registerSpatialObject(field,object){field.objects.set(object.id,object);return object;}
 function removeSpatialObject(field,id){field.visibleRelationships.forEach(key=>{if(key.startsWith(id+'::')||key.endsWith('::'+id))field.visibleRelationships.delete(key);});return field.objects.delete(id);}
 function updateViewport(field,viewport){field.viewport={...viewport};return field.viewport;}
 function relationshipKey(a,b){return `${a}::${b}`;}
 Object.assign(J,{createSpatialField,registerSpatialObject,removeSpatialObject,updateViewport,relationshipKey});
})();
