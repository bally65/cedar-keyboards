/* Three.js under the MIT license, see three-LICENSE.txt in this directory. */
import * as T from 'three'
window.ArcScene = function (el, asset, onPick) {
  const gl = el.getContext('webgl2', { antialias: true, alpha: true, preserveDrawingBuffer: true })
  if (!gl) return null
  const renderer = new T.WebGLRenderer({ canvas: el, context: gl, alpha: true, antialias: true })
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-125, 125, 125, -125, 0.5, 1500)
  camera.up.set(0, 0, 1)
  const light = new T.DirectionalLight(0xfff9ef, 2.05)
  light.position.set(-135, -186, 322)
  light.target.position.set(74, 46, 0)
  Object.assign(light.shadow.camera, {
    left: -147,
    right: 147,
    top: 155,
    bottom: -145,
    near: 8,
    far: 680,
  })
  light.shadow.mapSize.set(1536, 1536)
  light.castShadow = true
  light.shadow.bias = -0.0004
  light.shadow.normalBias = 0.15
  const fill = new T.DirectionalLight(0xe3f4ff, 1.25)
  fill.position.set(170, 65, 169)
  const hemi = new T.HemisphereLight(0xfffef6, 0xdde6e1, 1.42)
  hemi.position.set(0, 0, 1)
  scene.add(light, light.target, hemi, fill)
  const material = (color, rough = 0.68) =>
    new T.MeshStandardMaterial({ color, roughness: rough, metalness: 0.03 })
  const pine = material(0x245343),
    foot = material(0x193b35),
    socket = material(0x22302d),
    dark = material(0x173b33),
    ink = material(0x101e22)
  const ivory = material(0xf1ede1),
    sage = material(0xb6d1bf),
    orange = material(0xff975c),
    active = material(0xffbd80),
    press = material(0xe86a31)
  const brass = material(0xc5ac72, 0.37),
    steel = material(0xabaeaa, 0.45)
  const base = new T.Group()
  scene.add(base)
  const cube = new T.BoxGeometry(1, 1, 1)
  function obj(parent, geometry, paint, loc, rot) {
    const item = new T.Mesh(geometry, paint)
    parent.add(item)
    if (loc) item.position.set(...loc)
    if (rot) item.rotation.set(...rot)
    item.castShadow = true
    item.receiveShadow = true
    return item
  }
  function box(parent, dims, paint, x, y, z) {
    const item = obj(parent, cube, paint, [x, y, z])
    item.scale.set(...dims)
    return item
  }
  function array(str, Type) {
    const bin = atob(str),
      d = new Uint8Array(bin.length)
    for (let j = 0; j < bin.length; j++) d[j] = bin.charCodeAt(j)
    return new Type(d.buffer)
  }
  function geometry(blob) {
    const v = array(blob[0], Int16Array),
      f = array(blob[1], Uint16Array)
    const g = new T.BufferGeometry()
    g.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(v, (e) => e / 100),
        3,
      ),
    )
    g.setIndex(new T.BufferAttribute(f, 1))
    g.computeVertexNormals()
    return g
  }
  const cap = geometry(asset.cap)
  const floor = obj(
    scene,
    new T.PlaneGeometry(500, 500),
    new T.ShadowMaterial({ opacity: 0.14 }),
    [79, 38, -0.1],
  )
  floor.castShadow = false
  let side = null,
    az = -0.83,
    elv = 0.52,
    zoom = 1,
    targets = [],
    group = [],
    spec = null
  const keyboard = {}
  function legend(name) {
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = 192
    const c = canvas.getContext('2d')
    name =
      {
        SHIFT: 'Shift',
        CTRL: 'Ctrl',
        TAB: 'Tab',
        ENTER: 'Enter',
        FN1: 'Fn 1',
        FN2: 'Fn 2',
        ESC: 'Esc',
        BSP: 'Back',
        ALT: 'Alt',
        SPACE: 'Space',
        GUI: 'Meta',
        SEMI: ';',
        QUOTE: "'",
        SLASH: '/',
        DOT: '.',
        COMMA: ',',
      }[name] || name
    c.textAlign = 'center'
    c.textBaseline = 'middle'
    c.font = 'bold ' + Math.min(79, 218 / name.length) + 'px Arial, sans-serif'
    c.fillStyle = '#132e29'
    c.fillText(name, 96, 98)
    const tex = new T.CanvasTexture(canvas)
    tex.colorSpace = T.SRGBColorSpace
    const label = new T.PlaneGeometry(11.6, 11.6, 12, 12)
    const pos = label.attributes.position
    for (let n = 0; n < pos.count; n++)
      pos.setZ(n, 12.87 + 36 - Math.sqrt(36 * 36 - pos.getX(n) ** 2 - pos.getY(n) ** 2))
    const mesh = new T.Mesh(
      label,
      new T.MeshBasicMaterial({
        map: tex,
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -2,
      }),
    )
    return mesh
  }
  function create(which) {
    const hand = new T.Group()
    base.add(hand)
    const p = asset.body[which],
      list = []
    obj(hand, geometry(p.tray), pine)
    const line = new T.Shape(p.perimeter.map(([x, y]) => new T.Vector2(x, y)))
    const thickness = new T.ExtrudeGeometry(line, { depth: 2.9, bevelEnabled: false })
    obj(hand, thickness, foot, [0, 0, 13.6])
    const screw = new T.CylinderGeometry(2.6, 2.6, 1.1, 24).rotateX(Math.PI / 2)
    for (const [x, y] of p.screws) {
      obj(hand, screw, steel, [x, 124 - y, 17.1])
      box(hand, [2.4, 0.6, 0.04], ink, x, 124 - y, 17.69)
    }
    if (which === 'R') {
      box(hand, [17.8, 33.0, 1.4], ink, 28, 106.86, 17.4)
      box(hand, [9, 7.4, 3.1], steel, 28, 121, 19.56)
      const ic = box(hand, [6.4, 6.4, 1.3], socket, 28, 106.9, 18.7)
      ic.rotation.z = 0.76
      for (const x of [20.38, 35.62])
        for (let j = 0; j < 13; j++) box(hand, [1.38, 1.38, 0.29], brass, x, 122.1 - 2.54 * j, 18.28)
    }
    box(hand, [4, 26, 8], socket, p.link, 106.57, 20.6)
    for (const spec of asset.keys.filter((k) => k.side === which)) {
      const pose = new T.Group()
      hand.add(pose)
      const rocker = new T.Group()
      pose.add(rocker)
      box(pose, [15.55, 15.55, 1.0], socket, 0, 0, 0.5)
      box(pose, [13.74, 13.74, 3.4], ink, 0, 0, 2.5)
      box(pose, [11.89, 11.89, 2.8], socket, 0, 0, 5.15)
      const top = obj(rocker, cap, ivory, [0, 0, 5.7])
      top.userData.sw = spec.sw
      const mark = legend(spec.code)
      rocker.add(mark)
      const towerGeometry = new T.BufferGeometry()
      const idx = [0, 1, 2, 2, 3, 0, 4, 6, 5, 6, 4, 7]
      for (let j = 0; j < 4; j++) {
        const k = (j + 1) % 4
        idx.push(j, j + 4, k, k, j + 4, k + 4)
      }
      towerGeometry.setAttribute('position', new T.BufferAttribute(new Float32Array(24), 3))
      towerGeometry.setIndex(idx)
      const tower = obj(hand, towerGeometry, pine)
      list.push({ sw: spec.sw, pose, rocker, top, mark, tower })
    }
    return { hand, list }
  }
  function update(data) {
    spec = data
    if (side !== data.side) {
      if (side) keyboard[side].hand.visible = false
      side = data.side
      if (!keyboard[side]) keyboard[side] = create(side)
      keyboard[side].hand.visible = true
      group = keyboard[side].list
      az = (side === 'L' ? -1 : 1) * Math.abs(az)
      targets = group.map((g) => g.top)
    }
    const table = new Map(data.keys.map((o) => [o.sw, o]))
    for (let item of group) {
      const k = table.get(item.sw)
      const chosen = data.pick.includes(k.sw)
      const chosenKey = k.sw === data.current
      item.pose.position.set(...k.seat)
      item.pose.rotation.set(
        (k.pitch * Math.PI) / 180,
        (k.roll * Math.PI) / 180,
        (k.yaw * Math.PI) / 180,
        'ZYX',
      )
      item.rocker.position.z = chosenKey ? -data.depth : 0
      item.top.material = chosenKey
        ? data.depth > 0
          ? press
          : orange
        : chosen
          ? active
          : k.row === 1
            ? sage
            : k.row === 3
              ? sage
              : ivory
      const g = item.tower.geometry,
        xyz = g.attributes.position
      const coord = (e, n) => e * 9.15 + 3 * (e < 0 ? Math.min : Math.max)(0, n / k.axis[2])
      for (let i = 0; i < 4; i++) {
        const dx = coord(i === 0 || i === 3 ? -1 : 1, k.u[2]),
          dy = coord(i < 2 ? -1 : 1, k.v[2])
        const q = k.seat.map((v, j) => v + dx * k.u[j] + dy * k.v[j])
        xyz.setXYZ(i, ...q)
        xyz.setXYZ(i + 4, q[0], q[1], 16.38)
      }
      xyz.needsUpdate = true
      g.computeVertexNormals()
      g.computeBoundingSphere()
    }
    draw()
  }
  function draw() {
    const w = el.clientWidth,
      h = el.clientHeight
    if (!w || !h || !spec) return
    renderer.setSize(w, h, false)
    const X = 79,
      Y = 40,
      Z = 18
    camera.position.set(
      X + 395 * Math.cos(elv) * Math.sin(az),
      Y - 395 * Math.cos(elv) * Math.cos(az),
      Z + 395 * Math.sin(elv),
    )
    camera.lookAt(X, Y, Z)
    const upright = Math.sin(elv)
    const viewDepth = Math.abs(Math.cos(az)) * 178 + Math.abs(Math.sin(az)) * 169
    const viewWidth = Math.abs(Math.sin(az)) * 178 + Math.abs(Math.cos(az)) * 169
    const height = upright*viewDepth + 48*Math.cos(elv)
    const span = Math.max(viewWidth+16,(height+10)*w/h)/zoom
    Object.assign(camera, {
      left: -span / 2,
      right: span / 2,
      top: (span * h) / w / 2,
      bottom: (-span * h) / w / 2,
    })
    camera.updateProjectionMatrix()
    renderer.render(scene, camera)
  }
  const ro = new ResizeObserver(() => draw())
  ro.observe(el)
  const ray = new T.Raycaster()
  let drag
  el.addEventListener('pointerdown', (ev) => {
    el.setPointerCapture(ev.pointerId)
    drag = [ev.clientX, ev.clientY, az, elv]
  })
  el.addEventListener('pointermove', (ev) => {
    if (!drag) return
    const x = ev.clientX - drag[0],
      y = ev.clientY - drag[1]
    if (Math.hypot(x, y) < 3) return
    az = drag[2] - x * 0.009
    elv = Math.max(0.075, Math.min(1.55, drag[3] + y * 0.009))
    draw()
  })
  el.addEventListener('pointerup', (ev) => {
    if (!drag) return
    const move = Math.hypot(drag[0] - ev.clientX, drag[1] - ev.clientY)
    drag = null
    if (move > 5) return
    const r = el.getBoundingClientRect()
    ray.setFromCamera(
      new T.Vector2(
        (2 * (ev.clientX - r.left)) / r.width - 1,
        1 - (2 * (ev.clientY - r.top)) / r.height,
      ),
      camera,
    )
    const key = ray.intersectObjects(targets, false)[0]
    if (key) onPick(key.object.userData.sw)
  })
  el.addEventListener('pointercancel', () => (drag = null))
  function view(name) {
    const mul = side === 'R' ? 1 : -1
    if (name === 'top') {
      az = 0
      elv = 1.545
      zoom = 1.02
    } else if (name === 'profile') {
      az = mul * 1.54
      elv = 0.21
      zoom = 1.14
    } else if (name === 'in' || name === 'out')
      zoom = Math.min(2.5, Math.max(0.72, zoom * (name === 'in' ? 1.15 : 1 / 1.15)))
    else {
      az = mul * 0.83
      elv = 0.52
      zoom = 1
    }
    draw()
  }
  return { update, view }
}
