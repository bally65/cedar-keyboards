'use strict'
{
  const $ = (n) => document.getElementById(n),
    all = (n) => [...document.querySelectorAll(n)]
  const labels = all('[data-en]').map((n) => [n, n.innerHTML, n.dataset.en])
  let en = !navigator.language.toLowerCase().startsWith('zh')
  const tr = (x, y) => (en ? y : x)
  const s = {
    side: 'L',
    layer: 0,
    view: 'front',
    degree: 18,
    finish: 'ink',
    assist: false,
    levels: { L: 8, R: 8 },
    hint: null,
    focus: 'ink',
  }
  const initialInk = $('hero').getAttribute('src')
  const db = GLIDE,
    cv = $('preview'),
    flat = $('flat'),
    oled = $('screen'),
    ctx = oled.getContext('2d')
  let live = null
  try {
    live = window.GlideScene(cv, db, oled)
  } catch {}
  if (!live) {
    cv.hidden = true
    flat.hidden = false
    flat.tabIndex = 0
    flat.setAttribute('aria-label', 'Glide panel')
    for (const e of all('[data-view]')) e.disabled = e.dataset.view !== 'front'
  }
  const target = live ? cv : flat
  let timer = 0,
    lastTap = null,
    action = null,
    hold = 0
  function draw() {
    const level = s.levels[s.side]
    const key = s.side + '/' + s.layer + '/' + (s.hint === 'LIGHT' ? level : s.hint || 'BASE')
    const bytes = atob(db.frames[key]),
      img = ctx.createImageData(128, 64)
    for (let y = 0; y < 64; y++)
      for (let x = 0; x < 128; x++) {
        const bit = bytes.charCodeAt(128 * (y >> 3) + x) & (1 << (y % 8))
        const v = (128 * y + x) * 4
        const c = bit ? [212, 244, 253] : s.finish === 'ink' ? [7, 19, 29] : [32, 70, 87]
        for (let m = 0; m < 3; m++) img.data[v + m] = c[m] * (bit ? 0.45 + 0.055 * level : 1)
        img.data[v + 3] = bit ? 255 : 0
      }
    ctx.putImageData(img, 0, 0)
    if (live) live.render(s)
    else {
      flat.classList.toggle('guide', s.assist)
      flat.style.background = s.finish === 'ink' ? '#07131d' : '#204657'
    }
  }
  function select() {
    for (const [name, val] of Object.entries({
      hand: s.side,
      angle: s.degree,
      layer: s.layer,
      view: s.view,
      finish: s.focus,
    }))
      for (const e of all('[data-' + name + ']'))
        e.setAttribute('aria-pressed', String(e.dataset[name] === String(val)))
    $('lightGuide').setAttribute('aria-pressed', String(s.assist))
    $('lightGuide').disabled = s.view === 'inside'
    const height = { 12: 19.89, 18: 24.88, 24: 29.65 }[s.degree]
    $('size').textContent =
      tr('斜座 ', 'Cradle ') +
      s.degree +
      '°  /  ' +
      tr('高度 ', 'height ') +
      height.toFixed(2) +
      ' mm  /  128 × 64 OLED'
    $('caption').textContent = {
      ink: tr('墨黑　18°', 'Ink　18°'),
      mist: tr('霧藍　18°', 'Mist　18°'),
      keys: tr('左手　18°', 'Left　18°'),
      side: tr('亮度　24°', 'Brightness　24°'),
      pair: tr('雙手　18°', 'Pair　18°'),
    }[s.focus]
  }
  function tip() {
    $('status').textContent =
      s.view === 'inside'
        ? tr('六片銅箔在面板下方', 'Six pads beneath the cover')
        : s.assist
          ? tr('直接滑過橘色區域', 'Swipe inside the orange band')
          : tr('在模型的面板下緣左右滑', 'Swipe along the lower edge')
  }
  function feedback(hint, ms = 1100) {
    clearTimeout(timer)
    s.hint = hint
    $('status').textContent =
      hint === 'LIGHT'
        ? tr('本側亮度 ', 'Brightness ') + s.levels[s.side] + ' / 16'
        : hint === 'MUTE'
          ? tr('已模擬切換靜音', 'Mute toggle simulated')
          : hint === 'VOL +'
            ? tr('音量增加', 'Volume up')
            : hint === 'VOL -'
              ? tr('音量降低', 'Volume down')
              : tr('輕點喚醒，雙點切換靜音', 'Tap to wake, twice to mute')
    draw()
    if (ms)
      timer = setTimeout(() => {
        s.hint = null
        tip()
        draw()
      }, ms)
  }
  function dismiss() {
    clearTimeout(timer)
    clearTimeout(hold)
    s.hint = null
    action = null
    lastTap = null
    $('marker').hidden = true
    select()
    tip()
    draw()
  }
  function language() {
    document.documentElement.lang = en ? 'en' : 'zh-Hant'
    for (const [n, a, b] of labels) n.innerHTML = en ? b : a
    $('lang').textContent = tr('EN', '繁中')
    dismiss()
  }
  function contact(e) {
    const r = target.getBoundingClientRect(),
      x = e.clientX - r.left,
      y = e.clientY - r.top
    if (live) return live.coord(x, y)
    return { x: (x / r.width - 0.5) * 37.32, d: 2.4 + (y / r.height) * 46.8 }
  }
  function indicator(e) {
    const r = target.parentElement.getBoundingClientRect()
    $('marker').hidden = false
    $('marker').style.left = e.clientX - r.left + 'px'
    $('marker').style.top = e.clientY - r.top + 'px'
  }
  function down(e) {
    if (e.button !== 0 || !e.isPrimary || s.view === 'inside') return
    const v = contact(e)
    if (!v) return
    if (Math.abs(v.x) > 14.74 || Math.abs(v.d - db.pad_depth) > db.pad_h / 2) {
      if (Math.abs(v.x) < 20 && v.d >= 0 && v.d <= 51.6) {
        s.assist = true
        dismiss()
      }
      return
    }
    target.setPointerCapture(e.pointerId)
    const now = performance.now()
    v.x = Math.min(12.5, Math.max(-12.5, v.x))
    action = { id: e.pointerId, to: v.x, start: v.x, time: now, mode: '', motion: 0 }
    indicator(e)
    clearTimeout(timer)
    s.hint = null
    draw()
    $('status').textContent = tr('滑動調音量，停住調亮度', 'Swipe for volume, hold for light')
    hold = setTimeout(() => {
      if (action && action.motion < 2.25 && action.mode === '') {
        action.mode = 'LIGHT'
        lastTap = null
        feedback('LIGHT', 0)
      }
    }, 650)
  }
  function move(e) {
    const a = action
    if (!a || e.pointerId !== a.id) return
    const p = contact(e)
    if (!p || Math.abs(p.d - db.pad_depth) > 8) {
      dismiss()
      return
    }
    indicator(e)
    const x = Math.max(-12.5, Math.min(12.5, p.x))
    a.motion = Math.max(a.motion, Math.abs(p.x - a.start))
    const n = Math.trunc((x - a.to) / 3.75)
    if (!n) return
    lastTap = null
    clearTimeout(hold)
    a.to += n * 3.75
    if (a.mode === 'LIGHT') {
      s.levels[s.side] = Math.min(16, Math.max(1, s.levels[s.side] + n))
      feedback('LIGHT', 0)
    } else {
      a.mode = 'VOL'
      feedback(n > 0 ? 'VOL +' : 'VOL -', 0)
    }
  }
  function up(e) {
    if (!action || action.id !== e.pointerId) return
    const a = action,
      now = performance.now()
    action = null
    clearTimeout(hold)
    $('marker').hidden = true
    if (a.mode) {
      feedback(s.hint)
      return
    }
    if (a.motion < 2.25 && now - a.time <= 240) {
      if (lastTap && a.time - lastTap.end <= 320 && Math.abs(a.start - lastTap.x) < 5.5) {
        lastTap = null
        feedback('MUTE')
      } else {
        lastTap = { x: a.start, end: now }
        feedback(null)
      }
    } else {
      lastTap = null
      tip()
    }
  }
  target.addEventListener('pointerdown', down)
  target.addEventListener('pointermove', move)
  target.addEventListener('pointerup', up)
  target.addEventListener('pointercancel', dismiss)
  target.addEventListener('lostpointercapture', () => {
    if (action) dismiss()
  })
  target.addEventListener('keydown', (e) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'm', 'M'].includes(e.key)) return
    e.preventDefault()
    if (s.view === 'inside') return
    if (['ArrowUp', 'ArrowDown'].includes(e.key)) {
      s.levels[s.side] = Math.min(16, Math.max(1, s.levels[s.side] + (e.key === 'ArrowUp' ? 1 : -1)))
      feedback('LIGHT')
    } else feedback(e.key === 'ArrowRight' ? 'VOL +' : e.key === 'ArrowLeft' ? 'VOL -' : 'MUTE')
  })
  $('lang').onclick = () => {
    en = !en
    language()
  }
  $('lightGuide').onclick = () => {
    s.assist = !s.assist
    dismiss()
  }
  for (const n of all('[data-view]'))
    n.onclick = () => {
      s.view = n.dataset.view
      dismiss()
    }
  for (const n of all('[data-hand]'))
    n.onclick = () => {
      s.side = n.dataset.hand
      dismiss()
    }
  for (const n of all('[data-layer]'))
    n.onclick = () => {
      s.layer = Number(n.dataset.layer)
      dismiss()
    }
  for (const n of all('[data-angle]'))
    n.onclick = () => {
      s.degree = Number(n.dataset.angle)
      if (live) s.view = 'side'
      dismiss()
    }
  for (const n of all('[data-finish]'))
    n.onclick = () => {
      s.focus = n.dataset.finish
      if (['ink', 'mist'].includes(s.focus)) s.finish = s.focus
      const photo = $('ref-' + s.focus)
      $('hero').src =
        s.focus === 'ink' ? initialInk : photo ? photo.src : 'images/Grove42-Glide-' + s.focus + '.png'
      dismiss()
      $('hero').alt = 'Grove42 Glide ' + $('caption').textContent
    }
  language()
  new ResizeObserver(draw).observe(target.parentElement)
}
