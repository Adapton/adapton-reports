// Set the preference before paint. Do not put controls into a report's
// document query results: some historical explorers bind every select.
(() => {
  const root = document.documentElement
  root.dataset.reportTheme = document.currentScript.dataset.reportTheme
  const system = matchMedia('(prefers-color-scheme: dark)')
  function read() {
    try { return localStorage.getItem('theme') } catch { return null }
  }
  let select, mode
  const darkQueries = []
  function apply(value) {
    mode = ['light','dark'].includes(value) ? value : 'auto'
    const palette = mode === 'auto' ? (system.matches ? 'dark' : 'light') : mode
    root.dataset.palette = palette
    root.style.colorScheme = palette
    if (mode === 'auto') root.removeAttribute('data-theme')
    else root.dataset.theme = mode
    if (select) select.value = mode
    for (const query of darkQueries) query.mediaText = palette === 'dark' ? 'all' : 'not all'
    // The canvas explorers already redraw on resize.
    if (select) window.dispatchEvent(new Event('resize'))
  }
  apply(read())
  system.addEventListener('change', () => { if (mode === 'auto') apply(mode) })
  addEventListener('storage', e => { if (e.key === 'theme' || e.key === null) apply(read()) })
  addEventListener('pageshow', e => { if (e.persisted) apply(read()) })
  document.addEventListener('DOMContentLoaded', () => {
    // Keep each report's own palettes, including its chart and print styles.
    for (const sheet of document.styleSheets) {
      if (sheet.href && new URL(sheet.href).origin !== location.origin) continue
      if (sheet.href && location.protocol === "file:") continue
      for (const rule of sheet.cssRules || []) {
        if (rule.media && /^\(prefers-color-scheme:\s*dark\)$/.test(rule.media.mediaText))
          darkQueries.push(rule.media)
      }
    }
    const host = document.createElement('div')
    host.id = 'report-appearance'
    const shadow = host.attachShadow({mode:'open'})
    shadow.innerHTML = `<style>
      :host {display:block;position:relative;z-index:1}
      label {display:flex;align-items:center;justify-content:flex-end;gap:9px;
             font:600 14px/1.4 system-ui,sans-serif;padding:8px 4%;color:inherit}
      select {background:Canvas;color:CanvasText;cursor:pointer;font:inherit;
              padding:6px 12px;border:1px solid currentColor;border-radius:24px}
      @media print { :host {display:none} }
    </style><label>Theme <select>
      <option value="light">Light</option><option value="dark">Dark</option>
      <option value="auto">Auto</option>
    </select></label>`
    select = shadow.querySelector('select')
    select.onchange = () => {
      apply(select.value)
      try {
        if (mode === 'auto') localStorage.removeItem('theme')
        else localStorage.setItem('theme', mode)
      } catch { /* The choice still applies to this document. */ }
    }
    document.body.prepend(host)
    apply(mode)
  })
})()
