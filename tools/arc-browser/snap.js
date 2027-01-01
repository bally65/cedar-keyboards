/* Grove42 Snap mechanical demonstration, all rigid transforms are in millimeters.
 * The preview omits solder fillets, connector contacts, wire routing and spring deflection. */
import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
window.SnapScene = function (canvas, data, choose) {
  const context = canvas.getContext('webgl2', {
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  })
  if (!context) return null
  const renderer = new T.WebGLRenderer({ canvas, context, alpha: true, antialias: true })
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-100, 100, 100, -100, 0.2, 1400)
  const V = (...a) => new T.Vector3(...a)
  const Z = V(0, 0, 1)
  camera.up.copy(Z)
  const keyLight = new T.DirectionalLight(0xfff8e6, 1.85)
  keyLight.position.set(-142, -170, 325)
  keyLight.target.position.set(65, 40, 2)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(2048, 2048)
  Object.assign(keyLight.shadow.camera, {
    left: -185,
    right: 185,
    top: 185,
    bottom: -185,
    near: 2,
    far: 680,
  })
  keyLight.shadow.bias = -0.00025
  keyLight.shadow.normalBias = 0.12
  const fill = new T.DirectionalLight(0xf0f8ff, 1.17)
  fill.position.set(125, 175, 160)
  const rear = new T.DirectionalLight(0xfffcf0, 1.48)
  rear.position.set(55, -90, -240)
  scene.add(keyLight, keyLight.target, fill, rear, new T.HemisphereLight(0xffffff, 0xb3d8ef, 1.5))
  const mat = (c, r = 0.48, m = 0) =>
    new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m, side: T.DoubleSide })
  const capPaint = mat(0xffedcd),
    navy = mat(0x164459),
    deep = mat(0x122c3c),
    slate = mat(0x355a70),
    pale = mat(0xbbdacd),
    foam = mat(0x78a39e),
    black = mat(0x222e37),
    glass = mat(0x4b626c),
    orange = mat(0xfd8740),
    gold = mat(0xfeb44a, 0.3, 0.65),
    brass = mat(0xdb9125),
    silver = mat(0xccd9dc, 0.34, 0.65),
    green = mat(0x31735d),
    socket = mat(0x27282c)
  function bytes(s, T) {
    const raw = atob(s),
      v = new Uint8Array(raw.length)
    for (let i = 0; i < raw.length; i++) v[i] = raw.charCodeAt(i)
    return new T(v.buffer)
  }
  function geometry(raw, a) {
    const g = new T.BufferGeometry()
    const values = Float32Array.from(bytes(raw[0], Int16Array), (v) => v / 200)
    if (a) {
      const branch = bytes(raw[2], Uint8Array)
      for (let n = 0; n < branch.length; n++) {
        const i = n * 3,
          q = FlexMath.deform(a.folds, values[i], values[i + 1], values[i + 2], branch[n], 1)
        values[i] = q[0]
        values[i + 1] = q[1]
        values[i + 2] = q[2] + data.z0
      }
    }
    g.setAttribute('position', new T.BufferAttribute(values, 3))
    g.setIndex(new T.BufferAttribute(bytes(raw[1], Uint16Array), 1))
    g.computeVertexNormals()
    return g
  }
  function group(parent, pos = [0, 0, 0]) {
    const obj = new T.Group()
    obj.position.fromArray(pos)
    parent.add(obj)
    return obj
  }
  function mesh(parent, geom, color, pos = [0, 0, 0]) {
    const obj = new T.Mesh(geom, color)
    obj.position.fromArray(pos)
    parent.add(obj)
    obj.castShadow = true
    obj.receiveShadow = true
    return obj
  }
  const cache = new Map()
  function box(parent, dims, pos, color, edge = 0.08) {
    const key = dims.join(',') + '-' + edge
    if (!cache.has(key)) cache.set(key, new RoundedBoxGeometry(...dims, 1, edge))
    return mesh(parent, cache.get(key), color, pos)
  }
  const cylinder = new T.CylinderGeometry(1, 1, 1, 24).rotateX(Math.PI / 2)
  function pin(parent, x, y, z, r, h, color) {
    let obj = mesh(parent, cylinder, color, [x, y, z])
    obj.scale.set(r, r, h)
    return obj
  }
  function orient(obj, k) {
    obj.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(V(...k.u), V(...k.v), V(...k.axis)))
  }
  const solids = {}
  for (const name of ['cap', 'body', 'socket', 'shim', 'support']) solids[name] = geometry(data[name])
  const sides = {}
  const base = mesh(
    scene,
    new T.PlaneGeometry(510, 510),
    new T.ShadowMaterial({ opacity: 0.16 }),
    [69, 40, -0.2],
  )
  base.castShadow = false
  function fixed(at) {
    const node = group(at),
      body = mesh(node, solids.socket, socket)
    for (let [x, y, d] of [
      [-6.985, 2.54, -1],
      [5.715, 5.08, 1],
    ]) {
      box(node, [1.8, 1.65, 0.65], [x, y, -6.93], silver)
      box(node, [0.55, 1.35, 1.18], [x - 0.58 * d, y, -7.52], silver)
      box(node, [2.94, 1, 0.22], [x - 2.42 * d, y, -7.985], gold)
    }
    for (let [x, y] of [
      [2.54, 5.08],
      [-3.81, 2.54],
    ])
      for (let sign of [-1, 1]) {
        box(node, [1.3, 0.12, 1.7], [x, y + sign * 0.35, -6.9], gold, 0.02)
      }
    return { node, body }
  }
  function loose(at, paint) {
    const sw = group(at),
      cap = mesh(at, solids.cap, paint, [0, 0, 5.7])
    mesh(sw, solids.body, black)
    box(sw, [5, 4.5, 2.4], [0, 0, 7.05], orange)
    box(sw, [4.0, 1.2, 2.64], [0, 0, 8.88], orange, 0.05)
    box(sw, [1.2, 4.0, 2.64], [0, 0, 8.88], orange, 0.05)
    for (const x of [-5.98, 5.98]) {
      box(sw, [1.66, 8.6, 3.3], [x, 0, 3.33], glass, 0.25)
      for (const y of [-6.42, 6.42]) box(sw, [2.36, 1.34, 2.26], [x * 0.82, y, 2.08], black, 0.16)
    }
    for (let [x, y] of [
      [2.54, 5.08],
      [-3.81, 2.54],
    ])
      box(sw, [1.04, 0.44, 3.35], [x, y, -6.675], gold, 0.025)
    pin(sw, 0, 0, -6.68, 1.82, 3.3, black)
    const pegs = [-5.08, 5.08].map((x) => pin(sw, x, 0, -6.58, 0.75, 3.12, black))
    return { sw, cap, paint, pegs }
  }
  function newHand(h) {
    const a = data[h],
      root = group(scene),
      built = group(root),
      sheet = group(root),
      picks = []
    const defs = []
    mesh(built, geometry(a.tray), deep)
    mesh(built, geometry(a.parts.deck), navy, [0, 0, data.deck_z])
    mesh(built, geometry(a.parts.bed), foam, [0, 0, 9])
    mesh(built, geometry(a.parts.grid), brass, [0, 0, 3])
    mesh(built, solids.shim, pale, [h === 'R' ? 19.6 : 138.4, 103.775, 15.6])
    mesh(sheet, geometry(a.flex, a), brass)
    mesh(sheet, geometry(a.stiff, a), green)
    for (let [x, y] of a.mounts) pin(built, x, 124 - y, 21.34, 2.68, 1.42, silver)
    mesh(built, geometry(a.parts.lid), navy, [0, 0, 20.6])
    {
      const ux = a.port
      box(built, [17.78, 33.02, 1.44], [ux, 106.86, 18.75], black)
      box(built, [9, 7.6, 3.15], [ux, 120.72, 21.04], silver, 0.52)
      box(built, [6.7, 6.7, 1.2], [ux, 108, 20.05], glass).rotation.z = Math.PI / 4
      for (let x of [ux - 7.62, ux + 7.62])
        for (let i = 0; i < 13; i++) box(built, [1, 1, 0.3], [x, 122.1 - i * 2.54, 19.6], gold)
    }
    for (const k of a.switches) {
      const x = group(sheet, k.seat)
      orient(x, k)
      const back = fixed(x)
      box(x, [3.83, 1.6, 1.34], [0, -3.65, -7.275], black)
      box(x, [0.36, 1.38, 0.09], [0.84, -3.65, -7.94], silver)
      const ctr = group(built, k.seat)
      orient(ctr, k)
      const move = loose(ctr, k.r === 1 ? pale : k.r === 3 ? slate : capPaint)
      move.cap.userData.id = back.body.userData.id = k.sw
      picks.push(move.cap, back.body)
      defs.push({ k, back, move })
    }
    return { root, built, sheet, picks, defs }
  }
  const section = group(scene),
    cut = group(section),
    fixedBase = fixed(cut)
  const detail = {}
  for (const [n, m] of Object.entries({ pi: brass, fr4: green, deck: navy, bed: foam }))
    detail[n] = mesh(cut, geometry(data.detail[n]), m)
  const di = box(cut, [3.85, 1.7, 1.35], [0, -3.65, -7.275], black)
  const film = mesh(cut, solids.support, orange)
  const active = loose(cut, orange)
  const ray = new T.Raycaster()
  let current = null,
    state = null,
    yaw = -2.04,
    ang = 0.79,
    mag = 1
  function moveParts(v, selected, s, offset = 0) {
    const q = SnapMath.pose(selected ? s.time : 0)
    v.sw.position.z = offset + q.lift
    v.cap.position.z = offset + 5.7 + q.cap + q.free
    v.cap.material = selected ? orange : v.paint
    v.cap.visible = !q.hide
    if (s.explode && v === active && s.view === 'section') {
      v.cap.visible = true
      v.cap.position.z = offset + 5.7 + q.cap + q.free * 0.7 + q.lift
    }
    for (const p of v.pegs) p.visible = selected ? s.pegs : true
  }
  function refresh(s, reset = false) {
    if (!sides[s.hand]) sides[s.hand] = newHand(s.hand)
    state = s
    current = sides[s.hand]
    for (const obj of Object.values(sides)) obj.root.visible = obj === current && s.view !== 'section'
    current.built.visible = s.view !== 'back'
    section.visible = s.view === 'section'
    for (const { k, back, move } of current.defs) {
      const picked = k.sw === s.key
      back.body.material = picked ? orange : socket
      if (picked) orient(cut, k)
      moveParts(move, picked, s)
    }
    const parts = s.explode && section.visible
    detail.bed.position.z = parts ? -11 : 0
    film.position.z = parts ? -11 : 0
    fixedBase.node.position.z = parts ? -5 : 0
    detail.deck.position.z = parts ? 4.5 : 0
    di.position.z = -7.275
    moveParts(active, true, s, parts ? 4.5 : 0)
    if (reset) preset('reset')
    else draw()
  }
  function draw() {
    if (!state) return
    const bounds = canvas.getBoundingClientRect()
    if (!bounds.width || !bounds.height) return
    const aspect = bounds.width / bounds.height
    const solo = state.view === 'section',
      flip = state.view === 'back'
    const center = solo ? V(0, 0, state.explode ? 12.3 : 6.2) : V(79, flip ? 62 : 41, flip ? 16 : 26)
    const dir = V(Math.cos(yaw) * Math.cos(ang), Math.sin(yaw) * Math.cos(ang), Math.sin(ang))
    camera.position.copy(center).addScaledVector(dir, 340)
    camera.lookAt(center)
    const width = solo ? 60 : flip ? 212 : 237
    const height = solo ? (state.explode ? 83 : 54) : flip ? 141 : 178
    const h = Math.max(height, width / aspect) / mag
    camera.top = h / 2
    camera.bottom = -camera.top
    camera.left = (-h * aspect) / 2
    camera.right = -camera.left
    camera.updateProjectionMatrix()
    base.visible = ang > 0.1 && !flip
    base.position.z = solo ? (state.explode ? -29 : -19) : -0.12
    renderer.render(scene, camera)
    const overlay = document.getElementById('callouts')
    if (!solo || !state.explode || Math.abs(ang) > 0.8 || mag > 1.16) {
      overlay.replaceChildren()
      return
    }
    const en = document.documentElement.lang === 'en'
    const W = bounds.width,
      H = bounds.height,
      narrow = W < 490
    overlay.setAttribute('viewBox', '0 0 ' + W + ' ' + H)
    const pieces = [
      [active.cap.position.z + 3.6, -1, 7.75, '鍵帽', 'Keycap', 1],
      [active.sw.position.z + 1, 1, 7.5, '可換軸體', 'Switch', 1],
      [3, -1, 8, '定位架', 'Deck', 0],
      [-5.7, 1, 7.1, '補強軟板', 'Flex', 0],
      [-12.5, -1, 1.9, '固定軸座', 'Socket', 0],
      [-20.7, 1, 7.4, '成形底托', 'Bed', 0],
    ]
    const labels = []
    const last = { 1: 0, '-1': 0 }
    for (const [z, sign, rad, zh, english, activeColor] of pieces) {
      const p = (zh === '固定軸座' ? V(-0.635, 3.81, z) : V(0, 0, z))
        .applyMatrix4(cut.matrixWorld)
        .project(camera)
      const y = ((1 - p.y) * H) / 2
      const x = ((p.x + 1) * W) / 2 + (sign * rad * H) / h
      const edge = sign < 0 ? Math.max(12, W * 0.105) : W - Math.max(12, W * 0.105)
      const labX = narrow ? (sign < 0 ? 9 : W - 9) : edge
      let labY = Math.max(last[sign] + (narrow ? 17 : 28), Math.min(y, H - (narrow ? 27 : 16)))
      last[sign] = labY
      if (labY > H - 7 || y < 0 || y > H) continue
      const title = en ? english : zh,
        color = activeColor ? '#aa4716' : '#23546a',
        sz = narrow ? 11 : 14
      const edgeX = labX - sign * (5 + title.length * sz * (en ? 0.59 : 1))
      if ((edgeX - x) * sign < 5) continue
      labels.push(
        '<path d="M' +
          x +
          ' ' +
          y +
          'L' +
          edgeX +
          ' ' +
          labY +
          '" fill="none" stroke="' +
          color +
          '" opacity=".6" stroke-width="1"/><circle cx="' +
          x +
          '" cy="' +
          y +
          '" r="2.4" fill="' +
          color +
          '"/><text x="' +
          labX +
          '" y="' +
          (labY + sz * 0.35) +
          '" fill="' +
          color +
          '" text-anchor="' +
          (sign < 0 ? 'start' : 'end') +
          '" font-size="' +
          sz +
          '">' +
          title +
          '</text>',
      )
    }
    overlay.innerHTML = labels.join('')
  }
  function preset(n) {
    if (n === 'closer' || n === 'far')
      mag = Math.max(0.62, Math.min(2.65, mag * (n === 'closer' ? 1.2 : 1 / 1.2)))
    else {
      mag = 1
      if (state.view === 'section') {
        yaw = 1.03
        ang = 0.36
      } else if (state.view === 'back') {
        yaw = 1.17
        ang = -0.96
      } else {
        yaw = -2.14
        ang = 0.82
      }
      if (n === 'side') {
        yaw = -3.06
        ang = state.view === 'back' ? -0.2 : 0.21
      }
      if (n === 'above') {
        yaw = -Math.PI / 2
        ang = state.view === 'back' ? -1.566 : 1.566
      }
    }
    draw()
  }
  let p0 = null
  canvas.addEventListener('pointerdown', (event) => {
    canvas.setPointerCapture(event.pointerId)
    p0 = [event.clientX, event.clientY, yaw, ang]
  })
  canvas.addEventListener('pointermove', (event) => {
    if (!p0) return
    yaw = p0[2] - (event.clientX - p0[0]) * 0.011
    ang = Math.max(-1.569, Math.min(1.569, p0[3] + (event.clientY - p0[1]) * 0.01))
    draw()
  })
  canvas.addEventListener('pointerup', (event) => {
    if (!p0) return
    const delta = Math.hypot(event.clientX - p0[0], event.clientY - p0[1])
    p0 = null
    if (delta > 5 || !current || state.view === 'section') return
    const b = canvas.getBoundingClientRect()
    ray.setFromCamera(
      {
        x: ((event.clientX - b.left) / b.width) * 2 - 1,
        y: 1 - ((event.clientY - b.top) / b.height) * 2,
      },
      camera,
    )
    const hits = current.defs
      .map((q) => (state.view === 'back' ? q.back.body : q.move.cap))
      .filter((o) => o.visible)
    const item = ray.intersectObjects(hits, false)[0]
    if (item) choose(item.object.userData.id)
  })
  canvas.addEventListener('pointercancel', () => (p0 = null))
  function resize() {
    renderer.setSize(Math.max(1, canvas.clientWidth), Math.max(1, canvas.clientHeight), false)
    draw()
  }
  const observer = new ResizeObserver(resize)
  observer.observe(canvas)
  resize()
  return { refresh, preset }
}
