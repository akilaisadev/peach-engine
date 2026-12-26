// The pop-up behind the shield: one switch for the site you are on.
const $ = (id) => document.getElementById(id)
const ask = (m) => chrome.runtime.sendMessage(m)
const PEACH = 'plmjfkmhmncmkhiccdahgkdepefifibj'
const [tab] = await chrome.tabs.query({ active: true, currentWindow: true })
// a page that has only just started loading has no address yet, only the one it is going to
const address = tab?.url || tab?.pendingUrl || ''
const url = URL.canParse(address) ? new URL(address) : null
const web = !!url && /^https?:$/.test(url.protocol)

function draw(level) {
  const on = level > 0
  $('switch').setAttribute('aria-checked', on)
  document.body.classList.toggle('off', !on)
  $('state').textContent = !web ? 'Nothing to block here' : on ? 'Blocking ads and trackers' : 'Off for this site'
}
$('site').textContent = web ? url.hostname.replace(/^www\./, '') : 'Browser page'
$('switch').disabled = $('hide').disabled = !web
document.body.classList.toggle('plain', !web)
if (web) {
  draw(await ask({ what: 'getFilteringMode', hostname: url.hostname }))
  const counts = async () => {
    const n = await chrome.runtime.sendMessage(PEACH, { count: tab.id }).catch(() => null)
    if (n) { $('count').textContent = n.tab.toLocaleString(); $('today').textContent = n.today.toLocaleString() }
  }
  await counts()
  setInterval(counts, 700)
} else draw(0)

$('switch').onclick = async () => {
  const off = $('switch').getAttribute('aria-checked') === 'true'
  $('switch').disabled = true
  draw(off ? 0 : 3) // at once; the new rules take a moment
  // back to the general setting, or to full strength when that is off
  const level = off ? 0 : (await ask({ what: 'getDefaultFilteringMode' })) || 3
  draw(await ask({ what: 'setFilteringMode', hostname: url.hostname, level }))
  $('switch').disabled = false
  chrome.tabs.reload(tab.id)
}
$('hide').onclick = async () => {
  await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['/js/scripting/tool-overlay.js', '/js/scripting/zapper.js'] })
  window.close()
}
$('options').onclick = () => { chrome.runtime.openOptionsPage(); window.close() }
