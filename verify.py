"""Original-scene / saved-answer examiner for Quiet Room 09. No builder dependency."""
import bpy as b
import sys, re, math
from collections import Counter
from pathlib import Path
from mathutils import Vector
answer='--' in sys.argv and '--answer' in sys.argv[sys.argv.index('--')+1:]
s=b.context.scene
O=s.objects
ctrl=O['00  MEASUREMENT']
initial=(3.95,1.78) if answer else (3.46,1.68)
EPS=.0001
def eq(a,t,item='scalar'):
    assert abs(a-t)<EPS,(item,a,t)
def vec(v,t,item):
    assert len(v)==len(t) and all(abs(a-b)<EPS for a,b in zip(v,t)),(item,tuple(v),t)
assert not b.data.actions and not b.data.libraries
assert not [p for p in b.utils.blend_paths(absolute=False) if p and p!='<builtin>']
if not answer:
    assert not re.search(rb'(?i)[a-z]:[\\/]users[\\/]|/home/|/users/',Path(b.data.filepath).read_bytes())
assert s.unit_settings.system=='METRIC'
eq(s.unit_settings.scale_length,1)
vec((ctrl['Range m'],ctrl['Height m']),initial,'saved controller')
assert s.camera in [O[name] for name in ('01  Listening room','02  Alignment','03  Bench','04  Ruler')]
assert O['04  Ruler'].data.type=='ORTHO'
eq(O['04  Ruler'].data.ortho_scale,7.02)
view=b.context.view_layer
assert view.use and len(s.view_layers)==1
def active(layer):
    assert not (layer.exclude or layer.holdout or layer.indirect_only or layer.hide_viewport),layer.name
    assert not layer.collection.hide_render and not layer.collection.hide_viewport,layer.name
    for child in layer.children:active(child)
active(view.layer_collection)
for ob in O:
    if ob.type in {'CAMERA','EMPTY'}:continue
    assert ob.visible_get(view_layer=view) and not ob.hide_render and not ob.hide_viewport,ob.name
    if ob.type!='LIGHT':
        assert ob.visible_camera and not ob.is_holdout,ob.name
        assert len(ob.data.materials)>0 and all(m and m.use_nodes for m in ob.data.materials),ob.name
    if ob.type=='MESH':assert len(ob.data.polygons)>0,ob.name
    for mod in ob.modifiers:assert mod.show_render and mod.show_viewport,(ob.name,mod.name)
    if ob.type=='LIGHT': assert ob.data.energy>0,ob.name
car=O['Range carriage'];head=O['Height stage']
assert head.parent==car and not car.parent
assert len(car.children)==29 and len(head.children)==59
for obj in b.data.collections['06   Range carriage'].objects:
    if obj!=car:assert obj.parent==car,obj.name
for obj in b.data.collections['07   Adjustable instrument'].objects:
    if obj!=head:assert obj.parent==(car if obj.name=='Moving cable' else head),obj.name
for obj in b.data.collections['04   Reference source'].objects:assert not obj.parent,obj.name
for key in ('Monitor cabinet','Monitor baffle','Driver flange','Speaker plinth','Source foundation','Rail bed','Acoustic glass','Scale bed','Control sign','Elliptical guide','Paper diaphragm','Index pointer','Moving cable','Lead keeper','Mount pivot','Strain relief','Probe body','Slide plate','Lock collar','XLR plug','Capsule face'):
    assert key in O,key
drivers=[f for owner in [*O,*b.data.curves] if owner.animation_data for f in owner.animation_data.drivers]
assert len(drivers)==7 and all(not f.mute for f in drivers)
assert all(var.targets[0].id==ctrl for f in drivers for var in f.driver.variables)
mods=Counter(m.type for ob in O for m in ob.modifiers)
assert mods['ARRAY']>=62 and mods['BEVEL']>=629
print('QUIET ROOM',b.app.version_string,len(O),'objects',len(b.data.materials),'materials',len(drivers),'drivers',dict(mods),flush=True)
fixed={}
rest={}

def check(r,h,first=False):
    if not first:
        ctrl['Range m']=r;ctrl['Height m']=h
        ctrl.update_tag();view.update()
    deps=b.context.evaluated_depsgraph_get()
    def obj(key):return O[key].evaluated_get(deps)
    def points(key):
        ob=obj(key);mw=ob.matrix_world.copy()
        mesh=ob.to_mesh()
        xyz=[mw@v.co for v in mesh.vertices]
        ob.to_mesh_clear()
        return xyz
    def bounds(key):
        xyz=points(key)
        return tuple(min(v[i] for v in xyz) for i in range(3)),tuple(max(v[i] for v in xyz) for i in range(3))
    def box(key,pos,dims=None):
        lo,hi=bounds(key)
        vec([(u+v)/2 for u,v in zip(lo,hi)],pos,key)
        if dims:vec([v-u for u,v in zip(lo,hi)],dims,key+' size')
    axis=r-1.97
    tip=r-2.22
    assert all(f.is_valid for f in drivers)
    ruler=obj('04  Ruler')
    vec(ruler.matrix_world.translation,(-.132,-2.31,2.435),'calibration camera')
    rot=ruler.matrix_world.to_3x3()
    vec(rot@Vector((0,0,-1)),Vector((0,2.31,-1.599)).normalized(),'calibration direction')
    vec(rot@Vector((1,0,0)),(1,0,0),'camera roll')
    vec((ruler.data.shift_x,ruler.data.shift_y),(0,0),'film shift')
    eq(ruler.data.ortho_scale,7.02)
    # A correct projection also needs the original visible depth and square pixels.
    eq(ruler.data.clip_start,.028,'calibration near clip')
    eq(ruler.data.clip_end,1000.,'calibration far clip')
    assert ruler.data.sensor_fit=='AUTO','calibration sensor fit'
    eq(s.render.pixel_aspect_x/s.render.pixel_aspect_y,1.,'square render pixels')
    assert not s.render.use_border,'partial render border'
    vec(obj('Range carriage').matrix_world.translation,(axis,0,0),'carriage origin')
    vec(obj('Height stage').matrix_world.translation,(axis,0,h),'vertical stage')
    box('Source foundation',(-2.566,0,.144),(.812,1.129,.094))
    box('Speaker plinth',(-2.566,0,.536),(.755,1.074,.1))
    box('Monitor cabinet',(-2.604,0,1.336),(.685,1.02,1.416))
    box('Driver flange',(-2.22,0,1.102),(.021,.736,.736))
    box('Rail bed',(.81,0,.157),(4.30,.43,.058))
    box('Hardened rail',(.81,-.148,.233),(4.209,.048,.048))
    box('Hardened rail.001',(.81,.148,.233),(4.209,.048,.048))
    box('Console',(1.665,5.184,1.023),(3.94,.78,.109))
    box('Acoustic glass',(1.65,4.349,1.93),(4.258,.025,1.799))
    box('Scale bed',(.832,-.418,.002),(4.274,.374,.004))
    box('Scale tenth',(.83,-.297,.005),(4.106,.116,.002))
    box('Index mark',(.78,-.392,.005), (4.017,.075,.002))
    for k in range(1,10):
        name='Fine graduation'+('.%03d'%(k-1) if k>1 else '')
        span=.089 if k==5 else .048
        width=.004 if k==5 else .0022
        box(name,(.78+.01*k,-.244-span*.5,.005),(4+width,span,.002))
        xx=sorted(set(round(v.x,4) for v in points(name)))
        assert len(xx)==82,name
        for i in range(41):
            eq((xx[2*i]+xx[2*i+1])/2,-1.22+.01*k+.1*i,name)
    box('Slide plate',(axis,0,.307),(.392,.453,.075))
    box('Lower sleeve',(axis,0,.712),(.092,.092,.591))
    box('Sliding shaft',(axis,0,h-.45),(.048,.048,.85))
    box('Mount pivot',(axis,0,h-.051))
    box('Probe body',(axis-.006,0,h),(.314,.074,.074))
    box('XLR plug',(axis+.194,0,h))
    box('Strain relief',(axis+.254,0,h))
    box('Capsule face',(axis-.236,0,h),(.028,.048,.048))
    lo,hi=bounds('Capsule face')
    eq(lo[0],tip,'front face excluding grille')
    sh=bounds('Sliding shaft')
    assert sh[0][2] > bounds('Slide plate')[1][2] and sh[0][2]<bounds('Lock collar')[1][2]
    up=obj('Index pointer')
    end=up.matrix_world@up.data.splines[0].points[-1].co.to_3d()
    vec(end,(tip,-.338,.017),'pointer tip')
    cable=obj('Moving cable')
    spline=cable.data.splines[0]
    assert spline.type=='NURBS' and spline.use_endpoint_u
    for index,x,z in [(0,.274,h),(1,.402,h-.053),(2,.387,h-.211),(3,.181,.63*h+.105),(4,.086,.29*h+.5),(-1,.143,.431)]:
        vec(cable.matrix_world@spline.points[index].co.to_3d(),(axis+x,0,z),'cable control '+str(index))
    cv=points('Moving cable')
    peak=max(v.z for v in cv)
    assert h<=peak<h+.011 and min(v.z for v in cv)>.419,('cable extent',peak)
    # Confirm runtime transforms of every component, including tiny grill wires.
    for ob in O:
        q=obj(ob.name).matrix_world.copy()
        if ob==car or ob.parent==car or ob.parent==head:
            q.translation-=Vector((axis,0,h if ob==head or ob.parent==head else 0))
            d=rest
        else:d=fixed
        tup=tuple(k for row in q for k in row)
        if first:d[ob.name]=tup
        else:vec(tup,d[ob.name],ob.name+' relative pose')
    print('PASS',r,h,'tip',round(tip,4),'axis',round(axis,4),'shaft floor',round(sh[0][2],4),'cable top',round(peak,4),flush=True)
check(*initial,first=True)
for case in [(2.4,1.24),(4.6,1.90),(2.4,1.90),(4.6,1.24),(3.95,1.78),(3.46,1.68),initial]:check(*case)
print('PASS saved', 'answer' if answer else 'source','and full motion checks; returned to saved settings')
