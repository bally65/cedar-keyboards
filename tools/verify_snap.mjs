/** Recompute every pad, sleeve, USB scan and axial move using the viewer's own functions. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'
const read = (path) => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const [db, math, flex] = vm.runInNewContext(
  ['snap-data', 'snap-core', 'flex-core'].map((k) => read('docs/' + k + '.js')).join('\n') +
    '\n;[SNAP,SnapMath,FlexMath]',
)
const near = (x, y, d = 0.00006) => assert.ok(Math.abs(x - y) <= d, x + ' differs from ' + y)
let count = 0
for (let hand of 'LR') {
  const m = db[hand],
    tag = 'Grove42Snap' + hand
  const dir = 'hardware/snap/projects/' + tag + '/'
  const saved = JSON.parse(read(dir + 'formed-poses.json'))
  assert.equal(saved.usb_x, m.port)
  assert.equal(m.pads.filter((p) => p[0] === 'U1').length, 26)
  assert.equal(m.pads.filter((p) => p[0] === 'J1').length, 0)
  assert.equal(m.traces.length, 149)
  assert.equal(m.folds.length, 14)
  assert.equal(m.switches.length, 21)
  for (const n of ['deck', 'lid', 'grid', 'bed']) assert.ok(m.parts[n]?.length === 2)
  const sockets = read(dir + 'socket-map.csv')
    .trim()
    .split('\n')
    .slice(1)
    .map((n) => n.split(','))
  for (let [i, k] of m.switches.entries()) {
    const a = saved.keys[i],
      info = math.spec(k),
      title = 'SW' + k.sw
    for (const id of ['sw', 'code', 'r', 'c']) assert.equal(k[id], a[id])
    assert.equal(info.side, hand)
    assert.equal(info.socket, title)
    assert.equal(math.mirror(math.mirror(k.sw)), k.sw)
    const [x, y, n] = k.flat
    for (const [z, target] of [
      [6.54, 'seat'],
      [19.34, 'contact'],
    ]) {
      const loc = flex.deform(m.folds, x, y, z, n, 1)
      loc[2] += db.z0
      loc.forEach((v, j) => near(v, a[target][j]))
    }
    const pins = (ref, id) => m.pads.find((q) => q[0] === ref && +q[1] === id)
    assert.equal(pins('U1', hand === 'L' ? 6 + k.c : 30 - k.c)[2], info.col)
    assert.equal(pins('U1', hand === 'L' ? 23 + k.r : 10 + k.r)[2], info.row)
    const o = sockets.find((q) => q[0] === title)
    const sleevePoints = math.nominal(k)
    for (let j of [0, 1]) {
      const pad = pins(title, j + 1)
      near(pad[3], +o[7 + j * 2])
      near(pad[4], 124 - o[8 + j * 2])
      const p = flex.deform(m.folds, +o[11 + j * 2], 124 - o[12 + j * 2], -0.06, n, 1)
      p[2] += db.z0
      p.forEach((v, q) => near(v, sleevePoints[j][q], 0.0001))
    }
    const local = 'K' + String(k.sw).padStart(2, '0')
    assert.equal(pins(title, 1)[2], info.col)
    assert.equal(pins(title, 2)[2], local)
    assert.equal(pins(info.diode, 1)[2], local)
    assert.equal(pins(info.diode, 2)[2], info.row)
    let prev = 0
    for (let t = 0; t <= 100; t++) {
      const q = math.pose(t)
      assert.equal(q.fixed, 0)
      assert.ok(q.lift >= prev && q.lift <= 16)
      if (t <= 41) assert.equal(q.lift, 0)
      else near(q.cap, 4.6)
      const at = math.translate(k, q.lift)
      near(Math.hypot(...at.map((v, l) => v - k.seat[l])), q.lift)
      prev = q.lift
    }
    near(prev, 16)
    count++
  }
}
const page = read('docs/downloads/Grove42-Snap-Offline.html')
const scripts = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)]
assert.equal(scripts.length, 6)
scripts.forEach(([_, s], i) => {
  new vm.Script(s)
  if (i > 0)
    assert.equal(
      s.trim(),
      read(
        'docs/' + ['', 'snap-data', 'flex-core', 'snap-core', 'snap-view', 'snap-ui'][i] + '.js',
      ).trim(),
    )
})
assert.equal(count, 42)
console.log(
  'Snap: 2 native controllers, 42 switch axes, 84 sleeve locations, 4242 pull positions and offline scripts passed',
)
