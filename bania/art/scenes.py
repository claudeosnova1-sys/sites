"""Временная графика для первого экрана: парная с печью и зимний Днепр.
Запуск: python scenes.py <hot|cold|summer|still|prytulok|silver|mayachok|bilyi> <wide|tall|split|card> <out.png> [scale%] [samples]
Нужен Python 3.13 и пакет bpy 5.2."""
import bpy, sys, math, random
from mathutils import Vector
scene_name, shape, out = sys.argv[1:4]
scale = int(sys.argv[4]) if len(sys.argv) > 4 else 100
spp = int(sys.argv[5]) if len(sys.argv) > 5 else 96
R = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = bpy.context.collection

def lin(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)) + (1,)

def mat(name, col, rough=.6, metal=0, emit=None, strength=0, bump=None, col2=None, scale=(1,1,1), nscale=4, detail=8, bstr=.3, trans=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans
    if emit: b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = strength
    if col2 or bump:
        tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); no = n.new('ShaderNodeTexNoise')
        oi = n.new('ShaderNodeObjectInfo'); ad = n.new('ShaderNodeVectorMath')
        l.new(tc.outputs['Object'], ad.inputs[0]); l.new(oi.outputs['Random'], ad.inputs[1])
        mu = n.new('ShaderNodeVectorMath'); mu.operation='SCALE'; mu.inputs['Scale'].default_value = 30
        l.new(oi.outputs['Random'], mu.inputs[0]); l.new(mu.outputs[0], ad.inputs[1])
        l.new(ad.outputs[0], mp.inputs[0]); mp.inputs['Scale'].default_value = scale
        l.new(mp.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = nscale; no.inputs['Detail'].default_value = detail
        if col2:
            cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.33; cr.color_ramp.elements[1].position=.68
            cr.color_ramp.elements[0].color = lin(col); cr.color_ramp.elements[1].color = lin(col2)
            hs = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange')
            mr.inputs['To Min'].default_value=.65; mr.inputs['To Max'].default_value=1.2
            l.new(oi.outputs['Random'], mr.inputs['Value']); l.new(mr.outputs[0], hs.inputs['Value'])
            l.new(no.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], hs.inputs['Color']); l.new(hs.outputs[0], b.inputs['Base Color'])
        if bump:
            bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bstr; bp.inputs['Distance'].default_value = bump
            l.new(no.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal'])
    return m

def finish(o, m, bevel=0, smooth=False):
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('b','BEVEL'); b.width = bevel; b.segments = 3
    if smooth: o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons))
    return o
def box(c, s, m, bevel=.008, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object
    o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return finish(o, m, bevel)
def cyl(c, r, h, m, rot=(0,0,0), v=40, r2=None, bevel=0):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r if r2 is None else r2, depth=h, location=c, rotation=rot)
    o = finish(bpy.context.object, m, bevel, True); 
    e = o.modifiers.new('e','EDGE_SPLIT'); return o
def light(kind, c, power, col, size=.5, rot=(0,0,0)):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = lin(col)[:3]
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('l', d); o.location = c; o.rotation_euler = rot; C.objects.link(o); return o
def rock(c, r, m, sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=c, rotation=[R.random()*6 for _ in range(3)])
    o = bpy.context.object; o.scale = (1, R.uniform(.7,1), R.uniform(.55,.8))
    t = bpy.data.textures.new('t','CLOUDS'); t.noise_scale = r*1.1
    d = o.modifiers.new('d','DISPLACE'); d.texture = t; d.strength = r*.55; d.texture_coords='GLOBAL'
    return finish(o, m, 0, True)
def cam(loc, target, lens, shift=(0,0)):
    d = bpy.data.cameras.new('c'); d.lens = lens; d.shift_x, d.shift_y = shift
    o = bpy.data.objects.new('c', d); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); S.camera = o; return d
def world(stops, strength):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); cr = n.new('ShaderNodeValToRGB')
    l.new(tc.outputs['Generated'], sx.inputs[0]); l.new(sx.outputs['Z'], cr.inputs[0]); l.new(cr.outputs[0], n['Background'].inputs[0])
    e = cr.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for i,(p,c) in enumerate(stops): e[i].position = p; e[i].color = lin(c)
    n['Background'].inputs[1].default_value = strength

def flame(c, w, h, seed):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=(math.pi/2,0,R.uniform(-.3,.3))); o = bpy.context.object
    o.scale = (w,h,1)
    m = bpy.data.materials.new('fl'); m.use_nodes = True; n,l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o.data.materials.append(m)
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'],sp.inputs[0])
    mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.2,1.1,1); mp.inputs['Location'].default_value=(seed*3.7,seed,0)
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Distortion'].default_value=1.2; no.inputs['Detail'].default_value=3
    l.new(tc.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs['Vector'])
    def M(op,a,b):
        k=n.new('ShaderNodeMath'); k.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: l.new(v,k.inputs[i])
        return k.outputs[0]
    side=M('MULTIPLY',M('ABSOLUTE',M('SUBTRACT',sp.outputs['X'],.5),0),1.5)
    v=M('SUBTRACT',M('SUBTRACT',M('MULTIPLY',no.outputs[0],1.75),M('MULTIPLY',sp.outputs['Y'],.85)),side)
    cr=n.new('ShaderNodeValToRGB'); l.new(v,cr.inputs[0]); e=cr.color_ramp.elements
    e[0].position=.12; e[0].color=lin('#a01c00'); e[1].position=.75; e[1].color=lin('#fff0b0'); k=e.new(.38); k.color=lin('#ff7a12')
    em=n.new('ShaderNodeEmission'); em.inputs[1].default_value=4.5; l.new(cr.outputs[0],em.inputs[0])
    tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); mr=n.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value=.08; mr.inputs['From Max'].default_value=.42; l.new(v,mr.inputs['Value'])
    l.new(mr.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2])
    ou=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],ou.inputs[0])

def hot():
    log = mat('log','#4a2712',.55,bump=.02,col2='#8a5128',scale=(.6,8,8),nscale=5)
    plank = mat('plank','#5a3218',.5,bump=.01,col2='#94592c',scale=(8,.5,8),nscale=4)
    wood = mat('wood','#8a5527',.45,bump=.006,col2='#c08448',scale=(.7,9,9),nscale=4)
    iron = mat('iron','#16130f',.42,.85,bump=.004,nscale=60,bstr=.25)
    stone = mat('stone','#2b2825',.75,bump=.02,col2='#66605a',nscale=9)
    slab = mat('slab','#3a342e',.8,bump=.02,col2='#6b6055',nscale=5,bstr=.5)
    brass = mat('brass','#b08440',.28,1)
    salt = mat('salt','#c8623a',.5,bump=.02,col2='#ffb08a',nscale=6,emit='#ff5a1c',strength=.16)
    leafs = [mat('leaf%d'%i,c,.6) for i,c in enumerate(['#4d5b22','#66732c','#3b491b'])]
    linen = mat('linen','#d9cdb8',.95,bump=.003,nscale=160)
    # стены из брёвен, пол, потолок
    r=.125
    for i in range(12):
        z=r+i*.225
        cyl((0,2.05,z), r*1.04, 9, log, (0,math.pi/2,0))
        for x in (-3.4,3.1): 
            o=cyl((x,0,z), r*1.04, 9, log, (0,math.pi/2,math.pi/2))
    for i in range(34): box((-3.6+i*.2,0,-.02),(.192,7,.04),plank,.006)
    for i in range(34): box((-3.6+i*.2,0,2.62),(.192,7,.04),plank,.006)
    # соляная стена за печью
    for ix in range(8):
        for iz in range(13):
            box((.42+ix*.235+(.1175 if iz%2 else 0),1.86+R.uniform(-.012,.012),.24+iz*.165),(.228,.09,.158),salt,.014)
    for x in (.24,2.44): box((x,1.82,1.26),(.07,.16,2.3),wood)
    for z,w in ((.5,16),(1.3,26),(2.15,22)):
        light('AREA',(.5,1.62,z),w*.5,'#ff8a45',.25,(-math.pi/2,0,-.5)); light('AREA',(2.3,1.62,z),w*.5,'#ff8a45',.25,(-math.pi/2,0,.5))
    light('AREA',(1.3,1.5,2.5),30,'#ff9a55',1.2,(math.radians(-35),0,0))
    # печь
    X,Y=1.3,1.12
    box((X,Y,.06),(1.5,1.1,.12),slab,.02)
    box((X,Y+.33,.72),(1.08,.12,1.2),iron); box((X-.48,Y,.72),(.12,.78,1.2),iron); box((X+.48,Y,.72),(.12,.78,1.2),iron)
    box((X,Y,.24),(1.08,.78,.24),iron); box((X,Y,1.17),(1.08,.78,.32),iron)
    f=Y-.40
    for dx in (-.41,.41): box((X+dx,f,.68),(.1,.05,.74),iron,.012)
    for z in (.36,1.0): box((X,f,z),(.92,.05,.1),iron,.012)
    for dx in (-.455,.455):
        for z in (.36,.68,1.0): cyl((X+dx*.92,f-.035,z),.014,.02,brass,(math.pi/2,0,0),16)
    cyl((X+.41,f-.075,.7),.014,.26,brass,(0,0,0),20); 
    for z in (.6,.8): cyl((X+.41,f-.045,z),.009,.07,brass,(math.pi/2,0,0),12)
    coal=mat('coal','#120a06',.9,bump=.02,nscale=12,emit='#ff4a08',strength=1.4)
    bark=mat('bark','#24130a',.9,bump=.03,col2='#5a3015',nscale=12)
    for i,(dx,z,a) in enumerate([(-.12,.43,.25),(.14,.43,-.2),(0,.52,.05)]): cyl((X+dx*.6,Y-.13+i*.05,z),.055,.6,bark,(0,math.pi/2,a),18)
    for i in range(30): rock((X+R.uniform(-.34,.34),Y+R.uniform(-.28,.2),.385),R.uniform(.02,.04),coal,2)
    for i in range(5): flame((X-.24+i*.12,Y-.12+.07*(i%3),.64+R.uniform(-.03,.05)),.34,R.uniform(.46,.62),i+1)
    light('POINT',(X,Y-.22,.66),26,'#ff7420',.14); light('AREA',(X,f-.12,.6),34,'#ff7a28',.6,(-math.pi/2+.35,0,0))
    # камни
    for i in range(120):
        a=R.random()*6.28; q=math.sqrt(R.random()); lay=R.random()
        rock((X+math.cos(a)*q*.5*(1-lay*.45),Y+math.sin(a)*q*.36*(1-lay*.45),1.38+lay*.26),R.uniform(.06,.1),stone)
    for z in (1.36,1.47):
        for dy,l in ((-.4,1.12),(.4,1.12)): cyl((X,Y+dy,z),.012,l,iron,(0,math.pi/2,0),12)
        for dx in (-.55,.55): cyl((X+dx,Y,z),.012,.8,iron,(math.pi/2,0,0),12)
    cyl((X+.1,Y+.18,2.1),.09,1.2,iron,v=48)
    # полок, шайка, ковш, веник, полотенце
    for i in range(5): box((-1.2,1.05+i*.17,.78),(2.5,.15,.05),wood,.012)
    box((-1.2,.99,.68),(2.5,.05,.14),wood,.01)
    for x in (-2.3,-.1): box((x,1.1,.35),(.09,.09,.7),wood); box((x,1.75,.35),(.09,.09,.7),wood)
    for i in range(4): box((-1.2,.45+i*.15,.38),(2.1,.13,.045),wood,.01)
    for x in (-2.05,-.35): box((x,.68,.18),(.08,.5,.36),wood)
    bx,by,bz=-.3,1.2,.805
    for i in range(18):
        a=i/18*math.tau; box((bx+math.cos(a)*.155,by+math.sin(a)*.155,bz+.14),(.018,.056,.28),wood,.004,(0,0,a))
    for z in (.06,.22): 
        bpy.ops.mesh.primitive_torus_add(major_radius=.168,minor_radius=.007,location=(bx,by,bz+z)); finish(bpy.context.object,brass,0,True).scale=(1,1,2)
    cyl((bx,by,bz+.22),.148,.01,mat('water','#0c1a1c',.03))
    cyl((bx+.02,by-.02,bz+.36),.013,.52,wood,(.0,.75,.5),16)
    cyl((bx+.42,by+.05,bz+.05),.02,.34,wood,(math.pi/2,0,.9),14)
    for i in range(650):
        t=R.random(); a=.9; sp=(.03+t*.15)
        c=Vector((-1.02+R.gauss(0,sp*.6)-t*.32,by+.02+R.gauss(0,sp*.5)+t*.1,bz+.05+abs(R.gauss(0,sp*.42))))
        bpy.ops.mesh.primitive_circle_add(vertices=6,radius=R.uniform(.016,.028),fill_type='NGON',location=c,rotation=[R.uniform(-1,1),R.uniform(-1,1),R.random()*6])
        o=bpy.context.object; o.scale=(1,.62,1); o.data.materials.append(R.choice(leafs))
    cyl((-.88,by-.02,bz+.05),.022,.36,bark,(0,math.pi/2,-.3),14)
    for i in range(4): box((-1.95,1.35,bz+.03+i*.05),(.42,.3,.046),linen,.02,(0,0,.04*i))
    # окно в синий вечер
    wx,wz=-.28,1.78
    box((wx,1.93,wz),(.62,.05,.62),mat('sky','#16384a',.6,emit='#2f7396',strength=.3))
    for dx in (-.34,.34): box((wx+dx,1.86,wz),(.08,.16,.76),wood)
    for dz in (-.34,.34): box((wx,1.86,wz+dz),(.76,.16,.08),wood)
    box((wx,1.88,wz),(.03,.06,.62),wood); box((wx,1.88,wz),(.62,.06,.03),wood)
    light('AREA',(wx,1.75,wz),9,'#5fb0d8',.55,(-math.pi/2,0,0))
    # абажур
    for i in range(7): box((-2.62+i*.07,1.8-abs(i-3)*.012,1.9),(.045,.02,.5),wood,.004)
    light('POINT',(-2.41,1.80,1.9),16,'#ffa55a',.07)
    light('AREA',(.4,-1.6,2.45),62,'#ffc8a0',2.2,(math.radians(38),0,0)); light('AREA',(1.4,-.7,2.4),38,'#ffcba6',.8,(math.radians(40),0,0))
    world([(0,'#0a0705'),(1,'#1a110b')],.25)
    if shape=='wide': cam((-.2,-3.35,1.42),(-.12,1.5,1.12),29)
    else: cam((.78,-3.5,1.42),(.86,1.5,1.36),35)

def cold():
    snow=mat('snow','#dfeaf2',.7,bump=.05,nscale=1.6,bstr=.5); 
    ice=mat('ice','#7fa6b8',.16,bump=.015,col2='#d7e6ee',nscale=.55,bstr=.35)
    water=mat('water','#04161c',.04,bump=.02,nscale=5,bstr=.12)
    wood=mat('wood','#4a3322',.65,bump=.01,col2='#7d5b3c',scale=(.7,9,9),nscale=4)
    woody=mat('woody','#4a3322',.65,bump=.01,col2='#7d5b3c',scale=(9,.7,9),nscale=4)
    dark=mat('dark','#1d1613',.6,bump=.01,col2='#3d2c22',scale=(.6,9,9),nscale=4)
    win=mat('win','#ffb060',.4,emit='#ff9a3c',strength=5)
    lamp=mat('lamp','#ffb060',.4,emit='#ffb45e',strength=22); iron=mat('iron','#111417',.4,.9)
    # лёд с прорубью
    hx,hy,hw,hh=.55,1.5,1.5,1.15
    def sheet(x0,x1,y0,y1,z,m):
        box(((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.18),m,.02)
    for a in ((-60,hx-hw,-6,90),(hx+hw,60,-6,90),(hx-hw,hx+hw,-6,hy-hh),(hx-hw,hx+hw,hy+hh,90)): sheet(*a,-.09,ice)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(hx,hy,-.16)); o=bpy.context.object; o.scale=(5,5,1); o.data.materials.append(water)
    box((hx,hy,-.6),(5,5,.1),mat('deep','#010506',1))
    # сугробы на льду
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=700,y_subdivisions=700,size=60,location=(0,26,-.1)); g=bpy.context.object
    from mathutils import noise
    for v in g.data.vertices:
        x,y=v.co.x,v.co.y+26
        d=max(abs(x-hx)/hw,abs(y-hy)/hh)
        n=noise.noise((x*2.6,y*2.6,1))*.5+noise.noise((x*6.5,y*6.5,5))*.3+noise.noise((x*15,y*15,9))*.12
        h=noise.noise((x*.2,y*.15,0))*.34+.03+n*.05
        ridge=math.exp(-((d-1.26)/.13)**2)*(.17+n*.24)
        v.co.z=max(h*min(1,max(0,(d-1.2)*1.4)),0)+ridge+(-.02 if h<0 else .03) if d>1.05 else -.35
    finish(g,snow,0,True)
    # причал слева и лестница
    for i in range(46): box((-2.55,-1.5+i*.2,.34),(1.9,.18,.06),wood,.012)
    for y in (0,2,4,6): 
        for x in (-3.35,-1.75): cyl((x,y,.1),.08,.9,wood,v=20)
    for i in range(16): rock((-3.3+R.uniform(-.2,.3),R.uniform(-1,7),.38),R.uniform(.08,.22),snow)
    for x in (-1.32,-.86):
        pass
    for dy in (-.28,.28):
        cyl((hx-hw+.12,hy+dy,.42),.03,1.5,wood,(0,-.18,0),20); cyl((hx-hw-.18,hy+dy,1.13),.03,.62,wood,(0,math.pi/2,0),20); cyl((hx-hw-.46,hy+dy,.6),.03,1.1,wood,v=20)
    for i in range(4): box((hx-hw+.14+i*.03,hy,.1-i*.2+.18),(.1,.56,.035),wood,.008)
    # фонари
    for x,y,z in ((-1.72,2.3,1.35),(-1.72,5.6,1.35),(2.55,3.35,.32)):
        if z>1: cyl((x,y,.75),.035,1.1,wood,v=16)
        cyl((x,y,z),.06,.17,lamp,v=24); 
        for dz in (-.1,.1): cyl((x,y,z+dz),.085,.025,iron,v=24)
        cyl((x,y,z+.16),.085,.1,iron,v=24,r2=.02)
        for k in range(4): cyl((x+.07*math.cos(k*1.57),y+.07*math.sin(k*1.57),z),.006,.2,iron,v=8)
        light('POINT',(x,y-.12,z),38,'#ff9440',.07)
    # домик на воде
    hx2,hy2=2.6,10.5; W,D,H=5.2,3.6,2.5
    box((hx2-.3,hy2-.3,.28),(7.4,5.4,.3),wood,.02)
    for i in range(13): cyl((hx2,hy2-D/2,.55+i*.2),.112,W+.3,dark,(0,math.pi/2,0),24)
    for i in range(13): cyl((hx2-W/2,hy2,.55+i*.2),.112,D+.3,dark,(math.pi/2,0,0),24)
    box((hx2,hy2,1.7),(W-.05,D-.05,H),dark)
    for s in (-1,1):
        box((hx2,hy2+s*1.18,3.62),(W+1,2.75,.1),dark,.01,(-s*.62,0,0)); box((hx2,hy2+s*1.2,3.74),(W+1.06,2.8,.16),snow,.07,(-s*.62,0,0))
    bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=1); bpy.data.objects.remove(bpy.context.object)
    me=bpy.data.meshes.new('gable'); me.from_pydata([(hx2-W/2,hy2-D/2,2.95),(hx2-W/2,hy2+D/2,2.95),(hx2-W/2,hy2,4.3)],[],[(0,1,2)]); go=bpy.data.objects.new('g',me); C.objects.link(go); me.materials.append(dark)
    for x,w,z,h in ((hx2-1.55,.95,1.75,1.0),(hx2+1.45,1.25,1.75,1.0)):
        box((x,hy2-D/2-.1,z),(w,.06,h),win,.0)
        for dx in (-w/2,0,w/2): box((x+dx,hy2-D/2-.15,z),(.07,.06,h+.1),wood)
        for dz in (-h/2,0,h/2): box((x,hy2-D/2-.15,z+dz),(w+.1,.06,.07),wood)
        light('AREA',(x,hy2-D/2-.35,z),70,'#ff9a48',1,(-math.pi/2+.5,0,0))
    box((hx2-.05,hy2-D/2-.12,1.45),(.95,.08,1.95),wood,.01); box((hx2-.05,hy2-D/2-.17,1.75),(.4,.05,.6),win,0)
    cyl((hx2+1.4,hy2+.5,4.5),.17,1.5,iron,v=24)
    # дальний берег
    tree=mat('tree','#1f3d49',1); 
    for i in range(640):
        x=R.uniform(-105,60); y=R.uniform(54,66); k=1.4+1.5*(noise.noise((x*.09,0,0))+.5)
        rock((x,y,k*R.uniform(.2,.75)),k*R.uniform(.5,.95),tree,2)
    light('SUN',(0,0,5),.55,'#8fc4e6',.3,(math.radians(52),0,math.radians(-38)))
    world([(0,'#8fa9b4'),(.03,'#c39a86'),(.12,'#5f8496'),(.38,'#1e4a5c'),(1,'#0a2430')],.62)
    if shape=='wide': cam((.1,-3.6,1.75),(.45,6,1.0),26)
    elif shape=='split': cam((.1,-3.9,2.0),(.45,6,.95),23,(-.2,0))
    else: cam((.75,-4.4,2.1),(.95,6,.9),30,(-.17,0))


def shore(tree,n=420):
    from mathutils import noise
    for i in range(n):
        x=R.uniform(-60,60); y=R.uniform(54,66); k=1.4+1.5*(noise.noise((x*.09,0,0))+.5)
        rock((x,y,k*R.uniform(.2,.75)),k*R.uniform(.5,.95),tree,2)
def lampad(x,y,z,p,lamp,iron):
    cyl((x,y,z),.06,.17,lamp,v=24)
    for dz in (-.1,.1): cyl((x,y,z+dz),.085,.025,iron,v=24)
    cyl((x,y,z+.16),.085,.1,iron,v=24,r2=.02); light('POINT',(x,y-.12,z),p,'#ff9440',.07)

def house(kind):
    """Условные домики по описаниям с сайта клиента. Временно, до настоящих фото."""
    wood=mat('wood','#4a3322',.65,bump=.01,col2='#7d5b3c',scale=(.7,9,9),nscale=4)
    body={'prytulok':('#3a2418','#6d4527'),'silver':('#5c3a20','#9a6a3a'),'mayachok':('#15120f','#2c2621'),'bilyi':('#d8d2c4','#f1ece0')}[kind]
    wall=mat('wall',body[0],.65,bump=.012,col2=body[1],scale=(.6,9,9),nscale=4)
    dark=mat('dark','#1d1410',.6,bump=.01,col2='#3d2a1e',scale=(9,9,.7),nscale=4)
    roof=mat('roof','#17191a',.55,.2,bump=.01,nscale=20); snow=mat('snow','#dfeaf2',.7,bump=.04,nscale=2,bstr=.5)
    win=mat('win','#ffb060',.4,emit='#ff9a3c',strength=4.5); iron=mat('iron','#111417',.4,.9); lamp=mat('lamp','#ffb060',.4,emit='#ffb45e',strength=22)
    rope=mat('rope','#b59a6a',.9,bump=.004,nscale=90)
    water=mat('water','#0a2a34',.07,bump=.05,nscale=1.1,bstr=.22,detail=4)
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,60,-.12)); bpy.context.object.data.materials.append(water)
    W,D2,H=dict(prytulok=(4.6,3.4,4.5),silver=(4.4,3.2,2.35),mayachok=(3.2,2.8,2.35),bilyi=(3.5,2.9,2.45))[kind]
    f=-D2/2
    for i in range(int((D2+3.2)/.2)): box((0,f-1.7+i*.2,.2),(W+1.6,.185,.07),wood,.01)
    for x in (-W/2-.6,-W/5,W/5,W/2+.6): cyl((x,f-1.6,-.05),.13,.6,dark,v=20)
    box((0,f-1.78,.12),(W+1.6,.06,.2),wood)
    if kind in('prytulok','silver'):
        for i in range(int(H/.2)): cyl((0,f,.36+i*.2),.112,W+.3,wall,(0,math.pi/2,0),24)
        for s in (-1,1):
            for i in range(int(H/.2)): cyl((s*W/2,0,.36+i*.2),.112,D2+.3,wall,(math.pi/2,0,0),20)
    elif kind=='mayachok':
        for i in range(int(W/.16)): box((-W/2+.08+i*.16,f-.02,.24+H/2),(.15,.05,H),wall,.012)
        for s in (-1,1):
            for i in range(int(D2/.16)): box((s*(W/2+.01),f+.08+i*.16,.24+H/2),(.05,.15,H),wall,.012)
    else:
        for x in (-W/2,-W/6-.12,W/6+.12,W/2): box((x,f-.03,.24+H/2),(.15,.09,H),dark,.01)
        for z in (.32,1.12,.24+H-.06): box((0,f-.04,z),(W+.15,.09,.14),dark,.01)
        for x,a in ((-W/3-.05,.62),(W/3+.05,-.62)): box((x,f-.02,.72),(.11,.07,1.0),dark,.01,(0,a,0))
    box((0,0,.24+H/2),(W-.04,D2-.04,H),wall,0)
    top=.24+H; rise=1.25; ang=math.atan2(rise,W/2+.35); L=math.hypot(rise,W/2+.35)
    me=bpy.data.meshes.new('g'); me.from_pydata([(-W/2-.05,f-.01,top-.02),(W/2+.05,f-.01,top-.02),(0,f-.01,top+rise*.93)],[],[(0,1,2)]); go=bpy.data.objects.new('g',me); C.objects.link(go); me.materials.append(wall if kind!='bilyi' else wall)
    if kind=='bilyi': box((0,f-.05,top+rise*.42),(.13,.08,rise*.8),dark,.01)
    for s in (-1,1):
        box((s*(W/4+.12),-.1,top+rise/2),(L+.25,D2+1.3,.1),roof,.01,(0,s*ang,0)); box((s*(W/4+.13),-.1,top+rise/2+.1),(L+.2,D2+1.24,.13),snow,.055,(0,s*ang,0))
    def window(x,z,w,h,y=f):
        box((x,y-.12,z),(w,.05,h),win,0)
        for dx in (-w/2,0,w/2): box((x+dx,y-.16,z),(.07,.07,h+.12),wood if kind!='bilyi' else dark)
        for dz in (-h/2,0,h/2): box((x,y-.16,z+dz),(w+.12,.07,.07),wood if kind!='bilyi' else dark)
        light('AREA',(x,y-.45,z),34,'#ff9a48',.8,(-math.pi/2+.6,0,0))
    def door(x,h=1.95): box((x,f-.13,.24+h/2),(.92,.09,h),wood if kind!='silver' else dark,.01); box((x,f-.19,.24+h*.68),(.36,.05,.42),win,0); cyl((x+.34,f-.21,1.15),.02,.16,iron,v=12)
    if kind=='prytulok':
        door(0); window(-1.45,1.5,.9,.95); window(1.45,1.5,.9,.95); window(-1.25,3.75,.95,1.0,f+.02); window(1.25,3.75,.95,1.0,f+.02); window(0,3.75,.8,1.3,f+.02)
        for i in range(6): box((0,f-1.05+i*.185,2.62),(W+.5,.17,.07),wood,.01)
        for x in (-W/2-.15,0,W/2+.15): box((x,f-1.05,1.42),(.13,.13,2.4),wood,.01)
        box((0,f-1.08,3.42),(W+.5,.09,.08),wood)
        for i in range(27): box((-W/2-.15+i*(W+.3)/26,f-1.08,3.02),(.045,.045,.78),wood,.004)
    elif kind=='silver':
        door(-.95); window(.85,1.5,1.35,1.0)
        cyl((1.75,f-.75,.62),.27,.76,wood,v=28,bevel=.02)
        for z in (.38,.62,.86): cyl((1.75,f-.75,z),.278,.035,iron,v=28)
        cyl((-2.0,f-1.35,1.7),.05,3.2,wood,v=16); box((-1.66,f-1.35,2.95),(.62,.02,.42),mat('flag','#0d0d0e',.9,bump=.03,nscale=4),.004,(0,.06,.1))
        for i in range(6):
            bpy.ops.mesh.primitive_torus_add(major_radius=.2-.012*i,minor_radius=.024,location=(-1.72,f-.72,.27+i*.045)); finish(bpy.context.object,rope,0,True)
        bpy.ops.mesh.primitive_torus_add(major_radius=.3,minor_radius=.032,location=(.85,f-.17,2.42),rotation=(math.pi/2,0,0)); o=finish(bpy.context.object,wood,0,True)
        for k in range(4): cyl((.85,f-.17,2.42),.016,.8,wood,(math.pi/2-math.pi/2,k*math.pi/4,0),12)
    elif kind=='mayachok':
        door(-.7); window(.72,1.5,.95,.95); box((.72,f-.13,2.28),(1.05,.05,.26),wood,.012)
        for i in range(4): box((0,f-1.95-i*.22,.08-i*.14),(1.0,.2,.05),wood,.008)
        for s in (-1,1): cyl((s*.54,f-1.86,.72),.03,1.1,wood,v=16); cyl((s*.54,f-2.25,.78),.026,.95,wood,(.75,0,0),v=16)
    else:
        door(0,1.9); window(-1.12,1.68,.68,.85); window(1.12,1.68,.68,.85)
    cyl((W/4,.4,top+rise*.9),.13,1.1,iron,v=24)
    lampad(-W/2-.55,f-1.45,1.25,30,lamp,iron); cyl((-W/2-.55,f-1.45,.7),.03,1.0,wood,v=14)
    lampad(W/2+.5,f-1.4,.36,24,lamp,iron)
    shore(mat('tree','#1f3d49',1)); light('SUN',(0,0,5),.9,'#8fc4e6',.3,(math.radians(48),0,math.radians(-32)))
    world([(0,'#8fa9b4'),(.03,'#d0a084'),(.12,'#6a8b9a'),(.38,'#24505f'),(1,'#0a2430')],.72)
    z=3.4 if kind=='prytulok' else 1.55; d={'prytulok':11.6,'silver':8.6,'mayachok':7.6,'bilyi':7.7}[kind]
    cam((-2.1,f-d*.95,1.9),(.0,0,z),36)

def summer():
    wood=mat('wood','#8a6844',.7,bump=.008,col2='#b9946a',scale=(9,.6,9),nscale=4); woodx=mat('woodx','#8a6844',.7,bump=.008,col2='#b9946a',scale=(.6,9,9),nscale=4)
    dark=mat('dark','#4a3322',.65,bump=.01,col2='#76532f',scale=(.6,9,9),nscale=4); iron=mat('iron','#1a1c1d',.45,.85)
    water=mat('water','#2f6470',.05,bump=.06,nscale=1.5,bstr=.2,detail=5); linen=mat('linen','#efe7d8',.95,bump=.003,nscale=160)
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,60,-.45)); bpy.context.object.data.materials.append(water)
    for i in range(40): box((-5+i*.2,1.2,0),(.188,6.4,.06),wood,.01)
    for i in range(3): box((-1,4.44,-.12-i*.02),(8.2,.08,.16),woodx)
    for i in range(16): box((4.2,2.0+i*.2,-.0),(2.4,.185,.06),woodx,.01)
    for x in (-4.6,-1.9,.8): cyl((x,4.4,-.1),.1,1.6,dark,v=20)
    # перила и лестница в воду
    for x in (-4.9,-3.3,-1.7): box((x,4.3,.5),(.09,.09,1.0),woodx)
    for z in (.98,.55): box((-3.3,4.3,z),(3.3,.07,.07),woodx)
    for s in (-.3,.3): cyl((.1+s,4.56,.35),.03,1.7,woodx,v=18)
    for i in range(3): box((.1,4.56,.02-i*.2),(.6,.12,.035),woodx)
    # стол и кресло
    for i in range(5): box((-2.5+i*.19,1.7,.74),(.18,1.25,.045),wood,.01)
    for x in (-2.45,-1.8):
        for y in (1.2,2.2): box((x,y,.37),(.07,.07,.7),woodx)
    def chair(cx,cy,a):
        g=[]
        for i in range(5): g.append(box((-.26+i*.13,0,.40),(.12,.62,.03),wood,.008,(-.12,0,0)))
        for i in range(5): g.append(box((-.26+i*.13,.40,.74),(.12,.03,.78),wood,.008,(-.35,0,0)))
        for s in (-.4,.4):
            g.append(box((s,-.05,.58),(.12,.72,.03),wood,.008)); g.append(box((s*.95,-.3,.29),(.06,.06,.58),woodx)); g.append(box((s*.95,.25,.29),(.06,.06,.58),woodx))
        e=bpy.data.objects.new('e',None); C.objects.link(e)
        for o in g: o.parent=e
        e.location=(cx,cy,.03); e.rotation_euler=(0,0,a)
    chair(-1.05,1.75,-1.9); chair(-3.35,1.75,1.75)
    for i in range(3): box((-2.1,1.45,.79+i*.045),(.36,.26,.042),linen,.018,(0,0,.05*i))
    tea=mat('tea','#f4efe6',.25); 
    for x,y in ((-2.25,2.0),(-1.95,1.85)): cyl((x,y,.81),.04,.09,tea,v=28); cyl((x,y,.853),.034,.004,mat('t2','#7a3312',.1),v=24)
    # мангал
    mx,my=2.35,2.3
    box((mx,my,.78),(1.0,.36,.03),iron); 
    for dy in (-.18,.18): box((mx,my+dy,.87),(1.0,.02,.2),iron)
    for dx in (-.5,.5): box((mx+dx,my,.87),(.02,.36,.2),iron)
    for dx in (-.45,.45):
        for dy in (-.15,.15): cyl((mx+dx,my+dy,.4),.014,.78,iron,v=10)
    emb=mat('emb','#1a0d08',.9,emit='#ff4a10',strength=2.2,bump=.02,nscale=14)
    for i in range(70): rock((mx+R.uniform(-.44,.44),my+R.uniform(-.13,.13),.83),R.uniform(.025,.045),emb,2)
    for i in range(6): cyl((mx-.36+i*.145,my,.985),.006,.62,iron,(math.pi/2,0,0),10)
    meat=mat('meat','#6b2c14',.45,bump=.012,nscale=18)
    for i in range(6):
        for j in range(5): rock((mx-.36+i*.145,my-.16+j*.08,.985),.042,meat,2)
    shore(mat('tree','#4f7a3e',1,col2='#7da254',nscale=2),520)
    light('SUN',(0,0,5),4.2,'#ffd9a8',.03,(math.radians(58),0,math.radians(48)))
    world([(0,'#e9dfca'),(.05,'#dfe6e2'),(.25,'#a9cfdc'),(1,'#5a9bbb')],.95)
    cam((-.2,-4.4,1.9),(-.35,6,.62),25)

def still():
    hot(); S.camera=None
    light('AREA',(-1.0,-.3,2.0),20,'#ffdcb8',1.0,(math.radians(28),0,0)); light('AREA',(.9,.4,1.3),16,'#ff8a40',.5,(math.radians(80),0,math.radians(75)))
    d=cam((-.35,-.75,1.6),(-.66,1.3,.97),41)

{'hot':hot,'cold':cold,'summer':summer,'still':still}.get(scene_name,lambda: house(scene_name))()
S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03
S.cycles.max_bounces=6; S.cycles.sample_clamp_indirect=4; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.render.resolution_x, S.render.resolution_y = {'wide':(2240,1260),'split':(2240,960),'tall':(1080,1680 if scene_name=='hot' else 1240),'card':(1080,1080)}[shape]
S.render.resolution_percentage=scale; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure={'hot':.6,'still':.15,'summer':0}.get(scene_name,.5)
S.render.image_settings.file_format='PNG'; S.render.filepath=out
bpy.ops.render.render(write_still=True)
