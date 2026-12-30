/** Verify the browser geometry against the exported CAD datums and printed trial reports. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'
const read = (path) => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const readJSON = (file) => JSON.parse(read(file))
const context = vm.createContext({})
const [D, A] = vm.runInContext(
  read('docs/arc-data.js') + '\n' + read('docs/arc-core.js') + '\n;[ARC_DATA,ArcMath]',
  context,
)
const assembly = readJSON('hardware/mechanical/Arc/switches.json')
const catalog = readJSON('docs/trials/catalog.json')
const near = (actual, expected, tol = 1e-6) =>
  assert.ok(Math.abs(actual - expected) < tol, `${actual} != ${expected}`)
assert.equal(D.keys.length, 42)
assert.ok(A.valid(D.defaults))
assert.deepEqual(
  JSON.parse(JSON.stringify(D.defaults)),
  readJSON('hardware/mechanical/Arc/Grove42-Arc-fit.json'),
)
for (const [i, base] of D.keys.entries()) {
  const pos = A.shape(base, D.defaults)
  assert.equal(pos.sw, i + 1)
  for (const key of ['u', 'v', 'seat', 'axis', 'contact']) {
    for (const [j, x] of pos[key].entries()) near(x, assembly[i][key][j])
  }
}
const visits = new Set()
let states = 0
for (const hand of ['L', 'R']) {
  for (const f of A.fingers) {
    const thumb = f === 'thumb'
    for (const alt of ['pinky', 'index'].includes(f) ? [false, true] : [false]) {
      const group = A.series(D.keys, hand, f, alt)
      assert.equal(group.length, 3)
      for (let n = thumb ? 4 : 52; n <= (thumb ? 12 : 90); n++) {
        let input = JSON.parse(JSON.stringify(D.defaults))
        input[hand][f] = n
        const [a, b, c] = group.map((k) => A.shape(k, input))
        const file = A.trial(input, hand, f)
        assert.ok(catalog[file], file)
        visits.add(file)
        for (const key of [a, c]) {
          near(key.contact[2] - b.contact[2], catalog[file].end_rise_mm, 0.000051)
          near(Math.abs(thumb ? key.roll : key.pitch), catalog[file].tilt_deg, 0.000051)
          for (const t of [0, 2, 4]) {
            const moved = key.contact.map((x, j) => x - key.axis[j] * t)
            near(Math.hypot(...moved.map((x, j) => x - key.contact[j])), t)
            if (!thumb) near(Math.hypot(moved[1] - b.contact[1], moved[2] - b.contact[2] - n), n + t)
          }
        }
        states++
      }
    }
  }
}
assert.equal(visits.size, 135)
assert.equal(states, 486)
for (const [finger, value] of [
  ['index', 91],
  ['middle', 51],
  ['pinky', null],
  ['ring', 54.5],
  ['thumb', 13],
  ['thumb', 3],
]) {
  const d = JSON.parse(JSON.stringify(D.defaults))
  d.L[finger] = value
  assert.equal(A.valid(d), false)
}
assert.equal(A.valid(readJSON('firmware/profiles/Grove42/keymap.json')), false)
const offline = read('docs/downloads/Grove42-Arc-Offline.html')
const scripts = [...offline.matchAll(/<script>([\s\S]*?)<\/script>/g)]
assert.equal(scripts.length, 5)
for (const [i, s] of scripts.entries()) {
  new vm.Script(s[1])
  if (i > 0)
    assert.equal(s[1].trim(), read('docs/arc-' + ['', 'data', 'core', 'view', 'ui'][i] + '.js').trim())
}
console.log(
  'PASS',
  D.keys.length,
  'resting keys,',
  states,
  'column settings,',
  visits.size,
  'trial archives, four embedded Arc scripts.',
)
