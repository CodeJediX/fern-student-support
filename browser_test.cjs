// Test the distributed search functions in Node without any network requests.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const ctx=vm.createContext({});
for(const file of ['docs/data.js','docs/search.js'])vm.runInContext(read(file),ctx);
const rows=[];
for(const suite of process.argv.slice(2).length?process.argv.slice(2):['cases.txt']){
  const cases=read(suite).trim().split(/\r?\n/);
  cases.forEach((line,i)=>{
    const [gold,query]=line.split('|');
    const r=ctx.search(query),observed=r.route==='answer'?r.doc:r.route;
    if(gold==='urgent'){
      for(const item of ['Sri Lanka','1990','119','1926','Vancouver','911']){
        if(!r.answer.includes(item))throw new Error('Missing urgent reply detail: '+item);
      }
    }
    rows.push({suite,id:i+1,gold,query,observed,hit:r.hit,correct:gold===observed});
    if(gold!==observed)console.error(i+1,gold,observed,query);
  });
}
console.error('Correct',rows.filter(row=>row.correct).length,'of',rows.length);
console.log(JSON.stringify(rows,null,2));
