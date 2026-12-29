for (const h of document.querySelectorAll('main h2,main h3,main h4,main h5,main h6')) {
  const label=h.textContent.trim();
  const tools=document.createElement('span');
  tools.className='links36';
  const link=document.createElement('a');
  link.href='#'+h.id;
  link.textContent='#';
  link.setAttribute('aria-label','Permalink to '+label);
  const copy=document.createElement('button');
  copy.type='button';
  copy.textContent='copy link';
  copy.setAttribute('aria-label','Copy link to '+label);
  copy.setAttribute('aria-live','polite');
  let timer;
  copy.onclick=async () => {
    try { await navigator.clipboard.writeText(link.href); }
    catch { window.prompt('Copy this section link',link.href); return; }
    copy.textContent='copied!';
    clearTimeout(timer);
    timer=setTimeout(()=>copy.textContent='copy link',1800);
  };
  tools.append(link,copy);
  h.append(tools);
}
