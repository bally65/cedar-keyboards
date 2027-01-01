import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'
const read = (path) => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const [db, math, g] = vm.runInNewContext(
  ['snap-data', 'slide-data', 'slide-core'].map((k) => read('docs/' + k + '.js')).join('\n') +
    '\n;[SNAP,SlideFit,SLIDE]',
)
const canon = (v) => JSON.parse(JSON.stringify(v))
const base = JSON.parse(read('hardware/slide/Grove42-Slide-fit.json'))
const proof = JSON.parse(read('hardware/slide/CAD/verified.json'))
assert.deepEqual(canon(g.defaults), proof.settings)
assert.deepEqual(canon(math.decode(g, base)), proof.settings)
assert.deepEqual(canon(math.record(g.defaults)), base)
assert.equal(Object.keys(g.meshes).length, 15)
let branches = 0,
  cases = 0
for (const h of 'LR') {
  assert.deepEqual(canon(g.limits[h]), proof[h].limits)
  const s = h === 'L' ? 1 : -1
  for (const a of [0, 5, 10, 15, 20]) {
    for (let yaw = -4; yaw <= 20; yaw++) {
      const range = g.limits[h][a][yaw + 4]
      const [lo, hi, west, east] = range
      assert.ok(lo >= 94 && lo <= hi && hi <= 188 && lo - east >= 3 - 1e-5 && hi - west < 310)
      const f = [0, yaw, a, 11, 0]
      math.keep(g, h, f)
      assert.equal(f[0], lo)
      const y = (yaw * Math.PI) / 180,
        b = (a * Math.PI) / 180
      const pivot = math.transform(f, h, [79, 65, 0])
      assert.ok(Math.abs(pivot[0] + s * lo) < 1e-6 && Math.abs(pivot[1]) < 1e-6)
      for (const key of db[h].switches) {
        const q = math.transform(f, h, key.contact)
        assert.ok(-s * q[0] >= 3)
        const x0 = key.contact[0] - 79,
          z = key.contact[2]
        const vx = Math.cos(b) * x0 - s * Math.sin(b) * z
        const xx = -s * lo + Math.cos(y) * vx + s * Math.sin(y) * (key.contact[1] - 65)
        assert.ok(Math.abs(q[0] - xx) < 1e-6)
      }
      for (const c of [lo, hi]) {
        for (let t = 11; t <= 33; t++) {
          for (const u of [-6, 0, 6]) {
            const v = [c, yaw, a, t, u]
            const pair = { ...g.defaults, [h]: v }
            assert.deepEqual(canon(math.decode(g, math.record(pair))[h]), v)
            assert.ok(math.stats(g, db, pair).gap >= 5.999)
            const p = math.palm(g, h, v)
            const p1 = math.palm(g, h, [c, yaw, a, t + 1, u])
            assert.ok(Math.abs(Math.hypot(...p.map((x, j) => p1[j] - x)) - 1) < 1e-6)
            cases++
          }
        }
      }
      branches++
    }
  }
}
for (const input of [
  null,
  {},
  { ...base, version: 2 },
  ...['axis_mm', 'yaw_deg', 'tent_deg', 'reach_mm', 'inward_mm'].map((k) => ({
    ...base,
    L: { ...base.L, [k]: 1.1 },
  })),
  { ...base, L: { ...base.L, tent_deg: 20, axis_mm: 94, yaw_deg: 20 } },
])
  assert.throws(() => math.decode(g, input))
const html = read('docs/downloads/Grove42-Slide-Offline.html')
const files = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)]
assert.equal(files.length, 5)
files.forEach(([_, s], i) => {
  new vm.Script(s)
  assert.equal(
    s.trim(),
    read(
      'docs/' + ['snap-data', 'slide-data', 'slide-core', 'slide-view', 'slide-ui'][i] + '.js',
    ).trim(),
  )
})
console.log(
  'Slide: ' +
    branches +
    ' mirrored angle cases, ' +
    cases +
    ' edge positions, JSON round-trips and offline scripts passed',
)
