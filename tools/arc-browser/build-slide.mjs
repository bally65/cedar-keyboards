import { readFile, writeFile } from 'node:fs/promises'
const output = await Bun.build({
  entrypoints: ['./slide.js'],
  target: 'browser',
  format: 'iife',
  minify: true,
})
if (!output.success || output.outputs.length !== 1) throw new Error(String(output.logs))
const text = (await output.outputs[0].text()).replace(/[ \t]+$/gm, '')
const license = await readFile('node_modules/three/LICENSE', 'utf8')
await writeFile('../../docs/slide-view.js', '/*!\n' + license.trim() + '\n*/\n' + text)
