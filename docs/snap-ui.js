'use strict'
{
  const $ = (id) => document.getElementById(id)
  const s = { hand: 'L', key: 17, view: 'section', time: 100, pegs: true, explode: true }
  const names = {
    SPACE: 'Space',
    ENTER: 'Enter',
    SHIFT: 'Shift',
    TAB: 'Tab',
    FN1: 'Fn 1',
    FN2: 'Fn 2',
    BSP: 'Backspace',
    SEMI: ';',
    QUOTE: "'",
    ALT: 'Alt',
    CTRL: 'Ctrl',
    ESC: 'Esc',
    COMMA: ',',
    DOT: '.',
    SLASH: '/',
  }
  let en = !navigator.language.toLowerCase().startsWith('zh'),
    renderer = null,
    anim = null
  const t = (zh, eng) => (en ? eng : zh)
  const stringNodes = [...document.querySelectorAll('[data-en]')].map((n) => [
    n,
    n.textContent,
    n.dataset.en,
  ])
  const key = () => SNAP[s.hand].switches.find((k) => k.sw === s.key)
  function options() {
    $('key').replaceChildren()
    for (const k of SNAP[s.hand].switches) {
      const opt = document.createElement('option')
      opt.value = k.sw
      opt.textContent = 'SW' + k.sw + '　' + (names[k.code] || k.code)
      $('key').append(opt)
    }
  }
  function display(reset = false) {
    const k = key(),
      spec = SnapMath.spec(k),
      pose = SnapMath.pose(s.time)
    const back = s.view === 'back',
      single = s.view === 'section'
    for (const b of document.querySelectorAll('[data-view]'))
      b.setAttribute('aria-pressed', String(b.dataset.view === s.view))
    for (const b of document.querySelectorAll('[data-hand]'))
      b.setAttribute('aria-pressed', String(b.dataset.hand === s.hand))
    for (const b of document.querySelectorAll('[data-pin]'))
      b.setAttribute('aria-pressed', String((b.dataset.pin === '5') === s.pegs))
    const choice = s.time < 17 ? 0 : s.time < 58 ? 41 : 100
    for (const b of document.querySelectorAll('[data-t]'))
      b.setAttribute('aria-pressed', String(+b.dataset.t === choice && !back))
    $('key').value = k.sw
    $('chosen').textContent =
      t(s.hand === 'L' ? '左手' : '右手', s.hand === 'L' ? 'Left' : 'Right') +
      '　' +
      spec.socket +
      ' / ' +
      (names[k.code] || k.code) +
      ' · ' +
      spec.tilt.toFixed(1) +
      '°'
    $('hint').textContent = !renderer
      ? t('裝配示意圖', 'Assembly render')
      : single
        ? t('拖曳旋轉 · F 鍵剖面套用所選軸向', 'Drag to orbit · F sample at selected angle')
        : t('拖曳旋轉，點選位置', 'Drag to orbit. Select a key.')
    $('desc').textContent = s.pegs
      ? t(
          '五腳 MX　兩支金屬腳、中央柱，另有兩支塑膠定位柱。',
          '5-pin MX · Two metal contacts, a center post and two fixing pegs.',
        )
      : t(
          '三腳 MX　兩支金屬腳和中央柱，兩側定位孔留空。',
          '3-pin MX · Two metal contacts and a center post. The two side holes stay empty.',
        )
    $('partsToggle').hidden = !single || !renderer
    $('explode').checked = s.explode
    $('travel').value = Math.round(s.time)
    $('travel').disabled = back || !renderer
    $('travel').setAttribute(
      'aria-valuetext',
      back
        ? t('軸座固定', 'Socket fixed')
        : t('開關移出 ', 'Switch lift ') + pose.lift.toFixed(1) + ' mm',
    )
    $('play').textContent = anim !== null ? t('暫停', 'Pause') : t('播放示範', 'Play')
    $('play').disabled = !renderer
    $('stageBadge').hidden = single && s.explode && !!renderer
    $('stageBadge').textContent = back
      ? t('背面 · 軸座固定', 'Back · Fixed sockets')
      : single && s.explode
        ? t('分層示意 · 間距已拉開', 'Separated for inspection')
        : t('開關移出 ', 'Switch lift ') + pose.lift.toFixed(1) + ' mm'
    $('instruction').textContent = back
      ? t(
          '橘色是所選開關的插座。插座由組裝者焊好，換軸時留在軟板上。',
          'The orange socket stays on the flexible circuit when you change the switch.',
        )
      : single && s.explode
        ? t(
            '這裡只為看清支點而拉開各層。實際換軸不拆軟板或插座。',
            'The layers are separated for inspection. Leave the board and socket in place when swapping.',
          )
        : s.time < 17
          ? t(
              '先拔 USB-C，扶穩底殼。取下這顆鍵帽，再用拔軸器。',
              'Unplug USB-C. Steady the case, remove the cap and use a switch puller.',
            )
          : s.time < 58
            ? t(
                '夾住開關的前後卡扣，沿著這顆按鍵自己的軸線上提。',
                'Release the front and back clips, then pull along the switch axis.',
              )
            : t(
                '對準新軸的兩支金屬腳。順著原角度裝回，遇到阻力就停下。',
                'Check both metal pins. Insert at the same angle and stop if there is resistance.',
              )
    if (renderer) renderer.refresh(s, reset)
    else {
      const img = single ? 'module' : back ? 'foil' : 'swap'
      $('backup').src = window.SnapImages?.[img] || 'images/Grove42-Snap-' + img + '.png'
      $('stageBadge').textContent = t('靜態示意', 'Illustration')
    }
  }
  function language() {
    document.documentElement.lang = en ? 'en' : 'zh-Hant'
    document.title = 'Grove42 Snap · ' + t('凹面熱插拔鍵盤', 'Hot-swap keywell')
    for (const [node, zh, eng] of stringNodes) node.textContent = t(zh, eng)
    $('lang').textContent = t('EN', '繁中')
    $('guide').href =
      'https://github.com/bally65/cedar-keyboards/blob/main/' + t('SNAP.zh-TW.md', 'SNAP.md')
    display()
  }
  function pause() {
    if (anim !== null) cancelAnimationFrame(anim)
    anim = null
  }
  function choose(sw) {
    pause()
    s.key = sw
    display()
  }
  $('key').onchange = () => choose(+$('key').value)
  $('lang').onclick = () => {
    en = !en
    language()
  }
  $('travel').oninput = () => {
    pause()
    s.time = +$('travel').value
    s.explode = false
    display()
  }
  $('explode').onchange = () => {
    s.explode = $('explode').checked
    display()
  }
  for (const b of document.querySelectorAll('[data-view]'))
    b.onclick = () => {
      pause()
      s.view = b.dataset.view
      if (s.view === 'section') {
        s.time = 100
        s.explode = true
      }
      display(true)
    }
  for (const b of document.querySelectorAll('[data-cam]'))
    b.onclick = () => renderer?.preset(b.dataset.cam)
  for (const b of document.querySelectorAll('[data-hand]'))
    b.onclick = () => {
      if (s.hand === b.dataset.hand) return
      pause()
      s.hand = b.dataset.hand
      s.key = SnapMath.mirror(s.key)
      options()
      display()
    }
  for (const b of document.querySelectorAll('[data-pin]'))
    b.onclick = () => {
      pause()
      s.pegs = b.dataset.pin === '5'
      s.view = 'section'
      s.explode = true
      s.time = 100
      display(true)
    }
  for (const b of document.querySelectorAll('[data-t]'))
    b.onclick = () => {
      pause()
      const reset = s.view === 'back'
      if (reset) s.view = 'keys'
      s.explode = false
      s.time = +b.dataset.t
      display(reset)
    }
  $('play').onclick = () => {
    if (anim !== null) {
      pause()
      display()
      return
    }
    const reset = s.view === 'back'
    if (reset) s.view = 'keys'
    s.explode = false
    s.time = 0
    const start = performance.now()
    function tick(now) {
      const a = Math.max(0, now - start)
      s.time =
        a < 2350 ? 100 * Math.min(1, a / 2350) : a < 3700 ? 100 : Math.max(0, 100 - (a - 3700) / 23.5)
      anim = a < 6050 ? requestAnimationFrame(tick) : null
      display()
    }
    anim = requestAnimationFrame(tick)
    display(reset)
  }
  options()
  try {
    renderer = window.SnapScene($('view'), SNAP, choose)
  } catch (e) {
    console.warn(e.message)
  }
  if (!renderer) {
    $('view').hidden = true
    $('backup').hidden = false
    document.querySelectorAll('[data-cam]').forEach((b) => (b.hidden = true))
  }
  language()
  renderer?.preset('reset')
}
