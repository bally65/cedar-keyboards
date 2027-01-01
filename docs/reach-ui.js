'use strict'
{
  const $ = (id) => document.getElementById(id),
    all = (s) => [...document.querySelectorAll(s)]
  const labels = all('[data-en]').map((el) => [el, el.textContent, el.dataset.en])
  let en = !navigator.language.startsWith('zh')
  const t = (cn, us) => (en ? us : cn)
  const db = REACH,
    F = ReachFit,
    store = 'cedar.reach.v1',
    copy = (v) => JSON.parse(JSON.stringify(v))
  const s = { cfg: copy(db.profile), hand: 'L', col: 1, view: 'hand', layer: 0, hit: 0 }
  let scene
  try {
    const saved = localStorage.getItem(store)
    if (saved) s.cfg = F.validate(JSON.parse(saved))
  } catch {}
  const hand = () => s.cfg[s.hand],
    v = () => hand()[s.col],
    other = () => (s.hand === 'L' ? 'R' : 'L')
  const handName = (h) => (h === 'L' ? t('左手', 'Left') : t('右手', 'Right'))
  const names = (i) =>
    t(
      ['食指內側', '食指', '中指', '無名指', '小指', '小指外側', '拇指'],
      ['Inner index', 'Index', 'Middle', 'Ring', 'Little', 'Outer little', 'Thumb'],
    )[i]
  const desc = (h, j) =>
    [0, 1, 2]
      .map((k) => db.keyboard[0][F.code(h, j, k) - 1])
      .map(
        (c) =>
          ({
            COMMA: ',',
            DOT: '.',
            SEMI: ';',
            QUOTE: "'",
            SLASH: '/',
            SHIFT: 'Shift',
            SPACE: 'Space',
            CTRL: 'Ctrl',
            ENTER: 'Enter',
            BSP: 'Back',
            TAB: 'Tab',
            ALT: 'Alt',
            GUI: 'Meta',
            ESC: 'Esc',
          })[c] || c,
      )
      .join(' · ')
  function pick(h, j, hit = 0) {
    s.hit = hit
    s.hand = h
    s.col = j
    update('')
  }
  function drag(dx, dy) {
    const a = F.set(hand(), s.col, 0, dx)
    const b = F.set(hand(), s.col, 1, dy)
    sync(a || b)
  }
  try {
    scene = window.ReachScene($('scene'), db, pick, drag)
  } catch {}
  if (!scene) {
    $('scene').hidden = true
    $('camera').hidden = true
    $('plan').hidden = false
    all('[data-view]').forEach((b) => (b.disabled = !['top', 'side'].includes(b.dataset.view)))
    s.view = 'top'
  }
  function diagram() {
    let svg = ''
    const h = s.hand
    if (s.view === 'side') {
      svg = '<path d="M-102 60 H102" stroke="#728790" stroke-width="3"/>'
      for (let k = 0; k < 3; k++) {
        const p = F.local(v(), k, 0, 0, 19.34)
        const a = F.frame(v(), k)
        svg +=
          '<g transform="translate(' +
          p[1] * 3 +
          ' ' +
          (38 - p[2] * 3) +
          ') rotate(' +
          (-a.a * 180) / Math.PI +
          ')"><rect x="-19" y="10" width="38" height="37" rx="3" fill="#23455a"/><rect x="-25" y="-6" width="50" height="19" rx="4" fill="#efab62"/></g>'
      }
    } else {
      svg = '<rect x="-97" y="-105" width="194" height="210" rx="12" fill="#254f66"/>'
      for (let j = 0; j < 7; j++)
        for (let k = 0; k < 3; k++) {
          const [x, y] = F.place(h, j, hand()[j], k)
          const key = db.keyboard[0][F.code(h, j, k) - 1]
          svg +=
            '<g data-pick="' +
            j +
            '" transform="translate(' +
            (x - 92) +
            ' ' +
            (-40 - y) +
            ')"><rect x="-8.6" y="-8.6" width="17.2" height="17.2" rx="2" fill="' +
            (s.col === j ? '#ffab50' : '#fdf7e9') +
            '"/><text text-anchor="middle" fill="#183f51" y="1.6" font-size="' +
            (key.length > 2 ? 4 : 6) +
            '">' +
            key +
            '</text></g>'
        }
    }
    $('plan').innerHTML = svg
  }
  const ids = ['dx', 'dy', 'far', 'near']
  function signed(val) {
    return (val > 0 ? '+' : '') + Number(val).toFixed(1)
  }
  function offset(q, i) {
    if (q === 0) return t('置中', 'Center') + '  0 mm'
    const word =
      i === 0
        ? q > 0
          ? t('往外', 'Out')
          : t('往內', 'In')
        : q > 0
          ? t('往前', 'Forward')
          : t('往後', 'Back')
    return word + '  ' + Math.abs(q).toFixed(1) + ' mm'
  }
  function table() {
    $('sheets').innerHTML = ['L', 'R']
      .map(
        (h) =>
          '<div><table><thead><tr><th>' +
          handName(h) +
          '</th><th>' +
          t('橫移', 'Lat.') +
          '</th><th>' +
          t('前後', 'Fore') +
          '</th><th>A</th><th>B</th></tr></thead><tbody>' +
          s.cfg[h]
            .map(
              (v, j) =>
                '<tr class="' +
                (s.hand === h && s.col === j ? 'on' : '') +
                '"><td><button data-j="' +
                j +
                '" data-h="' +
                h +
                '">J' +
                (j + 1) +
                '　' +
                names(j) +
                '</button></td><td>' +
                signed(v[0]) +
                '</td><td>' +
                signed(v[1]) +
                '</td><td>' +
                v[2] +
                '°</td><td>' +
                v[3] +
                '°</td></tr>',
            )
            .join('') +
          '</tbody></table></div>',
      )
      .join('')
  }
  function update(reason = '', reset = false) {
    const a = v(),
      i = s.col,
      thumb = i === 6
    for (const [name, val] of Object.entries({ hand: s.hand, view: s.view, layer: s.layer })) {
      for (const el of all('[data-' + name + ']'))
        el.setAttribute('aria-pressed', String(el.dataset[name] === String(val)))
    }
    for (const b of all('[data-pitch]'))
      b.setAttribute(
        'aria-pressed',
        String(
          hand()
            .slice(0, 6)
            .every((q, j) => Math.abs(q[0] - (j - 2.5) * (Number(b.dataset.pitch) - 22)) < 0.06),
        ),
      )
    const [left, right] = F.bounds(hand(), i)
    $('dx').min = left
    $('dx').max = right
    $('dy').min = thumb ? -4 : -5
    $('dy').max = thumb ? 4 : 5
    ids.forEach((id, n) => ($(id).value = a[n]))
    $('xv').textContent = offset(a[0], 0)
    $('yv').textContent = offset(a[1], 1)
    $('av').textContent = a[2] + '°'
    $('bv').textContent = a[3] + '°'
    const key = handName(s.hand) + ' · ' + names(i),
      one = thumb ? t('左端', 'Left end') : t('遠端', 'Far'),
      two = thumb ? t('右端', 'Right end') : t('近端', 'Near')
    $('focus').textContent = key + '   /   J' + (i + 1)
    $('hud').textContent = desc(s.hand, i)
    $('d1').textContent = F.horizontal(a, 0).toFixed(2) + ' mm'
    $('d2').textContent = F.horizontal(a, 2).toFixed(2) + ' mm'
    $('firstTip').textContent = one + t('到中鍵', ' to home')
    $('secondTip').textContent = two + t('到中鍵', ' to home')
    $('farName').textContent = 'A  ' + one + t('角度', ' angle')
    $('nearName').textContent = 'B  ' + two + t('角度', ' angle')
    $('pitch').textContent = thumb ? '—' : F.gap(hand(), i).toFixed(1) + ' mm'
    $('degree').hidden = s.view !== 'side'
    $('degree').textContent = 'A ' + a[2] + '°　 B ' + a[3] + '°'
    $('tip').textContent = !scene
      ? t('平面備援圖。請用滑桿或下方表格調整。', '2D preview. Use the sliders or table.')
      : {
          side: t(
            '中鍵固定。畫面左邊是近端 B，右邊是遠端 A。兩端分開調，角度變大時指距會縮短。',
            'The middle stays fixed. End B is on the left of this view. Increasing the angle reduces projected reach.',
          ),
          bottom: t(
            '橘色鎖點對應目前這一列。先卸載，再一起鬆開兩支 M3，沿長槽滑動後交替鎖緊。',
            'Orange marks show both underside locks. Unload, loosen both M3 screws, slide the group and tighten alternately.',
          ),
          pair: t(
            '兩手可有不同手型。拖動任一鍵帽切換列，勾選同步會複製本手全部設定。',
            'Both hands can differ. Drag a key to edit its group. Mirror edits copies this entire hand.',
          ),
          top: t(
            '往畫面上方推代表往螢幕方向移。指列最小中心距為 19.6 mm。',
            'Up is toward the screen. Minimum horizontal center spacing is 19.6 mm.',
          ),
          hand: t(
            '拖動橘色鍵移整列，按其他鍵可換列。拖曳空白處旋轉，切到側面看弧度。',
            'Drag a key to move its group. Drag empty space to rotate. Select Curve to see both angles.',
          ),
        }[s.view]
    const select = $('selected')
    if (select.dataset.h !== s.hand || reset) {
      select.replaceChildren()
      for (let k = 0; k < 7; k++) {
        const option = document.createElement('option')
        option.value = k
        option.textContent = 'J' + (k + 1) + '　' + names(k) + '　' + desc(s.hand, k)
        select.append(option)
      }
      select.dataset.h = s.hand
    }
    select.value = i
    $('status').textContent =
      reason ||
      (thumb
        ? t(
            '拇指組橫放。A 和 B 分別對應左、右兩端。',
            'Thumb group runs across. A and B are its left and right ends.',
          )
        : t(
            '本列可橫移 ' + signed(left) + ' 至 ' + signed(right) + ' mm。靠近相鄰列時會停住。',
            'Current range ' +
              signed(left) +
              ' to ' +
              signed(right) +
              ' mm. Movement stops before the next rail.',
          ))
    if (!reason && left === right)
      $('status').textContent = t(
        '這一列已夾在最小間距內。先移開相鄰列，或選「標準」。',
        'At minimum spacing. Move a neighbor or choose Regular.',
      )
    $('status').classList.toggle('changed', !!reason || left === right)
    const mm = s.cfg.mount[s.hand],
      range = db.limits[mm[2]][mm[1] + 4]
    $('mc').min = range[0]
    $('mc').max = range[1]
    ;['mc', 'ma', 'mt', 'md', 'mu'].forEach((n, i) => {
      $(n).value = mm[i]
      $(n + 'Val').textContent = i === 4 ? offset(mm[i], 0) : mm[i] + (i === 1 || i === 2 ? '°' : ' mm')
    })
    $('mountSummary').textContent =
      handName(s.hand) + '　' + mm[0] + ' mm　/　' + mm[1] + '°　/　' + mm[2] + '°'
    $('caption').textContent =
      s.hand + '   /   ' + ['BASE', 'FN 1', 'FN 2'][s.layer] + (s.hit ? '   SW' + s.hit : '')
    F.draw($('pixels'), db, s.hand, s.layer, s.hit)
    if (scene) scene.update(s, reset)
    else diagram()
    table()
    try {
      localStorage.setItem(store, JSON.stringify(s.cfg))
    } catch {}
  }
  function sync(hit = false) {
    if ($('together').checked) {
      s.cfg[other()] = copy(hand())
      s.cfg.mount[other()] = s.cfg.mount[s.hand].slice()
    }
    update(
      hit
        ? t('已到機構邊界或相鄰列的預留距離。', 'Reached a travel stop or neighboring clearance.')
        : '',
    )
  }
  function language() {
    document.documentElement.lang = en ? 'en' : 'zh-Hant'
    document.title = 'Grove42 Reach · ' + t('指列調整', 'Column fit')
    labels.forEach(([el, cn, eng]) => (el.textContent = en ? eng : cn))
    $('lang').textContent = t('EN', '繁中')
    update('', true)
  }
  $('lang').onclick = () => {
    en = !en
    language()
  }
  all('[data-view]').forEach(
    (b) =>
      (b.onclick = () => {
        s.view = b.dataset.view
        update('', true)
      }),
  )
  all('[data-hand]').forEach((b) => (b.onclick = () => pick(b.dataset.hand, s.col)))
  all('[data-pitch]').forEach(
    (b) =>
      (b.onclick = () => {
        F.applyPitch(hand(), Number(b.dataset.pitch))
        sync()
      }),
  )
  all('[data-camera]').forEach((b) => (b.onclick = () => scene?.zoom(b.dataset.camera)))
  all('[data-layer]').forEach(
    (b) =>
      (b.onclick = () => {
        s.layer = Number(b.dataset.layer)
        update()
      }),
  )
  ids.forEach(
    (name, k) => ($(name).oninput = () => sync(F.set(hand(), s.col, k, Number($(name).value)))),
  )
  $('stand').ontoggle = () => {
    if ($('stand').open && scene) {
      s.view = 'pair'
      update('', true)
    }
  }
  ;['mc', 'ma', 'mt', 'md', 'mu'].forEach(
    (name, i) =>
      ($(name).oninput = () => {
        const m = s.cfg.mount[s.hand]
        m[i] = Number($(name).value)
        const [l, r] = db.limits[m[2]][m[1] + 4],
          prev = m[0]
        m[0] = Math.max(l, Math.min(r, m[0]))
        if (scene) s.view = 'pair'
        sync(prev !== m[0])
      }),
  )
  $('together').onchange = () => sync()
  $('selected').onchange = () => pick(s.hand, Number($('selected').value))
  $('sheets').onclick = (e) => {
    const b = e.target.closest('[data-j]')
    if (b) pick(b.dataset.h, +b.dataset.j)
  }
  $('plan').onclick = (e) => {
    const b = e.target.closest('[data-pick]')
    if (b) pick(s.hand, +b.dataset.pick)
  }
  $('restore').onclick = () => {
    const def = db.profile[s.hand][s.col]
    let blocked = false
    for (let i = 0; i < 4; i++) blocked = F.set(hand(), s.col, i, def[i]) || blocked
    sync(blocked)
  }
  $('all').onclick = () => {
    s.cfg = copy(db.profile)
    $('together').checked = false
    s.hand = 'L'
    s.col = 1
    s.layer = 0
    s.view = scene ? 'hand' : 'top'
    update('', true)
  }
  $('load').onclick = () => $('file').click()
  $('file').onchange = async () => {
    const file = $('file').files[0]
    if (!file) return
    try {
      if (file.size > 4096) throw Error('file too large')
      s.cfg = F.validate(JSON.parse(await file.text()))
      $('together').checked = false
      update('', true)
    } catch {
      update(
        t('設定檔不符。請確認檔案、角度和間距。', 'Check the file format, spacing and tilt limits.'),
      )
    }
    $('file').value = ''
  }
  function download(blob, file) {
    const link = document.createElement('a'),
      url = URL.createObjectURL(blob)
    link.href = url
    link.download = file
    link.click()
    setTimeout(() => URL.revokeObjectURL(url), 2200)
  }
  $('save').onclick = () =>
    download(
      new Blob([JSON.stringify(F.validate(s.cfg), null, 2) + '\n'], { type: 'application/json' }),
      'Grove42-Reach-fit.json',
    )
  $('card').onclick = () => download(card(), 'Grove42-Reach-card.pdf')
  function card() {
    const cv = document.createElement('canvas')
    cv.width = 2970
    cv.height = 2100
    const ctx = cv.getContext('2d')
    ctx.scale(10, 10)
    const dark = '#183e52',
      teal = '#266b78',
      clay = '#a7451a',
      white = '#fff'
    function text(q, x, y, z = 3.55, c = dark, align = 'left', weight = 550, max = 265) {
      ctx.font = weight + ' ' + z + 'px system-ui, sans-serif'
      ctx.textAlign = align
      ctx.fillStyle = c
      ctx.fillText(q, x, y, max)
    }
    function rect(x, y, w, h, c, r = 0) {
      ctx.fillStyle = c
      ctx.beginPath()
      ctx.roundRect(x, y, w, h, r)
      ctx.fill()
    }
    rect(0, 0, 297, 210, white)
    text('CEDAR KEYS     /     GROVE42 REACH', 12, 12, 3.45, teal, 'left', 730)
    text('REV H     /     mm    +    °', 285, 12, 3.45, teal, 'right', 680)
    rect(12, 15, 273, 0.27, dark)
    text(t('雙手指列鎖定表', 'My column setup'), 12, 26.5, 7.3, dark, 'left', 780)
    text(
      t('以鍵盤中線和螢幕方向為基準', 'Use the centerline and display edge as references'),
      284,
      26,
      3.4,
      teal,
      'right',
    )
    for (const side of ['L', 'R']) {
      const dx = side === 'L' ? 12 : 152
      const names = t(
        [handName(side), '中心 U', '前後 Y', 'A 角', 'B 角', 'A 距', 'B 距'],
        [side, 'U', 'Y', 'A°', 'B°', 'A mm', 'B mm'],
      )
      const xx = [3, 46, 62, 78, 94, 112, 130]
      rect(dx, 34, 133, 9, dark, 1.3)
      names.forEach((k, i) => text(k, dx + xx[i], 40, 3.2, white, i ? 'right' : 'left'))
      s.cfg[side].forEach((v, j) => {
        const y = 44 + j * 11
        rect(dx, y, 133, 10.9, j % 2 ? '#f1f4f1' : '#f6f9f6')
        const values = [
          'J' + (j + 1) + ' ' + desc(side, j).replaceAll(' · ', ' '),
          ((j < 6 ? 55 + j * 22 : 63) + v[0]).toFixed(1),
          signed(v[1]),
          v[2] + '°',
          v[3] + '°',
          F.horizontal(v, 0).toFixed(1),
          F.horizontal(v, 2).toFixed(1),
        ]
        values.forEach((val, i) =>
          text(
            val,
            dx + xx[i],
            y + 6.8,
            3.65,
            i === 0 ? teal : dark,
            i ? 'right' : 'left',
            i === 0 ? 670 : 510,
            i === 0 ? 29 : 15,
          ),
        )
      })
    }
    for (const side of ['L', 'R']) {
      const [c, yaw, tilt, travel, sideways] = s.cfg.mount[side]
      const words = t(
        ['軸心', '外轉', '托架', '掌托', '橫移'],
        ['Axis', 'Turn', 'Shoe', 'Palm', 'Shift'],
      )
      const vals = [c, yaw + '°', tilt + '°', travel, signed(sideways)]
      text(
        words.map((w, j) => w + ' ' + vals[j]).join('    '),
        side === 'L' ? 13 : 153,
        127,
        3.65,
        clay,
        'left',
        660,
        130,
      )
    }
    const notes = t(
      [
        'U 為由本手托盤內側 PCB 原點往小指量到中鍵的距離。Y 往螢幕為正。一般列中線 Y = 0，拇指基準 Y = −69 mm。',
        'A、B 為兩端的內傾角。一般列 A 在遠端、B 在掌側，拇指組 A 在左、B 在右。距離是兩顆鍵帽中心的平面投影。',
        '斷電再調。鬆開底下兩顆 M3 調整位置。調端鍵弧度用側面 M2，托住座體，不可拉扯軟板、導線或插座。',
        '鎖緊後試按四角及每顆鍵，確認沒有干涉、夾線、晃動或滑移。調整表屬工程模型，實際手感與耐用度仍需打樣。',
      ],
      [
        'U runs outward from the inner PCB datum of that hand. Positive Y is toward the screen. Add Y to zero for fingers, or to −69 mm for thumbs.',
        'A and B are far and near tilt angles. On thumbs A is left and B right. A mm and B mm give projected distances to the home contact.',
        'Disconnect USB. Use the two underside M3 screws for position and side M2 locks for angle. Hold each seat. Never pull the flex or wires.',
        'Recheck every key and corner after tightening. Inspect pinching and slippage on real parts. This setup card represents design geometry only.',
      ],
    )
    notes.forEach((q, i) => text(q, 12, 137 + i * 7.6, 3.75))
    rect(12, 172, 100, 0.27, teal)
    for (let k = 0; k <= 100; k++)
      rect(12 + k, 172, 0.15, k % 10 === 0 ? 4 : k % 5 === 0 ? 2.65 : 1.3, teal)
    text('0', 12, 181.5)
    text('100 mm', 112, 181.5, 3.6, dark, 'right')
    text(
      t('A4 橫印 100%　／　只有標尺為原尺寸', 'A4 landscape 100%   /   Only the ruler is full size'),
      284,
      178,
      3.75,
      clay,
      'right',
    )
    text('bally65.github.io/cedar-keyboards/reach.html', 12, 196, 3.6, teal)
    text('GROVE42     /     REACH', 284, 196, 3.75, teal, 'right', 700)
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
  language()
}
