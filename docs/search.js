// Client-only lexical retrieval. No server inference and no chat storage.
const {docs, RULES, MESSAGES} = knowledge;
const normalise = q => q.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
const stopWords = new Set(('how would should where what when why which who the and for any '+
  'has was have with that there from about help please need can get you this could are will '+
  'want does into someone students student university ubc campus before after until check').split(' '));
function terms(s) {
  return new Set(normalise(s).split(' ').filter(w=>w.length>2 && !stopWords.has(w))
    .map(w=>({test:'exam',tests:'exam',quiz:'exam',quizzes:'exam',rereading:'revision',
      tuition:'financ',budget:'financ',afford:'financ',finances:'financ',financial:'financ',
      essays:'writing',essay:'writing',pals:'friends'}[w] ||
      (w.length>4 ? w.replace(/(ing|ies|ed|s)$/,'') : w))));
}
const corpus = Object.keys(docs).filter(k=>k!=='I').flatMap(k=>
  docs[k].passages.map((passage,i)=>({
    id:k+(i+1),key:k, words:terms(docs[k].title+' '+passage)
  })));
const vocab=new Set(corpus.flatMap(p=>[...p.words]));
const idf=new Map([...vocab].map(w=>[w,1+Math.log((corpus.length+1)/
  (1+corpus.filter(p=>p.words.has(w)).length))]));
const mass=set=>[...set].reduce((s,w)=>s+(idf.get(w)||2)**2,0);
function score(query,doc){
  const overlap = [...query].filter(t=>doc.has(t));
  return mass(overlap)/Math.sqrt(Math.max(1,mass(query)*mass(doc)));
}
function search(q,prev=''){
  const text=normalise(q), match=p=>new RegExp(p).test(text);
  const done=(route,answer,k)=>({route,answer,...(k?{...docs[k],doc:k}:{})});
  for(const [name,pattern] of Object.entries(RULES)){
    if(!new RegExp(pattern).test(name==='privacy'?q.toLowerCase():text))continue;
    if(name==='urgent')return done(name,MESSAGES.urgent+docs.I.passages.join(' ')+
      ' This chat cannot send help.','I');
    if(name==='refer')return done(name,MESSAGES.refer+docs.G.passages[0],'G');
    return done(name,MESSAGES[name]);
  }
  const linked=new Set(Object.keys(docs).filter(k=>k!=='I' &&
    docs[k].aliases.some(term=>(' '+text).includes(' '+term))));
  if(match(knowledge.NEGATE))linked.delete('G');
  if(match(knowledge.INJURY)){linked.delete('H');linked.add('J')}
  if(!linked.size&&match(knowledge.VAGUE))return done('clarify',MESSAGES.clarify);
  if(!linked.size&&match(knowledge.EXAM)&&text.split(' ').length<7)
    return done('clarify',MESSAGES.exam);
  const excluded=new Set([...linked].flatMap(k=>docs[k].precedes));
  const more=knowledge.MORE.includes(text);
  if(more&&!corpus.some(x=>x.id===prev))return done('clarify',MESSAGES.clarify);
  const words=terms(q);
  const ranked=corpus.map(p=>({...p,score:score(words,p.words)}))
    .sort((a,b)=>b.score-a.score);
  let hit=ranked.find(p=>!linked.size||linked.has(p.key)&&!excluded.has(p.key));
  if(!hit)return done('clarify',MESSAGES.clarify);
  if(more)hit=ranked.find(x=>x.key===prev[0]&&x.id!==prev);
  else if(match(knowledge.INJURY))hit=ranked.find(x=>x.id==='J2');
  else if(hit.key==='H'&&match('no assigned|without an advisor|don t have|not assigned|nobody has been assigned'))
    hit=ranked.find(x=>x.id==='H2');
  else if(hit.key==='C'&&match('split|smaller|break (it |them )?down|divide|large project'))
    hit=ranked.find(x=>x.id==='C2');
  else if(hit.key==='D'&&match('test myself|self test|remember|knowledge|practice|gaps|rereading'))
    hit=ranked.find(x=>x.id==='D1');
  else if(hit.key==='L'&&match('cit(at|ing|e)|librar|research'))
    hit=ranked.find(x=>x.id==='L2');
  if(!linked.size&&!more && hit.score<0.19)return done('abstain',MESSAGES.abstain);
  const k=hit.key, doc=docs[k],i=Number(hit.id[1])-1;
  if(k==='G'&&match(knowledge.NEGATE))return done('clarify',MESSAGES.clarify);
  const passages=[doc.passages[i],doc.passages[1-i]];
  const pair='BEGHJK'.includes(k)||(k==='F'&&match('commut|off campus'));
  const answer=pair?passages.join(' '):passages[0];
  const response={...done('answer',answer,k),passages,hit:hit.id,linked:[...linked],
    more,another:!more&&!pair,kind:'CDE'.includes(k)?'General guidance':'UBC Vancouver',
    cos:hit.score.toFixed(3),base:ranked[0].id,raw:ranked[0].score.toFixed(3)};
  if(doc.referrals.length && match(knowledge.PERSIST)&&!match(knowledge.NEGATE)){
    const ref=doc.referrals[0];
    response.referral={...docs[ref],doc:ref,action:docs[ref].passages[0]};
  }
  return response;
}
