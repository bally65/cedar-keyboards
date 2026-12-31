'use strict'
{
  const $ = (id) => document.getElementById(id)
  const s = { hand: 'L', key: 17, mode: 'fold', fold: 100, trace: true }
  let en = !navigator.language.toLowerCase().startsWith('zh'),
    renderer = null,
    pending = 0
  const trans = (zh, eng) => (en ? eng : zh)
  const words = [...document.querySelectorAll('[data-en]')].map((n) => [n, n.textContent, n.dataset.en])
  const labels = {
    SPACE: 'Space',
    ENTER: 'Enter',
    FN1: 'Fn 1',
    FN2: 'Fn 2',
    SEMI: ';',
    QUOTE: "'",
    SLASH: '/',
    COMMA: ',',
    DOT: '.',
    BSP: 'Backspace',
    ESC: 'Esc',
    TAB: 'Tab',
    SHIFT: 'Shift',
    ALT: 'Alt',
    CTRL: 'Ctrl',
  }
  const keyName = (k) => labels[k.code] || k.code
  function options() {
    $('key').replaceChildren()
    for (const k of FLEX[s.hand].switches) {
      const opt = document.createElement('option')
      opt.value = k.sw
      opt.textContent = 'SW' + k.sw + '　' + keyName(k)
      $('key').append(opt)
    }
  }
  function show(reset = false) {
    const k = FLEX[s.hand].switches.find((t) => t.sw === s.key)
    const c = FlexMath.pins(k)
    $('key').value = k.sw
    const parts = s.mode === 'parts',
      keys = s.mode === 'keys'
    const $mode = {
      flat: trans(
        '一片攤平的軟板。多條切槽讓各指列可以獨立彎折。',
        'The slots isolate the fingers. Each hand starts as one flat circuit.',
      ),
      fold: trans(
        '琥珀色軟板在兩鍵間彎曲，綠色補強片保持平整。只在組裝時成形。',
        'Amber bridges bend while the green backers stay flat. Shape once during assembly.',
      ),
      parts: trans(
        '從上往下是定位架、U 形墊框、軟板與底托。這裡拉開了間距。',
        'Deck, U-shaped spacer, flexible circuit and bed, separated for inspection.',
      ),
      keys: trans(
        '立體定位架承受按鍵力。切回凹面可看單鍵電路。',
        'Seats in the deck take the keystrokes. Return to Formed to see the circuit.',
      ),
    }
    $('percent').textContent = s.fold + '%'
    $('fold').value = s.fold
    $('copper').checked = s.trace && !keys
    $('copper').disabled = keys
    $('chosen').textContent =
      (s.hand === 'L' ? trans('左手', 'Left') : trans('右手', 'Right')) +
      '　SW' +
      s.key +
      ' / ' +
      keyName(k)
    $('stage').textContent = $mode[s.mode]
    $('hint').textContent = renderer
      ? trans('拖曳旋轉，點選按鍵位置', 'Drag to orbit. Pick a key.')
      : trans('靜態示意，仍可查詢鍵位', 'Static view. Select a key below.')
    for (const id of ['col', 'diode', 'row']) $(id).textContent = c[id]
    const route = s.hand === 'L' ? trans('排線', 'Ribbon') : trans('主控', 'Controller')
    $('path').textContent =
      route +
      ' ' +
      c.port +
      trans(' 腳。', ' pins. ') +
      (s.trace && !keys
        ? trans('走線顏色區分訊號，兩面銅箔疊在一起顯示。', 'Colors show both copper layers together.')
        : trans('按下開關時兩個焊點導通。', 'Pressing connects both contacts.'))
    for (const b of document.querySelectorAll('[data-hand]'))
      b.setAttribute('aria-pressed', String(b.dataset.hand === s.hand))
    for (const b of document.querySelectorAll('[data-mode]'))
      b.setAttribute(
        'aria-pressed',
        String(b.dataset.mode === s.mode && (s.fold === 100 || s.fold === 0)),
      )
    if (renderer) renderer.refresh(s, reset)
    else {
      const src = keys ? 'assembly' : parts ? 'stack' : 'front'
      const ref = $('backup').dataset.ref || 'images/Grove42-Flex-front.png'
      $('backup').src = window.FlexImages?.[src] || ref.replace('-front.png', '-' + src + '.png')
    }
  }
  function language() {
    for (const [el, zh, english] of words) el.textContent = trans(zh, english)
    $('lang').textContent = en ? '繁中' : 'EN'
    document.documentElement.lang = en ? 'en' : 'zh-Hant'
    $('manual').href =
      'https://github.com/bally65/cedar-keyboards/blob/rev-f.1/' + (en ? 'FLEX.md' : 'FLEX.zh-TW.md')
    document.title = 'Grove42 Flex · ' + trans('凹面鍵盤軟板設計', 'A flexible switch matrix')
    show()
  }
  $('lang').onclick = () => {
    en = !en
    language()
  }
  $('key').onchange = () => {
    s.key = +$('key').value
    show()
  }
  $('copper').onchange = () => {
    s.trace = $('copper').checked
    show()
  }
  for (const btn of document.querySelectorAll('[data-mode]'))
    btn.onclick = () => {
      s.mode = btn.dataset.mode
      s.fold = s.mode === 'flat' ? 0 : 100
      show(true)
    }
  for (const btn of document.querySelectorAll('[data-hand]'))
    btn.onclick = () => {
      if (s.hand === btn.dataset.hand) return
      s.hand = btn.dataset.hand
      const k = s.key - 1
      s.key = k < 36 ? Math.floor(k / 12) * 12 + 12 - (k % 12) : 79 - s.key
      options()
      show()
    }
  for (const btn of document.querySelectorAll('[data-cam]'))
    btn.onclick = () => renderer?.preset(btn.dataset.cam === 'reset' ? s.mode : btn.dataset.cam)
  $('fold').oninput = () => {
    let reset = s.mode === 'parts' || s.mode === 'keys' || s.mode === 'flat'
    s.fold = +$('fold').value
    s.mode = s.fold === 0 ? 'flat' : 'fold'
    if (pending) cancelAnimationFrame(pending)
    pending = requestAnimationFrame(() => {
      pending = 0
      show(reset)
    })
  }
  options()
  try {
    renderer = window.FlexRenderer($('view'), FLEX, (k) => {
      s.key = k
      show()
    })
  } catch (e) {
    console.warn('3D preview unavailable', e.message)
  }
  if (!renderer) {
    $('backup').hidden = false
    $('view').hidden = true
    $('copper').parentElement.hidden = true
    $('fold').disabled = true
    document.querySelectorAll('[data-cam]').forEach((b) => (b.hidden = true))
  }
  language()
}
