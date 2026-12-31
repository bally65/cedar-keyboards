'use strict'
const FlexMath = (() => {
  function deform(hinges, x, y, z, n, fraction) {
    if (!n || !fraction) return [x, y, z]
    const [cx, cy, u, v, t, arc, theta] = hinges[n - 1]
    const d = (x - cx) * u + (y - cy) * v
    if (d <= t) return [x, y, z]
    const ang = theta * fraction * Math.min(1, (d - t) / arc)
    const R = arc / (theta * fraction),
      extra = Math.max(0, d - t - arc)
    const shift = t + (R - z) * Math.sin(ang) + extra * Math.cos(ang) - d
    return [x + u * shift, y + v * shift, R - (R - z) * Math.cos(ang) + extra * Math.sin(ang)]
  }
  function pins(k) {
    const col = 'C' + k.c,
      row = 'R' + k.r,
      diode = 'D' + k.sw,
      own = 'K' + String(k.sw).padStart(2, '0')
    const left = k.c < 6
    return {
      col,
      row,
      diode,
      own,
      port: left ? 'J1 · ' + (1 + k.c) + ' / ' + (7 + k.r) : 'U1 · ' + (30 - k.c) + ' / ' + (10 + k.r),
    }
  }
  return { deform, pins }
})()
