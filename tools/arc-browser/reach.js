/* Interactive assembly. Use component transforms, never screen-space image warps. */
import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
window.ReachScene = function (canvas, data, choose, shift) {
  const fit = ReachFit
  const context = canvas.getContext('webgl2', {
    antialias: true,
    alpha: true,
    preserveDrawingBuffer: true,
  })
  if (!context) return null
  const engine = new T.WebGLRenderer({ canvas, context, antialias: true, alpha: true })
  engine.setPixelRatio(Math.min(devicePixelRatio || 1, 2))
  engine.shadowMap.enabled = true
  engine.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene(),
    cam = new T.OrthographicCamera(-175, 175, 132, -132, 0.5, 4000)
  const V = (...v) => new T.Vector3(...v)
  const rad = Math.PI / 180
  cam.up.set(0, 0, 1)
  const light = new T.DirectionalLight(0xfff6e7, 2.1)
  light.position.set(-250, -430, 650)
  light.castShadow = true
  light.shadow.mapSize.set(2048, 2048)
  Object.assign(light.shadow.camera, {
    left: -300,
    right: 300,
    bottom: -300,
    top: 300,
    near: 1,
    far: 1500,
  })
  light.shadow.bias = -0.00008
  light.shadow.normalBias = 0.16
  const rim = new T.DirectionalLight(0xd7eaff, 1.48)
  rim.position.set(350, 320, 226)
  const bottom = new T.DirectionalLight(0xfff2dc, 0.85)
  bottom.position.set(-75, -200, -460)
  scene.add(light, rim, bottom, new T.HemisphereLight(0xfffdf6, 0xe2eeff, 1.4))
  const mat = (c, r = 0.55, m = 0.04) =>
    new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m, side: T.DoubleSide })
  const navy = mat(0x153f56),
    marine = mat(0x1f5a70),
    slate = mat(0x385668),
    sage = mat(0x77a29d),
    leaf = mat(0xa1d8c8),
    paper = mat(0xfff3d7),
    hot = mat(0xffa459),
    tan = mat(0xeaa274),
    copper = mat(0xd7974a, 0.44, 0.46),
    film = mat(0xe2a246),
    backer = mat(0x357464),
    metal = mat(0xabc4c0, 0.37, 0.23),
    ink = mat(0x132a36),
    black = mat(0x0a1a22),
    dial = mat(0xffbf61, 0.36, 0.42)
  const binary = (str, type) => {
    const v = Uint8Array.from(atob(str), (c) => c.charCodeAt(0))
    return new type(v.buffer)
  }
  const cache = new Map()
  function geo(label) {
    if (cache.has(label)) return cache.get(label)
    const [vertices, indices, k] = data.meshes[label]
    const g = new T.BufferGeometry()
    g.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(binary(vertices, Int16Array), (n) => n / k),
        3,
      ),
    )
    g.setIndex(new T.BufferAttribute(binary(indices, Uint16Array), 1))
    g.computeVertexNormals()
    cache.set(label, g)
    return g
  }
  function group(parent, xyz = [0, 0, 0]) {
    const q = new T.Group()
    q.position.fromArray(xyz)
    parent.add(q)
    return q
  }
  function model(parent, shape, material, xyz = [0, 0, 0]) {
    const o = new T.Mesh(typeof shape === 'string' ? geo(shape) : shape, material)
    o.castShadow = true
    o.receiveShadow = true
    o.position.fromArray(xyz)
    parent.add(o)
    return o
  }
  const boxes = new Map()
  function block(p, dims, c, v) {
    let key = dims.join(',')
    if (!boxes.has(key)) boxes.set(key, new RoundedBoxGeometry(...dims, 1, 0.27))
    return model(p, boxes.get(key), c, v)
  }
  const round = new T.CylinderGeometry(1, 1, 1, 32).rotateX(Math.PI / 2)
  function stud(p, r, d, c, xyz) {
    const q = model(p, round, c, xyz)
    q.scale.set(r, r, d)
    return q
  }
  function canvasTexture(w, h) {
    const cv = document.createElement('canvas')
    cv.width = w
    cv.height = h
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    return { cv, tex }
  }
  const texts = new Map()
  function glyph(parent, name) {
    if (!texts.has(name)) {
      const { cv, tex } = canvasTexture(128, 128),
        ctx = cv.getContext('2d')
      ctx.font = '600 ' + (name.length === 1 ? 65 : 38) + 'px system-ui'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillStyle = '#192f37'
      ctx.fillText(name, 64, 64, 118)
      tex.needsUpdate = true
      texts.set(name, new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }))
    }
    const p = model(parent, new T.PlaneGeometry(13, 13), texts.get(name), [0, 0, 19.58])
    p.castShadow = p.receiveShadow = false
    return p
  }
  function neck(p, k) {
    const g = new T.BufferGeometry(),
      length = 16
    const pts = new Float32Array((length + 1) * 4 * 3)
    g.setAttribute('position', new T.BufferAttribute(pts, 3))
    const ix = []
    for (let j = 0; j < length; j++)
      for (let t = 0; t < 4; t++) {
        const a = j * 4 + t,
          b = j * 4 + ((t + 1) % 4)
        ix.push(a, b, b + 4, a, b + 4, a + 4)
      }
    g.setIndex(ix)
    const n = model(p, g, film)
    n.frustumCulled = false
    return (v) => {
      const q = fit.frame(v, k)
      for (let i = 0; i <= length; i++) {
        const a = (Math.abs(q.a) * i) / length
        for (const [l, x, z] of [
          [0, -4, -0.06],
          [1, 4, -0.06],
          [2, 4, 0.06],
          [3, -4, 0.06],
        ]) {
          g.attributes.position.setXYZ(
            i * 4 + l,
            x,
            (1 - k) * (9.2 + (q.r - z) * Math.sin(a)),
            q.r - (q.r - z) * Math.cos(a),
          )
        }
      }
      g.attributes.position.needsUpdate = true
      g.computeVertexNormals()
    }
  }
  const words = {
    SPACE: 'Space',
    FN1: 'Fn 1',
    FN2: 'Fn 2',
    ESC: 'Esc',
    SHIFT: 'Shift',
    CTRL: 'Ctrl',
    ALT: 'Alt',
    ENTER: '↵',
    BSP: '⌫',
    TAB: 'Tab',
    GUI: 'Meta',
    SEMI: ';',
    QUOTE: "'",
    SLASH: '/',
    DOT: '.',
    COMMA: ',',
  }
  const picks = [],
    hands = {}
  function column(parent, h, j) {
    const wrapper = group(parent),
      unit = group(wrapper)
    const rail = model(unit, 'reach_rail', slate, [0, 0, -24])
    block(unit, [7.2, 3.4, 6.3], ink, [3.35, -5.75, -3.21])
    const keys = []
    for (let k = 0; k < 3; k++) {
      const no = fit.code(h, j, k),
        name = data.keyboard[0][no - 1]
      const base = group(unit),
        moving = group(base)
      const outer = k !== 1
      const fast = []
      if (outer) {
        model(base, 'reach_wing', sage, [0, 0, -17.85])
        for (const y of [-4.4, 4.4]) {
          const g = group(base, [0, y, -14.5])
          g.rotation.y = Math.PI / 2
          stud(g, 1, 16, metal, [0, 0, 0.95])
          for (const s of [-1, 1]) {
            stud(g, 2.27, 2.3, dial, [0, 0, s * 7.75])
            stud(g, 0.92, 0.13, ink, [0, 0, s * 8.9])
          }
          fast.push(g)
        }
      }
      model(base, 'pi' + k, film)
      model(base, 'stiff', backer)
      model(base, 'reach_plate', marine, [0, 0, 1.66])
      model(base, 'socket', black, [0, 0, 6.54])
      model(base, 'body', ink, [0, 0, 6.54])
      block(base, [4.05, 1.87, 1.44], ink, [-4.55, -4.5, -0.78])
      const cap = model(moving, 'cap', paper, [0, 0, 12.24])
      const text = glyph(moving, words[name] || name)
      cap.userData = { h, j, k, no }
      picks.push(cap)
      keys.push({ base, cap, moving, text, flex: outer ? neck(unit, k) : null, k, no })
    }
    return { wrapper, unit, rail, keys }
  }
  const baseplate = model(scene, 'base', metal)
  function hand(h) {
    const pivot = group(scene),
      slot = group(pivot),
      c = group(slot),
      n = 'reach_' + h.toLowerCase() + '_'
    const core = group(c)
    model(core, n + 'tray', navy)
    model(core, n + 'rim', marine, [0, 0, 23])
    model(core, n + 'pod', navy, [h === 'R' ? 0 : 184, 60, 7])
    model(core, n + 'hub', backer, [0, 0, 5.4])
    const palm = model(core, 'saddle', tan, [h === 'R' ? 115 : 69, -101, 22.8])
    const pos = h === 'R' ? 0 : 184
    model(core, h === 'R' ? 'oled_carrier' : 'oled_l_mount', marine, [pos, 60, 20.61])
    model(core, h === 'R' ? 'oled_bezel' : 'oled_l_trim', marine, [pos, 60, 33.51])
    model(core, 'oled_lens', black, [h === 'R' ? 0 : 143, 60, 34.76])
    const { cv, tex } = canvasTexture(128, 64)
    tex.minFilter = T.LinearFilter
    tex.magFilter = T.NearestFilter
    const gl = model(core, new T.PlaneGeometry(21.744, 10.864), new T.MeshBasicMaterial({ map: tex }), [
      h === 'R' ? 20.5 : 163.5,
      41.501,
      35.64,
    ])
    gl.castShadow = gl.receiveShadow = false
    const usb = h === 'R' ? 23.8 : 160.2
    block(core, [11.7, 15.1, 5.5], black, [usb, 68.1, 21.06])
    const cord = new T.CatmullRomCurve3([
      V(usb, 74, 21.05),
      V(usb, 85, 21.05),
      V(usb, 106, 15),
      V(usb, 134, 8),
    ])
    model(core, new T.TubeGeometry(cord, 20, 1.63, 16, false), black)
    const clamps = [],
      modules = []
    for (let j = 0; j < 7; j++) {
      modules.push(column(c, h, j))
      const screws = []
      for (let i = 0; i < 2; i++) {
        const holder = group(core)
        stud(holder, 3.45, 0.6, metal, [0, 0, -0.3])
        const cap = stud(holder, 2.9, 1.85, dial, [0, 0, -1.525])
        const hex = model(
          holder,
          new T.CylinderGeometry(1.16, 1.16, 0.08, 6).rotateX(Math.PI / 2),
          black,
          [0, 0, -2.47],
        )
        screws.push({ holder, cap })
      }
      clamps.push(screws)
    }
    const stands = [0, 5, 10, 15, 20].map((t) =>
      model(slot, n + 'shoe' + String(t).padStart(2, '0'), sage),
    )
    return { pivot, slot, stands, palm, c, core, cv, tex, clamps, modules }
  }
  for (const h of 'LR') hands[h] = hand(h)
  let view = '',
    active = '',
    idx = -1,
    zoom = 1,
    st = null,
    grab = null
  const orbit = new OrbitControls(cam, canvas)
  orbit.enableZoom = false
  orbit.enablePan = false
  orbit.enableDamping = false
  function draw() {
    engine.render(scene, cam)
  }
  function resize() {
    const w = canvas.clientWidth || 650,
      h = canvas.clientHeight || 420
    engine.setSize(w, h, false)
    const [vw, vh] = {
      pair: [678, 352],
      hand: [271, 262],
      top: [244, 258],
      side: [111, 78],
      bottom: [237, 249],
    }[view] || [300, 300]
    const span = Math.max(vw, (w / h) * vh)
    cam.left = -span / 2
    cam.right = span / 2
    cam.top = (span * h) / w / 2
    cam.bottom = -cam.top
    cam.zoom = zoom
    cam.updateProjectionMatrix()
    draw()
  }
  function aim() {
    let [a, b, c] = {
      hand: [67, -242, 457],
      pair: [32, -225, 532],
      top: [0, -2, 545],
      side: [350, -50, 65],
      bottom: [0, 3, -510],
    }[view]
    if (view === 'hand' && active === 'R') a *= -1
    const tar = V(0, view === 'pair' ? -40 : 0, view === 'side' ? 0 : 18)
    orbit.target.copy(tar)
    cam.position.copy(tar).add(V(a, b, c))
    cam.lookAt(tar)
    orbit.update()
    resize()
  }
  function update(s, refit = false) {
    const moved =
      refit ||
      s.view !== view ||
      (s.hand !== active && s.view !== 'pair') ||
      (s.col !== idx && s.view === 'side')
    st = s
    view = s.view
    active = s.hand
    idx = s.col
    baseplate.visible = view === 'pair'
    for (const h of 'LR') {
      const obj = hands[h]
      obj.c.visible = h === active || view === 'pair'
      obj.core.visible = view !== 'side'
      const desk = view === 'pair',
        sign = h === 'L' ? 1 : -1
      const [center, turn, tilt, travel, offset] = s.cfg.mount[h]
      obj.pivot.position.set(desk ? -sign * center : 0, 0, desk ? 3 : 0)
      obj.pivot.rotation.z = desk ? -sign * turn * rad : 0
      obj.slot.position.set(desk ? -92 * Math.cos(tilt * rad) : 0, 0, 0)
      obj.stands.forEach((el, i) => (el.visible = desk && tilt === i * 5))
      obj.c.position.set(
        desk ? 0 : -92,
        desk ? 0 : 40,
        desk ? 8.4 + (sign === -1 ? 184 * Math.sin(tilt * rad) : 0) : 0,
      )
      obj.c.rotation.y = desk ? -sign * tilt * rad : 0
      obj.palm.position.set(h === 'R' ? 115 + offset : 69 - offset, -91 - travel, 22.8)
      fit.draw(obj.cv, data, h, s.layer, h === active ? s.hit : 0)
      obj.tex.needsUpdate = true
      for (const [j, m] of obj.modules.entries()) {
        const v = s.cfg[h][j],
          chosen = h === active && j === idx
        const [x, y, z] = fit.origin(h, j, v)
        m.wrapper.visible = view !== 'side' || chosen
        m.wrapper.position.set(...(view === 'side' ? [92, -40, 3] : [x, y, z]))
        m.wrapper.rotation.z = j === 6 && view !== 'side' ? Math.PI / 2 : 0
        m.rail.material = chosen ? marine : slate
        for (let i = 0; i < 2; i++) {
          const q = obj.clamps[j][i]
          if (j === 6) q.holder.position.set((h === 'L' ? 121 : 63) + (i ? 26.5 : -26.5), y, 0)
          else q.holder.position.set(x, i ? 26.5 : -26.5, 0)
          q.cap.material = chosen ? hot : slate
        }
        for (const k of m.keys) {
          const f = fit.frame(v, k.k)
          k.base.position.set(0, f.y, f.z)
          k.base.rotation.x = f.a
          if (k.flex) k.flex(v)
          k.moving.position.z = s.hit === k.no ? -3.9 : 0
          k.cap.material = chosen ? hot : j === 6 ? tan : k.k === 1 ? leaf : paper
          k.text.rotation.z = j === 6 && view !== 'side' ? -Math.PI / 2 : 0
        }
      }
    }
    if (moved) {
      zoom = 1
      aim()
    } else draw()
  }
  const ray = new T.Raycaster()
  const screen = (ev) => {
    const r = canvas.getBoundingClientRect()
    ray.setFromCamera(
      new T.Vector2(((ev.clientX - r.x) / r.width) * 2 - 1, 1 - ((ev.clientY - r.y) / r.height) * 2),
      cam,
    )
  }
  canvas.addEventListener(
    'pointerdown',
    (ev) => {
      if (grab || ev.button !== 0 || view === 'bottom') return
      screen(ev)
      const hit = ray.intersectObjects(picks).find((q) => {
        const d = q.object.userData
        return (d.h === active || view === 'pair') && (view !== 'side' || d.j === idx)
      })
      if (!hit) return
      ev.stopImmediatePropagation()
      canvas.setPointerCapture(ev.pointerId)
      const { h, j, no } = hit.object.userData
      const frame = hands[h].c
      const plane = new T.Plane().setFromNormalAndCoplanarPoint(
        V(0, 0, 1).transformDirection(frame.matrixWorld),
        hit.point,
      )
      grab = {
        id: ev.pointerId,
        plane,
        frame,
        start: frame.worldToLocal(hit.point.clone()),
        v: st.cfg[h][j].slice(),
        h,
        j,
      }
      choose(h, j, no)
    },
    true,
  )
  canvas.addEventListener(
    'pointermove',
    (ev) => {
      if (!grab || ev.pointerId !== grab.id || view === 'side') return
      screen(ev)
      const p = ray.ray.intersectPlane(grab.plane, V())
      if (!p) return
      const d = grab.frame.worldToLocal(p).sub(grab.start)
      if (d.length() < 0.21) return
      shift(grab.v[0] + d.x * (grab.h === 'L' ? -1 : 1), grab.v[1] + d.y)
    },
    true,
  )
  function release(ev) {
    if (!grab || grab.id !== ev.pointerId) return
    grab = null
    choose(active, idx, 0)
  }
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture'])
    canvas.addEventListener(type, release, true)
  orbit.addEventListener('change', draw)
  new ResizeObserver(resize).observe(canvas)
  return {
    update,
    zoom(op) {
      if (op === 'reset') {
        zoom = 1
        aim()
        return
      }
      zoom = Math.max(0.7, Math.min(3.2, zoom * (op === 'plus' ? 1.2 : 1 / 1.2)))
      resize()
    },
  }
}
