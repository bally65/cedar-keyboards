'use strict'
// Top view in board millimetres. The physical key coordinates always come from
// the PCB profile. Pose is a desk preview only and is kept out of keymap.json.
const GROVE = (() => {
  const byId = (name) => document.getElementById(name)
  const vals = { gap: 60, yaw: 10, tilt: 5 }
  const defaults = { ...vals }
  const rad = Math.PI / 180
  const setText = (id, label) => {
    byId(id).textContent = label
  }
  function init(redraw) {
    try {
      const stored = JSON.parse(localStorage.getItem('cedar.grove.pose') || '{}')
      if (Number.isInteger(stored.gap) && stored.gap % 5 === 0 && stored.gap >= 10 && stored.gap <= 270)
        vals.gap = stored.gap
      if (Number.isInteger(stored.yaw) && stored.yaw >= 0 && stored.yaw <= 24) vals.yaw = stored.yaw
      if ([0, 5, 10].includes(stored.tilt)) vals.tilt = stored.tilt
    } catch {}
    function update() {
      try {
        localStorage.setItem('cedar.grove.pose', JSON.stringify(vals))
      } catch {}
      redraw()
    }
    for (const key of ['gap', 'yaw']) {
      const el = byId('desk-' + key)
      el.oninput = () => {
        vals[key] = Number(el.value)
        update()
      }
    }
    for (const btn of byId('tenting').querySelectorAll('button')) {
      btn.onclick = () => {
        vals.tilt = Number(btn.dataset.degrees)
        update()
      }
    }
    byId('deskReset').onclick = () => {
      Object.assign(vals, defaults)
      update()
    }
  }
  const pathFor = (data, sign) =>
    data.outline
      .map(
        ([a, m, b], i) =>
          (i ? 'L' : 'M') + a.join(' ') + ' A6 6 0 0 ' + (sign === 1 ? '1' : '0') + ' ' + b.join(' '),
      )
      .join(' ') + ' Z'
  function plan(m, en) {
    const t = (a, b) => (en ? b : a)
    const { gap, yaw, tilt } = vals
    const ct = Math.cos(tilt * rad),
      sn = Math.sin(yaw * rad),
      cs = Math.cos(yaw * rad)
    const margin = tilt ? 11 : 7
    const [outer, inner] = m.desk[tilt][yaw]
    const span = inner - outer
    const projectedY = m.halves.L.palm.map(([x, y]) => sn * ct * (x - m.w / 2) + cs * (y - m.h / 2))
    const centerY = margin - Math.min(...projectedY)
    const w = span * 2 + gap + 14,
      h = centerY + Math.max(...projectedY) + margin
    const project = (s, x, y) => {
      const a = ct * (x - m.w / 2),
        b = y - m.h / 2
      return [w / 2 - s * (inner + gap / 2) + cs * a - s * sn * b, centerY + s * sn * a + cs * b]
    }
    const positions = m.positions.map((k) => {
      const sign = k.side === 'L' ? 1 : -1
      const [x, y] = project(sign, k.x, k.y)
      return { ...k, x: x - 3, y: y - 3, turn: k.angle + sign * yaw }
    })
    let back = '',
      ends = []
    for (const sign of [1, -1]) {
      const side = sign === 1 ? 'L' : 'R',
        p = m.halves[side]
      const [cx, cy] = project(sign, m.w / 2, m.h / 2)
      const path = pathFor(p, sign)
      const shape = (fill, width) =>
        '<path d="' +
        path +
        '" fill="' +
        fill +
        '" stroke="' +
        fill +
        '" stroke-width="' +
        width +
        '" stroke-linejoin="round"/>'
      const group =
        'translate(' +
        cx +
        ' ' +
        cy +
        ') rotate(' +
        sign * yaw +
        ') scale(' +
        ct +
        ' 1) translate(' +
        -m.w / 2 +
        ' ' +
        -m.h / 2 +
        ')'
      back += '<g transform="' + group + '">'
      const rim = 'M' + p.palm.map((q) => q.join(' ')).join(' L') + ' Z'
      const xid = 'palm' + side
      const axis = side === 'L' ? 0 : m.w
      back +=
        '<defs><linearGradient id="' +
        xid +
        '" gradientUnits="userSpaceOnUse" x1="' +
        axis +
        '" y1="92" x2="' +
        (axis - sign * 11.08) +
        '" y2="131.48">' +
        [
          [0, '#ffffff', 0.08],
          [0.12, '#ffffff', 0.18],
          [0.35, '#ffffff', 0.025],
          [0.55, '#081812', 0.24],
          [0.8, '#ffffff', 0.11],
          [0.91, '#ffffff', 0.21],
          [1, '#041813', 0.38],
        ]
          .map(
            ([d, col, k]) =>
              '<stop offset="' + d + '" stop-color="' + col + '" stop-opacity="' + k + '"/>',
          )
          .join('') +
        '</linearGradient></defs>'
      if (tilt)
        back +=
          '<path d="' +
          rim +
          '" fill="#ba6946" stroke="#ba6946" stroke-width="6.6" stroke-linejoin="round"/>'
      back += '<path d="' + rim + '" fill="var(--kbd)"/><path d="' + rim + '" fill="url(#' + xid + ')"/>'
      back += shape('var(--plate)', 0.1)
      for (const [x, y] of p.mounts)
        back +=
          '<circle cx="' +
          x +
          '" cy="' +
          y +
          '" r="2.35" fill="#d4d9d0" stroke="#233e35" stroke-width=".3"/><path d="M' +
          (x - 1) +
          ' ' +
          (y - 1) +
          'l2 2" stroke="#414940" stroke-width=".4"/>'
      back +=
        '<text x="' +
        (sign > 0 ? 91 : 66) +
        '" y="8.4" font-family="Arial,sans-serif" font-size="3.2" fill="#fffce7" text-anchor="middle" font-weight="700" letter-spacing=".6">GROVE 42</text>'
      if (sign < 0) {
        back +=
          '<rect x="19.1" y=".6" width="17.8" height="33" rx="1.6" fill="#223139"/><rect x="23.5" y="-.4" width="9" height="7.4" rx="1" fill="#d9e0db"/><path d="M28 11l5 5-5 5-5-5z" fill="#545b5d"/><circle cx="28" cy="27.5" r="1.8" fill="#989b93"/>'
        for (const x of [20.38, 35.62])
          for (let j = 0; j < 13; j++)
            back += '<circle cx="' + x + '" cy="' + (1.9 + j * 2.54) + '" r=".66" fill="#cfb072"/>'
      }
      back += '<rect x="' + (p.link - 2.5) + '" y="4" width="5" height="27" rx=".9" fill="#252c2d"/></g>'
      ends.push(project(sign, p.link, 17.43))
    }
    const [[xl, yl], [xr, yr]] = ends
    const cable =
      'M' +
      xl +
      ' ' +
      yl +
      ' C' +
      (xl + 10) +
      ' ' +
      (yl - 12) +
      ' ' +
      (xr - 10) +
      ' ' +
      (yr - 12) +
      ' ' +
      xr +
      ' ' +
      yr
    back +=
      '<path d="' +
      cable +
      '" stroke="#343f3e" stroke-width="7" fill="none"/><path d="' +
      cable +
      '" stroke="#d4845e" stroke-width=".7" fill="none"/>'
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h)
    svg.setAttribute('aria-hidden', 'true')
    svg.classList.add('desk-plan')
    svg.innerHTML = back
    for (const k of ['gap', 'yaw']) byId('desk-' + k).value = vals[k]
    byId('desk-gap').setAttribute('aria-valuetext', gap + ' mm')
    byId('desk-yaw').setAttribute('aria-valuetext', yaw + '°')
    setText('gapOut', gap + ' mm')
    setText('yawOut', yaw + '°')
    for (const btn of byId('tenting').querySelectorAll('button'))
      btn.setAttribute('aria-pressed', String(+btn.dataset.degrees === tilt))
    setText('deskSpan', t('約佔桌寬 ', 'Approx. width ') + Math.round(span * 2 + gap) + ' mm')
    setText('deskRise', t('內緣高差 ', 'Inner rise ') + (m.w * Math.sin(tilt * rad)).toFixed(1) + ' mm')
    const spanPx = 157 * Math.cos(tilt * rad),
      risePx = 157 * Math.sin(tilt * rad)
    const left = 'M8 48 L' + (8 + spanPx) + ' ' + (48 - risePx) + ' L' + (8 + spanPx) + ' 53 L8 53Z'
    const rail = 'M8 46 L' + (8 + spanPx) + ' ' + (46 - risePx)
    byId('deskFront').innerHTML =
      '<line x1="1" x2="355" y1="55" y2="55" stroke="#919e97" stroke-width=".8"/>' +
      ['', 'translate(356,0) scale(-1,1)']
        .map(
          (rot) =>
            '<g transform="' +
            rot +
            '"><path d="' +
            left +
            '" fill="' +
            (tilt ? '#b9603c' : '#738681') +
            '"/><path d="' +
            rail +
            '" fill="none" stroke="var(--kbd)" stroke-width="6"/><path transform="translate(0,-7)" d="' +
            rail +
            '" fill="none" stroke="var(--plate)" stroke-width="6" stroke-dasharray="17,2"/></g>',
        )
        .join('')
    return { positions, svg, w, h }
  }
  function inspect(m, en) {
    const control = byId('palmCursor')
    const samples = m.contour
    const coords = samples.map(([z], i) => [30 + (i * 12.5) / 8, 20 + (16.8 - z) * 12.5])
    const path = 'M' + coords.map((row) => row.join(' ')).join(' L')
    const svg = byId('palmLine')
    svg.innerHTML =
      '<path d="' +
      path +
      ' H436 A17 17 0 0 1 453 68.25 V122 H7 V35 A15 15 0 0 1 22 20 Z" fill="#cce0d6"/>' +
      '<path d="' +
      path +
      '" fill="none" stroke="#215447" stroke-width="3" stroke-linecap="round"/>' +
      '<path d="M30 20 V122 M280 70 V122 M430 51.25 V122" stroke="#789c8b" stroke-dasharray="4 5"/>' +
      '<g id="palmProbe"><path d="M-24 0 H24" stroke="#a94619" stroke-width="2.8" stroke-linecap="round"/><circle r="7" fill="#ed8041" stroke="white" stroke-width="2"/></g>'
    function measure() {
      const i = Math.round(+control.value * 8)
      const [height, angle] = samples[i]
      const [x, y] = coords[i]
      const z = height.toFixed(2) + ' mm'
      const slope = (angle > 0 ? '+' : '') + angle.toFixed(1) + '°'
      byId('palmProbe').setAttribute(
        'transform',
        'translate(' + x + ' ' + y + ') rotate(' + -angle + ')',
      )
      setText('palmZ', z)
      setText('palmAngle', slope)
      setText('palmStation', Number(control.value) + ' / 32 mm')
      control.setAttribute(
        'aria-valuetext',
        (en ? 'Height ' : '高度 ') + z + (en ? ', slope ' : '，坡角 ') + slope,
      )
    }
    control.oninput = measure
    measure()
  }
  return { init, plan, inspect }
})()
