/** Browser geometry and display data compared with the actual saved switch placements. */
import vm from 'node:vm'
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
const read = (s) => readFileSync(new URL('../' + s, import.meta.url), 'utf8')
const load = (n) => JSON.parse(read('hardware/reach/' + n))
const copy = (o) => JSON.parse(JSON.stringify(o))
const [fit, db] = vm.runInNewContext(
  read('docs/reach-data.js') + '\n' + read('docs/reach-core.js') + '\n;[ReachFit,REACH]',
  { atob },
)
const near = (a, b, epsilon = 1e-6) => assert.ok(Math.abs(a - b) < epsilon, [a, b].join(' != '))
const ref = load('checks/assembly.json')
assert.deepEqual(copy(fit.validate(db.profile)), ref.source)
assert.deepEqual(copy(db.limits), load('checks/limits.json'))
const keys = load('checks/contacts.json')
const glyph = load('checks/screen-frames.json')
let poses = 0,
  views = 0,
  states = 0
for (const h of 'LR') {
  const regular = copy(db.profile[h])
  for (const pitch of [19.6, 22.0, 24.4]) {
    fit.applyPitch(regular, pitch)
    for (let i = 0; i < 6; i++) near(fit.gap(regular, i), pitch)
  }
  for (const j of Array.from({ length: 7 }, (_, i) => i)) {
    const v = db.profile[h][j]
    for (let i = 0; i < 3; i++) {
      const n = fit.code(h, j, i)
      const a = fit.place(h, j, v, i)
      const got = keys[h][j].contacts[i]
      assert.equal(n, got.number)
      a.forEach((x, w) => near(x, got.point[w]))
      poses++
      const stage = (n - 1) % 3
      const frame = fit.pixels(db, h, stage, n)
      assert.equal(frame.length, 1024)
      const bytes = Buffer.from(frame)
      const { createHash } = await import('node:crypto')
      assert.equal(createHash('sha256').update(bytes).digest('hex'), glyph[h][n])
      states++
    }
    for (let t = 60; t <= 180; t++) {
      for (const sign of [-1, 1]) {
        const k = 1 - sign,
          angle = t / 10,
          m = [0, 0, angle, angle]
        const pos = fit.frame(m, k)
        near(pos.r * Math.abs(pos.a), 7.2)
        const dist = fit.horizontal(m, k)
        assert.ok(dist >= 19.05 && dist <= 23.52)
        const z = fit.place(h, j, m, k)
        const origin = fit.origin(h, j, m)
        near(Math.hypot(z[0] - origin[0], z[1] - origin[1]), dist)
        views++
      }
    }
    for (const a of [-200, 0, 200]) {
      const q = copy(db.profile)
      for (let ax = 0; ax < 4; ax++) fit.set(q[h], j, ax, a)
      fit.validate(q)
      if (j < 6) assert.ok(fit.gap(q[h], j) >= 19.6)
    }
  }
}
assert.equal(poses, 42)
const ex = load('examples-asymmetric.json')
assert.deepEqual(copy(fit.validate(ex)), ex)
for (const i of [null, {}, 6, NaN, 'hello', 1e100]) {
  const v = copy(db.profile)
  v.L[0][0] = i
  assert.throws(() => fit.validate(v))
}
for (const settings of [
  [93, 0, 0, 1, 0],
  [150, 22, 0, 5, 0],
  [150, 0, 3, 5, 0],
  [150, 0, 0, 21, 0],
  [150, 0, 0, 1, 4],
]) {
  let v = copy(db.profile)
  v.mount.L = settings
  assert.throws(() => fit.validate(v))
}
let count = 0
for (const v of Object.keys(db.limits))
  for (let yaw = -4; yaw <= 20; yaw++) {
    const [l, h, e, w, f, r] = db.limits[v][yaw + 4]
    assert.ok(l >= 94 && h <= 188 && l <= h && l - e >= 3.49 && h - w < 308 && f >= -180 && r <= 100)
    for (const m of [l, h]) {
      const candidate = copy(db.profile)
      candidate.mount.R = [m, yaw, Number(v), 20, 6]
      fit.validate(candidate)
      count++
    }
  }
for (const [name, [p, i, scale]] of Object.entries(db.meshes)) {
  const points = Buffer.from(p, 'base64'),
    idx = Buffer.from(i, 'base64')
  assert.ok([80, 128].includes(scale) && points.length % 6 === 0 && idx.length % 6 === 0, name)
  for (let j = 0; j < idx.length; j += 2) assert.ok(idx.readUInt16LE(j) < points.length / 6, name)
}
const offline = read('docs/downloads/Grove42-Reach-Offline.html')
const scripts = [...offline.matchAll(/<script>([\s\S]*?)<\/script>/g)]
assert.equal(scripts.length, 4)
for (let i = 0; i < 4; i++) {
  const code = scripts[i][1]
  new vm.Script(code)
  assert.equal(code.trim(), read('docs/reach-' + ['data', 'core', 'view', 'ui'][i] + '.js').trim())
}
console.log(
  'Reach:',
  poses,
  'key centers,',
  states,
  'OLED frame matches,',
  views,
  'end poses,',
  count,
  'stand endpoints, 4 offline scripts passed',
)

// The two standalone files work together without a network, including the current
// locally saved finger positions. Both use exactly the same firmware bitmaps.
const edit = read('docs/reach-map.html')
const dataLink = offline.match(/href="data:text\/html;base64,([^"]+)"/)
assert.equal(Buffer.from(dataLink[1], 'base64').toString(), edit)
const es = Array.from(edit.matchAll(/<script>([\s\S]*?)<\/script>/g), (m) => m[1])
assert.equal(es.length, 4)
es.forEach((s) => new vm.Script(s))
const [rem, models, stock] = vm.runInNewContext(
  [...es.slice(0, 3), ';[GROVE,CEDAR.models,REACH]'].join('\n'),
  { window: {}, atob },
)
assert.deepEqual(Object.keys(models), ['Grove42'])
assert.deepEqual(copy(stock.panels), copy(db.panels))
assert.deepEqual(copy(models.Grove42.keymap.layers), copy(db.keyboard))
for (const cfg of [db.profile, load('examples-asymmetric.json')]) {
  const a = rem.slots(cfg)
  assert.equal(a.length, 42)
  for (const [i, v] of a.entries()) {
    const id = fit.code(v.side, v.j, v.k)
    assert.equal(i + 1, id)
    assert.equal(v.side, models.Grove42.positions[i].side)
    const [x, y] = fit.place(v.side, v.j, cfg[v.side][v.j], v.k)
    near(v.x + 3 - (v.side === 'L' ? 8 : 214), x)
    near(48 - v.y - 3, y)
    for (const q of a.slice(0, i)) assert.ok(Math.max(Math.abs(q.x - v.x), Math.abs(q.y - v.y)) > 17.93)
  }
}
console.log('Map editor: 2 layouts × 42 remap targets, 6 base images and embedded editor passed')
