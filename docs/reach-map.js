'use strict'
// Side-by-side orthographic plan. Reuse the Reach contact model and native firmware pixels.
// The files saved by this editor contain the same 42 bindings on both hardware variants.
const GROVE = (() => {
  const w = 406,
    h = 142
  let fit = REACH.profile,
    custom = false,
    lastClick = 0
  function init(redraw) {
    function adopt() {
      fit = REACH.profile
      custom = false
      try {
        const raw = localStorage.getItem('cedar.reach.v1')
        if (raw) {
          fit = ReachFit.validate(JSON.parse(raw))
          custom = !['L', 'R'].every(
            (side) => JSON.stringify(fit[side]) === JSON.stringify(REACH.profile[side]),
          )
        }
      } catch {}
    }
    adopt()
    window.addEventListener('storage', (event) => {
      if (event.key === 'cedar.reach.v1' || event.key === null) {
        adopt()
        redraw()
      }
    })
  }
  function slots(config) {
    const slots = []
    for (const side of 'LR') {
      const ox = side === 'L' ? 8 : 214
      for (const [j, v] of config[side].entries())
        for (let k = 0; k < 3; k++) {
          const n = ReachFit.code(side, j, k)
          const [x, y] = ReachFit.place(side, j, v, k)
          slots[n - 1] = { side, j, k, x: x + ox - 3, y: 48 - y - 3, turn: 0 }
        }
    }
    return slots
  }
  function plan(m, en) {
    const svg = document.createDocumentFragment()
    const art = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
    art.setAttribute('class', 'desk-plan')
    art.setAttribute('viewBox', '0 0 ' + w + ' ' + h)
    art.setAttribute('aria-hidden', 'true')
    const positions = slots(fit)
    let scene = ''
    svg.append(art)
    for (const side of 'LR') {
      const left = side === 'L',
        ox = left ? 8 : 214,
        screen = ox + (left ? 161 : 23)
      scene += `<g transform="translate(${ox},3)"><rect width="184" height="134" rx="12" fill="var(--kbd)"/><rect x="3" y="3" width="178" height="128" rx="10" fill="var(--plate)"/></g>`
      for (const [j, v] of fit[side].entries()) {
        const [x, y] = ReachFit.origin(side, j, v)
        const xc = x + ox,
          yc = 48 - y
        scene += `<rect x="${xc - 9.52}" y="${yc - 33.6}" width="19.04" height="67.2" rx="3" fill="var(--kbd)" transform="rotate(${j === 6 ? 90 : 0} ${xc} ${yc})"/>`
      }
      scene += `<rect x="${screen - 19}" y="11" width="38" height="40" rx="5" fill="var(--kbd)"/><rect x="${screen - 17}" y="21" width="34" height="19" rx="1.6" fill="#081621"/><text x="${screen}" y="64" text-anchor="middle" font-size="5.5" font-weight="700" letter-spacing=".6" fill="var(--key)">${left ? 'LEFT' : 'RIGHT'}</text>`
      const cv = document.createElement('canvas')
      cv.width = 128
      cv.height = 64
      cv.setAttribute('aria-label', side + ' · ' + ['BASE', 'FN1', 'FN2'][layer])
      Object.assign(cv.style, {
        position: 'absolute',
        left: ((screen - 15.5) * 100) / w + '%',
        top: (22.75 * 100) / h + '%',
        width: (31 * 100) / w + '%',
        height: (15.5 * 100) / h + '%',
        imageRendering: 'pixelated',
        pointerEvents: 'none',
      })
      ReachFit.draw(cv, REACH, side, layer, testing ? lastClick : selection + 1)
      svg.append(cv)
    }
    art.innerHTML = scene
    $('mapPose').textContent = custom
      ? tr('本機指列位置', 'Local finger positions')
      : tr('預設指列位置', 'Stock finger positions')
    $('mapNote').textContent = testing
      ? tr('螢幕亮格顯示最後試按的位置。', 'Displays highlight the most recent tap.')
      : tr('螢幕亮格顯示選取的鍵。', 'Displays highlight the selected key.')
    return { svg, positions, w, h }
  }
  function explain(i) {
    const { side, j, k } = slots(fit)[i]
    const title = tr(
      ['食指內側', '食指', '中指', '無名指', '小指', '小指外側', '拇指'][j],
      ['Inner index', 'Index', 'Middle', 'Ring', 'Little', 'Outer little', 'Thumb'][j],
    )
    const row =
      j === 6
        ? tr(['左', '中', '右'][k], ['left', 'middle', 'right'][k])
        : tr(['遠端', '中間', '近端'][k], ['far', 'middle', 'near'][k])
    $('matrix').textContent =
      (side === 'L' ? tr('左手', 'Left') : tr('右手', 'Right')) + ' · ' + title + ' · ' + row
    $('posInfo').textContent = 'SW' + (i + 1) + '   /   Reach  ' + side + ' · J' + (j + 1)
  }
  return {
    init,
    plan,
    slots,
    explain,
    hit(i) {
      lastClick = i
    },
  }
})()
