/* Explorable assembly. A real stand at each tilt, a sliding bearing under each palm.
 * The layers below the plate have been simplified for this web view. */
import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
window.SlideScene = function (canvas, data, kbd) {
  const context = canvas.getContext('webgl2', {
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  })
  if (!context) return null
  const engine = new T.WebGLRenderer({ canvas, context, alpha: true, antialias: true })
  engine.setPixelRatio(Math.min(devicePixelRatio || 1, 2))
  engine.shadowMap.enabled = true
  engine.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene()
  const cam = new T.OrthographicCamera(-340, 340, 200, -200, 0.5, 4200)
  cam.up.set(0, 0, 1)
  const orbit = new OrbitControls(cam, canvas)
  orbit.enablePan = true
  orbit.enableDamping = false
  orbit.enableZoom = false
  orbit.minPolarAngle = 0.002
  orbit.maxPolarAngle = Math.PI * 0.95
  const V = (...a) => new T.Vector3(...a)
  const phi = Math.PI / 180
  const keyLight = new T.DirectionalLight(0xfff4df, 2.2)
  keyLight.position.set(-340, -405, 820)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  Object.assign(keyLight.shadow.camera, {
    left: -400,
    right: 400,
    bottom: -360,
    top: 360,
    near: 1,
    far: 1800,
  })
  keyLight.shadow.normalBias = 0.12
  keyLight.shadow.bias = -0.00014
  const rim = new T.DirectionalLight(0xd6eeff, 1.38)
  rim.position.set(320, 465, 340)
  const under = new T.DirectionalLight(0xfbeedc, 1.04)
  under.position.set(0, 250, -330)
  scene.add(keyLight, rim, under, new T.HemisphereLight(0xfffefa, 0xe5eef1, 1.7))
  const paint = (color, s = 0.64, m = 0.04) =>
    new T.MeshStandardMaterial({ color, roughness: s, metalness: m, side: T.DoubleSide })
  const navy = paint(0x13425c),
    panel = paint(0x225267),
    flint = paint(0x76a29f),
    warm = paint(0xf3a064),
    salmon = paint(0xe68852),
    paper = paint(0xfff6dc),
    mint = paint(0xc8e5cf),
    dark = paint(0x1e313e),
    champagne = paint(0xead79f, 0.32, 0.46),
    metal = paint(0xabbcba, 0.55, 0.23),
    underlay = paint(0x56676b),
    black = paint(0x172635)
  function bytes(raw, type) {
    const txt = atob(raw),
      arr = new Uint8Array(txt.length)
    for (let i = 0; i < txt.length; i++) arr[i] = txt.charCodeAt(i)
    return new type(arr.buffer)
  }
  const cache = new Map()
  function geo(raw, units = 80) {
    if (cache.has(raw)) return cache.get(raw)
    const buffer = new T.BufferGeometry()
    buffer.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(bytes(raw[0], Int16Array), (v) => v / units),
        3,
      ),
    )
    buffer.setIndex(new T.BufferAttribute(bytes(raw[1], Uint16Array), 1))
    buffer.computeVertexNormals()
    cache.set(raw, buffer)
    return buffer
  }
  const seg = (parent, pos = [0, 0, 0]) => {
    const o = new T.Group()
    o.position.fromArray(pos)
    parent.add(o)
    return o
  }
  function piece(parent, g, mat, pos = [0, 0, 0]) {
    const o = new T.Mesh(g, mat)
    parent.add(o)
    o.position.fromArray(pos)
    o.castShadow = o.receiveShadow = true
    return o
  }
  function part(p, n, c, z = 0) {
    return piece(p, geo(data.meshes[n]), c, [0, 0, z])
  }
  const cylinder = new T.CylinderGeometry(1, 1, 1, 32).rotateX(Math.PI / 2)
  function post(parent, mat, x, y, z, r, height) {
    const o = piece(parent, cylinder, mat, [x, y, z])
    o.scale.set(r, r, height)
    return o
  }
  const blank = (x, y, z, e) => new RoundedBoxGeometry(x, y, z, 2, e)
  const deck = part(scene, 'base', metal)
  const straps = []
  for (let y of [-170, -24, 24, 90])
    straps.push(piece(scene, blank(570, 12, 7, 1), underlay, [0, y, -3.5]))
  function legend(at, what) {
    const pic = document.createElement('canvas')
    pic.width = pic.height = 128
    const ctx = pic.getContext('2d')
    const symbols = {
      FN1: 'Fn 1',
      FN2: 'Fn 2',
      BSP: '⌫',
      ENTER: '↵',
      SEMI: ';',
      QUOTE: "'",
      COMMA: ',',
      DOT: '.',
      SLASH: '/',
      CTRL: 'Ctrl',
      TAB: 'Tab',
      SHIFT: 'Shift',
      SPACE: 'Space',
      GUI: 'Meta',
      ALT: 'Alt',
      ESC: 'Esc',
    }
    const s = symbols[what] || what
    ctx.font = '600 ' + (s.length > 2 ? 36 : 65) + 'px system-ui'
    ctx.fillStyle = '#142d34'
    ctx.textBaseline = 'middle'
    ctx.textAlign = 'center'
    ctx.fillText(s, 64, 64, 117)
    const tx = new T.CanvasTexture(pic)
    tx.colorSpace = T.SRGBColorSpace
    const label = piece(
      at,
      new T.PlaneGeometry(13, 13),
      new T.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }),
      [0, 0, 12.98],
    )
    label.castShadow = false
  }
  const hands = {}
  const plug = blank(11.7, 16, 5.6, 0.97)
  function create(h) {
    const prefix = h.toLowerCase() + '_'
    const m = kbd[h],
      axis = seg(scene),
      foot = seg(axis),
      tray = seg(foot)
    const stands = [0, 5, 10, 15, 20].map((a) =>
      part(foot, prefix + 'foot' + String(a).padStart(2, '0'), flint),
    )
    part(tray, prefix + 'tray', navy)
    const palmFrame = seg(tray, h === 'L' ? [0, 32, 0] : [158, 32, 0])
    palmFrame.scale.x = h === 'L' ? 1 : -1
    const slope = seg(palmFrame)
    slope.rotation.z = Math.atan2(data.dy, data.dx)
    const saddle = part(slope, 'saddle', warm)
    const locks = [38, 82].map((x) => {
      const g = seg(slope, [x, 0, 0])
      post(g, champagne, 0, 0, 2.65, 2.9, 1.8)
      post(g, metal, 0, 0, 3.9, 3.45, 0.6)
      return g
    })
    const kbase = seg(tray)
    for (const [n, z, color] of [
      ['deck', kbd.deck_z, panel],
      ['bed', 9, dark],
      ['grid', 3, dark],
      ['lid', 20.6, panel],
    ])
      piece(kbase, geo(m.parts[n], 200), color, [0, 0, z])
    for (const [x, y] of m.mounts) post(kbase, metal, x, 124 - y, 21.3, 2.65, 1.4)
    piece(kbase, plug, black, [m.port, 132.55, 21.045])
    const cable = new T.CatmullRomCurve3([
      V(m.port, 139, 21.045),
      V(m.port, 163, 21.045),
      V(m.port, 181, 17),
      V(m.port, 204, 11),
    ])
    piece(kbase, new T.TubeGeometry(cable, 26, 1.62, 14, false), dark)
    for (const k of m.switches) {
      const at = seg(kbase, k.seat)
      at.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(V(...k.u), V(...k.v), V(...k.axis)))
      piece(at, geo(kbd.body, 200), black)
      const mat = k.sw === 38 || k.sw === 41 ? salmon : k.r === 3 || k.r === 1 ? mint : paper
      piece(at, geo(kbd.cap, 200), mat, [0, 0, 5.7])
      legend(at, k.code)
    }
    const clamp = seg(scene)
    const bar = part(clamp, 'anchor', dark, -5.5)
    for (const dx of [-24, 24]) {
      post(clamp, metal, dx, 0, 7.1, 5, 1)
      post(clamp, champagne, dx, 0, 8.975, 4.8, 2.75)
      const recess = piece(
        clamp,
        new T.CylinderGeometry(1.73, 1.73, 0.11, 6).rotateX(Math.PI / 2),
        dark,
        [dx, 0, 10.36],
      )
    }
    hands[h] = { axis, foot, tray, stands, saddle, locks, clamp, bar }
  }
  create('L')
  create('R')
  let view = '',
    zoom = 1,
    active = 'L',
    current,
    focus = 'both'
  function draw() {
    engine.render(scene, cam)
  }
  function bounds() {
    const w = canvas.clientWidth || 620,
      h = canvas.clientHeight || 400
    engine.setSize(w, h, false)
    const span = focus === 'both' ? Math.max(704, (390 * w) / h) : Math.max(300, (276 * w) / h)
    cam.left = -span / 2
    cam.right = span / 2
    cam.top = (span * h) / w / 2
    cam.bottom = -cam.top
    cam.zoom = zoom
    cam.updateProjectionMatrix()
    draw()
  }
  function point() {
    const cx = focus === 'both' ? 0 : (active === 'L' ? -1 : 1) * current[active][0]
    const target = V(cx, focus === 'both' ? -30 : -22, 17)
    const delta = {
      typing: [80, -490, 735],
      top: [0, -2, 840],
      lock: [0, -3, 905],
      palm: [-30, 245, -750],
      low: [74, -705, 195],
    }[view]
    cam.position.copy(target).add(V(...delta))
    cam.up.set(0, 0, 1)
    orbit.target.copy(target)
    cam.lookAt(target)
    orbit.update()
    bounds()
  }
  function update(pair, h, next, reset = false) {
    current = pair
    const jump = reset || next !== view || (h !== active && focus !== 'both')
    view = next
    active = h
    deck.visible = view !== 'palm'
    for (const o of straps) o.visible = deck.visible
    for (const side of ['L', 'R']) {
      const a = hands[side],
        v = pair[side]
      const [c, yaw, tent, reach, lateral] = v
      const s = side === 'L' ? 1 : -1,
        b = tent * phi
      a.axis.position.set(-s * c, 0, 3)
      a.axis.rotation.z = -s * yaw * phi
      a.foot.position.set(-79 * Math.cos(b), -65, 0)
      a.tray.position.set(0, 0, 8.4 + (s < 0 ? 158 * Math.sin(b) : 0))
      a.tray.rotation.y = -s * b
      a.tray.visible = view !== 'lock'
      a.stands.forEach((o, i) => (o.visible = i === tent / 5 && view !== 'palm'))
      a.saddle.position.set(60 + lateral, -reach, 10.5)
      for (const o of a.locks) o.position.y = -reach
      a.clamp.position.set(-s * (c + 24), 0, 0)
      a.clamp.visible = view !== 'palm'
      a.saddle.material = side === h ? warm : salmon
    }
    if (jump) {
      zoom = 1
      point()
    } else if (focus === 'both') draw()
    else point()
  }
  function command(mode) {
    if (mode === 'reset') {
      focus = 'both'
      zoom = 1
      point()
      return
    }
    if (mode === 'solo') {
      focus = focus === 'both' ? 'single' : 'both'
      zoom = 1
      point()
      return
    }
    zoom = Math.min(3.4, Math.max(0.72, zoom * (mode === 'plus' ? 1.19 : 1 / 1.19)))
    bounds()
  }
  orbit.addEventListener('change', draw)
  new ResizeObserver(bounds).observe(canvas)
  return { update, command }
}
