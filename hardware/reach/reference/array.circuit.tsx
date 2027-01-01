// Grove42 Reach matrix reference. This view verifies connections, pad centers and paths.
// ORDER GATE: measure switch pins and module headers. Use the KiCad plots plus
// the separate stiffener and bend map only after the fabricator confirms stack and assembly.
// Outline and copper are evaluated again in the release geometry checks.
import { Fragment } from 'react'
import design from './design.json'
const X = (v: number) => v - design.config.width_mm / 2
const Y = (v: number) => design.config.height_mm / 2 - v
const pad = (pin: any, x: number, y: number) => (
  <platedhole
    key={pin.pin}
    shape="circle"
    holeDiameter={pin.drill}
    outerDiameter={pin.od}
    pcbX={pin.x - x}
    pcbY={y - pin.y}
    portHints={['pin' + pin.pin]}
  />
)
const sourceIds = new Map()
let next = 0
for (const p of design.parts)
  for (const pin of p.pads)
    if (pin.net) {
      if (!sourceIds.has(pin.net)) sourceIds.set(pin.net, 'source_trace_' + next)
      next++
    }
export default () => (
  <board
    width={design.config.width_mm}
    height={design.config.height_mm}
    layers={2}
    material={design.config.id === 'Reach3' ? 'flex' : 'fr4'}
    thickness={design.config.pcb_mm}
    solderMaskColor="yellow"
    routingDisabled
    title="Grove42 Reach matrix reference"
  >
    {design.parts
      .filter((p) => p.kind !== 'Mount')
      .map((p) => {
        const pins = p.pads.filter((v) => v.pin)
        const x = (Math.min(...pins.map((t) => t.x)) + Math.max(...pins.map((t) => t.x))) / 2
        const y = (Math.min(...pins.map((t) => t.y)) + Math.max(...pins.map((t) => t.y))) / 2
        const i = Number(p.ref.replace(/[^0-9]/g, '')) - 1
        const schX = 4 * (i % 6),
          schY = -4 * Math.floor(i / 6)
        const footprint = <footprint>{pins.map((v) => pad(v, x, y))}</footprint>
        const common = { name: p.ref, pcbX: X(x), pcbY: Y(y), footprint }
        if (p.kind === 'MX')
          return (
            <switch
              key={p.ref}
              {...common}
              type="spst"
              schX={schX}
              schY={schY}
              layer="bottom"
              footprint={
                <footprint>
                  {pins.map((v) => (
                    <smtpad
                      key={v.pin}
                      shape="rect"
                      width={v.w}
                      height={v.h}
                      pcbX={x - v.x}
                      pcbY={y - v.y}
                      portHints={['pin' + v.pin]}
                    />
                  ))}
                </footprint>
              }
            />
          )
        if (p.kind === 'D35')
          return (
            <diode
              key={p.ref}
              {...common}
              schX={schX + 1.8}
              schY={schY}
              manufacturerPartNumber="1N4148W-7-F"
              layer="bottom"
              footprint={
                <footprint>
                  {pins.map((v) => (
                    <smtpad
                      key={v.pin}
                      shape="rect"
                      width={v.w}
                      height={v.h}
                      pcbX={x - v.x}
                      pcbY={y - v.y}
                      portHints={['pin' + v.pin]}
                    />
                  ))}
                </footprint>
              }
            />
          )
        const labels = Object.fromEntries(
          pins.map((v) => ['pin' + v.pin, v.label.replace('+', '_PLUS').replace('-', '_MINUS')]),
        )
        return (
          <chip
            key={p.ref}
            {...common}
            schX={p.kind === 'Module' ? -8 : -4 + 4 * (i % 4)}
            schY={p.kind === 'Module' ? 0 : -10 - 5 * Math.floor(i / 4)}
            layer={p.back ? 'bottom' : 'top'}
            footprint={
              p.kind === 'Module' ? (
                footprint
              ) : (
                <footprint>
                  {pins.map((v) => (
                    <smtpad
                      key={v.pin}
                      shape="rect"
                      width={v.w}
                      height={v.h}
                      pcbX={p.back ? x - v.x : v.x - x}
                      pcbY={y - v.y}
                      portHints={['pin' + v.pin]}
                    />
                  ))}
                </footprint>
              )
            }
            pinLabels={labels}
            schPinArrangement={p.kind === 'Module' ? { leftSize: 13, rightSize: 13 } : { rightSize: 7 }}
          />
        )
      })}
    {design.parts.flatMap((p) =>
      p.pads
        .filter((a) => !a.pin)
        .map((a, i) => <hole key={p.ref + 'H' + i} diameter={a.drill} pcbX={X(a.x)} pcbY={Y(a.y)} />),
    )}
    {design.parts.flatMap((p) =>
      p.pads
        .filter((a) => a.net)
        .map((a) => (
          <Fragment key={p.ref + '.' + a.pin}>
            <trace name={'N_' + p.ref + '_' + a.pin} from={p.ref + '.pin' + a.pin} to={'net.' + a.net} />
          </Fragment>
        )),
    )}
    {design.traces.map((t, i) => (
      <pcbtrace
        {...{ source_trace_id: sourceIds.get(t.net) }}
        key={'t' + i}
        layer={t.layer === 'F' ? 'top' : 'bottom'}
        thickness={t.width}
        route={t.points.map(([x, y]) => ({
          route_type: 'wire' as const,
          layer: t.layer === 'F' ? ('top' as const) : ('bottom' as const),
          width: t.width,
          x: X(x),
          y: Y(y),
        }))}
      />
    ))}
    {design.vias.map((v, i) => (
      <via
        key={'v' + i}
        pcbX={X(v.x)}
        pcbY={Y(v.y)}
        outerDiameter={v.od}
        holeDiameter={v.drill}
        fromLayer="top"
        toLayer="bottom"
      />
    ))}
  </board>
)
