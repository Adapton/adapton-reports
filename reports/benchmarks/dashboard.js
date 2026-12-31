'use strict'
const $=id=>document.getElementById(id)
const form=$('filters'),ports={ocaml:'OCaml',rust:'Rust'}
const grades=['Well polished','Polished','Evidence','Constraint','Audit','Planned','Unassessed']
const esc=text=>String(text).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
function evidence(path) {
  return path.startsWith('https://')?path:'../'+path.replace(/^(\d{3})(?=#|$)/,'$1/')
}
function column(row,port){
  const data=row[port],grade=data.grade
  const tone=grade.includes('olished')?'grade':grade==='Constraint'?'problem':grade==='Evidence'?'evidence':'neutral'
  const source=data.url?'<a href="'+esc(data.url)+'">'+ports[port]+' '+(data.component?'component':data.url.endsWith('.patch')?'patch':data.url.endsWith('.zip')?'source ZIP':'source')+' ↗</a>':'<span class="problem">Missing · queued</span>'
  const entry=data.entry?(port==='ocaml'?'adapton-bench-':'')+data.entry:''
  const status=data.url?'<small>'+esc(data.package)+(entry?' · '+esc(entry):'')+'</small>':''
  const replay=data.replay?'<small>Replay · '+data.replay.join(', ')+'</small>':data.sweep?'':'<small>No matched replay</small>'
  const sweep=data.sweep?'<a href="#sweep" data-demand="'+esc(data.sweep)+'">Report 45 sweep ↗</a>':''
  const release=data.release?'<a href="'+esc(data.release)+'">crate ↗</a>':''
  return '<div class="port"><b class="mobile">'+ports[port]+'</b><strong class="'+tone+'">'+esc(grade)+'</strong>'+source+status+release+sweep+replay+'</div>'
}
function card(row){
  const context=[row.contract,row.finding,row.limit].map(x=>'<p>'+esc(x)+'</p>').join('')
  const info=Object.entries(ports).map(([port,name])=>{
    const t=row[port]
    return '<p><b>'+name+'</b> '+(t.crossing?' · Register crossing '+esc(t.crossing):'')+
     (t.replay?'<br><code>adapton-bench-replay-'+port+' --case '+row.id+' --output '+row.id+'-'+port+'.jsonl</code>':'')+
     (t.study?' · <a href="'+esc(evidence(t.study))+'">Port study</a>':'')+
     (t.sourceStatus?' · Snapshot source status '+esc(t.sourceStatus):'')+'</p>'
  }).join('')
  return '<article id="'+row.id+'"><div><small>'+esc(row.family)+' · '+esc(row.role)+'</small><h3>'+esc(row.name)+' <a aria-label="Link to '+esc(row.name)+'" href="#'+row.id+'">#</a></h3>'+
   '<a href="'+esc(evidence(row.report))+'">Study ↗</a>'+
   (row.inputs?' · <a href="'+esc(row.inputs)+'">Circuit generator ↗</a>':'')+
   (row.related?' · <a href="'+esc(evidence(row.related))+'">Size sweep ↗</a>':'')+'</div>'+
   column(row,'ocaml')+column(row,'rust')+'<details><summary>Evidence and next test</summary>'+context+info+
   (row.browser?'<p><a href="'+esc(evidence(row.browser.report))+'">Browser OCaml</a> · '+esc(row.browser.grade)+' '+esc(row.browser.size||'')+'</p>':'')+
   '</details></article>'
}
function start(rows){
 const fields=form.elements
 const choices={family:[...new Set(rows.map(r=>r.family))].sort(),role:[...new Set(rows.map(r=>r.role))],
  ocaml:grades,rust:grades,replay:['Recipe','Gap'],work:['Missing','Source only','Candidate','Released'],port:Object.values(ports)}
 for(const [key,options] of Object.entries(choices)){
  fields[key].add(new Option('All',''))
  for(const option of options)fields[key].add(new Option(option,option))
 }
 const pairs=rows.flatMap(r=>[r.ocaml,r.rust])
 const summary=[
  [rows.length,'Benchmarks',''],[rows.filter(r=>r.role==='Whole benchmark').length,'Whole benchmarks','role=Whole+benchmark'],
  [pairs.filter(t=>t.package==='Missing').length,'Missing ports','work=Missing'],
  [pairs.filter(t=>t.package==='Source only').length,'Source only','work=Source+only'],
  [pairs.filter(t=>t.replay||t.sweep).length,'Replay recipes','replay=Recipe'],[pairs.filter(t=>t.package==='Released').length,'Released entries','work=Released'],[pairs.filter(t=>t.package==='Candidate').length,'Candidates','work=Local']]
 $('summary').innerHTML=summary.map(([n,name,query])=>'<a href="?'+query+'#inventory"><strong>'+n+'</strong>'+name+'</a>').join('')
 function render(update=false){
  const filters=Object.fromEntries(new FormData(form))
  const shown=rows.filter(r=>{
   if(filters.q&&!([r.family,r.name,r.contract,r.finding,r.limit,r.ocaml.entry,r.rust.entry].join(' ').toLowerCase().includes(filters.q.toLowerCase().trim())))return false
   if(['family','role'].some(k=>filters[k]&&filters[k]!==r[k]))return false
   if(Object.keys(ports).some(k=>filters[k]&&filters[k]!==r[k].grade))return false
   return Object.entries(ports).some(([k,name])=>(!filters.port||filters.port===name)&&(!filters.replay||Boolean(r[k].replay||r[k].sweep)===(filters.replay==="Recipe"))&&(!filters.work||r[k].package===filters.work))
  })
  $('result').textContent=shown.length+' of '+rows.length+' benchmarks · '+shown.filter(r=>r.role==='Whole benchmark').length+' whole'
  $('list').innerHTML=shown.map(card).join('')||'<p>No matching rows. Reset the filters to see all benchmarks.</p>'
  if(update){
   const query=new URLSearchParams(Object.entries(filters).filter(([,v])=>v))
   history.replaceState(null,'',location.pathname+(query.size?'?'+query:''))
  }
 }
 const query=new URLSearchParams(location.search)
 for(const [key,value] of query)if(key==='q'||choices[key]?.includes(value))fields[key].value=value
 form.oninput=()=>render(true)
 form.onsubmit=e=>e.preventDefault()
 form.onreset=()=>setTimeout(()=>render(true))
 render()
 if(location.hash)$(location.hash.slice(1))?.scrollIntoView()
}
fetch('catalog.json').then(r=>r.json()).then(start).catch(e=>{$('result').textContent='Catalog unavailable. Open the JSON links to inspect the records.';console.error(e)})
