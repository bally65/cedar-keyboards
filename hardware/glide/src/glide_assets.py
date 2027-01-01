"""Compact, measured assembly meshes and true firmware framebuffers for the local viewer."""
from pathlib import Path
import sys,json,base64
import glide_shape as g
from cadgen import read_step
from reach_assets import mesh
sys.path[:0]=[str(g.ROOT/'firmware/glide')]
from glyphs import pixels

def prepare():
    d=dict(angles=g.ANGLES,default=g.REF,center=g.C,front=g.FRONT,lip=g.LIP,run=g.RUN,oled=g.OC,pads=g.PADS,pad_depth=g.PAD_S,pad_w=g.PAD_W,pitch=g.PITCH,pad_h=g.PAD_H)
    d['meshes']={}
    for name in ('lens','r_12','r_18','r_24'):
        d['meshes'][name]=mesh(read_step(g.BASE/f'CAD/STEP/glide_{name}.step'))
    d['meshes']['display']=mesh(g.display())
    d['meshes']['electrode']=mesh(g.electrode(0))
    d['meshes']['pillars']=mesh(g.rings())
    d['meshes']['cpu']=mesh(g.bd.Compound(children=g.orig.cpu()))
    frames={}
    for h in 'LR':
        for i in range(3):
            for name in ['BASE','VOL +','VOL -','MUTE','NO USB',*range(1,17)]:
                hint=None if name=='BASE' else ('LIGHT' if type(name)==int else name)
                b=pixels(h,i,(),hint,name if type(name)==int else 8)
                frames[f'{h}/{i}/{name}']=base64.b64encode(b).decode()
    d['frames']=frames
    (g.ROOT/'docs/glide-data.js').write_text('const GLIDE='+json.dumps(d,separators=(',',':'))+';\n')
    print(len(d['meshes']),'CAD groups',len(d['frames']),'OLED states')
if __name__=='__main__':prepare()
