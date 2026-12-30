import { readFile, writeFile } from 'node:fs/promises'

const result = await Bun.build({
  entrypoints: ['./viewer.js'],
  target: 'browser',
  format: 'iife',
  minify: true,
})
if (!result.success || result.outputs.length !== 1) throw new Error(String(result.logs))
const license = await readFile('node_modules/three/LICENSE', 'utf8')
const bundle = (await result.outputs[0].text()).replace(/[ \t]+$/gm, '')
await writeFile('../../docs/three-LICENSE.txt', license)
await writeFile('../../docs/arc-view.js', '/*!\n' + license.trim() + '\n*/\n' + bundle)
