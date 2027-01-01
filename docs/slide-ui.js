'use strict'
{
  const $ = (n) => document.getElementById(n)
  const all = (s) => [...document.querySelectorAll(s)]
  const labels = all('[data-en]').map((q) => [q, q.textContent, q.dataset.en])
  let lang = navigator.language.toLowerCase().startsWith('zh') ? 'zh' : 'en'
  const t = (zh, en) => (lang === 'zh' ? zh : en)
  const fresh = () => ({ L: SLIDE.defaults.L.slice(), R: SLIDE.defaults.R.slice() })
  let state = fresh(),
    h = 'L',
    mode = 'typing',
    scene = null
  const fit = SlideFit
  const mm = (x) => x + ' mm'
  const fmt = (x) => Number(x).toFixed(1) + ' mm'
  const idx = ['center', 'yaw', 'tilt', 'reach']
  const current = () => state[h]
  const sides = { L: 'R', R: 'L' }
  const storage = 'cedar.slide.v1'
  try {
    const store = localStorage.getItem(storage)
    if (store) state = fit.decode(SLIDE, JSON.parse(store))
  } catch {}
  try {
    scene = window.SlideScene($('v'), SLIDE, SNAP)
  } catch {}
  if (!scene) {
    $('flat').hidden = false
    $('v').hidden = true
    $('cam').hidden = true
    all('[data-mode]').forEach((b) => (b.disabled = b.dataset.mode !== 'top'))
    mode = 'top'
  }
  function fallback() {
    let s = '<rect x="-310" y="-110" width="620" height="300" fill="#cdd9d6" rx="15" />'
    for (const side of ['L', 'R']) {
      const v = state[side]
      const pts = SNAP[side].switches.map((k) => fit.transform(v, side, k.contact))
      const origin = fit.transform(v, side, [79, 55, 0])
      const angle = (side === 'L' ? 1 : -1) * v[1]
      s +=
        '<rect x="' +
        (origin[0] - 85) +
        '" y="' +
        (-origin[1] - 77) +
        '" width="170" height="170" rx="17" fill="#245068" transform="rotate(' +
        angle +
        ' ' +
        origin[0] +
        ' ' +
        -origin[1] +
        ')"/>'
      pts.forEach(
        ([x, y], i) =>
          (s +=
            '<rect x="' +
            (x - 8.1) +
            '" y="' +
            (-y - 8.1) +
            '" width="16.2" height="16.2" rx="2" fill="#fff6dd" transform="rotate(' +
            (angle + SNAP[side].switches[i].angle) +
            ' ' +
            x +
            ' ' +
            -y +
            ')"/>'),
      )
      const [x, y] = fit.palm(SLIDE, side, v)
      s +=
        '<rect x="' +
        (x - 42) +
        '" y="' +
        (-y - 18) +
        '" width="84" height="36" rx="8" fill="#e99b54" transform="rotate(' +
        (angle + (side === 'L' ? 15.68 : -15.68)) +
        ' ' +
        x +
        ' ' +
        -y +
        ')"/>'
    }
    $('flat').innerHTML = s
  }
  function update(reason = '', reset = false) {
    const v = current(),
      [min, max] = fit.bounds(SLIDE, h, v)
    for (const [name, val] of Object.entries({ hand: h, mode, shift: v[4] }))
      for (const b of all('[data-' + name + ']'))
        b.setAttribute('aria-pressed', String(b.dataset[name] === String(val)))
    $('center').min = min
    $('center').max = max
    idx.forEach((id, i) => ($(id).value = v[i] - (i === 3 ? 11 : 0)))
    $('cx').textContent = mm(v[0])
    $('ax').textContent = v[1] + '°'
    $('tx').textContent = v[2] + '°'
    $('rx').textContent = mm(v[3] - 11)
    $('ux').textContent = mm(v[4])
    const d = fit.stats(SLIDE, SNAP, state)
    $('gap').textContent = mm(d.spacing)
    $('fingers').textContent = fmt(d.index)
    $('room').textContent = fmt(d.gap)
    const caption = t(h === 'L' ? '左手' : '右手', h === 'L' ? 'Left' : 'Right')
    $('modeText').textContent = scene
      ? caption + t('　/　拖曳旋轉', '　/　Drag to orbit')
      : t('平面示意', 'Top-view sketch')
    $('guideText').textContent = {
      typing: t(
        '橘色是可移動的掌托。調整轉軸後，觀察兩手食指 F 和 J 的間距。',
        'The orange palm rests move. Watch the F–J distance as you slide the supports.',
      ),
      top: t(
        '把 F 與 J 放在兩手食指自然落下的位置。拖動下方數值比較。',
        'Aim for a relaxed reach to F and J. Try changing one side at a time.',
      ),
      low: t(
        '內側抬高由托架決定。兩手可分開換成 0°、5°、10°、15° 或 20°。',
        'Tenting comes from the selected shoe. Pick 0°, 5°, 10°, 15° or 20° per hand.',
      ),
      lock: t(
        '鍵盤已從托架提起。靠中線的是轉軸，外側螺絲在弧槽裡移動。',
        'Keyboard bodies removed. The inner bolt is the pivot. The outer one follows the arc.',
      ),
      palm: t(
        '由下往上看。兩個沉槽裡的螺絲一起鬆開才可滑動。橫移要換掌托底面的孔。',
        'Underside. Loosen both recessed screws to slide. Move both to matching tapped holes to shift sideways.',
      ),
    }[mode]
    const rows = ['L', 'R'].map((side) => {
      const [c, a, b, r, u] = state[side]
      const values = [
        t(side === 'L' ? '左' : '右', side),
        c,
        c + 48,
        a + '°',
        b + '°',
        r - 11,
        u > 0 ? '+' + u : u,
        d.reach[side].projection.toFixed(1),
      ]
      return '<tr>' + values.map((n) => '<td>' + n + '</td>').join('') + '</tr>'
    })
    $('values').innerHTML = rows.join('')
    $('datum').textContent = t(
      '軸心與外螺絲從底板中線量起。掌托從最靠鍵盤的端點量起，正值橫移代表往內。食指距離為掌托中心到 F 或 J 的桌面投影。淨距採整組外框保守估算。',
      'Measure both bolts from the plate centerline. Start the palm slide at the key-side stop. Positive offset is inward. Reach is the projected distance from the pad center to F or J. Clearance uses conservative projected bounds.',
    )
    $('notice').textContent =
      reason ||
      t(
        '最小軸心距中線 ' + min + ' mm，依目前角度留空。設定僅保存在這台裝置。',
        'Minimum center offset ' +
          min +
          ' mm at this angle. Saved on this device when storage is available.',
      )
    $('notice').classList.toggle('bad', !!reason)
    if (scene) scene.update(state, h, mode, reset)
    else fallback()
    try {
      localStorage.setItem(storage, JSON.stringify(fit.record(state)))
    } catch {}
  }
  function sync(reason = '') {
    const prior = current()[0]
    fit.keep(SLIDE, h, current())
    if ($('both').checked) {
      const other = sides[h]
      const v = current()
      v[0] = Math.max(v[0], fit.bounds(SLIDE, other, v)[0])
      state[other] = v.slice()
    }
    update(
      prior !== current()[0]
        ? t(
            '角度改變，已將轉軸移到 ' + current()[0] + ' mm，保留兩手淨距。',
            'Offset moved to ' + current()[0] + ' mm for clearance at this angle.',
          )
        : reason,
    )
  }
  function language() {
    document.documentElement.lang = t('zh-Hant', 'en')
    document.title = 'Grove42 Slide · ' + t('調整掌托和鍵盤', 'Fit your keyboard')
    $('lang').textContent = t('EN', '繁中')
    for (const [n, a, b] of labels) n.textContent = t(a, b)
    update()
  }
  idx.forEach((id, i) =>
    $(id).addEventListener('input', () => {
      current()[i] = Number($(id).value) + (i === 3 ? 11 : 0)
      sync()
    }),
  )
  all('[data-hand]').forEach(
    (b) =>
      (b.onclick = () => {
        h = b.dataset.hand
        update()
      }),
  )
  all('[data-mode]').forEach(
    (b) =>
      (b.onclick = () => {
        mode = b.dataset.mode
        update('', true)
      }),
  )
  all('[data-shift]').forEach(
    (b) =>
      (b.onclick = () => {
        current()[4] = Number(b.dataset.shift)
        sync()
      }),
  )
  all('[data-cam]').forEach((b) => (b.onclick = () => scene?.command(b.dataset.cam)))
  $('lang').onclick = () => {
    lang = t('en', 'zh')
    language()
  }
  $('both').onchange = () => sync()
  $('clear').onclick = () => {
    state = { L: [132, 0, 0, 22, 0], R: [132, 0, 0, 22, 0] }
    mode = scene ? 'typing' : 'top'
    update('', true)
  }
  $('reset').onclick = () => {
    state = fresh()
    $('both').checked = false
    mode = scene ? 'typing' : 'top'
    update('', true)
  }
  $('load').onclick = () => $('pick').click()
  $('pick').onchange = async () => {
    const file = $('pick').files[0]
    if (!file) return
    try {
      if (file.size > 4096) throw Error('size')
      const pair = fit.decode(SLIDE, JSON.parse(await file.text()))
      state = pair
      $('both').checked = false
      update('', true)
    } catch {
      update(
        t(
          '無法套用。請使用 Slide 設定檔，並檢查角度與兩手淨距。',
          'Use a valid Slide setup file. Check the angles and clearance.',
        ),
      )
    }
    $('pick').value = ''
  }
  $('save').onclick = () => {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(fit.record(state), null, 2) + '\n'], { type: 'application/json' }),
    )
    const a = document.createElement('a')
    a.href = url
    a.download = 'Grove42-Slide-fit.json'
    a.click()
    setTimeout(() => URL.revokeObjectURL(url), 2000)
  }
  // Fixed A4 landscape. No print dialog or network fonts are required.
  function card() {
    const cv = document.createElement('canvas')
    cv.width = 2970
    cv.height = 2100
    const ctx = cv.getContext('2d')
    ctx.scale(10, 10)
    const navy = '#193b4a',
      sea = '#286470',
      sage = '#e8f2f0',
      hot = '#ac4a21',
      white = '#ffffff'
    function rect(x, y, w, z, c, r = 1) {
      ctx.fillStyle = c
      ctx.beginPath()
      ctx.roundRect(x, y, w, z, r)
      ctx.fill()
    }
    function line(x, y, u, v, color, width = 0.26) {
      ctx.beginPath()
      ctx.moveTo(x, y)
      ctx.lineTo(u, v)
      ctx.strokeStyle = color
      ctx.lineWidth = width
      ctx.stroke()
    }
    function word(s, x, y, size, color = navy, bold = false, align = 'left', max = 266) {
      ctx.font = (bold ? 'bold ' : '') + size + 'px system-ui, sans-serif'
      ctx.fillStyle = color
      ctx.textAlign = align
      ctx.fillText(s, x, y, max)
    }
    rect(0, 0, 297, 210, white, 0)
    word('CEDAR KEYS    /    GROVE42 SLIDE', 13, 13, 3.6, sea, true)
    word('REV G     /     mm  +  °', 284, 13, 3.45, sea, true, 'right')
    line(13, 16, 284, 16, sea)
    word(t('我的鍵盤調整卡', 'My split keyboard setup'), 13, 27.5, 7.2, navy, true)
    const d = fit.stats(SLIDE, SNAP, state)
    word('F – J    ' + fmt(d.index), 284, 27, 4.7, sea, true, 'right')
    rect(13, 34, 271, 80, sage, 3)
    const scale = 0.289,
      X = (x) => 148.5 + x * scale,
      Y = (y) => 69 - y * scale
    line(148.5, 37, 148.5, 110, sea)
    const headings = t(
      ['手別', '軸心', '外螺絲', '外轉角', '抬高托架', '掌托行程', '橫移', '掌心到食指'],
      ['Hand', 'Pivot', 'Outer bolt', 'Turn', 'Shoe', 'Travel', 'Shift', 'Palm to index'],
    )
    const pos = [28, 55, 87, 119, 150, 183, 215, 257]
    rect(13, 118, 271, 10, navy, 1)
    headings.forEach((n, i) => word(n, pos[i], 124.7, 3.6, white, true, 'center', 34))
    for (const side of ['L', 'R']) {
      const v = state[side],
        s = side === 'L' ? 1 : -1,
        [c, yaw, tent, r, u] = v
      const home = fit.transform(v, side, [79, 53, 0])
      ctx.save()
      ctx.translate(X(home[0]), Y(home[1]))
      ctx.rotate((s * yaw * Math.PI) / 180)
      rect(-24.9, -23.8, 49.8, 51.7, navy, 3.5)
      ctx.restore()
      for (const k of SNAP[side].switches) {
        const [x, y] = fit.transform(v, side, k.contact)
        ctx.save()
        ctx.translate(X(x), Y(y))
        ctx.rotate(((s * yaw + k.angle) * Math.PI) / 180)
        rect(-2.32, -2.31, 4.64, 4.62, ['F', 'J'].includes(k.code) ? '#f4a672' : white, 0.5)
        if (['F', 'J'].includes(k.code)) word(k.code, 0, 0.94, 2.5, navy, true, 'center')
        ctx.restore()
      }
      const p = d.reach[side].palm
      ctx.save()
      ctx.translate(X(p[0]), Y(p[1]))
      ctx.rotate((s * (yaw + 15.68) * Math.PI) / 180)
      rect(-12.1, -5.1, 24.2, 10.2, '#ed965b', 3)
      ctx.restore()
      word(side, s === 1 ? 21 : 276, 43, 5.2, sea, true, 'center')
      const values = [
        t(s === 1 ? '左' : '右', side),
        c,
        c + 48,
        yaw + '°',
        tent + '°',
        r - 11,
        u > 0 ? '+' + u : u,
        d.reach[side].projection.toFixed(1),
      ]
      values.forEach((a, i) =>
        word(a, pos[i], s === 1 ? 136 : 147, 4.6, i === 0 ? hot : navy, true, 'center'),
      )
      line(13, s === 1 ? 139 : 151, 284, s === 1 ? 139 : 151, '#bdd1d2')
    }
    word(t('位置示意，非等比例', 'Illustration only'), 19, 109, 3.1, sea)
    word(t('兩軸中心距　', 'Pivot spacing   ') + mm(d.spacing), 277, 109, 3.45, sea, true, 'right')
    const steps = t(
      [
        '1　拔掉兩條 USB-C，取下鍵盤。從底板中線量到轉軸和外螺絲，兩孔中心相距 48 mm。用量角器調好外轉角，交替鎖緊。',
        '2　掌托從最靠鍵盤的端點量起。橫移為正代表往內，兩支腳都選靠外的孔。往外移則選靠內的孔。確認鎖好再放回。',
        '3　按四角、拇指鍵和掌托，確認無滑移或翹動，再接兩條資料線。圖表依標準鍵區計算，沒有更改單手的鍵距。',
      ],
      [
        '1    Disconnect both cables and lift off the halves. Measure from the centerline. Bolts are 48 mm apart. Set yaw with a protractor and tighten evenly.',
        '2    Measure palm travel from the key-side stop. For positive inward shift, choose both outboard holes. For outward shift, choose both inboard holes.',
        '3    Press the corners, thumb keys and supports. Check for movement before reconnecting both devices. Finger pitch remains fixed.',
      ],
    )
    steps.forEach((w, i) => word(w, 13, 160 + i * 8.5, 4.05))
    line(13, 188, 113, 188, sea, 0.32)
    for (let i = 0; i <= 100; i++)
      line(13 + i, 188, 13 + i, 188 + (i % 10 === 0 ? 4 : i % 5 === 0 ? 2.4 : 1.3), sea, 0.16)
    word('0', 13, 196, 3.3, sea)
    word('100 mm', 113, 196, 3.3, sea, true, 'right')
    word(
      t('A4 橫印 100%　／　只有標尺為原尺寸', 'A4 at 100%   /   Only the ruler is full size'),
      283,
      191.6,
      3.7,
      sea,
      true,
      'right',
    )
    const jpg = Uint8Array.from(atob(cv.toDataURL('image/jpeg', 0.95).split(',')[1]), (ch) =>
      ch.charCodeAt(0),
    )
    const out = [],
      offset = [0],
      enc = new TextEncoder()
    let n = 0
    function push(s) {
      const bytes = typeof s === 'string' ? enc.encode(s) : s
      out.push(bytes)
      n += bytes.length
    }
    function obj(i, s) {
      offset.push(n)
      push(i + ' 0 obj\n' + s + '\nendobj\n')
    }
    push('%PDF-1.4\n')
    obj(1, '<< /Type /Catalog /Pages 2 0 R >>')
    obj(2, '<< /Type /Pages /Kids [3 0 R] /Count 1 >>')
    obj(
      3,
      '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 841.8898 595.2756] /Resources << /XObject << /Art 4 0 R >> >> /Contents 5 0 R >>',
    )
    offset.push(n)
    push(
      '4 0 obj\n<< /Type /XObject /Subtype /Image /ColorSpace /DeviceRGB /Width 2970 /Height 2100 /BitsPerComponent 8 /Filter /DCTDecode /Length ' +
        jpg.length +
        ' >>\nstream\n',
    )
    push(jpg)
    push('\nendstream\nendobj\n')
    const body = 'q\n841.8898 0 0 595.2756 0 0 cm\n/Art Do\nQ\n'
    obj(5, '<< /Length ' + body.length + ' >>\nstream\n' + body + 'endstream')
    const pointer = n
    push(
      'xref\n0 6\n0000000000 65535 f \n' +
        offset
          .slice(1)
          .map((value) => String(value).padStart(10, '0') + ' 00000 n \n')
          .join('') +
        'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n' +
        pointer +
        '\n%%EOF\n',
    )
    return new Blob(out, { type: 'application/pdf' })
  }
  $('sheet').onclick = () => {
    const url = URL.createObjectURL(card()),
      link = document.createElement('a')
    link.href = url
    link.download = 'Grove42-Slide-card.pdf'
    link.click()
    setTimeout(() => URL.revokeObjectURL(url), 2500)
  }
  language()
}
