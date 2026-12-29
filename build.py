"""QUIET ROOM 09 | A stereophonic workshop study in ash, walnut and indigo.
Blender 4.5 LTS, stock tools only. Units in metres.
"""
import bpy as b, math, sys, random, struct, re
from pathlib import Path
from mathutils import Vector
from math import cos,sin,tau,pi
root=Path(__file__).resolve().parent
rng=random.Random(91)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='Quiet Room 09'
s.unit_settings.system='METRIC'
s.unit_settings.length_unit='METERS'
def group(name):
    global g
    g=b.data.collections.new(name)
    s.collection.children.link(g)
P=None
def add(name,data,loc=(0,0,0)):
    o=b.data.objects.new(name,data)
    g.objects.link(o)
    if P:o.parent=P
    o.location=loc
    return o
def color(h):
    def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return tuple(lin(int(h[i:i+2],16)/255) for i in (0,2,4))+(1.,)
def material(name,h,r=.49,m=0):
    a=b.data.materials.new(name)
    a.diffuse_color=color(h)
    a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=color(h)
    p.inputs['Metallic'].default_value=m
    p.inputs['Roughness'].default_value=r
    return a
def grain(name,h1,h2,scale,r=.53):
    a=material(name,h2,r)
    nd=a.node_tree.nodes.new
    ln=a.node_tree.links.new
    uv=nd('ShaderNodeTexCoord');uv.location=(-1150,10)
    mult=nd('ShaderNodeVectorMath');mult.operation='MULTIPLY';mult.location=(-960,10)
    mult.inputs[1].default_value=scale
    ln(uv.outputs['Object'],mult.inputs[0])
    noise=nd('ShaderNodeTexNoise');noise.location=(-740,10)
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=4.
    noise.inputs['Roughness'].default_value=.67
    noise.inputs['Distortion'].default_value=.32
    ln(mult.outputs[0],noise.inputs['Vector'])
    ramp=nd('ShaderNodeValToRGB');ramp.location=(-470,110)
    ramp.color_ramp.elements[0].position=.25
    ramp.color_ramp.elements[0].color=color(h1)
    ramp.color_ramp.elements[1].position=.79
    ramp.color_ramp.elements[1].color=color(h2)
    ln(noise.outputs[0],ramp.inputs[0])
    p=a.node_tree.nodes.get('Principled BSDF')
    ln(ramp.outputs[0],p.inputs['Base Color'])
    bump=nd('ShaderNodeBump');bump.location=(-410,-180)
    bump.inputs['Strength'].default_value=.16
    bump.inputs['Distance'].default_value=.002
    ln(noise.outputs[0],bump.inputs['Height'])
    ln(bump.outputs[0],p.inputs['Normal'])
    return a
def glow(name,h,v):
    a=material(name,h)
    p=a.node_tree.nodes['Principled BSDF']
    p.inputs['Emission Color'].default_value=color(h)
    p.inputs['Emission Strength'].default_value=v
    return a
oak=grain('Quarter sawn ash','9a623e','efc88d',(23,30,1.5))
walnut=grain('American walnut','3d1c14','a65731',(21,24,1.6),.32)
ply=grain('Amber birch','a45d2d','e8ae65',(3,32,26),.39)
floors=[grain('Smoked oak '+str(i),a,h,(1.6,31,18),.44) for i,(a,h) in enumerate([
 ('493224','ba8052'),('58402c','bd8b60'),('57321f','ab734f'),('593825','c68d5c')])]
indigo=grain('Midnight wool','0b1623','304964',(90,90,90),.91)
slate=grain('Denim wool','172c42','466078',(90,90,90),.91)
felt=material('Damping felt','101a26',.9)
black=material('Satin black','14191e',.38,.26)
rubber=material('Vulcanized rubber','151417',.77)
gun=material('Gunmetal','434c53',.3,.66)
metal=material('Brushed aluminium','c1c7c8',.24,.82)
gold=material('Champagne','e0ad60',.28,.72)
orange=material('Signal orange','f86228',.32,.21)
paper=material('Bone enamel','f5e0bc',.38,.07)
blue=material('Lacquered petrol','1b4150',.4)
white=glow('Warm diffuser','ffd79b',4)
live=glow('On air','ff6628',2.4)
mint=glow('Trace','9cfadc',1.8)
lcd=glow('Instrument panel','143641',.5)
glass=material('Studio glass','3c6e7b',.18,.35)
nt=glass.node_tree
mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(310,100)
trans=nt.nodes.new('ShaderNodeBsdfTransparent');trans.location=(10,300)
mix.inputs[0].default_value=.915
nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
nt.links.new(trans.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
nt.nodes['Material Output'].location=(540,100)
def geom(name,mat,loc,v,f,bev=0,sm=False):
    me=b.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.update()
    me.materials.append(mat)
    o=add(name,me,loc)
    if sm:
        for a in me.polygons:a.use_smooth=True
    if bev:
        d=o.modifiers.new('Edge radius','BEVEL')
        d.width=bev;d.segments=3 if bev>.006 else 2
        d.harden_normals=True
        if sm:
            d=o.modifiers.new('Face normals','WEIGHTED_NORMAL')
            d.keep_sharp=True
    return o
def block(name,mat,loc,size,bev=.004):
    x,y,z=(i*.5 for i in size)
    return geom(name,mat,loc,[(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
                [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],bev)
def array(o,n,delta):
    d=o.modifiers.new('Pitch','ARRAY');d.count=n
    d.use_relative_offset=False;d.use_constant_offset=True
    d.constant_offset_displace=delta
    return o
def tube(name,mat,loc,r,h,axis='Z',bev=.002,N=40):
    verts=[(r*cos(tau*j/N),r*sin(tau*j/N),z*h*.5) for z in (-1,1) for j in range(N)]
    polys=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
    ob=geom(name,mat,loc,verts,polys,bev,True)
    if axis=='X':ob.rotation_euler.y=pi/2
    if axis=='Y':ob.rotation_euler.x=pi/2
    return ob
def line(name,mat,pts,r=.005,arc=False):
    cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D'
    cu.resolution_u=16;cu.bevel_depth=r;cu.bevel_resolution=3
    sp=cu.splines.new('NURBS' if arc else 'POLY')
    handles=sp.points
    handles.add(len(pts)-1)
    for p,v in zip(handles,pts):p.co=(*v,1)
    if arc:
        sp.order_u=3
        sp.use_endpoint_u=True
    cu.materials.append(mat)
    return add(name,cu)
def font(name,mat,txt,loc,size,side='back',space=1):
    fo=b.data.curves.new(name,'FONT')
    fo.body=txt;fo.size=size
    fo.align_x='CENTER';fo.align_y='CENTER'
    fo.space_character=space;fo.extrude=.0012
    fo.materials.append(mat)
    ob=add(name,fo,loc)
    if side!='floor':ob.rotation_euler=(pi/2,0,{'back':0,'west':pi/2,'east':-pi/2}[side])
    return ob
def lamp(name,loc,to,power,shade,size,alt=0):
    a=b.data.lights.new(name,'AREA');a.energy=power;a.color=color(shade)[:3];a.shape='RECTANGLE' if alt else 'DISK'
    a.size=size
    if alt:a.size_y=alt
    ob=add(name,a,loc)
    ob.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return ob
group('00   Edit the two targets')
ctl=add('00  MEASUREMENT',None)
ctl.empty_display_type='PLAIN_AXES';ctl.empty_display_size=.15
for key,value,lo,hi,desc in [('Range m',3.46,2.40,4.60,'From speaker datum to capsule face along X'),
                              ('Height m',1.68,1.24,1.90,'Capsule centre above floor')]:
    ctl[key]=value
    ctl.id_properties_ui(key).update(min=lo,max=hi,description=desc,soft_min=lo,soft_max=hi)
def drive(o,prop,index,expr):
    d=o.driver_add(prop,index).driver;d.type='SCRIPTED'
    for symbol,key in [('r','Range m'),('h','Height m')]:
        if symbol not in expr:continue
        v=d.variables.new();v.name=symbol;v.type='SINGLE_PROP'
        v.targets[0].id=ctl;v.targets[0].data_path='["'+key+'"]'
    d.expression=expr
group('01   Shell and smoked oak floor')
block('Floor bed',black,(0,1,-.101),(11.1,11.5,.16))
for i in range(48):
    y=-4.45+(i+.5)*.24
    x=-5.4
    while x<5.399:
        w=min(5.4-x,rng.uniform(.55,2.65) if x==-5.4 else rng.uniform(1.86,2.74))
        if 0<5.4-x-w<.42:w=5.4-x
        block('Oak floorboard',rng.choice(floors),(x+w/2,y,-.0105),(w-.0018,.239,.021),.0012)
        x+=w
block('Ceiling',felt,(0,1,4.35),(11,11.46,.2))
for sign in [-1,1]:
    block('Side shell',felt,(sign*5.48,1.1,2.125),(.16,11.15,4.25),.001)
block('Rear wall',felt,(0,-4.53,2.125),(10.8,.16,4.25))
block('Control wall',blue,(0,6.64,2.125),(10.8,.16,4.25))
# Bay between the two spaces. Clear opening X=-0.48..3.78 and Z=1.03..2.83.
for x,w in [(-2.94,4.92),(4.59,1.62)]:block('Double wall',felt,(x,4.37,2.125),(w,.22,4.25))
for z,h in [(.515,1.03),(3.54,1.42)]:block('Sill wall',felt,(1.65,4.37,z),(4.26,.22,h))
for y in [-4.39,4.17]:block('Oak skirting',walnut,(0,y,.072),(10.72,.10,.144))
group('02   Acoustic foam and diffusion')
# Rounded ridges in alternating directions, each tile contains three actual prisms.
def tile(name,mat,loc,vert=False):
    v=[];f=[]
    for i in range(3):
        u=(i-1)*.214
        profile=[(-.106,0),(.106,0),(.013,.281),(-.013,.281)]
        j=len(v)
        for t in (-.319,.319):
            for a,d in profile:v.append((d,t,a+u) if not vert else (d,a+u,-t))
        for k in range(4):f.append(tuple(j+b for b in (k,(k+1)%4,(k+1)%4+4,k+4)))
        f.append(tuple(j+b for b in (3,2,1,0)));f.append(tuple(j+b for b in (4,5,6,7)))
    return geom(name,mat,loc,v,f,.003)
for side in (-1,1):
    for a in [0,1]:
        for d in [0,1]:
            ob=tile('Anechoic wedge',slate if a==d else indigo,(-side*5.399,(-3.575+a*.65)*side,.49+d*.65),a==d)
            array(array(ob,6,(0,1.3,0)),3,(0,0,1.30))
            if side<0:ob.rotation_euler.z=pi
# Full height corner diffusers, irregular depths.
for j in range(22):
    depth=.10+((j*j)%23)*.014
    x=-5.014+j*.103
    block('Quadratic diffuser',oak if j%4 else walnut,(x,4.26-depth/2,2.145),(.091,depth,4),.005)
for x in [-2.70,-.59,3.90]:
    block('Black reveal',black,(x,4.19,2.155),(.116,.14,3.98))
    block('Vertical amber line',white,(x,4.113,2.15),(.015,.014,3.91))
block('Plaque field',walnut,(-1.643,4.20,2.14),(1.978,.12,4.01),.012)
for j in range(4):
    block('Plaque seam',black,(-1.643,4.137,.95+j*.811),(1.954,.005,.005),.001)
font('Bay number',paper,'09',(-1.64,4.128,2.30),1.12)
font('Studio mark',paper,'QUIET ROOM',(-1.64,4.125,1.33),.155,space=1.26)
for i,h in enumerate([.088,.165,.302,.125,.265,.40,.221,.089,.194]):
    block('Signal glyph',gold,(-2.15+i*.1275,4.123,3.155),(.049,.031,h),.014)
for j in range(2):
    for q in range(3):
        array(block('Window slat',oak,(-.44,4.192,.279+q*.278+j*2.787),(.057,.093,.252),.005),53,(.08,0,0))
array(block('Window slat top',oak,(-.44,4.192,3.979),(.057,.093,.45)),53,(.08,0,0))
# Right-hand acoustic exit door and narrow vision glass.
block('Jamb',walnut,(4.58,4.157,1.39),(1.34,.19,2.78),.023)
block('Sound door',blue,(4.58,4.045,1.36),(1.17,.081,2.68),.024)
block('Door inset',gun,(4.43,3.997,1.72),(.38,.04,.79),.019)
block('Vision panel',black,(4.43,3.964,1.72),(.314,.028,.716),.012)
tube('Handle',metal,(4.948,3.914,1.16),.022,.47)
for z in (.95,1.37):tube('Mount',gun,(4.948,3.954,z),.028,.107,'Y')
font('Exit',paper,'EXIT',(4.58,4.13,3.05),.19)
# Five suspended acoustic clouds, golden edge lighting
for i in range(5):
    y=-3.39+i*1.646
    block('Ceiling raft',walnut,(0,y,4.137),(9.87,1.44,.19),.031)
    array(block('Ash lath',oak,(0,y-.63,4.012),(9.78,.086,.076)),11,(0,.126,0))
    block('Light channel',black,(0,y+.802,4.107),(9.70,.169,.208))
    block('Ceiling ribbon',white,(0,y+.802,3.996),(9.58,.105,.016))
# Sealed service door on south return
for i in (0,1,2,4,5,6):
    block('Return panel',indigo,(-4.51+i*1.50,-4.34,2.1),(1.433,.18,3.69),.05)
block('Service frame',walnut,(0,-4.352,1.36),(1.415,.194,2.72),.02)
block('Service leaf',blue,(0,-4.225,1.296),(1.295,.075,2.59),.019)
block('Pressure latch',metal,(-.47,-4.135,1.19),(.137,.121,.28),.017)
block('Door bar',gold,(0,-4.098,1.19),(.951,.071,.06),.017)
block('Service light',white,(0,-4.32,2.89),(.51,.197,.096),.02)

group('03   Isolated control room')
block('Acoustic glass',glass,(1.65,4.349,1.93),(4.258,.025,1.799),.001)
for x in [-.49,3.79]:
    block('Walnut window stile',walnut,(x,4.311,1.93),(.166,.457,1.999),.012)
    block('Inner seal',gun,(x,4.074,1.93),(.117,.026,1.91))
for z in [1.03,2.83]:
    block('Walnut window sill',ply,(1.65,4.288,z),(4.132,.505,.119),.015)
    block('Gasket',gun,(1.65,4.06,z),(4.14,.068,.076))
block('Inner mullion',gun,(2.935,4.297,1.93),(.046,.056,1.721))
block('Console',walnut,(1.665,5.184,1.023),(3.94,.78,.109),.023)
for x in [.02,1.67,3.25]:
    block('Console leg',gun,(x,5.184,.485),(.12,.715,.97))
for x in (.717,1.988):
    block('Monitor foot',gun,(x,5.262,1.105),(.434,.28,.049))
    block('Monitor neck',black,(x,5.364,1.277),(.11,.107,.329))
    block('Oscilloscope bezel',black,(x,5.209,1.553),(1.18,.083,.66),.022)
    block('Oscilloscope face',lcd,(x,5.162,1.553),(1.09,.01,.577))
    array(block('Scope grid',blue,(x,5.154,1.305),(1.054,.003,.004),0),9,(0,0,.061))
    array(block('Scope grid',blue,(x-.49,5.154,1.55),(.003,.003,.489),0),17,(.061,0,0))
    if x<1:
        for i in range(2):
            line('Illustrative sweep',[mint,live][i],[(x-.5+j/125,5.144,1.655-i*.23+.088*cos(.5*j+.0022*j*j+i)*sin(j*.079)) for j in range(126)],.007)
    else:
        for j in range(31):
            h=.07+.36*abs(sin(j*.33)*cos(.113*j))
            block('Synthetic band',mint if j<25 else live,(x-.48+j*.032,5.144,1.31+h/2),(.022,.007,h),.001)
    block('Console strip',gun,(x,4.907,1.145),(1.175,.209,.12))
    array(block('Fader',paper,(x-.512,4.856,1.212),(.029,.04,.019)),15,(.073,0,0))
    array(block('VU',live,(x-.497,4.795,1.155),(.033,.013,.011)),15,(.071,0,0))
block('Instrument shelf',gun,(3.269,5.318,1.649),(.576,.478,1.14),.014)
for j in range(6):
    z=1.19+j*.172
    block('Signal unit',black,(3.269,5.074,z),(.526,.031,.148))
    block('Level meter',mint,(3.161,5.052,z),(.134,.015,.026))
    array(tube('Dial',metal,(3.31,5.026,z),.033,.078,'Y'),3,(.085,0,0))
    array(tube('Leds',live,(3.071,5.047,z-.034),.006,.012,'Y',.001,12),4,(0,.021,0))
array(block('Rear fins',oak,(-.712,6.499,2.55),(.039,.121,2.76)),68,(.08,0,0))
block('Control sign',blue,(1.41,6.374,2.42),(2.25,.15,.468),.028)
font('Control lettering',paper,'MONITOR  /  A',(1.41,6.286,2.42),.191,space=1.16)
block('Control light',white,(1.689,5.968,2.946),(3.605,.114,.079),.013)
for x in (.4,2.95):tube('Cable fixture',gun,(x,5.968,3.618),.007,1.264)
# Enclosed benchtop chair
tube('Swivel base',gun,(1.361,5.925,.05),.317,.085)
tube('Chair stem',black,(1.361,5.925,.42),.053,.711)
block('Cushion',blue,(1.361,5.925,.82),(.512,.439,.112),.051)
block('Chair back',blue,(1.361,6.116,1.119),(.512,.087,.501),.043)

group('04   Reference source')
# Source points down +X. The reference plane x = -2.22 runs through the driver flange.
for xx in (-2.839,-2.293):
    for yy in (-.422,.422):
        tube('Elastomer pad',rubber,(xx,yy,.038),.061,.076)
        tube('Leveller',gold,(xx,yy,.083),.049,.027)
block('Source foundation',gun,(-2.566,0,.144),(.812,1.129,.094),.024)
block('Stand bottom',black,(-2.566,0,.218),(.731,1.053,.054))
for y in (-.389,.389):
    block('Stand upright',black,(-2.566,y,.365),(.567,.073,.243),.013)
    block('Post face',gold,(-2.28,y,.365),(.013,.065,.20))
block('Speaker plinth',black,(-2.566,0,.536),(.755,1.074,.1),.019)
for y in (-.432,.432):block('Isolation mat',rubber,(-2.566,y,.607),(.57,.091,.042))
block('Monitor cabinet',walnut,(-2.604,0,1.336),(.685,1.02,1.416),.042)
block('Baltic trim',ply,(-2.269,0,1.336),(.042,.94,1.34),.02)
block('Monitor baffle',black,(-2.242,0,1.336),(.022,.905,1.311),.01)
# Molded cone. Rings are ordered from the centre towards the outside.
def horn(name,mat,x,y,z,profile,ratio=1,N=96):
    verts=[(u,r*cos(tau*j/N),ratio*r*sin(tau*j/N)) for r,u in profile for j in range(N)]
    faces=[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(len(profile)-1) for j in range(N)]
    return geom(name,mat,(x,y,z),verts,faces,0,True)
for z,r,d,x,mat in [(1.102,.368,.021,-2.22,metal),(1.102,.352,.039,-2.205,rubber),(1.102,.275,.042,-2.203,black)]:
    tube('Driver flange',mat,(x,0,z),r,d,'X',.005,80)
horn('Paper diaphragm',gun,-2.18,0,1.102,[(.01,.006),(.081,.014),(.121,.024),(.249,.076),(.272,.08)])
horn('Roll surround',rubber,-2.18,0,1.102,[(.266,.078),(.275,.088),(.285,.091),(.299,.086),(.306,.068),(.312,.039),(.321,-.007)])
horn('Dust cover',black,-2.18,0,1.102,[(.0001,.084),(.035,.079),(.068,.064),(.089,.04),(.107,.021)])
horn('Cone reveal',gold,-2.18,0,1.102,[(.259,.078),(.262,.082),(.265,.082),(.268,.077)])
for j in range(10):
    y=.336*cos(j*tau/10);z=1.102+.336*sin(j*tau/10)
    tube('Driver mounting screw',metal,(-2.183,y,z),.010,.009,'X',.001,12)
    tube('Hex socket',black,(-2.178,y,z),.005,.004,'X',0,6)
# Burnished copper elliptical waveguide
horn('Elliptical guide',gold,-2.22,0,1.68,[(.04,.005),(.071,.007),(.118,.014),(.206,.031),(.276,.068),(.321,.096),(.344,.104),(.362,.099),(.379,.071),(.39,-.01)],.461)
tube('Throat',gun,(-2.205,0,1.68),.047,.031,'X',.006)
tube('Phase plug',black,(-2.186,0,1.68),.032,.017,'X')
for y in (-.371,.371):
    tube('Port trim',gun,(-2.221,y,.791),.065,.027,'X')
    tube('Vent',rubber,(-2.201,y,.791),.053,.014,'X')
for y in (-.405,.405):
    for z in (1.901,.725):
        tube('Cap screw',metal,(-2.22,y,z),.009,.02,'X',.001,8)
block('Maker plate',gold,(-2.22,0,1.923),(.023,.281,.064))
font('Label',black,'REF  01',(-2.206,0,1.922),.041,'west',1.11)
# Service panel on rear of cabinet
block('Amplifier plate',gun,(-2.951,0,1.313),(.024,.66,1.162),.011)
block('Driver back',black,(-2.966,0,1.482),(.018,.553,.707),.008)
array(block('Heat sink',gun,(-2.997,-.239,1.482),(.058,.017,.623),.004),14,(0,.0368,0))
block('Input face',black,(-2.972,0,.943),(.026,.541,.283),.009)
for y in (-.291,.291):
    for z in (.779,1.849):tube('Plate fastener',metal,(-2.967,y,z),.013,.01,'X',.001,6)
for y in (-.156,.156):
    tube('Gain pot',rubber,(-3.002,y,.976),.052,.046,'X')
    tube('Gain dial',metal,(-3.034,y,.976),.041,.025,'X')
    block('Dial notch',black,(-3.049,y,1.),(.006,.006,.026),.001)
    for k in range(11):
        a=pi*(k*.15-.25)
        tube('Dial index',paper,(-2.99,y+.069*cos(a),.976+.069*sin(a)),.004,.01,'X',.0006,10)
tube('Pilot',live,(-2.991,0,1.038),.011,.012,'X')
tube('Source socket',gold,(-2.997,0,.894),.051,.04,'X')
tube('Source plug',rubber,(-3.042,0,.894),.035,.078,'X')
tube('Source collar',metal,(-3.06,0,.894),.036,.012,'X')
font('Source text',paper,'S I G N A L',(-2.99,0,.998),.028,'east')
line('Speaker cable',black,[(-3.077,0,.894),(-3.259,-.076,.67),(-3.189,-.152,.078),(-3.252,.024,.014),(-3.462,.526,.014),(-4.696,.64,.017),(-4.932,3.379,.02),(-4.93,3.885,.176)],.013,True)
block('Signal wall box',black,(-4.93,3.991,.167),(.143,.243,.181),.013)

group('05   Index rail')
# Alignment marks and inlaid outline.
for y in (-.69,.69):
    block('Test boundary',paper,(-.131,y,.001),(6.392,.017,.002),0)
for x in (-3.327,3.065):
    block('Test end',paper,(x,0,.001),(.018,1.394,.002),0)
for r in (1.19,1.252):
    line('Source radius',gold,[(-2.22+r*cos(i*.015),r*sin(i*.015),.003) for i in range(-11,35)],.0026)
for x in (-.842,2.55):
    for y in (-.146,.146):
        tube('Pad',rubber,(x,y,.038),.065,.076)
        tube('Shim',gold,(x,y,.082),.045,.012)
    block('Cross member',gun,(x,0,.108),(.193,.414,.04))
block('Rail bed',black,(.81,0,.157),(4.30,.43,.058),.01)
block('Track datum',gold,(.81,-.218,.156),(4.278,.01,.036),.001)
for y in (-.148,.148):
    block('Guide footing',gun,(.81,y,.2),(4.208,.062,.028))
    tube('Hardened rail',metal,(.81,y,.233),.024,4.209,'X')
for x in (-1.276,2.896):block('End stop',orange,(x,0,.266),(.064,.414,.157),.015)
block('Scale bed',blue,(.832,-.418,.002),(4.274,.374,.004),.001)
array(block('Scale tenth',paper,(-1.22,-.297,.005),(.006,.116,.002),0),42,(.1,0,0))
for k in range(1,10):
    span=.089 if k==5 else .048
    array(block('Fine graduation',paper,(-1.22+.01*k,-.244-span*.5,.005),(.004 if k==5 else .0022,span,.002),0),41,(.1,0,0))
array(block('Index mark',orange,(-1.22,-.392,.005),(.017,.075,.002),0),9,(.5,0,0))
for i in range(9):
    font('Metres',paper,'%.1f'%(1+i*.5),(-1.22+.5*i,-.504,.006),.122,'floor')
font('Datum caption',paper,'X    /    METRES',(-2.192,-.97,.003),.161,'floor',1.2)
for x in (-.59,1.50):
    for y in (-.147,.147):tube('Bed fixing',metal,(x,y,.19),.014,.016,'Z',.001,8)

group('06   Range carriage')
car=add('Range carriage',None)
car.empty_display_size=.18
drive(car,'location',0,'r-1.97')
P=car
block('Slide plate',blue,(0,0,.307),(.392,.453,.075),.012)
for x in (-.112,.112):
    for y in (-.148,.148):
        block('Glide bearing',black,(x,y,.241),(.116,.093,.067),.015)
        tube('Slide bolt',metal,(x,y,.351),.018,.017,'Z',.003,8)
block('Carriage trim',gold,(0,-.232,.304),(.368,.014,.041),.006)
block('Lock switch',black,(.111,-.249,.305),(.069,.029,.042),.007)
tube('Index light',live,(.111,-.268,.304),.011,.012,'Y')
block('Index arm',orange,(-.125,-.218,.362),(.273,.031,.035),.008)
line('Index pointer',orange,[(-.25,-.223,.36),(-.25,-.293,.334),(-.25,-.338,.017)],.012)
tube('Mast foot',gun,(0,0,.38),.136,.071,bev=.006)
tube('Foot ring',gold,(0,0,.414),.124,.016)
tube('Lower sleeve',black,(0,0,.712),.046,.591,bev=.006)
tube('Lock collar',gun,(0,0,1.024),.065,.115,bev=.009)
tube('Lock stripe',orange,(0,0,1.041),.067,.017)
tube('Tensioner',gold,(0,-.081,1.021),.026,.048,'Y')
tube('Grip',black,(0,-.111,1.021),.035,.024,'Y')
for z in [.535,.829]:
    block('Lead keeper',black,(.048,0,z),(.068,.044,.031),.006)
    tube('Lead tie',orange,(.07,0,z),.023,.033)
tube('Collector',black,(.143,0,.39),.025,.093)
tube('Connector band',gold,(.143,0,.423),.027,.014)
group('07   Adjustable instrument')
head=add('Height stage',None);head.empty_display_size=.08
drive(head,'location',2,'h')
P=head
tube('Sliding shaft',metal,(0,0,-.45),.024,.85)
tube('Mount pivot',gun,(0,0,-.051),.045,.095,'Y')
tube('Mount nut',gold,(0,-.06,-.051),.027,.036,'Y',.002,8)
tube('Washer',gun,(0,-.079,-.051),.017,.006,'Y',.001)
tube('Recess',black,(0,-.082,-.051),.009,.002,'Y',.0003,6)
tube('Barrel saddle',black,(0,0,0),.061,.072,'X',.006)
tube('Probe body',metal,(-.006,0,0),.037,.314,'X',.004)
for x in [-.136,-.067,.111]:tube('Mic ring',gold,(x,0,0),.039,.011,'X')
tube('Signal band',orange,(.063,0,0),.039,.022,'X')
tube('Capsule shell',gun,(-.191,0,0),.027,.063,'X')
tube('Capsule face',metal,(-.236,0,0),.024,.028,'X')
array(tube('Acoustic gap',black,(-.221,0,0),.0278,.0028,'X',.0003,24),6,(0,0,.008))
tube('End grid',black,(-.2492,0,0),.019,.002,'X',.0003)
for j in range(20):
    a=tau*j/20
    tube('Tip grille',gun,(-.2502,.015*cos(a),.015*sin(a)),.0015,.0004,'X',0,8)
for j in range(18):
    a=tau*j/18
    tube('Grip flute',gun,(-.092,.0365*cos(a),.0365*sin(a)),.0018,.028,'X',.0003,8)
tube('Status pin',black,(.1,-.037,0),.007,.004,'Y',.0005)
tube('Pilot light',mint,(.1,-.039,0),.004,.002,'Y',.0003)
font('Instrument ID',paper,'09',(-.003,-.061,0),.027)
tube('XLR plug',black,(.194,0,0),.03,.089,'X')
tube('Plug accent',orange,(.193,0,0),.032,.009,'X')
tube('Strain relief',rubber,(.254,0,0),.019,.039,'X')
P=car
lead=line('Moving cable',rubber,[(.274,0,1.68),(.402,0,1.62),(.387,0,1.41),(.181,0,1.157),(.086,0,.986),(.07,0,.835),(.07,0,.536),(.143,0,.465),(.143,0,.431)],.009,True)
for i,e in enumerate(['h','h-.053','h-.211','.63*h+.105','.29*h+.5']):
    drive(lead.data.splines[0].points[i],'co',2,e)
P=None

group('08   Light and cameras')
lamp('Overhead silk',(-.55,-1.54,3.859),(-.85,.02,1),430,'fff0d9',3.23,2.1)
lamp('Monitor side',(-3.59,1.55,3.758),(-2.23,0,1.2),215,'ffcc84',1.65,1.31)
lamp('Blue rim',(.85,2.72,3.857),(.56,-.23,1.18),321,'abcfff',2.7,1.86)
lamp('Wall wash',(-3.951,-.62,3.831),(-5.27,.61,1.5),184,'cadfff',3.52,.62)
lamp('Console softbox',(1.3,4.825,3.412),(1.43,5.25,1.31),184,'d5f0ff',2.8,.77)
lamp('Desk glow',(1.33,5.715,2.827),(1.35,6.481,2.185),72,'ffd28a',2.13,.57)
lamp('Wall number',(-1.934,3.154,3.787),(-1.62,4.121,2.076),85,'ffd392',1.57,.61)
lamp('Rear amplifier',(-4.38,-1.17,2.15),(-2.92,0,1.23),38,'ffe0bb',1.16,1.18)
lamp('Door kicker',(3.771,2.958,3.72),(4.565,4.174,1.84),48,'ffd3ac',1.15)
lamp('Collector kick',(3.92,-1.854,2.673),(1.12,0,1.25),116,'ffe0b6',1.33,2.4)
def cam(name,loc,end,f):
    ob=add(name,b.data.cameras.new(name),loc)
    ob.data.lens=f
    ob.data.clip_start=.028
    ob.rotation_euler=(Vector(end)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return ob
s.camera=cam('01  Listening room',(3.44,-4.171,1.83),(-.22,.53,1.225),23.5)
detail=cam('02  Alignment',(2.58,-.642,1.783),(1.38,-.188,1.648),48)
detail.data.dof.use_dof=True
detail.data.dof.focus_distance=(Vector(detail.location)-Vector((1.403,0,1.68))).length
detail.data.dof.aperture_fstop=4.8
cam('03  Bench',(-3.98,-4.012,1.76),(1.193,3.083,1.038),27.1)
cal=cam('04  Ruler',(-.132,-2.31,2.435),(-.132,0,.836),27)
cal.data.type='ORTHO'
cal.data.ortho_scale=7.02
s.render.engine='CYCLES'
s.cycles.device='CPU';s.cycles.max_bounces=4
s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
s.render.threads_mode='FIXED';s.render.threads=4
s.render.resolution_x=1472;s.render.resolution_y=920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//views/';s.render.use_file_extension=True
s.render.use_stamp=False
for key in s.render.bl_rna.properties:
    if key.identifier.startswith('use_stamp_') and key.type=='BOOLEAN':setattr(s.render,key.identifier,False)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.04
b.context.view_layer.objects.active=ctl;ctl.select_set(True)
for area in b.context.screen.areas:
    space=area.spaces.active
    if area.type=='VIEW_3D':
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=4
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
    if area.type=='PROPERTIES':space.context='OBJECT'
b.context.view_layer.update()
b.context.preferences.filepaths.save_version=0
# Keep factory file-browser layout portable. Clear any cached folder and padding.
for screen in b.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type=='FILE_BROWSER' and space.params:space.params.directory=b'//'
dst=root/'QuietRoom09.blend'
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=False)
raw=bytearray(dst.read_bytes())
assert raw[:9]==b'BLENDER-v'
off=12
while off<len(raw):
    kind,size=struct.unpack_from('<4sI',raw,off)
    start=off+24
    if kind==b'DATA' and size==2088:
        at=start+96
        field=raw[at:at+768].split(b'\0',1)[0]
        if field==b'//' or re.match(rb'(?:[A-Za-z]:[\\/]|/home/|/Users/)',field):
            raw[at:at+768]=b'//'.ljust(768,b'\0')
    off=start+size
assert not re.search(rb'(?i)[a-z]:[\\/]users[\\/]|/home/|/users/',raw)
dst.write_bytes(raw)
print('READY',len(s.objects),len(b.data.materials),flush=True)

