'use strict'
{
  const $ = (id) => document.getElementById(id)
  const copy = () => JSON.parse(JSON.stringify(ARC_DATA.defaults))
  const samples = ARC_DATA.keys
  let fit = copy(),
    en = !navigator.language.toLowerCase().startsWith('zh'),
    f = 'index',
    side = 'L',
    aux = false,
    idx = 1,
    depth = 0,
    view = null
  const t = (zh, eng) => (en ? eng : zh)
  const langNodes = [...document.querySelectorAll('[data-en]')].map((e) => [
    e,
    e.textContent,
    e.dataset.en,
  ])
  const selected = (el, active) => el.setAttribute('aria-pressed', String(active))
  const names = {
    TAB: 'Tab',
    ESC: 'Esc',
    SHIFT: 'Shift',
    GUI: 'GUI',
    CTRL: 'Ctrl',
    ALT: 'Alt',
    SPACE: 'Space',
    ENTER: 'Enter',
    BSP: 'Back',
    FN1: 'Fn 1',
    FN2: 'Fn 2',
    SEMI: ';',
    QUOTE: "'",
    COMMA: ',',
    DOT: '.',
    SLASH: '/',
  }
  const label = (k) => names[k.code] || k.code
  const D = ArcMath.fingers
  const fingers = () =>
    en ? ['Pinky', 'Ring', 'Middle', 'Index', 'Thumb'] : ['小指', '無名指', '中指', '食指', '拇指']
  const isThumb = () => f === 'thumb'
  try {
    const d = JSON.parse(localStorage.getItem('cedar.arc.fit') || '{}')
    if (ArcMath.valid(d)) fit = d
  } catch {}
  const save = () => {
    try {
      localStorage.setItem('cedar.arc.fit', JSON.stringify(fit))
    } catch {}
  }
  function column(id) {
    const k = samples.find((x) => x.sw === id)
    if (!k) return
    f = ArcMath.finger(k)
    side = k.side
    aux = k.digit === 'pinky_outer' || k.digit === 'index_inner'
    idx = ArcMath.series(samples, side, f, aux).findIndex((v) => v.sw === id)
    depth = 0
    redraw()
  }
  let release = null
  function section(keys) {
    const stroke = +depth
    const a = keys[0].contact,
      b = keys[1].contact,
      c = keys[2].contact
    const length = Math.hypot(c[0] - a[0], c[1] - a[1])
    const u = [(c[0] - a[0]) / length, (c[1] - a[1]) / length]
    const project = (p) => (p[0] - b[0]) * u[0] + (p[1] - b[1]) * u[1]
    const scale = 8.45
    const X = (d) => 345 + scale * d
    const Y = (z) => 293 - scale * (z - 13.6)
    let back = '',
      parts = '',
      labels = ''
    back += '<rect x="34" y="267.65" width="622" height="25.35" rx="5" fill="#294d42"/>'
    const zz = keys[1].contact[2]
    if (!isThumb()) {
      const r = keys[1].radius,
        x = 27.8
      let path = ''
      for (let i = -60; i <= 60; i++) {
        const d = (i * x) / 60
        path +=
          (i === -60 ? 'M' : 'L') +
          X(d).toFixed(2) +
          ' ' +
          Y(zz + r - Math.sqrt(r * r - d * d)).toFixed(2)
      }
      labels +=
        '<path d="' + path + '" fill="none" stroke="#b34d26" stroke-width="1.9" stroke-dasharray="6 5"/>'
    }
    for (const [i, k] of keys.entries()) {
      const x = X(project(k.seat)),
        y = Y(k.seat[2]),
        ang = (Math.atan2(k.axis[0] * u[0] + k.axis[1] * u[1], k.axis[2]) * 180) / Math.PI
      const turn = (ang * Math.PI) / 180
      const delta = i === idx ? stroke : 0
      const sw = scale * 9
      const xl = x - sw * Math.cos(turn),
        xr = x + sw * Math.cos(turn),
        yl = y - sw * Math.sin(turn),
        yr = y + sw * Math.sin(turn)
      back +=
        '<path fill="#3c6b5c" d="M' + xl + ' ' + yl + ' L' + xr + ' ' + yr + ' V269 H' + xl + ' Z"/>'
      const kx = X(project(k.contact)),
        ky = Y(k.contact[2])
      const color = i === idx ? '#ffa25d' : i === 1 ? '#c9dfce' : '#f4e9d3'
      const id = 'k' + k.sw
      parts += '<g transform="translate(' + x + ' ' + y + ') rotate(' + ang + ') scale(' + scale + ')">'
      parts += '<path d="M-7.8 0H7.8V-1H7L5.2 -6.6H-5.2L-7 -1H-7.8Z" fill="#263936"/>'
      parts +=
        '<g transform="translate(0 ' +
        delta +
        ')"><rect x="-2.3" y="-10.2" width="4.6" height="6.1" fill="#a25a39"/><path d="M-8.48 -5.7Q-8.8 -5.7 -8.75 -6.03L-7.93 -13Q-7.84 -13.72 -7.1 -13.51A36 36 0 0 0 7.1 -13.51Q7.84 -13.72 7.93 -13L8.75 -6.03Q8.8 -5.7 8.48 -5.7Z" stroke="#24463b" stroke-width=".19" fill="' +
        color +
        '"/>'
      parts +=
        '<text x="0" y="-8.65" font-family="Arial,sans-serif" font-size="' +
        (label(k).length > 2 ? 2.68 : 3.3) +
        '" text-anchor="middle" font-weight="700" fill="#19382f">' +
        label(k) +
        '</text></g></g>'
      labels +=
        '<circle cx="' +
        kx +
        '" cy="' +
        ky +
        '" r="3.8" stroke="#fff" stroke-width="1.3" fill="#ad4826"/>'
      if (delta > 0) {
        const tx = kx - delta * scale * (k.axis[0] * u[0] + k.axis[1] * u[1])
        const ty = ky + delta * scale * k.axis[2]
        labels +=
          '<line x1="' +
          kx +
          '" y1="' +
          ky +
          '" x2="' +
          tx +
          '" y2="' +
          ty +
          '" stroke="#8d3714" stroke-width="2.5"/><circle cx="' +
          tx +
          '" cy="' +
          ty +
          '" r="4.6" fill="#8d3714"/>'
      }
      labels +=
        '<text font-family="Arial,sans-serif" text-anchor="middle" font-size="18" font-weight="600" fill="#38554c" x="' +
        x +
        '" y="315">SW' +
        k.sw +
        '</text>'
    }
    $('section').innerHTML = back + parts + labels
    $('section').setAttribute(
      'aria-label',
      fingers()[D.indexOf(f)] +
        ' ' +
        keys.map(label).join(' · ') +
        ', ' +
        label(keys[idx]) +
        ' ' +
        depth +
        ' mm',
    )
  }
  function redraw() {
    const all = samples.map((k) => ArcMath.shape(k, fit))
    const group = ArcMath.series(all, side, f, aux)
    const k = group[idx]
    const rise = group[0].contact[2] - group[1].contact[2]
    const title = fingers()[D.indexOf(f)]
    document.querySelectorAll('[data-side]').forEach((el) => selected(el, el.dataset.side === side))
    document.querySelectorAll('[data-f]').forEach((el) => selected(el, el.dataset.f === f))
    $('alt').checked = aux
    $('colChoice').hidden = !(f === 'index' || f === 'pinky')
    $('altText').textContent =
      f === 'index'
        ? t('查看食指內側列', 'Show inner index column')
        : t('查看最外側小指列', 'Show outer pinky column')
    $('chosen').textContent = title + '　' + group.map(label).join(' · ')
    $('hint').textContent = view
      ? t('拖曳旋轉，點鍵帽選取', 'Drag to rotate. Select a cap.')
      : t('組裝示意圖，下方可操作剖面', 'Assembly render. Explore the section below.')
    $('thumbNote').hidden = !isThumb()
    $('radiusLabel').textContent = isThumb()
      ? t('拇指兩端傾角', 'Thumb end tilt')
      : t('指列半徑', 'Column radius')
    $('lowEnd').textContent = isThumb() ? t('較平', 'Flatter') : t('較彎', 'Deeper')
    $('highEnd').textContent = isThumb() ? t('較彎', 'Deeper') : t('較平', 'Flatter')
    const range = $('radius')
    range.min = isThumb() ? 4 : 52
    range.max = isThumb() ? 12 : 90
    range.value = fit[side][f]
    $('radiusVal').textContent = fit[side][f] + (isThumb() ? '°' : ' mm')
    range.setAttribute('aria-valuetext', $('radiusVal').textContent)
    $('rise').textContent = rise.toFixed(2) + ' mm'
    $('tiltLabel').textContent = isThumb() ? t('向中央傾斜', 'Inward tilt') : t('軸座傾角', 'Seat angle')
    $('angle').textContent =
      (isThumb() ? Math.abs(group[0].roll) : Math.abs(group[0].pitch)).toFixed(1) + '°'
    const trial = ArcMath.trial(fit, side, f)
    $('trial').href =
      (window.ARC_OFFLINE ? 'https://bally65.github.io/cedar-keyboards/' : '') + 'trials/' + trial
    $('trial').download = trial
    $('trial').textContent =
      t(
        '下載' + (isThumb() ? (side === 'L' ? '左' : '右') : '') + title + '試按件　',
        'Print ' +
          (isThumb() ? (side === 'L' ? 'left ' : 'right ') : '') +
          title.toLowerCase() +
          ' strip · ',
      ) +
      $('radiusVal').textContent +
      ' ↓'
    $('trialNote').textContent =
      aux && f === 'index'
        ? t(
            '試按件採食指主列高度。內側列的中排另高 0.1 mm，兩列共用曲率。',
            'The strip uses the main index column. The inner home position sits 0.1 mm higher at the same radius.',
          )
        : t(
            'ZIP 內有一件可列印的 STL。裝三顆軸和鍵帽即可試按，無需通電。',
            'One printable STL in a ZIP. Fit three switches and caps without power.',
          )
    $('sectionTitle').textContent = title + t('剖面', ' section')
    $('depth').value = depth
    $('stroke').textContent = depth.toFixed(1) + ' mm'
    $('depth').setAttribute('aria-valuetext', depth.toFixed(1) + ' mm')
    $('axisNote').textContent = isThumb()
      ? t(
          '沿拇指三鍵的兩端連線投影。圓點是放開時的指腹接觸點。',
          'Thumbs projected along the chord of their fan. Dots mark the resting contacts.',
        )
      : t(
          '左邊靠手掌，右邊靠螢幕。虛線經過放開時的三個指腹接觸點。',
          'Palm at left, monitor at right. The dashed arc passes through the three resting contacts.',
        )
    if (!$('keys').children.length) {
      for (let i = 0; i < 3; i++) {
        let b = document.createElement('button')
        b.type = 'button'
        b.onclick = () => {
          idx = i
          redraw()
        }
        $('keys').append(b)
      }
    }
    ;[...$('keys').children].forEach((b, i) => {
      b.textContent = label(group[i])
      selected(b, i === idx)
    })
    $('readout').replaceChildren()
    D.forEach((key, j) => {
      const r = document.createElement('tr')
      const head = document.createElement('th')
      head.textContent = fingers()[j]
      r.append(head)
      for (const s of ['L', 'R']) {
        const cell = document.createElement('td')
        if (s === side && key === f) cell.classList.add('hot')
        cell.textContent = fit[s][key] + (key === 'thumb' ? '°' : ' mm')
        r.append(cell)
      }
      $('readout').append(r)
    })
    section(group)
    if (view) view.update({ side, keys: all, pick: group.map((r) => r.sw), current: k.sw, depth })
  }
  function language() {
    document.documentElement.lang = en ? 'en' : 'zh-Hant'
    document.title = 'Grove42 Arc · ' + t('指列曲率工坊', 'Keywell studio')
    $('lang').textContent = en ? '繁中' : 'EN'
    langNodes.forEach(([e, zh, eng]) => (e.textContent = t(zh, eng)))
    $('guide').href =
      'https://github.com/bally65/cedar-keyboards/blob/main/' + (en ? 'ARC.md' : 'ARC.zh-TW.md')
    redraw()
  }
  function hold(on) {
    if (on && release === null) {
      release = depth
      depth = 4
    } else if (!on && release !== null) {
      depth = release
      release = null
    } else return
    $('hold').classList.toggle('down', on)
    redraw()
  }
  for (const btn of document.querySelectorAll('[data-side]'))
    btn.onclick = () => {
      side = btn.dataset.side
      depth = 0
      redraw()
    }
  for (const btn of document.querySelectorAll('[data-f]'))
    btn.onclick = () => {
      f = btn.dataset.f
      aux = false
      idx = 1
      depth = 0
      redraw()
    }
  for (const btn of document.querySelectorAll('[data-view]'))
    btn.onclick = () => view?.view(btn.dataset.view)
  $('alt').onchange = () => {
    aux = $('alt').checked
    redraw()
  }
  $('radius').oninput = () => {
    fit[side][f] = Number($('radius').value)
    save()
    redraw()
  }
  $('depth').oninput = () => {
    depth = Number($('depth').value)
    redraw()
  }
  $('lang').onclick = () => {
    en = !en
    language()
  }
  $('hold').onpointerdown = (e) => {
    e.preventDefault()
    $('hold').setPointerCapture(e.pointerId)
    hold(true)
  }
  $('hold').onpointerup = $('hold').onpointercancel = $('hold').onlostpointercapture = () => hold(false)
  $('hold').onkeydown = (e) => {
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault()
      hold(true)
    }
  }
  $('hold').onkeyup = $('hold').onblur = () => hold(false)
  $('reset').onclick = () => {
    fit = copy()
    depth = 0
    save()
    language()
  }
  $('load').onclick = () => $('fitFile').click()
  $('fitFile').onchange = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    e.target.value = ''
    try {
      if (file.size > 4096) throw new Error('size')
      const input = JSON.parse(await file.text())
      if (!ArcMath.valid(input)) throw new Error('data')
      fit = input
      depth = 0
      save()
      redraw()
      $('saveNote').textContent = t(
        '已套用左右手尺寸。請用同一份曲率檔製圖。',
        'Fit loaded. Use the same dimensions for CAD.',
      )
    } catch {
      $('saveNote').textContent = t(
        '請選擇 Grove42-Arc-fit.json。現有尺寸已保留。',
        'Choose a valid Grove42-Arc-fit.json. Your current fit is unchanged.',
      )
    }
  }
  $('save').onclick = () => {
    if (!ArcMath.valid(fit)) return
    const data = URL.createObjectURL(
      new Blob([JSON.stringify(fit, null, 2) + '\n'], { type: 'application/json' }),
    )
    const a = document.createElement('a')
    a.href = data
    a.download = 'Grove42-Arc-fit.json'
    document.body.append(a)
    a.click()
    a.remove()
    setTimeout(() => URL.revokeObjectURL(data), 30000)
    $('saveNote').textContent = t(
      '已下載。使用 tools/arc_custom.py 重建定位架，勿寫入鍵盤。',
      'Saved. Rebuild the decks with tools/arc_custom.py. Keep this file off the keyboard.',
    )
  }
  try {
    view = window.ArcScene($('scene'), ARC_DATA, column)
  } catch {
    view = null
  }
  if (!view) {
    $('scene').hidden = $('views').hidden = $('zoom').hidden = true
    $('fallback').hidden = false
  }
  language()
}
