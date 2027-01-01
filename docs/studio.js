'use strict'
const $ = (id) => document.getElementById(id)
const models = CEDAR.models,
  clone = (x) => JSON.parse(JSON.stringify(x))
const word = {
  arcHint: ['凹面軟板，預組版可免焊換軸。', 'Swap MX switches on a preassembled keywell.'],
  arcOpen: ['自訂弧度 ↗', 'Fit ↗'],
  slideOpen: ['調掌托 ↗','Desk fit ↗'],
  snapOpen: ['3D 換軸 ↗', '3D swap ↗'],
  flexOpen: ['Flex 直焊 ↗', 'Flex ↗'],
  oldFlex: ['Flex 直焊版', 'Soldered Flex'],
  oldArc: ['Arc 接線版', 'Wired Arc'],
  flatKit: ['平面版套件', 'Flat kit'],
  palmTitle: ['掌托凹槽', 'Palm contour'],
  palmDesc: [
    '32 mm 的凹面先緩降 4 mm，再回升 1.5 mm。移動滑桿查看接觸面的高度與坡角。',
    'The 32 mm contour drops 4 mm and rises 1.5 mm. Slide along it to read the height and slope.',
  ],
  palmFile: ['試印小樣 STL', 'Test piece STL'],
  palmDrawing: ['看剖面 PDF', 'Profile PDF'],
  palmKit: ['外殼升級包', 'Case upgrade'],
  palmNote: [
    '四種鍵區共用 Rev D 底殼和斜座。Snap 需用自己的軟板、定位架、底托和格架。',
    'All four use Rev D trays and cradles. Match each switch deck to its circuit.',
  ],
  palmZLabel: ['離底面高度', 'Height above base'],
  palmAngleLabel: ['局部坡角', 'Local slope'],
  palmFrom: ['靠鍵盤側', 'Keys'],
  palmTo: ['靠手掌側', 'Palm'],
  palmCursorLabel: ['沿著剖面移動', 'Explore the profile'],
  palmFigure: [
    '掌側曲面示意。外緣半徑 3.4 mm，內緣 1.2 mm，兩個前角各 24 mm。',
    'Palm-side render. The outer roll has a 3.4 mm radius, the inner edge 1.2 mm and the front corners 24 mm.',
  ],
  deskGap: ['左右預留間距', 'Clear gap'],
  deskYaw: ['每側外轉', 'Angle per half'],
  deskTilt: ['內側墊高', 'Tenting'],
  deskFlat: ['平放', 'Flat'],
  deskNote: [
    '擺位示意不寫入鍵位檔。排線要留餘長。',
    'Pose is a preview only. Leave slack in the cable.',
  ],
  deskReset: ['重設擺位', 'Reset pose'],
  deskPaper: ['指尖試放圖 ↗', '1:1 hand fit ↗'],
  angleFigure: ['Grove42 裝上 10° 斜座時的正面示意圖。', 'Front view of Grove42 on the 10° cradles.'],
  large: ['放大檢視 ↗', 'Open render ↗'],
  mockup: [
    '組裝圖依各款機構模型繪製，鍵帽及電子零件為簡化外形。圖中為預設配置，尚未打樣。',
    'Render of the default assembly. Keycaps and electronics are simplified envelopes. No physical prototype has been built.',
  ],
  title: ['你的鍵盤，你來排。', 'Make the keys yours.'],
  summary: [
    '挑一把鍵盤，點選按鍵就能改功能。設定留在這台裝置。',
    'Pick a board, then select a key. Your edits stay on this device.',
  ],
  guide: ['組裝指南', 'Build guide'],
  load: ['匯入設定', 'Import'],
  save: ['下載 keymap.json', 'Get keymap.json'],
  mainLayer: ['主層', 'Base'],
  mapMode: ['改鍵', 'Edit'],
  testMode: ['試打', 'Try'],
  undo: ['↶ 復原', '↶ Undo'],
  redo: ['↷ 重做', '↷ Redo'],
  reset: ['還原此款預設', 'Reset layout'],
  assign: ['指定功能', 'Assign a key'],
  apply: ['套用', 'Apply'],
  shortcut: ['組合鍵', 'Shortcut'],
  sandbox: ['鍵位試打區', 'Typing sandbox'],
  clear: ['清除', 'Clear'],
  sandboxHint: [
    '用上方鍵盤試打。點一下 Fn 或修飾鍵會鎖住，再點一次解除。僅模擬美式鍵位，不會向系統送出快捷鍵。',
    'Tap the keyboard above. Fn and modifiers stay on until tapped again. This US-layout preview never sends shortcuts to your system.',
  ],
  hallTitle: ['磁軸觸發', 'Hall effect'],
  rapid: ['快速觸發', 'Rapid trigger'],
  hallDesc: [
    '百分比對應每顆感測器的校正訊號範圍，不代表毫米。快速觸發依轉向後的訊號差距判定。',
    'Percentages refer to the calibrated sensor signal, not travel in mm. Rapid trigger follows relative movement.',
  ],
  sim: ['試按一顆磁軸', 'Try a Hall switch'],
  depthHint: ['來回拖曳，觀察觸發和釋放。', 'Drag both ways to test the thresholds.'],
  buildHead: ['從螢幕到桌面', 'BUILD YOUR BOARD'],
  limits: [
    '工程原型，尚未打樣。下單前請核對實體軸腳、校正、外殼與製造廠規則。',
    'Unbuilt engineering prototype. Check fit, pinout, calibration and fabrication rules on samples before ordering.',
  ],
  bundle: ['↓ 硬體＋韌體套件', '↓ Board kit'],
  flash: ['↓ 韌體', '↓ Firmware'],
  fit: ['↓ 原尺寸 A4 圖', '↓ A4 fit check'],
  manual: ['硬體與校正手冊 ↗', 'Build and calibration ↗'],
  privacy: ['不連接鍵盤，不上傳輸入內容。', 'Offline editor. No keyboard connection or data upload.'],
}
const layouts = {
  Classic61: ['60% 錯列', '60% ANSI'],
  Classic87: ['無數字區', 'Tenkeyless'],
  Classic104: ['全尺寸', 'Full size'],
  Swap12: ['熱插拔小鍵盤', 'Hot-swap pad'],
  Swap48: ['熱插拔', 'Hot-swap'],
  Touch12: ['電容觸控', 'Touch pad'],
  Duo48: ['分體鍵盤', 'Split MX'],
  Grove42: ['人體工學分體', 'Ergonomic split'],
  Cedar12: ['快捷鍵盤', 'Shortcut pad'],
  Cedar16: ['數字鍵盤', 'Number pad'],
  Cedar48: ['精簡直列', 'Compact MX'],
  Cedar60: ['獨立數字列', 'Number row'],
  Cedar72: ['功能鍵列', 'Function row'],
  Breeze48: ['矮軸', 'Low profile'],
  Flux12: ['磁軸小鍵盤', 'Hall pad'],
  Flux48: ['磁軸直列', 'Hall effect'],
  Flux61: ['60% 磁軸', '60% Hall'],
}
const swatches = [
  ['杉林', 'Cedar', ['#f4eddc', '#b6cbb6', '#245242', '#f58b51', '#2b5148', '#6c8f7c']],
  ['暮藍', 'Twilight', ['#e4ecf0', '#b1c5dd', '#303e67', '#f2b356', '#273858', '#607793']],
  ['玫瑰', 'Rose', ['#fff4ea', '#ecc4c3', '#65374a', '#fc9679', '#8d5767', '#b97a83']],
  ['石墨', 'Graphite', ['#e5e4df', '#c5c7c8', '#2a3039', '#cadf78', '#353941', '#75797b']],
]
const legend = {
  ESC: 'Esc',
  BSP: '⌫',
  TAB: 'Tab',
  ENTER: 'Enter',
  SPACE: 'Space',
  SHIFT: 'Shift',
  RSHIFT: 'RShift',
  CTRL: 'Ctrl',
  RCTRL: 'RCtrl',
  ALT: 'Alt',
  RALT: 'RAlt',
  GUI: 'GUI',
  RGUI: 'RGUI',
  FN1: 'Fn 1',
  FN2: 'Fn 2',
  CAPS: 'Caps',
  DEL: 'Del',
  INS: 'Ins',
  HOME: 'Home',
  END: 'End',
  LEFT: '←',
  UP: '↑',
  RIGHT: '→',
  DOWN: '↓',
  MINUS: '-',
  EQUAL: '=',
  LB: '[',
  RB: ']',
  BSL: '\\',
  SEMI: ';',
  QUOTE: "'",
  GRAVE: String.fromCharCode(96),
  COMMA: ',',
  DOT: '.',
  SLASH: '/',
  EXCL: '!',
  AT: '@',
  HASH: '#',
  DOLLAR: '$',
  PERCENT: '%',
  CARET: '^',
  AMP: '&',
  STAR: '*',
  LP: '(',
  RP: ')',
  UNDER: '_',
  PLUS: '+',
  LC: '{',
  RC: '}',
  PIPE: '|',
  COLON: ':',
  DQUOTE: '"',
  TILDE: '~',
  LT: '<',
  GT: '>',
  QMARK: '?',
  PRT: 'Prt',
  SCROLL: 'Scr',
  PAUSE: 'Pause',
  PGUP: 'PgUp',
  PGDN: 'PgDn',
  TRNS: '▽',
  NONE: '—',
  NDIV: 'N/',
  NMUL: 'N*',
  NSUB: 'N-',
  NADD: 'N+',
  NENTER: 'N↵',
  NDOT: 'N.',
  NUM: 'Num',
}
let english = false,
  model = 'Cedar48',
  layer = 0,
  selection = 13,
  testing = false,
  theme = 0,
  category = 0,
  held = new Set(),
  combo = new Set(),
  cfg,
  history = [],
  redo = [],
  saved = true
const tr = (a, b) => (english ? b : a)
function label(key) {
  return key
    .split('+')
    .map((k) => legend[k] || k)
    .join('+')
}
function short(key) {
  if (!key.includes('+')) return label(key)
  return key
    .split('+')
    .map(
      (k) =>
        ({ CTRL: '⌃', SHIFT: '⇧', ALT: '⌥', GUI: '⌘', RCTRL: '⌃', RSHIFT: '⇧', RALT: '⌥', RGUI: '⌘' })[
          k
        ] || label(k),
    )
    .join('')
}
const commons = 'ESC TAB BSP ENTER SPACE DEL SHIFT CTRL ALT GUI CAPS FN1 FN2 NONE TRNS'.split(' ')
const groupCodes = [
  commons,
  'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.split(''),
  'MINUS EQUAL LB RB BSL SEMI QUOTE GRAVE COMMA DOT SLASH'.split(' ').concat(Object.keys(CEDAR.shifted)),
  'UP LEFT DOWN RIGHT HOME END PGUP PGDN INS PRT SCROLL PAUSE APP RSHIFT RCTRL RALT RGUI'.split(' '),
  Array.from({ length: 12 }, (_, i) => 'F' + (i + 1)),
  'NUM NDIV NMUL NSUB NADD NENTER N7 N8 N9 N4 N5 N6 N1 N2 N3 N0 NDOT'.split(' '),
]
const flat = Array.from(new Set(groupCodes.flat()))
const allowed = new Set(flat)
function wellFormed(key) {
  if (typeof key !== 'string' || key.length > 50) return false
  if (allowed.has(key)) return true
  const names = key.split('+'),
    last = names.pop()
  if (Object.hasOwn(CEDAR.mods, last)) names.push(last)
  else if (!Object.hasOwn(CEDAR.simple, last)) return false
  return (
    names.length > 0 &&
    new Set(names).size === names.length &&
    names.every((k) => Object.hasOwn(CEDAR.mods, k))
  )
}
function checkConfig(raw, tag) {
  const bad = () => {
    throw Error(tr('檔案格式、鍵數或型號不符。', 'Invalid file, mapping or board.'))
  }
  if (
    !raw ||
    !models[tag] ||
    !Object.hasOwn(models, tag) ||
    raw.schema !== 1 ||
    raw.model !== tag ||
    !Array.isArray(raw.layers) ||
    raw.layers.length !== 3
  )
    bad()
  let m = models[tag]
  for (const [i, l] of raw.layers.entries()) {
    if (
      !Array.isArray(l) ||
      l.length !== m.hw.key_count ||
      l.some((k) => !wellFormed(k) || (!i ? k === 'TRNS' : k === 'FN1' || k === 'FN2'))
    )
      bad()
  }
  for (let f of ['FN1', 'FN2'])
    if (!raw.layers[0].includes(f))
      throw Error(
        tr(
          '主層需保留 Fn 1 和 Fn 2。先在新位置加入，再改舊位置。',
          'Keep both Fn keys. Assign the new position before changing the original.',
        ),
      )
  if (m.family === 'Ergo' || m.family === 'Split') {
    const left = (i) => (m.family === 'Ergo' ? m.positions[i].side === 'L' : i % 12 < 6)
    if (
      ![true, false].every((side) =>
        raw.layers[0].some((k, i) => left(i) === side && ['FN1', 'FN2'].includes(k)),
      )
    )
      throw Error(tr('雙 USB-C 版左右手各需保留一個 Fn。', 'Keep an Fn key on each USB-C half.'))
  }
  const thresholds = (h) => {
    if (
      !h ||
      typeof h.rapid !== 'boolean' ||
      !Number.isInteger(h.press) ||
      !Number.isInteger(h.release) ||
      !Number.isInteger(h.delta) ||
      h.press < 15 ||
      h.press > 95 ||
      h.release < 2 ||
      h.release > 90 ||
      h.release >= h.press ||
      h.delta < 4 ||
      h.delta > 45
    )
      bad()
    return { press: h.press, release: h.release, rapid: h.rapid, delta: h.delta }
  }
  const hall = thresholds(raw.hall)
  const overrides = raw.hall.keys
  if (overrides !== undefined) {
    if (!overrides || Array.isArray(overrides) || typeof overrides !== 'object') bad()
    for (const [name, opt] of Object.entries(overrides)) {
      if (
        !m.hw.analog ||
        !/^[1-9][0-9]{0,2}$/.test(name) ||
        +name > m.hw.key_count ||
        !opt ||
        Object.keys(opt).length !== 4
      )
        bad()
      hall.keys ??= {}
      hall.keys[name] = thresholds(opt)
    }
  }
  return { schema: 1, model: tag, layers: clone(raw.layers), hall }
}
function press(el, on) {
  el.setAttribute('aria-pressed', String(on))
}
function button(text, fn, title = text) {
  let b = document.createElement('button')
  b.type = 'button'
  b.textContent = text
  b.title = title
  b.addEventListener('click', fn)
  return b
}
function notify(msg, bad = false) {
  $('notice').textContent = msg
  $('notice').dataset.bad = bad
}
function store() {
  try {
    localStorage.setItem('cedar.v1.' + model, JSON.stringify(cfg))
    localStorage.setItem('cedar.settings', JSON.stringify({ model, theme, english }))
    saved = true
  } catch {
    saved = false
  }
}
function status() {
  notify(
    saved
      ? tr(
          '✓ 已存於此裝置。複製設定檔到鍵盤後生效。',
          '✓ Saved locally. Copy the downloaded file to apply changes.',
        )
      : tr('無法儲存在此裝置，請先下載設定。', 'Storage unavailable. Download your changes.'),
    !saved,
  )
}
function clearHeld() {
  held.clear()
  $('held').textContent = ''
  $('typed').textContent = ''
}
function change(data) {
  try {
    const valid = checkConfig(data, model)
    if (JSON.stringify(valid) === JSON.stringify(cfg)) return
    history.push(clone(cfg))
    if (history.length > 100) history.shift()
    redo = []
    cfg = valid
    clearHeld()
    store()
    render()
    status()
  } catch (e) {
    notify(e.message, true)
  }
}
function switchModel(tag) {
  if (!Object.hasOwn(models, tag)) return
  $('view').classList.remove('zoomed')
  press($('zoom'), false)
  model = tag
  if (!window.CEDAR_OFFLINE && ['http:', 'https:'].includes(location.protocol)) {
    try {
      const url = new URL(location.href)
      url.searchParams.set('model', tag)
      window.history.replaceState(null, '', url)
    } catch {}
  }
  cfg = clone(models[model].keymap)
  let problem = false
  try {
    let s = localStorage.getItem('cedar.v1.' + model)
    if (s) cfg = checkConfig(JSON.parse(s), model)
  } catch {
    problem = true
  }
  history = []
  redo = []
  layer = 0
  selection =
    tag === 'Grove42'
      ? 37
      : models[tag].positions
        ? models[tag].positions.findIndex((k) => k.code === 'A')
        : models[tag].columns === 12
          ? (models[tag].rows - 3) * 12 + 1
          : 0
  testing = false
  clearHeld()
  combo.clear()
  $('search').value = ''
  $('pad').value = ''
  category = 0
  if (!problem) store()
  else saved = false
  render()
  status()
}
function styleBoard() {
  const one = swatches[theme][2]
  ;['key', 'key2', 'fn', 'hot', 'kbd', 'plate'].forEach((v, i) =>
    document.documentElement.style.setProperty('--' + v, one[i]),
  )
  $('themes').replaceChildren()
  swatches.forEach((c, i) => {
    let b = button(
      '',
      () => {
        theme = i
        styleBoard()
        store()
      },
      tr(c[0], c[1]),
    )
    b.className = 'swatch'
    b.style.background =
      'linear-gradient(130deg,' + c[2][2] + ' 0% 52%,' + c[2][0] + ' 52% 76%,' + c[2][3] + ' 76%)'
    b.setAttribute('aria-label', b.title)
    press(b, i === theme)
    $('themes').append(b)
  })
}
function boardUI() {
  const m = models[model],
    split = m.family === 'Split',
    touch = m.family === 'Touch',
    ergo = m.family === 'Ergo',
    classic = !!m.positions && !ergo,
    pose = ergo ? GROVE.plan(m, english) : null,
    w = ergo ? pose.w : split ? 369.4 : m.w + 6,
    h = ergo ? pose.h : m.h + 6,
    b = $('board')
  b.classList.toggle('ergo-board', ergo)
  $('desk').hidden = !ergo
  b.classList.toggle('split-board', split)
  b.classList.toggle('touch-board', touch)
  b.classList.toggle('classic-board', classic)
  b.style.setProperty('--enlarged', Math.ceil(w * 2.6) + 'px')
  const width = classic || ergo ? 1090 : split ? 1020 : m.columns > 6 ? 940 : Math.round(w * 4.05)
  b.style.width = 'min(100%,' + width + 'px)'
  b.style.setProperty('--ratio', w + '/' + h)
  b.style.setProperty('--small-label', Math.min(1.3, (45 / w) * 5.7) + 'cqw')
  b.replaceChildren()
  const toX = (x) => ((x + 3) / w) * 100 + '%',
    toY = (y) => ((y + 3) / h) * 100 + '%'
  if (ergo) b.append(pose.svg)
  else {
    const deck = document.createElement('div')
    deck.className = 'deck'
    b.append(deck)
    if (split) {
      deck.style.left = '0'
      deck.style.width = (173.7 / w) * 100 + '%'
      deck.style.top = '0'
      deck.style.bottom = '0'
      const second = deck.cloneNode()
      second.style.left = ((w - 173.7) / w) * 100 + '%'
      second.style.width = (173.7 / w) * 100 + '%'
      b.append(second)
    }
    const marker = document.createElement('div')
    marker.className = 'boardlabel'
    marker.textContent = model.replace(/(\D)(\d)/, '$1  /  $2').toUpperCase()
    Object.assign(marker.style, { left: toX(12), top: toY(7.6), fontSize: (100 * 2.95) / w + 'cqw' })
    b.append(marker)
    for (const [x, y] of split
      ? [0, 195.7].flatMap((dx) =>
          [
            [21, 4.5],
            [137.2, 4.5],
            [5, 95.5],
            [137.2, 95.5],
            [161.7, 95.5],
          ].map(([x, y]) => [x + dx, y]),
        )
      : m.mounts) {
      let p = document.createElement('i')
      p.className = 'screw'
      Object.assign(p.style, { width: (100 * 4.9) / w + '%', left: toX(x), top: toY(y) })
      b.append(p)
    }
    let ctrl = document.createElement('div')
    ctrl.className = 'cpu'
    ctrl.setAttribute('aria-hidden', 'true')
    Object.assign(ctrl.style, {
      width: (100 * (classic ? 21 : 17.78)) / w + '%',
      height: (100 * (classic ? 51 : 33.02)) / h + '%',
      top: toY(classic ? 0.53 : 0.63),
      left: toX((split ? 350.4 : m.ctrl) - (classic ? 10.5 : 8.89)),
    })
    ctrl.innerHTML = '<span class="usb"></span><span class="chip"></span><i></i><i></i>'
    b.append(ctrl)
    if (split) {
      const first = ctrl.cloneNode(true)
      first.style.left = toX(154.7 - 8.89)
      b.append(first)
    }
  }
  const side = 17.93
  for (let i = 0; i < m.hw.key_count; i++) {
    const pos = ergo ? pose.positions[i] : m.positions?.[i],
      r = pos?.r ?? Math.floor(i / m.columns),
      c = pos?.c ?? i % m.columns,
      keyW = side + m.pitch * ((pos?.u ?? 1) - 1),
      keyH = side + m.pitch * ((pos?.v ?? 1) - 1),
      cx = pos?.x ?? (split ? 32.2 + (c >= 6 ? 195.7 : 0) + (c % 6) * m.pitch : m.xy[0] + c * m.pitch),
      cy = pos?.y ?? m.xy[1] + r * m.pitch,
      top = cfg.layers[0][i],
      fn = top === 'FN1' || top === 'FN2'
    const val = cfg.layers[layer][i],
      src = fn || val === 'TRNS' ? top : val,
      t = short(src)
    const cap = button(
      '',
      () => clickKey(i, src),
      (classic || ergo ? 'SW' + (i + 1) : [r + 1, c + 1].join('·')) + '　' + label(src),
    )
    let color = fn
      ? 'fn'
      : src === 'ENTER' || src === 'NENTER' || src === 'ESC'
        ? 'hot'
        : /^[A-Z0-9]$/.test(src) || src === 'SPACE' || src === 'NONE' || /^N\d$/.test(src)
          ? ''
          : 'mod'
    if (ergo && !fn && [37, 40].includes(i)) color = 'hot'
    let span = document.createElement('span')
    span.textContent = t
    let selected = !testing && selection === i
    cap.className =
      'key ' +
      color +
      (selected ? ' picked' : '') +
      (held.has(src) || (fn && layer === Number(src[2])) ? ' held' : '') +
      (val === 'TRNS' && !fn ? ' inherit' : '')
    if (cfg.hall.keys?.[i + 1]) {
      cap.classList.add('tuned')
      cap.title += tr(' · 獨立磁軸設定', ' · Per-key Hall settings')
    }
    cap.dataset.index = i
    cap.setAttribute('aria-label', cap.title)
    press(cap, testing ? held.has(src) : selected)
    let typeSize = Math.min(5.6, Math.max(1.8, (keyW - 0.33) / Math.max(1, t.length)))
    cap.style.setProperty('--fs', (typeSize * 100) / w + 'cqw')
    Object.assign(cap.style, {
      left: toX(cx - keyW / 2),
      top: toY(cy - keyH / 2),
      width: (keyW * 100) / w + '%',
      height: (keyH * 100) / h + '%',
    })
    if (ergo) {
      cap.style.rotate = pos.turn + 'deg'
      if ([16, 19].includes(i)) cap.classList.add('ridge')
    }
    cap.append(span)
    b.append(cap)
  }
  $('name').textContent = model.replace(/(\D)(\d)/, '$1 $2')
  $('desc').textContent =
    (classic || ergo ? m.hw.key_count + tr(' 鍵', ' keys') : m.rows + ' × ' + m.columns) +
    '  /  ' +
    {
      Classic: 'ANSI MX',
      Ergo: tr('人體工學分體', 'Ergonomic split'),
      MX: tr('MX 焊接式', 'Soldered MX'),
      Hall: tr('磁軸 · 類比感測', 'Magnetic · Hall'),
      Choc: 'Choc V1',
      Socket: tr('MX 熱插拔', 'MX hot-swap'),
      Touch: tr('電容感應', 'Capacitive'),
      Split: tr('分體 MX', 'Split MX'),
    }[m.family] +
    (ergo || split ? '  /  2 × USB-C' : '  /  USB-C')
  for (const btn of $('layers').children) press(btn, layer === Number(btn.dataset.layer))
  $('zoom').hidden = m.columns <= 6
  $('modeHint').textContent = testing
    ? tr('點選鍵帽試打', 'Tap keycaps to preview')
    : tr('選取鍵帽，再指定新功能', 'Select a keycap, then assign a function')
}
function clickKey(i, src) {
  if (testing) {
    preview(src)
    boardUI()
  } else {
    selection = i
    hallPanel()
    boardUI()
    editor()
    notify(
      tr(
        '已選擇第 ' + (i + 1) + ' 鍵，從下方指定功能。',
        'Key ' + (i + 1) + ' selected. Pick a function below.',
      ),
    )
  }
  const current = $('board').querySelector('[data-index="' + i + '"]')
  if (current) current.focus({ preventScroll: true })
}
function assign(code) {
  const v = clone(cfg)
  if (layer && ['FN1', 'FN2'].includes(v.layers[0][selection])) {
    notify(tr('Fn 為跨層共用，請在主層調整。', 'Change the Fn key on the base layer.'), true)
    return
  }
  v.layers[layer][selection] = code
  change(v)
}
function palette() {
  const names = tr(
    ['常用', '英數', '符號', '方向及控制', '功能鍵', '數字區'],
    ['Basic', 'Letters', 'Symbols', 'Navigation', 'Function', 'Numpad'],
  )
  $('categories').replaceChildren()
  names.forEach((name, i) => {
    let b = button(name, () => {
      category = i
      $('search').value = ''
      palette()
    })
    press(b, category === i && !$('search').value)
    $('categories').append(b)
  })
  let query = $('search').value.toLowerCase().trim()
  let keys = query
    ? flat.filter((k) => [k, label(k)].some((v) => v.toLowerCase().includes(query)))
    : groupCodes[category]
  $('codes').replaceChildren()
  for (let k of keys) {
    if ((!layer && k === 'TRNS') || (layer && ['FN1', 'FN2'].includes(k))) continue
    let b = button(
      k === 'TRNS' ? tr('沿用主層', 'Inherit') : k === 'NONE' ? tr('停用', 'Disabled') : label(k),
      () => assign(k),
      k,
    )
    b.dataset.code = k
    b.classList.toggle('active', k === cfg.layers[layer][selection])
    $('codes').append(b)
  }
  if (!$('codes').children.length) $('codes').textContent = tr('沒有符合的按鍵', 'No matches')
  $('mods').replaceChildren()
  for (let k of ['CTRL', 'SHIFT', 'ALT', 'GUI']) {
    let b = button(label(k), () => {
      if (combo.has(k)) combo.delete(k)
      else combo.add(k)
      press(b, combo.has(k))
    })
    press(b, combo.has(k))
    $('mods').append(b)
  }
}
function editor() {
  const m = models[model],
    s = selection,
    x = cfg.layers[layer][s],
    base = cfg.layers[0][s],
    scan = m.positions?.[s]?.scan ?? s,
    columns = m.hw.column_pins?.length ?? m.columns,
    r = Math.floor(scan / columns),
    c = scan % columns
  $('which').textContent =
    tr('第 ' + (s + 1) + ' 鍵', 'KEY ' + (s + 1)) + ' / ' + (layer ? 'Fn ' + layer : tr('主層', 'BASE'))
  $('selectedKey').textContent = label(x === 'TRNS' || base.startsWith('FN') ? base : x)
  $('action').textContent =
    x === 'TRNS'
      ? tr('沿用主層', 'Inherit')
      : x === 'NONE'
        ? tr('停用', 'Disabled')
        : base.startsWith('FN')
          ? label(base)
          : x
  $('matrix').textContent = m.positions
    ? tr('掃描位置 ', 'Scan ') +
      'R' +
      r +
      ' / C' +
      c +
      '  ·  ' +
      m.positions[s].u +
      ' × ' +
      m.positions[s].v +
      'u'
    : tr('第 ' + (r + 1) + ' 列，第 ' + (c + 1) + ' 欄', 'Row ' + (r + 1) + ', col ' + (c + 1))
  $('posInfo').textContent = m.hw.touch_pins
    ? 'TP' + (s + 1) + '  ·  ' + m.hw.touch_pins[s]
    : 'SW' + (s + 1) + '  ·  ' + m.hw.row_pins[r] + ' / ' + m.hw.column_pins[c]
  $('fnHint').textContent = tr(
    'GUI 是 ⌘ 或 Windows 鍵。移動 Fn 時請先設定新位置，再改掉原位置。',
    'GUI means ⌘ or Windows. Assign Fn at its new location before removing the original.',
  )
  palette()
}
function preview(code) {
  let stream = $('pad')
  if (code === 'FN1' || code === 'FN2') {
    layer = layer === +code[2] ? 0 : +code[2]
    return
  }
  const pieces = code.split('+')
  if (pieces.length === 1 && Object.hasOwn(CEDAR.mods, code)) {
    if (held.has(code)) held.delete(code)
    else held.add(code)
    $('held').textContent = [...held].join(' + ')
    return
  }
  const last = pieces.pop()
  const mods = new Set([...held, ...pieces])
  $('typed').textContent = [...mods, last].join(' + ')
  let text = stream.value
  if ([...mods].some((s) => !['SHIFT', 'RSHIFT'].includes(s))) return
  const shifted = mods.size > 0
  const digits = '1234567890',
    symbols = '!@#$%^&*()'
  if (/^[A-Z]$/.test(last)) text += shifted ? last : last.toLowerCase()
  else if (/^[0-9]$/.test(last)) text += shifted ? symbols[digits.indexOf(last)] : last
  else if (/^N[0-9]$/.test(last)) text += last[1]
  else if (Object.hasOwn(CEDAR.shifted, last)) text += legend[last]
  else if (['ENTER', 'NENTER'].includes(last)) text += '\n'
  else if (last === 'BSP') text = text.slice(0, -1)
  else if (last === 'SPACE') text += ' '
  else if (last === 'TAB') text += '    '
  else if (last === 'ESC') clearHeld()
  else if (['NDIV', 'NADD', 'NSUB', 'NMUL', 'NDOT'].includes(last)) text += legend[last].slice(1)
  else if (groupCodes[2].includes(last)) {
    const extra = Object.entries(CEDAR.shifted).find((x) => x[1] === last)
    text += shifted && extra ? legend[extra[0]] : legend[last]
  }
  stream.value = text.slice(-8000)
  stream.scrollTop = stream.scrollHeight
}
let he = { on: false, armed: false, hi: 0, lo: 0 }
function hallMove() {
  const v = Number($('depth').value),
    o = activeHall(cfg)
  if (he.on) {
    he.hi = Math.max(v, he.hi)
    if (v <= 2 || (o.rapid ? he.hi - v >= o.delta : v <= o.release)) {
      he = { on: false, hi: v, lo: v, armed: v > 2 }
    }
  } else {
    he.lo = Math.min(v, he.lo)
    if (v <= 2) he.armed = false
    if (o.rapid && he.armed ? v - he.lo >= o.delta : v >= o.press)
      he = { on: true, hi: v, lo: v, armed: true }
  }
  $('led').dataset.on = he.on
  $('led').textContent = he.on ? tr('已觸發', 'Down') : tr('已釋放', 'Up')
  $('depthText').textContent = tr('訊號 ', 'Signal ') + v + '%'
  $('stem').setAttribute('transform', 'translate(0 ' + v * 0.275 + ')')
}
function activeHall(d) {
  return d.hall.keys?.[selection + 1] ?? d.hall
}
function hallPanel() {
  $('hall').hidden = !models[model].hw.analog
  if ($('hall').hidden) return
  const opt = activeHall(cfg)
  const specific = opt !== cfg.hall
  const binding = 'SW' + (selection + 1) + ' · ' + label(cfg.layers[0][selection])
  $('specific').checked = specific
  $('focusHall').textContent = tr('單獨調整 ' + binding, 'Tune only ' + binding)
  $('scopeHall').textContent = specific
    ? tr(
        '這顆鍵的設定會跨層套用。取消勾選就能跟回共用值。',
        'This switch uses its own values on all layers. Uncheck to inherit the defaults.',
      )
    : tr(
        '正在調整共用值。已有獨立設定的鍵不受影響。',
        'Editing shared values. Individual settings stay unchanged.',
      )
  $('tuneCount').textContent = tr('已自訂 ', 'Custom keys ') + Object.keys(cfg.hall.keys ?? {}).length
  $('rapid').checked = opt.rapid
  $('sliders').replaceChildren()
  for (let [k, name, min, max] of [
    ['press', tr('初次觸發', 'Actuation'), 15, 95],
    ['release', tr('固定釋放', 'Release'), 2, 90],
    ['delta', tr('回彈與重按', 'Retrigger'), 4, 45],
  ]) {
    if ((k === 'release' && opt.rapid) || (k === 'delta' && !opt.rapid)) continue
    let label = document.createElement('label'),
      slider = document.createElement('input'),
      v = document.createElement('output')
    slider.type = 'range'
    slider.min = min
    slider.max = k === 'release' ? Math.min(max, opt.press - 1) : max
    slider.value = opt[k]
    slider.id = 'hall-' + k
    v.textContent = opt[k] + '%'
    slider.oninput = () => {
      v.textContent = slider.value + '%'
    }
    slider.onchange = () => {
      let d = clone(cfg)
      const opt = activeHall(d)
      opt[k] = +slider.value
      if (opt.release >= opt.press) opt.release = opt.press - 1
      change(d)
    }
    label.append(name, slider, v)
    $('sliders').append(label)
  }
  he = { on: false, armed: false, hi: 0, lo: 0 }
  $('depth').value = 0
  hallMove()
}
function guide() {
  const f = models[model],
    n = f.hw.key_count
  const native = !f.halves && (!!f.positions || f.family === 'Split')
  const renderURL =
    (window.CEDAR_OFFLINE ? 'https://bally65.github.io/cedar-keyboards/' : '') +
    'images/' +
    model +
    (f.halves ? '-Snap-assembly' : native ? '-TypeC' : '') +
    '.png'
  $('assembly').hidden = !!window.CEDAR_OFFLINE
  if (!window.CEDAR_OFFLINE) {
    if ($('photo').getAttribute('src') !== renderURL) $('photo').src = renderURL
    $('photo').alt = tr(model + ' 預設組裝示意圖', model + ' default keyboard assembly')
    $('photoLink').href = renderURL
    $('figureName').textContent = tr(model + ' 組裝預覽', model + ' assembly')
  }
  $('buildTitle').textContent = tr('製作 ', 'Build ') + model
  const switches = {
    MX: 'Cherry MX',
    Classic: tr('五腳 MX', '5-pin MX'),
    Ergo: tr('MX 熱插拔', 'hot-swap MX'),
    Hall: 'Gateron Magnetic Jade Pro',
    Choc: 'Kailh Choc V1',
    Socket: 'MX + CPG151101S11',
    Split: 'MX',
    Touch: tr('電容電極', 'touch electrodes'),
  }
  if (f.halves) {
    const sizes = f.snap
    $('spec').textContent =
      n +
      ' × ' +
      switches[f.family] +
      ' · 2 × KB2040 · ' +
      tr('定位架 ', 'Deck ') +
      sizes.L.deck.join(' × ') +
      ' mm · ' +
      tr('軟板展開約 左 ', 'Flat FPC ≈ L ') +
      sizes.L.flat.join(' × ') +
      tr(' mm，右 ', ' mm, R ') +
      sizes.R.flat.join(' × ') +
      ' mm · ' +
      tr('可彎區 ', 'Flex ') +
      sizes.L.thickness +
      ' mm'
  } else {
    $('spec').textContent =
      n +
      ' × ' +
      switches[f.family] +
      (f.positions
        ? ' · RP2040-Plus 16MB · '
        : f.family === 'Split'
          ? ' · 2 × KB2040 · '
          : ' · KB2040 · ') +
      (f.family === 'Split' ? '167.7 + 167.7' : f.w) +
      ' × ' +
      f.h +
      ' mm PCB · ' +
      f.thickness +
      ' mm'
  }
  for (const [key, part] of [
    ['bundle', 'kit'],
    ['flash', 'firmware'],
    ['fit', 'fit'],
  ]) {
    const link = $(key),
      file =
        model +
        (f.halves ? '-Snap' : native ? '-TypeC' : '') +
        '-' +
        part +
        (part === 'fit' ? '.pdf' : '.zip')
    link.href =
      (window.CEDAR_OFFLINE ? 'https://bally65.github.io/cedar-keyboards/downloads/' : 'downloads/') +
      file
    link.download = file
  }
  const list = tr(
    [
      '下載此款套件，先用 1:1 定位板試配軸體，再核對控制板方向和 USB 開口。',
      '在 KB2040 裝好 CircuitPython，將韌體 ZIP 裡 CIRCUITPY 資料夾內的檔案複製到同名磁碟根目錄。',
      '備份原有設定後，將上方下載的 keymap.json 放到 CIRCUITPY 根目錄。鍵盤會重新載入。',
    ],
    [
      'Download this board kit. Check a full-scale switch cutout, the KB2040 orientation and its USB opening.',
      'Install CircuitPython on the KB2040. Copy the files inside the firmware ZIP’s CIRCUITPY folder to the root of that drive.',
      'Back up the existing layout and copy your exported keymap.json to the root of CIRCUITPY. The board reloads.',
    ],
  )
  $('flat').hidden = $('oldFlex').hidden = $('oldArc').hidden = !f.halves
  $('groveSide').hidden = true
  $('manualLink').href =
    'https://github.com/bally65/cedar-keyboards/blob/main/' + (english ? 'TYPEC.md' : 'TYPEC.zh-TW.md')
  $('palmCard').hidden = !f.halves
  $('palmDetail').hidden = !f.halves || !!window.CEDAR_OFFLINE
  if (f.halves) {
    $('manualLink').href =
      'https://github.com/bally65/cedar-keyboards/blob/main/' + (english ? 'SNAP.md' : 'SNAP.zh-TW.md')
    const root = window.CEDAR_OFFLINE ? 'https://bally65.github.io/cedar-keyboards/' : ''
    $('slideOpen').href=root+'slide.html'
    $('snapOpen').href = root + 'snap.html'
    $('arcOpen').href = root + 'arc.html'
    $('flexOpen').href = root + 'flex.html'
    $('oldArc').href = root + 'downloads/Grove42-Arc-kit.zip'
    $('flat').href = root + 'downloads/Grove42-kit.zip'
    $('oldFlex').href = root + 'downloads/Grove42-Flex-kit.zip'
    $('bundle').download = 'Grove42-Snap-kit.zip'
    $('bundle').href = root + 'downloads/' + $('bundle').download
    $('bundle').textContent = tr('↓ Snap 熱插拔套件', '↓ Snap kit')
    $('paper').href = root + 'downloads/Grove42-Arc-layout.pdf'
    $('fit').href = root + 'downloads/Grove42-Snap-guide.pdf'
    $('fit').download = 'Grove42-Snap-guide.pdf'
    $('fit').textContent = tr('↓ 預組圖解 PDF', '↓ Assembly PDF')
    $('buildTitle').textContent = tr('製作 Grove42 Snap', 'Build Grove42 Snap')
    $('palmDrawing').href = root + 'downloads/Grove42-profile.pdf'
    $('palmFile').href = root + 'downloads/Grove42-sample.stl'
    $('palmKit').href = root + 'downloads/Grove42-shells.zip'
    if (!window.CEDAR_OFFLINE && !$('detailPhoto').getAttribute('src'))
      $('detailPhoto').src = 'images/Grove42-detail.png'
    $('detailPhoto').alt = tr('拇指區下方的平滑掌托凹槽', 'Sculpted front of the left half')
    GROVE.inspect(f, english)
    list[0] = tr(
      'Snap 使用熱插拔軸座。委託預組時，請製作者預焊軸座、二極體、接頭和主控，裝好支撐件、軸體和鍵帽，並寫入韌體試鍵。',
      'Order a full Snap build with the sockets, diodes, headers and controller soldered, supports, switches and caps fitted, and firmware loaded and tested.',
    )
    list[1] = tr(
      '預組版已裝好韌體。要換軸先斷電，使用拔帽器和拔軸器，順著該鍵的角度拔出。只裝腳位相符的 MX 機械軸。',
      'On a preassembled unit, unplug the cable and use cap and switch pullers along that key’s own axis. Fit only matching MX contact switches.',
    )
    list.splice(
      1,
      0,
      tr(
        '左右各一條 USB-C 資料線，接電腦兩個資料埠或同一個集線器。兩側不要直接互接。',
        'Plug both USB-C leads into the computer or a data hub. Keep the two hands on separate ports.',
      ),
    )
    list.push(
      tr(
        '本側按住 Fn 使用標示層。先短按再按住可換另一層。跨手 Fn 另有選配的同步工具。',
        'Hold local Fn for the marked layer, or tap then hold for the other layer. Fn sync across hands is optional.',
      ),
    )
  }
  if (f.positions && !f.halves) {
    list[0] = tr(
      '先試裝 PCB 平衡桿及 6.25u 空白鍵。採五腳 MX 直接焊接，免定位板。',
      'Check PCB stabilizers and the 6.25u spacebar. Solder five-pin MX switches to the PCB without a plate.',
    )
    if (f.hw.analog)
      list[0] = tr(
        '試配支援 1.2 mm 的 PCB 平衡桿、6.25u 空白鍵和非磁性定位板。',
        'Dry-fit PCB stabilizers for 1.2 mm boards, a 6.25u spacebar and a nonmagnetic plate.',
      )
    list[1] = tr(
      'USB-C 版使用 Waveshare RP2040-Plus 16MB。裝對應的 CircuitPython，將五份韌體檔放進 CIRCUITPY。',
      'Use a Waveshare RP2040-Plus 16MB. Install the matching CircuitPython build and copy the five files to CIRCUITPY.',
    )
    list.push(
      tr(
        'Fn 1 加 H、J、K、L 是方向鍵。Fn 1 加數字列可送出 F1 到 F12。',
        'Hold Fn 1 with H, J, K or L for arrows, or use the number row for F1 through F12.',
      ),
    )
  }
  if (f.family === 'Touch')
    list[0] = tr(
      '檢查 12 個感應電極和 1 MΩ 下拉電阻。通電時手指先離開感應面。',
      'Check the 12 electrodes and 1 MΩ resistors. Keep fingers off the surface at startup.',
    )
  if (f.family === 'Split') {
    list[0] = tr(
      '兩邊各用一片 Duo24C 和一顆 KB2040，均用右版底殼與定位板。',
      'Build two matching Duo24C boards, each with a KB2040, right-pattern tray and plate.',
    )
    list[1] = tr(
      '分別載入左 L、右 R 兩份韌體。各用一條 USB-C 資料線接電腦或同一個集線器。',
      'Load the L and R folders separately. Use one data cable per hand to a computer or USB hub.',
    )
    list.push(
      tr(
        '按住本側 Fn 使用標示層。點按後再按住可換另一層。',
        'Hold local Fn or tap and hold to reach the other layer.',
      ),
    )
  }
  if (f.halves || f.family === 'Split')
    list[f.halves ? 3 : 2] = tr(
      '先備份，再將同一份 keymap.json 分別放入兩側 CIRCUITPY。左右的 hardware.py 不可互換。',
      'Back up first. Copy the same keymap.json to both drives. Keep each side’s own hardware.py.',
    )
  if (f.family === 'Socket')
    list.push(
      tr(
        '先將熱插拔軸座焊在背面，再托住軸座插入 MX 軸。',
        'Solder the sockets to the back. Support each socket when inserting its MX switch.',
      ),
    )
  if (f.hw.analog)
    list.push(
      tr(
        '接上序列終端機，按 Y 開始校正。放開所有鍵，依序按到底、放開，再按 S 儲存。',
        'Open the serial console. Send Y, release all keys, then fully press and release each switch. Send S to save.',
      ),
    )
  $('instructions').replaceChildren()
  for (let msg of list) {
    let item = document.createElement('li')
    item.textContent = msg
    $('instructions').append(item)
  }
}
function render() {
  document.documentElement.lang = english ? 'en' : 'zh-Hant'
  document.title = 'Cedar Keys / ' + tr('鍵盤工坊', 'Keymap Studio')
  for (const node of document.querySelectorAll('[data-t]'))
    node.textContent = word[node.dataset.t][+english]
  $('lang').textContent = tr('EN', '中文')
  $('manualLink').href =
    'https://github.com/bally65/cedar-keyboards/blob/main/' + (english ? 'BUILD.md' : 'BUILD.zh-TW.md')
  $('search').placeholder = tr('搜尋按鍵或代碼', 'Search keys')
  $('models').replaceChildren()
  const order = [
    'Grove42',
    'Cedar12',
    'Cedar16',
    'Cedar48',
    'Cedar60',
    'Cedar72',
    'Breeze48',
    'Swap12',
    'Swap48',
    'Touch12',
    'Duo48',
    'Flux12',
    'Flux48',
    'Flux61',
    'Classic61',
    'Classic87',
    'Classic104',
  ]
  for (let tag of [
    ...new Set([...order.filter((tag) => Object.hasOwn(models, tag)), ...Object.keys(models)]),
  ]) {
    let b = button('', () => switchModel(tag), tag),
      strong = document.createElement('strong'),
      desc = document.createElement('small')
    strong.textContent = tag.replace(/(\D)(\d)/, '$1 $2')
    desc.textContent = layouts[tag][+english]
    b.dataset.tag = tag
    b.append(strong, desc)
    press(b, tag === model)
    $('models').append(b)
  }
  const gallery = document.createElement('a')
  gallery.className = 'gallery-link'
  gallery.href =
    (window.CEDAR_OFFLINE ? 'https://bally65.github.io/cedar-keyboards/' : '') + 'gallery.html'
  gallery.textContent = tr('看全部圖鑑 ↗', 'Gallery ↗')
  $('models').append(gallery)
  $('zoom').textContent = $('view').classList.contains('zoomed') ? tr('縮回', 'Fit') : tr('放大', 'Zoom')
  $('undo').disabled = history.length === 0
  $('redo').disabled = redo.length === 0
  $('testPanel').hidden = !testing
  $('editPanel').hidden = testing
  press($('mapMode'), !testing)
  press($('testMode'), testing)
  styleBoard()
  boardUI()
  editor()
  hallPanel()
  guide()
}
function download() {
  try {
    const text = JSON.stringify(checkConfig(cfg, model), null, 2) + '\n'
    const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }))
    let a = document.createElement('a')
    a.href = url
    a.download = 'keymap.json'
    document.body.append(a)
    a.click()
    a.remove()
    setTimeout(() => URL.revokeObjectURL(url), 30000)
    notify(tr('已匯出 ' + model + ' 的 keymap.json。', 'Exported keymap.json for ' + model + '.'))
  } catch (e) {
    notify(e.message, true)
  }
}
$('zoom').onclick = () => {
  let zoom = $('view').classList.toggle('zoomed')
  press($('zoom'), zoom)
  $('zoom').textContent = zoom ? tr('縮回', 'Fit') : tr('放大', 'Zoom')
  $('view').scrollLeft = 0
}
$('lang').onclick = () => {
  english = !english
  render()
  store()
  status()
}
$('save').onclick = download
$('load').onclick = () => $('importFile').click()
$('importFile').onchange = async (e) => {
  const f = e.target.files[0]
  e.target.value = ''
  if (!f) return
  try {
    if (f.size > 50000) throw Error(tr('設定檔超過 50 KB。', 'File exceeds 50 KB.'))
    const raw = JSON.parse(await f.text())
    if (raw.model !== model)
      throw Error(
        tr('型號不符，請先切換到設定檔對應的鍵盤。', 'Choose the matching model before importing.'),
      )
    change(checkConfig(raw, model))
    notify(tr('已匯入設定，可用復原返回。', 'Layout imported. Undo to revert.'))
  } catch (err) {
    notify(err instanceof SyntaxError ? tr('無法解析 JSON 檔案。', 'Invalid JSON.') : err.message, true)
  }
}
$('undo').onclick = () => {
  if (!history.length) return
  redo.push(cfg)
  cfg = history.pop()
  store()
  clearHeld()
  render()
  status()
}
$('redo').onclick = () => {
  if (!redo.length) return
  history.push(cfg)
  cfg = redo.pop()
  store()
  clearHeld()
  render()
  status()
}
$('reset').onclick = () => {
  layer = 0
  change(clone(models[model].keymap))
  clearHeld()
  render()
  notify(tr('已套用預設。若有變更，可按復原。', 'Defaults selected. You can undo changes.'))
}
$('search').oninput = palette
for (let b of $('layers').children)
  b.onclick = () => {
    layer = Number(b.dataset.layer)
    boardUI()
    editor()
  }
$('mapMode').onclick = () => {
  testing = false
  clearHeld()
  render()
  status()
}
$('testMode').onclick = () => {
  testing = true
  clearHeld()
  render()
  notify(tr('試打只顯示在這個頁面，不會寫入裝置。', 'Preview stays in this tab.'))
}
$('clear').onclick = () => {
  $('pad').value = ''
  clearHeld()
  layer = 0
  boardUI()
}
$('assignChord').onclick = () => assign([...combo, $('chordKey').value].join('+'))
for (let key of Object.keys(CEDAR.simple)) $('chordKey').add(new Option(label(key), key))
$('chordKey').value = 'C'
$('rapid').onchange = () => {
  const d = clone(cfg)
  activeHall(d).rapid = $('rapid').checked
  change(d)
}
$('specific').onchange = () => {
  const d = clone(cfg)
  if ($('specific').checked) {
    const { press, release, rapid, delta } = d.hall
    d.hall.keys ??= {}
    d.hall.keys[selection + 1] = { press, release, rapid, delta }
  } else if (d.hall.keys) {
    delete d.hall.keys[selection + 1]
    if (!Object.keys(d.hall.keys).length) delete d.hall.keys
  }
  change(d)
}
$('depth').oninput = hallMove
english = !!navigator.language && !navigator.language.toLowerCase().startsWith('zh')
try {
  const s = JSON.parse(localStorage.getItem('cedar.settings') || '{}')
  if (typeof s.english === 'boolean') english = s.english
  if (Number.isInteger(s.theme) && s.theme >= 0 && s.theme < swatches.length) theme = s.theme
  if (Object.hasOwn(models, s.model)) model = s.model
} catch {}
GROVE.init(boardUI)
const requested = new URLSearchParams(location.search).get('model')
if (requested && Object.hasOwn(models, requested)) model = requested
switchModel(model)
