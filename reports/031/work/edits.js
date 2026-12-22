'use strict';
(async function () {
  const el = id => document.getElementById(id);
  const box = el('replay');
  const median = values => {
    const a = values.slice().sort((x,y) => x-y);
    return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2;
  };
  const rows = [];
  for (const lang of ['ml','rs']) {
    const response = await fetch('work/'+lang+'.jsonl');
    if (!response.ok) throw Error(lang);
    const data = (await response.text()).trim().split('\n').map(line=>JSON.parse(line));
    for (const [key,label] of [['adapton','Adapton'],[lang==='ml'?'structural':'incremental','Incr · structural'],['physical','Incr · physical'],['packed','Incr · packed']]) {
      if (lang==='rs' && key==='packed') continue;
      const traces=data.filter(a=>a[3]===key);
      rows.push({lang,key,label:(lang==='ml'?'OCaml':'Rust')+' · '+label,traces});
    }
  }
  function show() {
    const s=+el('trial').value, i=+el('step').value;
    const body=el('workrows');
    body.replaceChildren();
    for (const row of rows) {
      const sample=row.traces.filter(a=>a[1]===s);
      const [slot,m,n,p,l,e,h,q,b]=sample.find(a=>a[0]==='check')[4][i-1];
      const us=median(sample.filter(a=>a[0]==='time').map(a=>(a[4][i]-a[4][i-1])/1000));
      const tr=document.createElement('tr');
      for (const value of [row.label,slot,m,n,p,l,row.key==='adapton'?q:e,row.key==='adapton'?'—':h,b,us.toFixed(2)]) {
        const td=document.createElement('td');
        td.textContent=typeof value==='number'?value.toLocaleString('en-US'):value;
        tr.append(td);
      }
      body.append(tr);
    }
    el('which').textContent='Edit '+i+' of 128';
  }
  for(let s=12345;s<=12351;s++) el('trial').add(new Option(s,s));
  el('step').oninput=el('trial').onchange=show;
  for (const key of ['quiet','active']) el(key).onclick=()=>{
    const trace=rows[1].traces.find(a=>a[0]==='check'&&a[1]===+el('trial').value)[4];
    const i=trace.findIndex(a=>(a[1]>0)===(key==='active'));
    if(i>=0){el('step').value=i+1;show();}
  };
  show();
  box.hidden=false;
  el('loading').hidden=true;
})().catch(()=>document.getElementById('loading').textContent='Could not load the edit traces. The raw files are linked under Reproduction.');
