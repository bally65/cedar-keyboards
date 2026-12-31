/** The viewer is a dry assembly model. Check its axes, centers and electrical labels. */
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'
const read = (path) => readFileSync(new URL('../' + path, import.meta.url), 'utf8')
const json = (name) => JSON.parse(read(name))
const [F, A] = vm.runInNewContext(
  read('docs/flex-data.js') + '\n' + read('docs/flex-core.js') + '\n;[FLEX,FlexMath]',
)
const near = (a, b, tol = 1e-6) => assert.ok(Math.abs(a - b) < tol, `${a} != ${b}`)
let count = 0,
  wireCount = 0
for (const hand of 'LR') {
  const m = json('hardware/flex/projects/Grove42Flex' + hand + '/formed-poses.json')
  let h = F[hand]
  assert.equal(h.switches.length, 21)
  assert.equal(h.folds.length, 14)
  for (const [i, k] of h.switches.entries()) {
    const a = m.keys[i]
    const [x, y, n] = k.flat
    for (const param of ['code', 'sw', 'c', 'r']) assert.equal(k[param], a[param])
    for (const [off, field] of [
      [6.26, 'seat'],
      [19.06, 'contact'],
    ]) {
      const p = A.deform(h.folds, x, y, off, n, 1)
      p[2] += F.z0
      for (let j = 0; j < 3; j++) near(p[j], a[field][j], 0.00002)
    }
    const incidence = A.pins(k)
    assert.equal(incidence.own, 'K' + String(k.sw).padStart(2, '0'))
    for (const [ref, nets] of [
      ['SW' + k.sw, [incidence.col, incidence.own]],
      ['D' + k.sw, [incidence.own, incidence.row]],
      [hand === 'L' ? 'J1' : 'U1', [incidence.col, incidence.row]],
    ]) {
      const target = h.pads.filter((p) => p[0] === ref)
      const pins = nets.map((net) => +target.find((p) => p[2] === net)[1])
      if (ref === 'J1' || ref === 'U1') assert.equal(incidence.port, ref + ' · ' + pins.join(' / '))
      else assert.deepEqual(pins, [1, 2])
    }
    count++
  }
  for (const [i, b] of h.folds.entries()) {
    const [x, y, u, v, t, arc, theta] = b
    near(arc, 8 * theta)
    for (const fraction of [0, 0.25, 0.5, 0.75, 1]) {
      let previous = null
      let total = 0
      for (let step = 0; step <= 64; step++) {
        const d = t + (step * arc) / 64
        const q = A.deform(h.folds, x + u * d, y + v * d, 0, i + 1, fraction)
        if (previous) total += Math.hypot(...q.map((z, j) => z - previous[j]))
        previous = q
      }
      near(total, arc, 0.00001)
    }
  }
  for (const [net, layer, line] of h.traces) {
    assert.ok(['F', 'B'].includes(layer))
    assert.ok(h.pads.some((p) => p[2] === net))
    assert.ok(line.length >= 2)
    wireCount++
  }
  for (const array of [h.flex, h.stiff]) {
    assert.equal(Buffer.from(array[0], 'base64').length, 6 * Buffer.from(array[2], 'base64').length)
    assert.ok(Buffer.from(array[2], 'base64').every((id) => id <= 14))
  }
}
assert.equal(count, 42)
assert.equal(wireCount, 252)
const offline = read('docs/downloads/Grove42-Flex-Offline.html')
const scripts = [...offline.matchAll(/<script>([\s\S]*?)<\/script>/g)]
assert.equal(scripts.length, 5)
for (const [index, item] of scripts.entries()) {
  new vm.Script(item[1])
  if (index > 0)
    assert.equal(
      item[1].trim(),
      read('docs/flex-' + ['', 'data', 'core', 'view', 'ui'][index] + '.js').trim(),
    )
}
console.log(
  'PASS 42 key poses and net links, 28 bend lengths at five stages, 252 trace paths, self-contained Flex preview.',
)
