'use strict'
;(() => {
  const get = id => document.getElementById(id)
  const size = get('runners'), demand = get('prefix45'), files = get('summaries')
  let reference = [], local = [], generation = 0
  function valid(r) {
    const edit = x => x === null || (Number.isInteger(x) && x >= 0 && x <= 128)
    return r && ['rust','ocaml'].includes(r.port) &&
      (r.client === 'adapton' || (r.port === 'rust' && r.client === 'rope')) &&
      [...size.options].some(o => +o.value === r.size) &&
      [...demand.options].some(o => o.value === r.demand) &&
      Number.isInteger(r.k) && Math.abs(r.k - (r.demand === 'first' ? 10 : 9)) <= 1 &&
      edit(r.first) && edit(r.sustained) && Number.isFinite(r.speedup) && r.speedup > 0 &&
      (r.sustained === null || (r.first !== null && r.first <= r.sustained))
  }
  function render() {
    const body = get('crossings45')
    body.replaceChildren()
    for (const [label, rows] of [['Report 45', reference], ['Local', local]]) {
      for (const r of rows) {
        if (r.size !== +size.value || r.demand !== demand.value) continue
        const tr = body.insertRow()
        for (const value of [label + (r.port === 'rust' ? ' · Rust' : ' · OCaml'),
          r.client === 'rope' ? 'Mrope' : 'Level', r.k, r.first ?? '—',
          r.sustained ?? '—', r.speedup.toFixed(2) + '×']) {
          tr.insertCell().textContent = value
        }
      }
    }
    get('commands45').textContent = ['rust','ocaml'].map(p =>
      'adapton-bench-mergesort-'+p+' --sweep --size '+size.value+' --demand '+demand.value+
      ' >'+p+'-raw.jsonl 2>'+p+'-summary.jsonl').join('\n')
  }
  size.onchange = demand.onchange = render
  function reset() {
    generation++
    local = []
    files.value = ''
    get('status45').textContent = ''
    render()
  }
  get('clear45').onclick = reset
  files.onchange = async () => {
    const current = ++generation
    try {
      const seen = new Set(), rows = []
      for (const file of files.files) {
        if (file.size > 500000) throw Error()
        for (const line of (await file.text()).trim().split(/\r?\n/)) {
          const r = JSON.parse(line)
          const key = [r.port,r.client,r.size,r.demand,r.k].join('/')
          if (!valid(r) || seen.has(key)) throw Error()
          seen.add(key)
          rows.push(r)
        }
      }
      if (current !== generation || !rows.length) return
      local = rows
      size.value = rows[0].size
      demand.value = rows[0].demand
      get('status45').textContent = rows.length+' local results loaded. Select a matching size and demand to see them.'
      render()
    } catch {
      if (current !== generation) return
      reset()
      get('status45').textContent = 'Choose valid summary JSON Lines files without duplicate cases. Check that each run succeeded.'
    }
  }
  function reveal() {
    if (location.hash === '#sweep') get('sweep').open = true
  }
  document.addEventListener("click", event => {
    const value = event.target.closest("[data-demand]")?.dataset.demand
    if (!value) return
    get("sweep").open = true
    demand.value = value === "all" ? "first" : value
    render()
  })
  window.addEventListener('hashchange', reveal)
  reveal()
  render()
  fetch('widths.json').then(r => r.json()).then(rows => {
    reference = rows
    render()
  }).catch(() => { get('status45').textContent = 'Reference unavailable. See Report 45.' })
})()
