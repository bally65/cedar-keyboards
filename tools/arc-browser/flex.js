/* Form the actual laser-cut pattern by bending each constant-length web between tangents. */
import * as T from 'three'
window.FlexRenderer = function (canvas, data, select) {
  const context = canvas.getContext('webgl2', {
    alpha: true,
    antialias: true,
    preserveDrawingBuffer: true,
  })
  if (!context) return null
  const renderer = new T.WebGLRenderer({ canvas, context, alpha: true, antialias: true })
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-120, 120, 120, -120, 0.2, 1400)
  camera.up.set(0, 0, 1)
  const V = (...a) => new T.Vector3(...a),
    D = (p) => (p * Math.PI) / 180
  const sun = new T.DirectionalLight(0xfffaeb, 2.03)
  sun.position.set(-88, -128, 350)
  sun.target.position.set(77, 48, 9)
  sun.castShadow = true
  sun.shadow.mapSize.set(1536, 1536)
  Object.assign(sun.shadow.camera, { left: -168, right: 168, top: 163, bottom: -163, near: 3, far: 680 })
  sun.shadow.bias = -0.00025
  sun.shadow.normalBias = 0.12
  const rear = new T.DirectionalLight(0xfff6e9, 1.77)
  rear.position.set(19, 46, -225)
  scene.add(sun, sun.target, rear, new T.HemisphereLight(0xffffff, 0xf0f7ff, 1.58))
  const paint = (c, r = 0.63, m = 0) =>
    new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m, side: T.DoubleSide })
  const matt = (hex) => new T.MeshBasicMaterial({ color: hex, side: T.DoubleSide })
  const cream = paint(0xffefd7),
    sage = paint(0xb8d6bc),
    forest = paint(0x28594e),
    dark = paint(0x172922),
    brass = paint(0xf6b444, 0.37, 0.32),
    gray = paint(0x96aaa3, 0.48, 0.23),
    amber = paint(0xee9f26, 0.42, 0.17),
    mint = paint(0x508b70),
    orange = paint(0xff8b36),
    chip = paint(0x283029)
  const unitBox = new T.BoxGeometry(1, 1, 1),
    dot = new T.CircleGeometry(6.8, 24)
  const states = {},
    ray = new T.Raycaster()
  function object(parent, geom, mat, pos = [0, 0, 0]) {
    let o = new T.Mesh(geom, mat)
    o.position.fromArray(pos)
    o.castShadow = true
    o.receiveShadow = true
    parent.add(o)
    return o
  }
  const box = (parent, dims, mat, pos) => {
    const cube = object(parent, unitBox, mat, pos)
    cube.scale.fromArray(dims)
    return cube
  }
  function group(parent, where = [0, 0, 0]) {
    const g = new T.Group()
    parent.add(g)
    g.position.fromArray(where)
    return g
  }
  const floor = object(
    scene,
    new T.PlaneGeometry(520, 520),
    new T.ShadowMaterial({ opacity: 0.155 }),
    [79, 40, -0.1],
  )
  floor.castShadow = false
  function unpack(blob, Type) {
    const buf = atob(blob),
      a = new Uint8Array(buf.length)
    for (let i = 0; i < buf.length; i++) a[i] = buf.charCodeAt(i)
    return new Type(a.buffer)
  }
  function geometry(pkg) {
    const g = new T.BufferGeometry()
    const vertices = Float32Array.from(unpack(pkg[0], Int16Array), (v) => v / 200)
    g.setAttribute('position', new T.BufferAttribute(vertices, 3))
    g.setIndex(new T.BufferAttribute(unpack(pkg[1], Uint16Array), 1))
    g.computeVertexNormals()
    return g
  }
  const capShape = geometry(data.cap),
    spacerShape = geometry(data.shim)
  function bendSkin(parent, pkg, material, a) {
    const g = geometry(pkg)
    const mesh = object(parent, g, material),
      pos = g.attributes.position
    const initial = pos.array.slice(),
      ids = unpack(pkg[2], Uint8Array)
    return (fraction) => {
      for (let j = 0; j < ids.length; j++) {
        let i = 3 * j
        const p = FlexMath.deform(a.folds, initial[i], initial[i + 1], initial[i + 2], ids[j], fraction)
        pos.setXYZ(j, p[0], p[1], p[2] + data.z0)
      }
      pos.needsUpdate = true
      g.computeVertexNormals()
      g.computeBoundingSphere()
      return mesh
    }
  }
  function make(hand) {
    const a = data[hand],
      all = group(scene),
      board = group(all)
    const skins = [bendSkin(board, a.flex, amber, a), bendSkin(board, a.stiff, mint, a)]
    const body = group(all)
    const lower = object(body, geometry(a.parts.lower), paint(0x699784))
    const upper = object(body, geometry(a.parts.upper), forest)
    const spacer = object(body, spacerShape, sage, [hand === 'R' ? 19.6 : 138.4, 103.775, 15.6])
    const base = object(all, geometry(a.tray), forest)
    const built = group(all)
    const contact = group(all)
    box(built, [3.5, 25.4, 11.8], dark, [a.port, 106.57, 21.5])
    for (let i = 0; i < 10; i++) box(built, [0.72, 0.72, 1.4], brass, [a.port, 118 - i * 2.54, 27.7])
    if (hand === 'R') {
      box(built, [17.78, 33.02, 1.4], dark, [23.8, 106.86, 18.75])
      box(built, [8.96, 7.6, 3.1], gray, [23.8, 120.72, 21.0])
      box(built, [6.7, 6.7, 1.2], chip, [23.8, 108, 20.05]).rotation.z = Math.PI / 4
      for (let x of [16.18, 31.42])
        for (let i = 0; i < 13; i++) box(built, [1, 1, 0.3], brass, [x, 122.1 - i * 2.54, 19.6])
    }
    const markers = [],
      hits = []
    const invisible = new T.MeshBasicMaterial({
      colorWrite: false,
      depthWrite: false,
      side: T.DoubleSide,
    })
    const haloShape = new T.RingGeometry(6.55, 7.12, 56)
    const shell = paint(0x25352e)
    for (const k of a.switches) {
      const layer = group(built, k.seat)
      layer.quaternion.setFromRotationMatrix(
        new T.Matrix4().makeBasis(V(...k.u), V(...k.v), V(...k.axis)),
      )
      box(layer, [13.65, 13.65, 5], shell, [0, 0, -2.5])
      box(layer, [15.55, 15.55, 1.25], dark, [0, 0, 0.625])
      box(layer, [12.3, 12.3, 5.6], dark, [0, 0, 3.6])
      let shade = k.r === 3 ? sage : k.r === 1 ? paint(0xc9dcc4) : cream
      const cap = object(layer, capShape, shade, [0, 0, 5.7])
      const patch = group(board),
        halo = object(patch, haloShape, matt(0xff5823), [0, 0, 1.38])
      halo.castShadow = false
      const backHalo = object(patch, haloShape, halo.material, [0, 0, -0.23])
      backHalo.castShadow = false
      box(patch, [3.85, 1.65, 1.34], chip, [0, -3.65, -0.73])
      box(patch, [0.32, 1.4, 0.05], cream, [0.84, -3.65, -1.41])
      const hit = object(contact, dot, invisible)
      hit.userData.key = k.sw
      hit.castShadow = hit.receiveShadow = false
      hits.push(hit)
      markers.push({ k, patch, halo, backHalo, cap, shade, hit })
    }
    const tubes = new T.CylinderGeometry(1, 1, 1, 8),
      axis = V(0, 1, 0)
    const routes = group(board),
      strips = [],
      colors = [matt(0x91400c), matt(0xe8b354), matt(0x00f4ff), matt(0xe955ff), matt(0xff2700)]
    const pads = new T.InstancedMesh(
      new T.RingGeometry(0.75, 1.12, 24),
      matt(0xffcf67),
      a.pads.length * 2,
    )
    routes.add(pads)
    for (const [net, face, pts] of a.traces) {
      let line = new T.InstancedMesh(tubes, colors[0], (pts.length - 1) * 2)
      line.frustumCulled = false
      routes.add(line)
      strips.push({ net, face, pts, line })
    }
    const node = new T.Object3D()
    function xyzn(q, z, frac) {
      const p = FlexMath.deform(a.folds, q[0], q[1], z, q[2], frac)
      return V(p[0], p[1], p[2] + data.z0)
    }
    function posed(q, z, frac) {
      const p = xyzn(q, z, frac),
        normal = xyzn(q, z + 1, frac)
          .sub(p)
          .normalize()
      node.position.copy(p)
      node.quaternion.setFromUnitVectors(V(0, 0, 1), normal)
      node.scale.set(1, 1, 1)
      return node
    }
    function linework(frac, k) {
      const { col, row, own } = FlexMath.pins(k)
      for (const { line, net, face, pts } of strips) {
        const c = net === col ? 2 : net === row ? 3 : net === own ? 4 : face === 'F' ? 1 : 0
        const active = c >= 2
        line.material = colors[c]
        const rad = active ? 0.285 : 0.106
        let count = 0
        for (const delta of [1.42, -0.215]) {
          const surface = delta + (delta > 0 ? 1 : -1) * (active ? 0.36 : 0)
          let prev = xyzn(pts[0], surface, frac)
          for (let i = 1; i < pts.length; i++) {
            const end = xyzn(pts[i], surface, frac)
            const v = end.clone().sub(prev)
            const length = v.length()
            if (length > 0.0001) {
              node.position.copy(prev).lerp(end, 0.5)
              node.scale.set(rad, length + rad * 0.4, rad)
              node.quaternion.setFromUnitVectors(axis, v.normalize())
              node.updateMatrix()
              line.setMatrixAt(count++, node.matrix)
            }
            prev = end
          }
        }
        line.count = count
        line.instanceMatrix.needsUpdate = true
      }
      let count = 0
      for (const p of a.pads)
        if (p[7]) {
          for (const z of [1.5, -0.31]) {
            posed(p.slice(3, 6), z, frac)
            const scale = p[7] / 1.5
            node.scale.set(scale, scale, 1)
            node.updateMatrix()
            pads.setMatrixAt(count++, node.matrix)
          }
        }
      pads.count = count
      pads.instanceMatrix.needsUpdate = true
      pads.frustumCulled = false
    }
    let last = -1
    function update(state) {
      const frac = state.fold / 100
      const parts = state.mode === 'parts',
        assembled = state.mode === 'keys'
      if (frac !== last) {
        for (const mold of skins) mold(frac)
        last = frac
      }
      body.visible = parts || assembled
      base.visible = built.visible = assembled
      lower.position.z = 9 - (parts ? 33 : 0)
      upper.position.z = 17.6 + (parts ? 40 : 0)
      spacer.position.z = 15.6 + (parts ? 20 : 0)
      routes.visible = state.trace && !assembled
      if (routes.visible)
        linework(
          frac,
          a.switches.find((k) => k.sw === state.key),
        )
      for (const { k, patch, halo, backHalo, cap, shade, hit } of markers) {
        posed(k.flat, 0, frac)
        patch.position.copy(node.position)
        patch.quaternion.copy(node.quaternion)
        patch.rotateZ(-D(k.angle))
        const active = k.sw === state.key
        halo.visible = backHalo.visible = active
        cap.material = active ? orange : shade
        hit.position.copy(assembled ? V(...k.contact) : patch.position)
        hit.quaternion.copy(patch.quaternion)
      }
    }
    return { all, update, hits }
  }
  let selected = null,
    mode = 'fold',
    azimuth = -2.02,
    pitch = 0.78,
    zoom = 1
  function draw() {
    if (!selected) return
    const box = canvas.getBoundingClientRect()
    if (!box.width || !box.height) return
    const ratio = box.width / box.height
    const center = V(79, mode === 'keys' ? 40 : 62, mode === 'parts' ? 21 : 17)
    const cp = Math.cos(pitch)
    const dir = V(Math.cos(azimuth) * cp, Math.sin(azimuth) * cp, Math.sin(pitch))
    camera.position.copy(center).addScaledVector(dir, 475)
    camera.lookAt(center)
    const dia = mode === 'parts' ? 245 : mode === 'keys' ? 256 : 217
    const required =
      mode === 'keys'
        ? 196
        : mode === 'parts'
          ? 189
          : mode === 'flat'
            ? 138
            : 122 + 35 * Math.max(0, (Math.abs(Math.sin(pitch)) - 0.71) / 0.29)
    const area = Math.max(dia / ratio, required) / zoom
    camera.top = area / 2
    camera.bottom = -camera.top
    camera.left = (-area * ratio) / 2
    camera.right = -camera.left
    camera.updateProjectionMatrix()
    floor.visible = pitch > 0
    floor.position.z = mode === 'parts' ? -24.2 : mode === 'keys' ? -0.1 : 11.5
    renderer.render(scene, camera)
  }
  function resize() {
    renderer.setSize(Math.max(1, canvas.clientWidth), Math.max(1, canvas.clientHeight), false)
    draw()
  }
  function preset(what) {
    if (what === 'near' || what === 'far')
      zoom = Math.max(0.63, Math.min(2.9, zoom * (what === 'near' ? 1.22 : 1 / 1.22)))
    else {
      zoom = 1
      azimuth = -2.02
      pitch = 0.78
      if (what === 'back') {
        pitch = -1.1
        azimuth = -1.91
      }
      if (what === 'edge') {
        pitch = 0.18
        azimuth = -3.04
      }
      if (what === 'flat') {
        pitch = 1.568
        azimuth = -Math.PI / 2
      }
      if (what === 'parts') {
        pitch = 0.42
        azimuth = -2.08
      }
      if (what === 'keys') {
        pitch = 0.9
        azimuth = -1.9
      }
    }
    draw()
  }
  let start = null
  canvas.addEventListener('pointerdown', (e) => {
    canvas.setPointerCapture(e.pointerId)
    start = [e.clientX, e.clientY, azimuth, pitch]
  })
  canvas.addEventListener('pointermove', (e) => {
    if (!start) return
    azimuth = start[2] - (e.clientX - start[0]) * 0.011
    pitch = Math.max(-1.569, Math.min(1.569, start[3] + (e.clientY - start[1]) * 0.01))
    draw()
  })
  canvas.addEventListener('pointerup', (e) => {
    if (!start) return
    let delta = Math.hypot(e.clientX - start[0], e.clientY - start[1])
    start = null
    if (delta > 5) return
    const rect = canvas.getBoundingClientRect()
    ray.setFromCamera(
      {
        x: ((e.clientX - rect.left) / rect.width) * 2 - 1,
        y: 1 - ((e.clientY - rect.top) / rect.height) * 2,
      },
      camera,
    )
    const hit = ray.intersectObjects(selected.hits, false)[0]
    if (hit) select(hit.object.userData.key)
  })
  canvas.addEventListener('pointercancel', () => (start = null))
  const observer = new ResizeObserver(resize)
  observer.observe(canvas)
  resize()
  function refresh(state, reset = false) {
    if (!states[state.hand]) states[state.hand] = make(state.hand)
    selected = states[state.hand]
    mode = state.mode
    for (const s of Object.values(states)) s.all.visible = s === selected
    selected.update(state)
    if (reset) preset(mode)
    else draw()
  }
  return { refresh, preset }
}
