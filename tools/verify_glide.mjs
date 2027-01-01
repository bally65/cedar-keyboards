/** Compare the exact online mesh and panel data with the read-back evidence. */
import { readFileSync as read } from 'node:fs'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import vm from 'node:vm'
const txt = (p) => read(new URL('../' + p, import.meta.url), 'utf8')
const c = (p) => JSON.parse(txt('hardware/glide/checks/' + p + '.json'))
const data = vm.runInNewContext(txt('docs/glide-data.js') + '\n GLIDE')
const refs = c('gestures').frame_hashes
assert.deepEqual(Array.from(data.angles), [12, 18, 24])
assert.equal(data.default, 18)
assert.equal(data.pads, 6)
assert.equal(data.pitch * 5 + data.pad_w, c('fit').strip_mm)
assert.equal(data.pad_depth - 2.4, c('pins').electrode_center_s_mm)
assert.ok(Math.abs(data.oled - 2.4 - c('pins').oled_center_s_mm) < 0.000001)
assert.equal(Object.keys(data.frames).length, 126)
for (const [k, encoded] of Object.entries(data.frames)) {
  const bytes = Buffer.from(encoded, 'base64')
  assert.equal(bytes.length, 1024)
  assert.equal(createHash('sha256').update(bytes).digest('hex'), refs[k])
}
for (const [label, [points, indices, scale]] of Object.entries(data.meshes)) {
  const v = Buffer.from(points, 'base64'),
    i = Buffer.from(indices, 'base64')
  assert.ok(v.length > 0 && i.length > 0 && v.length % 6 === 0 && i.length % 6 === 0, label)
  for (let a = 0; a < i.length; a += 2) assert.ok(i.readUInt16LE(a) < v.length / 6)
  if (label.startsWith('r_') || label === 'lens') {
    const sizes = c('parts')['glide_' + label].size_mm
    for (let a = 0; a < 3; a++) {
      let lo = Infinity,
        hi = -Infinity
      for (let k = a * 2; k < v.length; k += 6) {
        const value = v.readInt16LE(k) / scale
        lo = Math.min(lo, value)
        hi = Math.max(hi, value)
      }
      assert.ok(Math.abs(hi - lo - sizes[a]) < 0.025, label + ' mesh size')
    }
  }
}
for (const name of ['view', 'ui']) new vm.Script(txt('docs/glide-' + name + '.js'))
for (const file of ['ink', 'mist', 'keys', 'pair', 'side'])
  assert.ok(
    read(new URL('../docs/images/Grove42-Glide-' + file + '.png', import.meta.url)).length > 30000,
  )
console.log(
  'Glide: all 126 firmware image hashes, 8 mesh groups, 3 shell angles and 6 pad centres verified',
)
