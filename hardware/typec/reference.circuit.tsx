// Secondary controller pin proof. Before ordering confirm module orientation, 2.54 mm
// pitch, row spacing, body height and rear plug corridor on the actual part.
// The KiCad assembly defines the rest of this board. No generation of a USB link on GPIO.
import { Fragment } from 'react'
import data from './design.json'
const u = data.parts[0]
const labels = Object.fromEntries(
  u.pads.map((p) => ['pin' + p.pin, p.label.replace('+', '_PLUS').replace('-', '_MINUS')]),
)
export default () => (
  <board width={data.config.width_mm} height={data.config.height_mm} layers={2} routingDisabled>
    <chip
      name="U1"
      pcbX={u.center[0] - data.config.width_mm / 2}
      pcbY={data.config.height_mm / 2 - u.center[1]}
      pinLabels={labels}
      schPinArrangement={{ leftSize: 20, rightSize: 20 }}
      footprint={
        <footprint>
          {u.pads.map((p) => (
            <platedhole
              key={p.pin}
              shape="circle"
              holeDiameter={p.drill}
              outerDiameter={p.od}
              pcbX={p.x - u.center[0]}
              pcbY={u.center[1] - p.y}
              portHints={['pin' + p.pin]}
            />
          ))}
        </footprint>
      }
    />
    {u.pads
      .filter((p) => p.net)
      .map((p) => (
        <Fragment key={p.pin}>
          <trace from={'U1.pin' + p.pin} to={'net.' + p.net} />
        </Fragment>
      ))}
  </board>
)
