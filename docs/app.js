'use strict';
const local = document.documentElement.dataset.engine==='ollama';
const $=s=>document.querySelector(s),box=$('input'),btn=$('form button'),log=$('#log');
if(local){
  $('#engine').textContent='Local Ollama';
  $('#privacy').textContent='Processed on this computer. Use fictional examples and omit personal details.';
}
const topics=['How can I plan my week?','I feel anxious about exams.',
 'How do I meet people on campus?','How can I book counselling?'];
let previous='',pending;
function add(el,tag,txt,cls=''){
 const n=document.createElement(tag);
 n.textContent=txt;n.className=cls;el.append(n);return n;
}
function choices(el,items){
 for(const q of items)add(el,'button',q).onclick=()=>{box.value=q;box.focus()};
}
choices($('#topics'),topics);
$('#clear').onclick=()=>{
 pending?.abort();previous='';log.replaceChildren();box.value='';
 $('#welcome').hidden=false;btn.disabled=false;box.focus();
};
function source(el,d){
 const a=add(el,'a',d.doc+'  ·  '+d.title+'  ↗');
 a.href=d.url;a.target='_blank';a.rel='noreferrer';
}
function draw(el,d){
 el.replaceChildren();el.classList.add(d.route);
 const names={refer:'Professional support',urgent:'Immediate support',clarify:'One question',
 abstain:'Outside these notes',privacy:'Privacy reminder',fallback:'Source only'};
 if(d.step){
  add(el,'div','Suggested first step · AI draft','tag');
  add(el,'p',d.step);
 }
 add(el,'div',names[d.route]||d.kind||d.route,'tag');
 add(el,'p',d.answer);
 if(d.url)source(el,d);
 if(d.suggestion){
  add(el,'div',d.label+'  ·  AI draft','tag');
  add(el,'div',d.suggestion);
 }
 if(d.referral){
  add(el,'div','Campus support','tag');add(el,'div',d.referral.action);source(el,d.referral);
 }
 if(d.hit && d.route==='answer'){
  const t=add(el,'details','');
  add(t,'summary','How this answer was made');
  const s=add(t,'section',''), ids=[d.hit,d.doc+(d.hit[1]=='1'?'2':'1')];
  const route=d.more?'Companion passage':(d.linked.join(', ')||'No alias')+' → '+d.concept;
  const lines=[(local?'MiniLM':'TF-IDF')+' top: '+d.base+' ('+d.raw+')   /   Selected: '+d.hit+' ('+d.cos+')',
   'Graph: '+route+'   /   '+d.service,
   ids[0]+'  '+d.passages[0],ids[1]+'  '+d.passages[1]];
  if(d.model)lines.push('Ollama  /  '+d.model+'  /  '+(d.tokens+(d.action_tokens||0))+
     ' generated tokens  /  '+(d.ms+(d.action_ms||0))+' ms');
  else lines.push('Browser search · No generative model or external chat service');
  for(const line of lines)add(s,'div',line);
 }
 if(d.route==='clarify')choices(add(el,'div','','choices'),d.answer.includes('revision')?
 ['How do I revise?','I have exam stress.','I missed my exam.']:topics);
}
$('form').onsubmit=async e=>{
 e.preventDefault();
 const q=box.value.trim();
 if(!q||btn.disabled)return;
 $('#welcome').hidden=true;
 log.querySelectorAll('.choices').forEach(n=>n.remove());
 const turn=add(log,'div',''),user=add(turn,'div','Question received','you');
 box.value='';btn.disabled=true;
 const reply=add(turn,'article','Checking guidance…');
 const ac=pending=new AbortController();
 reply.scrollIntoView({block:'nearest'});
 try{
  let d;
  if(local){
   const r=await fetch('./ask',{method:'POST',body:JSON.stringify({q,previous}),
    headers:{'Content-Type':'application/json'},signal:ac.signal});
   if(!r.ok)throw Error();
   d=await r.json();
  }else d=search(q,previous);
  if(ac.signal.aborted)return;
  user.textContent=['privacy','urgent','refer'].includes(d.route)?'Sensitive message hidden':q;
  previous=d.route==='answer'?d.hit:'';
  draw(reply,d);
  if(d.another)choices(add(reply,'div','','choices'),['What else?']);
 }catch{
  if(ac.signal.aborted)return;
  previous='';
  const emergency=search(q);
  if(emergency.route==='urgent')draw(reply,emergency);
  else reply.textContent='Service unavailable. Contact campus support directly.';
 }finally{
  if(!ac.signal.aborted){
   btn.disabled=false;box.focus({preventScroll:true});
   if(reply.getBoundingClientRect().height>innerHeight*.65)turn.scrollIntoView();
   else $('form').scrollIntoView({block:'nearest'});
  }
 }
};
