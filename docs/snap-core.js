'use strict'
const SnapMath = (() => {
  const clamp = (x) => Math.max(0, Math.min(1, x))
  const ease = (t) => t * t * (3 - 2 * t)
  function pose(t) {
    const cap = ease(clamp(t / 32))
    const lift = ease(clamp((t - 41) / 59)) * 16
    // Release the cross along the stem first. Move the loose cap out of the way.
    const separate = ease(clamp((t - 32) / 9))
    return { cap: 4.6 * cap, free: separate * 12, lift, fixed: 0, hide: t > 45 }
  }
  function mirror(i) {
    return i <= 36 ? Math.floor((i - 1) / 12) * 12 + 12 - ((i - 1) % 12) : 79 - i
  }
  function tilt(k) {
    return (180 / Math.PI) * Math.acos(Math.max(-1, Math.min(1, k.axis[2])))
  }
  function spec(k) {
    return {
      side: k.c < 6 ? 'L' : 'R',
      socket: 'SW' + k.sw,
      diode: 'D' + k.sw,
      tilt: tilt(k),
      row: 'R' + k.r,
      col: 'C' + k.c,
    }
  }
  function translate(k, d) {
    return k.seat.map((x, i) => x + d * k.axis[i])
  }
  function nominal(k) {
    return [
      [2.54, 5.08],
      [-3.81, 2.54],
    ].map(([x, y]) => k.seat.map((q, i) => q + k.u[i] * x + k.v[i] * y - 6.6 * k.axis[i]))
  }
  return { pose, mirror, tilt, spec, translate, nominal }
})()
