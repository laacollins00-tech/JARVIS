'use strict';
(() => {
  const J = window.JarvisUI = window.JarvisUI || {};
  const clamp01 = value => Math.max(0, Math.min(1, Number(value) || 0));
  const InformationResolution = Object.freeze({GLANCE:'GLANCE',SUMMARY:'SUMMARY',ACTIVE:'ACTIVE',FOCUSED:'FOCUSED',DEEP:'DEEP'});
  const SpatialAnchor = Object.freeze({CENTER:'center',NEAR_CENTER:'near-center',UPPER_LEFT:'upper-left',UPPER_RIGHT:'upper-right',LOWER_LEFT:'lower-left',LOWER_RIGHT:'lower-right',PERIPHERAL_LEFT:'peripheral-left',PERIPHERAL_RIGHT:'peripheral-right',BACKGROUND:'background',FOREGROUND:'foreground'});
  const PHASES = new Set(['received','awaiting_confirmation','executing','result','uncertain','cancelled','unavailable']);
  const INITIATORS = new Set(['user','jarvis','system']);
  const INTERACTION_SOURCES = new Set(['voice','mouse','keyboard','touch','gesture','gaze','system','unknown']);
  const ATTENTION_SOURCES = new Set(['explicit','inferred','alert','workflow','ambient']);
  const uiBus = new EventTarget();
  function normalizeAttention(input={}) { return Object.freeze({priority:clamp01(input.priority),relevance:clamp01(input.relevance),urgency:clamp01(input.urgency),confidence:input.confidence==null?null:clamp01(input.confidence),activity:input.activity||'idle',focusState:input.focusState||'peripheral'}); }
  function attentionStyle(attention) { const p=Math.max(attention.priority,attention.relevance,attention.urgency); return {'--attention-opacity':String(.28+p*.72),'--attention-scale':String(.94+p*.06),'--attention-detail':String(p)}; }
  function createUiEvent(input={}) {
    if(!PHASES.has(input.phase)) throw new TypeError('Unsupported UI event phase.');
    if(!INITIATORS.has(input.initiatedBy)) throw new TypeError('Unsupported event initiator.');
    if(!INTERACTION_SOURCES.has(input.interactionSource)) throw new TypeError('Unsupported interaction source.');
    if(!ATTENTION_SOURCES.has(input.attentionSource)) throw new TypeError('Unsupported attention source.');
    return Object.freeze({id:crypto.randomUUID(),type:String(input.type||'ui.changed'),mode:input.mode||'idle',source:String(input.source||'client'),phase:input.phase,subject:input.subject||null,timestamp:input.timestamp||new Date().toISOString(),priority:clamp01(input.priority),relevance:clamp01(input.relevance),urgency:clamp01(input.urgency),confidence:input.confidence==null?null:clamp01(input.confidence),activity:input.activity||'idle',focusState:input.focusState||'context',resolution:input.resolution||InformationResolution.GLANCE,initiatedBy:input.initiatedBy,interactionSource:input.interactionSource,attentionSource:input.attentionSource,payload:Object.freeze({...input.payload}),receipt:input.receipt||null});
  }
  function emitUiEvent(input){const detail=createUiEvent(input);uiBus.dispatchEvent(new CustomEvent('jarvis:ui',{detail}));return detail;}
  function createUiState(){return {mode:'idle',activity:'idle',connection:'unknown',focusId:null,initiatedBy:'system',interactionSource:'system',attentionSource:'ambient',lastObservedAt:null};}
  Object.assign(J,{clamp01,InformationResolution,SpatialAnchor,normalizeAttention,attentionStyle,uiBus,createUiEvent,emitUiEvent,createUiState});
})();
