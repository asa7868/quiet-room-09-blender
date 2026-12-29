"""Render four independent stills from the saved scene. No file is resaved."""
from pathlib import Path
import bpy as b,sys
s=b.context.scene
root=Path(__file__).resolve().parent
draft='draft' in sys.argv
def clean(path):
    raw=path.read_bytes()
    chunks=[raw[:8]];i=8
    while i<len(raw):
        j=i+12+int.from_bytes(raw[i:i+4],'big')
        if raw[i+4:i+8] not in {b'tEXt',b'iTXt',b'zTXt'}:chunks.append(raw[i:j])
        i=j
    assert i==len(raw) and chunks[-1][4:8]==b'IEND'
    path.write_bytes(b''.join(chunks))
for label,cam,width,height in [('01-room','01  Listening room',1472,920),('02-alignment','02  Alignment',1184,888),('03-bench','03  Bench',1280,864),('04-ruler','04  Ruler',2040,840)]:
    if 'first' in sys.argv and label!='01-room':continue
    if label=='04-ruler':
        c=s.objects['00  MEASUREMENT']
        c['Range m']=3.95;c['Height m']=1.78
        c.update_tag();b.context.view_layer.update()
    s.camera=s.objects[cam]
    s.render.resolution_x=width;s.render.resolution_y=height
    s.render.resolution_percentage=46 if draft else 100
    s.cycles.samples=4 if draft else 16
    path=(root.parent if draft else root)/(label+'.png')
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)
    clean(path)

