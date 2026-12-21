// Keep the excerpts copyable and preserve whitespace from the source files.
const keywords=new Set('and as assert begin class constraint do done downto else end exception external false for fun function functor if in include inherit initializer lazy let match method module mutable new nonrec object of open or private rec sig struct then to true try type val virtual when while with land lor lsl lsr mod'.split(' '))
const token=/\(\*|"(?:\\[\s\S]|[^"\\])*"|'(?:\\.|[^'\\])'|[~?][a-z_]\w*|[a-zA-Z_][\w']*|\d[\d_]*|[=<>@^|&+*/$%#!?:~\-]+|\s+|[\s\S]/gy
export function ocaml(source){
 const code=document.createElement('code')
 code.className='language-ocaml'
 let previous=''
 token.lastIndex=0
 while(token.lastIndex<source.length){
  const start=token.lastIndex
  let [s]=token.exec(source),kind=''
  if(s==='(*'){
   let depth=1
   const nested=/\(\*|\*\)|"(?:\\.|[^"\\])*"/g
   nested.lastIndex=token.lastIndex
   while(depth){
    const next=nested.exec(source)
    if(!next)break
    if(next[0]==='(*')depth++
    if(next[0]==='*)')depth--
   }
   token.lastIndex=depth?source.length:nested.lastIndex
   s=source.slice(start,token.lastIndex)
   kind='comment'
  }else if(/^["']/.test(s))kind='string'
  else if(keywords.has(s))kind='keyword'
  else if(/^[A-Z]/.test(s))kind='constructor'
  else if(/^\d/.test(s))kind='number'
  else if(/^[~?]\w/.test(s))kind='label'
  else if(/^[a-z]/.test(s)&&['let','rec','and'].includes(previous))kind='binding'
  else if(/^[=<>@^|&+*/$%#!?:~\-]/.test(s))kind='operator'
  if(kind){
   const span=document.createElement('span')
   span.className='ml-'+kind
   span.textContent=s
   code.append(span)
  }else code.append(s)
  if(s.trim()&&kind!=='comment')previous=s
 }
 return code
}
