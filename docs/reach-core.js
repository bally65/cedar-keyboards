'use strict'
// Local u is outward on either hand, y is away from the typist.
// Board hardware, pin maps and laminate length are fixed for every configuration.
const ReachFit = (() => {
  const rad = Math.PI / 180,
    span = 7.2,
    root = 9.2
  const round = (x) => Math.round(10 * x) / 10
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x))
  const coordinate = (h, u) => (h === 'L' ? 184 - u : u)
  function frame(v, k) {
    const sign = 1 - k
    if (!sign) return { y: 0, z: 0, a: 0, r: Infinity }
    const a = v[k === 0 ? 2 : 3] * rad,
      r = span / a
    return {
      y: sign * (root * (1 + Math.cos(a)) + r * Math.sin(a)),
      z: root * Math.sin(a) + r * (1 - Math.cos(a)),
      a: a * sign,
      r,
    }
  }
  const local = (v, k, x, y, z) => {
    const q = frame(v, k)
    return [x, q.y + y * Math.cos(q.a) - z * Math.sin(q.a), q.z + y * Math.sin(q.a) + z * Math.cos(q.a)]
  }
  const origin = (h, j, v) => [
    coordinate(h, (j === 6 ? 63 : 55 + 22 * j) + v[0]),
    (j === 6 ? -69 : 0) + v[1],
    28,
  ]
  function place(h, j, v, k, z = 19.34) {
    const p = origin(h, j, v),
      d = local(v, k, 0, 0, z)
    return [p[0] - (j === 6 ? d[1] : 0), p[1] + (j === 6 ? 0 : d[1]), p[2] + d[2]]
  }
  const code = (h, j, k) => (j === 6 ? (h === 'L' ? 37 : 40) + k : (h === 'L' ? 6 - j : 7 + j) + k * 12)
  const horizontal = (v, k) => Math.abs(local(v, k, 0, 0, 19.34)[1])
  function bounds(array, i) {
    if (i === 6) return [-5, 5]
    return [
      i === 0 ? -6 : round(Math.max(-6, array[i - 1][0] - 2.4)),
      i === 5 ? 6 : round(Math.min(6, array[i + 1][0] + 2.4)),
    ]
  }
  function set(v, i, axis, value) {
    const [low, high] = axis === 0 ? bounds(v, i) : axis === 1 ? (i === 6 ? [-4, 4] : [-5, 5]) : [6, 18]
    const next = round(clamp(value, low, high))
    v[i][axis] = next
    return Math.abs(next - value) > 0.051
  }
  function gap(v, i) {
    if (i === 6) return 0
    const g = []
    if (i > 0) g.push(22 + v[i][0] - v[i - 1][0])
    if (i < 5) g.push(22 + v[i + 1][0] - v[i][0])
    return round(Math.min(...g))
  }
  function applyPitch(a, pitch) {
    if (!Number.isFinite(pitch) || pitch < 19.6 || pitch > 24.4) throw Error('pitch')
    for (let i = 0; i < 6; i++) a[i][0] = round((i - 2.5) * (pitch - 22))
  }
  function validate(data) {
    if (!data || data.model !== 'Grove42-Reach' || data.version !== 1) throw Error('model')
    const out = { model: data.model, version: 1 }
    for (const h of ['L', 'R']) {
      const a = data[h]
      if (!Array.isArray(a) || a.length !== 7) throw Error('hand')
      out[h] = a.map((v, i) => {
        if (
          !Array.isArray(v) ||
          v.length !== 4 ||
          !v.every((q) => Number.isFinite(q) && Math.abs(round(q) - q) < 1e-7)
        )
          throw Error('resolution')
        if (
          Math.abs(v[0]) > (i === 6 ? 5 : 6) ||
          Math.abs(v[1]) > (i === 6 ? 4 : 5) ||
          v[2] < 6 ||
          v[3] < 6 ||
          v[2] > 18 ||
          v[3] > 18
        )
          throw Error('range')
        if (i > 0 && i < 6 && v[0] - a[i - 1][0] < -2.400001) throw Error('spacing')
        return [...v]
      })
    }
    const m = data.mount === undefined ? REACH.profile.mount : data.mount
    out.mount = {}
    for (const h of 'LR') {
      const row = m?.[h]
      if (!Array.isArray(row) || row.length !== 5 || !row.every(Number.isInteger)) throw Error('mount')
      const [c, a, t, d, u] = row
      if (
        ![0, 5, 10, 15, 20].includes(t) ||
        a < -4 ||
        a > 20 ||
        d < 0 ||
        d > 20 ||
        ![-6, 0, 6].includes(u)
      )
        throw Error('mount')
      const [lo, hi] = REACH.limits[t][a + 4]
      if (c < lo || c > hi) throw Error('pivot')
      out.mount[h] = row.slice()
    }
    return out
  }
  function pixels(db, h, layer, sw = 0) {
    const bytes = Uint8Array.from(atob(db.panels[h][layer]), (c) => c.charCodeAt(0))
    if (sw) {
      const k = sw <= 36 ? Math.floor((sw - 1) / 12) : 3
      const c = k === 3 ? sw - 37 + (h === 'L' ? 3 : -3) : (sw - 1) % 6
      if (
        k < 3
          ? (h === 'L') === (sw - 1) % 12 < 6
          : sw >= 37 && sw <= 42 && (h === 'L' ? sw < 40 : sw > 39)
      ) {
        for (let j = 31 + 9 * k; j < 35 + 9 * k; j++)
          for (let i = 3 + 21 * c; i < 20 + 21 * c; i++) bytes[(j >> 3) * 128 + i] |= 1 << (j % 8)
      }
    }
    return bytes
  }
  function draw(cv, db, h, layer, sw) {
    const b = pixels(db, h, layer, sw),
      g = cv.getContext('2d')
    const img = g.createImageData(128, 64)
    for (let y = 0; y < 64; y++)
      for (let x = 0; x < 128; x++) {
        const on = b[(y >> 3) * 128 + x] & (1 << (y % 8))
        const z = (128 * y + x) * 4
        img.data[z] = on ? 218 : 8
        img.data[z + 1] = on ? 247 : 22
        img.data[z + 2] = on ? 254 : 33
        img.data[z + 3] = 255
      }
    g.putImageData(img, 0, 0)
  }
  return {
    frame,
    local,
    origin,
    place,
    code,
    horizontal,
    bounds,
    set,
    gap,
    applyPitch,
    validate,
    pixels,
    draw,
  }
})()
