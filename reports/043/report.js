for (const button of document.querySelectorAll('.copy')) {
  button.onclick = async () => {
    const url = button.previousElementSibling.href
    try {
      await navigator.clipboard.writeText(url)
      button.textContent = 'copied!'
      setTimeout(() => { button.textContent = 'copy link' }, 1800)
    } catch {
      window.prompt('Copy this section link', url)
    }
  }
}
const steps = [...document.querySelectorAll('.steps button')]
const cells = document.querySelectorAll('.stats dd')
const notes = [
  'Both displays start with A. Its price is 100 cents.',
  'A changed. An early Standing read would return 105. The last published price is still 100.',
  'B changed too. The selector still reads A, so the current answer stays at 105.',
  'The selector now reads B. The current price is 125, but the display still says 100.',
  'Stabilize, read and publish once. The display jumps directly from 100 to 125.'
]
function show(i) {
  const a = i >= 1 ? 105 : 100
  const b = i >= 2 ? 125 : 120
  const current = i >= 3 ? b : a
  const values = [a, b, i >= 3 ? 'B' : 'A', current, i === 4 ? current : 100]
  values.forEach((value, j) => cells[j].textContent = value)
  steps.forEach((button, j) => button.setAttribute('aria-pressed', String(i === j)))
  document.getElementById('why').textContent = notes[i]
}
steps.forEach((button, i) => button.onclick = () => show(i))
show(0)
