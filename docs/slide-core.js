'use strict'
// All desk coordinates are in mm. The model +Y points toward the screen.
const SlideFit = (() => {
  const rad = Math.PI / 180
  const fields = ['axis_mm', 'yaw_deg', 'tent_deg', 'reach_mm', 'inward_mm']
  const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n))
  function bounds(data, h, v) {
    const [, yaw, tent] = v
    return data.limits[h][String(tent)][yaw + 4]
  }
  function keep(data, h, v) {
    const [lo, hi] = bounds(data, h, v)
    v[0] = clamp(v[0], lo, hi)
    return v
  }
  function transform(v, h, pt) {
    const [c, yaw, tent] = v,
      s = h === 'L' ? 1 : -1
    const a = yaw * rad,
      b = tent * rad
    const [x, y, z] = pt
    const east = (x - 79) * Math.cos(b) - s * z * Math.sin(b)
    return [
      -s * c + Math.cos(a) * east + s * Math.sin(a) * (y - 65),
      -s * Math.sin(a) * east + Math.cos(a) * (y - 65),
      11.4 + (s > 0 ? x : 158 - x) * Math.sin(b) + z * Math.cos(b),
    ]
  }
  function palm(data, h, v) {
    const u = 60 + v[4],
      t = v[3] + 10
    const x = data.dx * u + data.dy * t
    return transform(v, h, [h === 'L' ? x : 158 - x, 32 + data.dy * u - data.dx * t, 21.65])
  }
  function stats(data, keys, pair) {
    const reach = {}
    let gap = 0
    for (const h of ['L', 'R']) {
      const v = pair[h],
        info = bounds(data, h, v)
      gap += v[0] - info[3]
      const home = keys[h].switches.find((k) => k.code === (h === 'L' ? 'F' : 'J'))
      const q = transform(v, h, home.contact)
      const p = palm(data, h, v)
      reach[h] = { home: q, palm: p, projection: Math.hypot(p[0] - q[0], p[1] - q[1]) }
    }
    return {
      reach,
      gap,
      spacing: pair.L[0] + pair.R[0],
      index: Math.hypot(...[0, 1].map((i) => reach.L.home[i] - reach.R.home[i])),
    }
  }
  function record(pair) {
    const form = (v) => Object.fromEntries(fields.map((key, i) => [key, i === 3 ? v[i] - 11 : v[i]]))
    return { model: 'Grove42-Slide', version: 1, L: form(pair.L), R: form(pair.R) }
  }
  function decode(data, obj) {
    if (!obj || obj.model !== 'Grove42-Slide' || obj.version !== 1) throw Error('model')
    const pair = {}
    for (const h of ['L', 'R']) {
      const v = fields.map((k) => obj[h]?.[k])
      if (
        !v.every(Number.isInteger) ||
        v[1] < -4 ||
        v[1] > 20 ||
        ![0, 5, 10, 15, 20].includes(v[2]) ||
        v[3] < 0 ||
        v[3] > 22 ||
        ![-6, 0, 6].includes(v[4])
      )
        throw Error('range')
      v[3] += 11
      const [lo, hi] = bounds(data, h, v)
      if (v[0] < lo || v[0] > hi) throw Error('clearance')
      pair[h] = v
    }
    return pair
  }
  return { bounds, keep, transform, palm, stats, record, decode }
})()
