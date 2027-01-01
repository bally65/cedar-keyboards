import * as T from 'three'
window.GlideScene = function (canvas, db, preview) {
  const context = canvas.getContext('webgl2', {
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  })
  if (!context) return null
  const renderer = new T.WebGLRenderer({
    canvas,
    context,
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  })
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2))
  const scene = new T.Scene(),
    cam = new T.OrthographicCamera(-50, 50, 47, -47, 0.1, 1200)
  const V = (...v) => new T.Vector3(...v)
  const rad = Math.PI / 180
  cam.up.set(0, 0, 1)
  const mat = (color, roughness = 0.42, metalness = 0.03) =>
    new T.MeshStandardMaterial({ color, roughness, metalness, side: T.DoubleSide })
  const hemi = new T.HemisphereLight(0xf4fcff, 0xd9e3e6, 1.45)
  const key = new T.DirectionalLight(0xfffaf2, 2.25),
    edge = new T.DirectionalLight(0xbadaed, 2.0)
  key.position.set(-300, -240, 500)
  edge.position.set(120, 225, 135)
  scene.add(hemi, key, edge)
  let W = 0,
    H = 0,
    viewer
  const cache = new Map()
  const decode = (s, Type) => new Type(Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer)
  function geo(name) {
    if (cache.has(name)) return cache.get(name)
    const [v, i, q] = db.meshes[name],
      g = new T.BufferGeometry()
    g.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(decode(v, Int16Array), (p) => p / q),
        3,
      ),
    )
    g.setIndex(new T.BufferAttribute(decode(i, Uint16Array), 1))
    g.computeVertexNormals()
    cache.set(name, g)
    return g
  }
  const node = (to) => {
    const x = new T.Group()
    to.add(x)
    return x
  }
  const mesh = (p, g, c, x = 0, y = 0, z = 0) => {
    let obj = new T.Mesh(typeof g === 'string' ? geo(g) : g, c)
    obj.position.set(x, y, z)
    p.add(obj)
    return obj
  }
  const housingMat = mat(0x225367),
    cover = mat(0x071421, 0.38),
    board = mat(0x196359),
    bronze = mat(0xda8a4c, 0.34, 0.28),
    pearl = mat(0xdbe5e3)
  const body = node(scene)
  const shell = mesh(body, 'r_18', housingMat)
  const cpu = mesh(body, 'cpu', mat(0x243339))
  const slope = node(scene),
    source = node(slope)
  const lens = mesh(source, 'lens', cover)
  const oled = mesh(source, 'display', board)
  const pads = mesh(source, 'pillars', pearl)
  const copper = node(source)
  for (let i = 0; i < 6; i++) mesh(copper, 'electrode', bronze, i * db.pitch)
  const texture = new T.CanvasTexture(preview)
  texture.colorSpace = T.SRGBColorSpace
  texture.generateMipmaps = false
  texture.magFilter = T.NearestFilter
  texture.minFilter = T.LinearFilter
  const windowMat = new T.MeshBasicMaterial({ map: texture, transparent: true, depthWrite: false })
  const windowLED = mesh(
    source,
    new T.PlaneGeometry(21.744, 10.864),
    windowMat,
    db.center,
    -db.oled,
    0.047,
  )
  const guide = mesh(
    source,
    new T.PlaneGeometry(29.48, db.pad_h),
    new T.MeshBasicMaterial({ color: 0xe3a266, transparent: true, opacity: 0.55, depthWrite: false }),
    db.center,
    -db.pad_depth,
    0.085,
  )
  const ray = new T.Raycaster(),
    plane = new T.Plane(),
    normal = V(0, 0, 1)
  function project(x, y, z) {
    const q = source.localToWorld(V(x, y, z)).project(cam)
    return [((1 + q.x) * W) / 2, ((1 - q.y) * H) / 2]
  }
  function render(s) {
    const split = s.view === 'inside',
      face = s.view === 'front',
      a = s.degree * rad
    const r = canvas.getBoundingClientRect()
    if (r.width < 1 || r.height < 1) return
    if (W !== r.width || H !== r.height) {
      W = r.width
      H = r.height
      renderer.setSize(W, H, false)
    }
    const sign = s.side === 'L' ? -1 : 1
    body.scale.x = sign
    body.position.x = -sign * db.center
    shell.geometry = geo('r_' + s.degree)
    slope.position.set(0, -db.front, db.lip)
    slope.rotation.x = a
    source.position.set(-db.center, db.run, 0)
    lens.position.z = split ? 18 : 0
    cover.color.set(s.finish === 'mist' ? 0x21485b : 0x071420)
    cover.transparent = split
    cover.opacity = split ? 0.42 : 1
    cover.depthWrite = !split
    copper.position.z = split ? 13 : 0
    oled.position.z = split ? 8.25 : 0
    pads.position.z = split ? 8.25 : 0
    windowLED.position.z = split ? 6.43 : 0.047
    guide.visible = s.assist && !split
    let dim = split ? 94 : face ? 63 : 67
    const v =
      s.view === 'side'
        ? V(sign * 155, -140, 89)
        : split
          ? V(sign * 110, -205, 186)
          : V(0, -220 * Math.sin(a), 220 * Math.cos(a))
    let aim = slope.localToWorld(V(0, db.run / 2, 0))
    if (split) aim.z += 2.5
    if (!split && !face) aim.z -= 4.65
    cam.position.copy(aim).add(v)
    cam.lookAt(aim)
    const h = Math.max(dim, ((face ? 50 : split ? 83 : 85) * H) / W)
    cam.left = (-h * W) / (2 * H)
    cam.right = -cam.left
    cam.top = h / 2
    cam.bottom = -cam.top
    cam.updateProjectionMatrix()
    scene.updateMatrixWorld(true)
    cam.updateMatrixWorld()
    normal.set(0, -Math.sin(a), Math.cos(a))
    plane.setFromNormalAndCoplanarPoint(normal, slope.position)
    texture.needsUpdate = true
    renderer.render(scene, cam)
    viewer = s
    const mid = project(db.center, -db.pad_depth, 0)
    return mid
  }
  function coord(px, py) {
    if (!viewer || viewer.view === 'inside') return null
    ray.setFromCamera({ x: (px / W) * 2 - 1, y: 1 - (2 * py) / H }, cam)
    const pos = ray.ray.intersectPlane(plane, V())
    if (!pos) return null
    const p = source.worldToLocal(pos)
    return { x: p.x - db.center, d: -p.y }
  }
  return { render, coord }
}
