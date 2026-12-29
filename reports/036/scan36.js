(() => {
  const box = document.getElementById('chunk-study');
  const work = box.querySelector('#chunk-case');
  const phase = box.querySelector('#chunk-window');
  const rows = [...box.querySelectorAll('tbody tr')];
  function redraw() {
    const group = rows.filter(row => row.dataset.work === work.value);
    const index = Number(phase.value);
    const values = group.map(row => row.dataset.times.split(',').map(Number).slice(index,index+2));
    const max = Math.max(...values.flat());
    for (const row of rows) row.hidden = !group.includes(row);
    const winners = [0,1].map(i => Math.min(...values.map(pair => pair[i])));
    group.forEach((row,j) => {
      values[j].forEach((v,i) => {
        row.cells[2+i].textContent = v.toFixed(3);
        row.cells[2+i].classList.toggle('lowest36',v===winners[i]);
        row.cells[4].children[i].style.width = (v/max*100)+'%';
      });
    });
    const best = winners.map((v,i) => group[values.findIndex(pair => pair[i]===v)].cells[0].textContent);
    box.querySelector('output').textContent = 'Lowest median for '+phase.selectedOptions[0].text.toLowerCase()+
      ' · Standing K='+best[0]+' · JSI K='+best[1];
  }
  for (const control of [work,phase]) control.addEventListener('change',redraw);
  redraw();
})();
