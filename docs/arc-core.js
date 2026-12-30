'use strict'
const ArcMath = (() => {
  const rad = Math.PI / 180
  const fingers = ['pinky', 'ring', 'middle', 'index', 'thumb']
  const finger = (k) => k.digit.split('_')[0]
  function shape(k, values) {
    let p = k.pitch,
      z = k.contact[2],
      r = k.radius,
      roll = k.roll
    if (k.row !== 3) {
      const base = z - r * (1 - Math.cos(p * rad))
      r = values[k.side][finger(k)]
      p = ((1 - k.row) * Math.asin(19.05 / r)) / rad
      z = base + r * (1 - Math.cos(p * rad))
    } else if (roll) {
      roll = Math.sign(roll) * values[k.side].thumb
      const factor = Math.tan((Math.abs(roll) * rad) / 2) / Math.tan(4 * rad)
      z += 1.8 * (factor - 1)
    }
    const [a, b, g] = [p, roll, k.yaw].map((t) => t * rad)
    const ca = Math.cos(a),
      sa = Math.sin(a),
      cb = Math.cos(b),
      sb = Math.sin(b),
      cg = Math.cos(g),
      sg = Math.sin(g)
    const u = [cg * cb, sg * cb, -sb],
      v = [cg * sb * sa - sg * ca, sg * sb * sa + cg * ca, cb * sa]
    const n = [cg * sb * ca + sg * sa, sg * sb * ca - cg * sa, cb * ca]
    const contact = [k.contact[0], k.contact[1], z]
    const seat = contact.map((v, i) => v - 12.8 * n[i])
    return { ...k, contact, seat, axis: n, u, v, pitch: p, roll, radius: r }
  }
  function valid(d) {
    return (
      !!d &&
      d.model === 'Grove42-Arc' &&
      d.version === 1 &&
      Object.keys(d).length === 4 &&
      ['L', 'R'].every(
        (s) =>
          d[s] &&
          Object.keys(d[s]).length === 5 &&
          Number.isInteger(d[s].thumb) &&
          d[s].thumb >= 4 &&
          d[s].thumb <= 12 &&
          fingers.slice(0, 4).every((f) => Number.isInteger(d[s][f]) && d[s][f] >= 52 && d[s][f] <= 90),
      )
    )
  }
  function series(list, side, f, aux = false) {
    const target = { pinky: aux ? 0 : 1, ring: 2, middle: 3, index: aux ? 5 : 4 }
    const pick = list.filter(
      (k) =>
        k.side === side &&
        (f === 'thumb'
          ? k.row === 3
          : k.row < 3 && k.col === (side === 'L' ? target[f] : 11 - target[f])),
    )
    return pick.sort((a, b) =>
      f === 'thumb' ? a.contact[0] - b.contact[0] : a.contact[1] - b.contact[1],
    )
  }
  function trial(fit, side, f) {
    if (!valid(fit) || !['L', 'R'].includes(side) || !fingers.includes(f))
      throw new Error('invalid trial')
    const choice = fit[side][f]
    if (f === 'thumb') return 'thumb-' + side.toLowerCase() + '-' + choice + 'deg.zip'
    const group = f === 'ring' || f === 'index' ? 'ring-index' : f
    return group + '-' + choice + 'mm.zip'
  }
  return { fingers, shape, valid, finger, series, trial }
})()
