// Cedar 48 Rev A. Verify the actual KB2040 row spacing and USB orientation,
// the MX switch fit, diode polarity and the case stack before ordering.
// This electronics-only reference uses the same hand-routed centerlines as
// the KiCad board. The KiCad project defines outline, mask and silkscreen.
import design from "./design.json"

const X = (v:number) => v - design.config.width_mm / 2
const Y = (v:number) => design.config.height_mm / 2 - v
const P = (pin:any, offsetX:number, offsetY:number) =>
  <platedhole key={pin.pin} shape="circle" holeDiameter={pin.drill} outerDiameter={pin.od}
    pcbX={pin.x - offsetX} pcbY={offsetY - pin.y} portHints={["pin"+pin.pin]} />
const u=design.parts[0]
const mx=design.parts.filter(part=>part.kind==="MX")
const diodes=design.parts.filter(part=>part.kind==="D35")
// Physical segments share the net of their associated logical source trace.
const sourceIds=new Map()
let next=0
for(const part of design.parts) for(const p of part.pads) if(p.net){
  if(!sourceIds.has(p.net)) sourceIds.set(p.net,"source_trace_"+next)
  next++
}
const header=Object.fromEntries(u.pads.map(pin=>["pin"+pin.pin, pin.label.replace("+","_PLUS").replace("-","_MINUS")]))
export default () => <board width={design.config.width_mm} height={design.config.height_mm}
  layers={2} thickness={1.6} title="Cedar 48 · Rev A" routingDisabled>
  <chip name="U1" pcbX={X(u.center[0])} pcbY={Y(u.center[1])} schX={-6} schY={0}
    pinLabels={header} schPinArrangement={{leftSize:13,rightSize:13}}
    footprint={<footprint>{u.pads.map(p=>P(p,u.center[0],u.center[1]))}</footprint>} />
  {mx.map((part,i)=>{
    const px=part.center[0]-.635, py=part.center[1]-3.81
    return <switch key={part.ref} name={part.ref} type="spst" pcbX={X(px)} pcbY={Y(py)}
      schX={(i%12)*4} schY={6-4*Math.floor(i/12)}
      footprint={<footprint>{part.pads.slice(0,2).map(p=>P(p,px,py))}</footprint>} />
  })}
  {diodes.map((part,i)=>
    <diode key={part.ref} name={part.ref} pcbX={X(part.center[0])} pcbY={Y(part.center[1])}
      schX={(i%12)*4+1.8} schY={6-4*Math.floor(i/12)} manufacturerPartNumber="1N4148"
      footprint={<footprint>{part.pads.map(p=>P(p,part.center[0],part.center[1]))}</footprint>} />)}
  {design.parts.flatMap(part=>part.pads.filter(p=>!p.pin).map((p,i)=>
    <hole key={part.ref+"hole"+i} pcbX={X(p.x)} pcbY={Y(p.y)} diameter={p.drill}/>))}
  {design.parts.flatMap(part=>part.pads.filter(p=>p.net).map(p=>
    <trace name={"N_"+part.ref+"_"+p.pin} from={part.ref+".pin"+p.pin} to={"net."+p.net} />))}
  {design.traces.map((t,i)=>
    <pcbtrace {...{source_trace_id:sourceIds.get(t.net)}} key={"t"+i} layer={t.layer==="F"?"top":"bottom"} thickness={t.width}
       route={t.points.map(([x,y])=>({route_type:"wire" as const, layer:t.layer==="F"?"top" as const:"bottom" as const, width:t.width, x:X(x),y:Y(y)}))} />)}
  {design.vias.map((v,i)=>
    <via key={"v"+i} pcbX={X(v.x)} pcbY={Y(v.y)} outerDiameter={v.od} holeDiameter={v.drill}
       fromLayer="top" toLayer="bottom" />)}
</board>
