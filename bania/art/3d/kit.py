"""Конструктор 3D-сцен бань: примитивы, запекание света (Cycles) и экспорт в компактный бинарный формат.
Единицы: метры, z вверх. Python 3.13 + bpy 5.2."""
import bpy, bmesh, math, random, json, struct, numpy as np
from mathutils import Matrix, Vector
from pack import write
pi = math.pi
def lin(h):
    h = h.lstrip('#'); return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))
# размер текстуры в метрах (u вдоль волокна, v поперёк)
SIZE = dict(wood=(1.15, .575), vag=(1.25, .66), brick=(1.0, .78), slate=(2.4, 1.2), deck=(1.6, .96), lam=(2.4, 1.2), roof=(1.05, .7), stucco=(1.5, 1.5), checker=(.6, .6),
            mosaic=(.6, .6), fabric=(.5, .5), relief=(1.2, .8), bamboo=(.8, .4), shingle=(1.0, 1.0), metal=(1, 1))

class Kit:
    def __init__(s, seed=1):
        s.V=[]; s.F=[]; s.U=[]; s.M=[]; s.C=[]; s.mats={}; s.T=Matrix(); s.R=random.Random(seed); s.lights=[]; s.seats=[]; s.views=[]; s.info={}
    def mat(s, name, col, tex=None, rough=.6, metal=0, emit=0, var=.12, env=1):
        s.mats[name]=dict(col=col, tex=tex, rough=rough, metal=metal, emit=emit, var=var, env=env); return name
    def at(s, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=1): return _At(s, Matrix.Translation((x,y,z)) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Rotation(ry,4,'Y') @ Matrix.Rotation(rx,4,'X') @ Matrix.Scale(k,4))
    def add(s, V, F, U, m, c=None):
        b=len(s.V); s.V += [tuple(s.T @ Vector(v)) for v in V]; var=s.mats[m]['var']
        c = 1+s.R.uniform(-var,var) if c is None else c
        flip = s.T.to_3x3().determinant() < 0
        for f,u in zip(F,U):
            f=[b+i for i in f]; u=list(u)
            if flip: f.reverse(); u.reverse()
            s.F.append(f); s.U.append(u); s.M.append(m); s.C.append(c)
    def sz(s, m): return SIZE.get(s.mats[m]['tex'], (1,1))
    def box(s, a, b, m, g=None, skip='', off=None, fit=False):
        """a, b углы; g ось волокна; skip грани, которые не видны: x X y Y z Z; fit: текстура один раз на верхнюю/лицевую грань"""
        a=[min(p,q) for p,q in zip(a,b)] if False else a
        lo=[min(p,q) for p,q in zip(a,b)]; hi=[max(p,q) for p,q in zip(a,b)]; d=[hi[i]-lo[i] for i in range(3)]
        g = 'xyz'.index(g) if g else d.index(max(d)); su,sv=s.sz(m); o=(s.R.random(),s.R.random()) if off is None else off
        V=[]; F=[]; U=[]
        for ax in range(3):
            i,j=(ax+1)%3,(ax+2)%3
            for sg in (0,1):
                if 'xyz'[ax] in skip and not sg or 'XYZ'[ax] in skip and sg: continue
                k=len(V)
                for p,q in ((0,0),(1,0),(1,1),(0,1)):
                    v=[0,0,0]; v[ax]=hi[ax] if sg else lo[ax]; v[i]=hi[i] if p else lo[i]; v[j]=hi[j] if q else lo[j]; V.append(v)
                f=[k,k+1,k+2,k+3]; f=f if sg else f[::-1]
                ua = g if g!=ax else i; va=[t for t in range(3) if t not in (ax,ua)][0]
                if fit:
                    ua,va = ((0,1) if ax==2 else (1,2) if ax==0 else (0,2))
                    U.append([((V[t][ua]-lo[ua])/d[ua],(V[t][va]-lo[va])/d[va]) for t in f])
                else: U.append([(V[t][ua]/su+o[0],V[t][va]/sv+o[1]) for t in f])
                F.append(f)
        s.add(V,F,U,m)
    def quad(s, p, m, uv=None, c=None):
        """четырёхугольник p0..p3 против часовой; uv в долях 0..1 или по метрам"""
        p=[Vector(q) for q in p]; su,sv=s.sz(m); w=(p[1]-p[0]).length; h=(p[3]-p[0]).length
        uv = uv or [(0,0),(w/su,0),(w/su,h/sv),(0,h/sv)]; s.add(p,[[0,1,2,3]],[uv],m,c)
    def decal(s, p, m): s.quad(p,m,[(0,0),(1,0),(1,1),(0,1)],1)
    def sheet(s, fn, nu, nv, m, closed=False, double=False, uv=None):
        """поверхность fn(u,v) -> xyz, нормаль du x dv"""
        V=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F=[]; U=[]; su,sv=s.sz(m); o=(s.R.random(),s.R.random())
        P=lambda i,j:V[j*(nu+1)+i]
        lu=[0]; lv=[0]
        for i in range(nu): lu.append(lu[-1]+(Vector(P(i+1,nv//2))-Vector(P(i,nv//2))).length)
        for j in range(nv): lv.append(lv[-1]+(Vector(P(nu//2,j+1))-Vector(P(nu//2,j))).length)
        def t(i,j): return (i/nu,j/nv) if uv=='fit' else ((lv[j]/su+o[0],lu[i]/sv+o[1]) if uv=='v' else (lu[i]/su+o[0],lv[j]/sv+o[1]))
        for j in range(nv):
            for i in range(nu):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; f=[b*(nu+1)+a for a,b in q]
                if len({tuple(round(c,5) for c in V[k]) for k in f})<3: continue
                F.append(f); U.append([t(*a) for a in q])
        s.add(V,F,U,m)
    def lathe(s, c, prof, m, n=20):
        vol=sum((a[0]+b[0])**2*(b[1]-a[1]) for a,b in zip(prof,prof[1:]))
        if vol<-1e-7 or abs(vol)<=1e-7 and prof[-1][0]>prof[0][0]: prof=prof[::-1]  # нормали наружу
        c=Vector(c); s.sheet(lambda u,v: _lerp(prof,v,lambda r,z: c+Vector((r*math.cos(u*2*pi),r*math.sin(u*2*pi),z))), n, len(prof)-1, m)
    def cyl(s, p, q, r, m, r2=None, n=14, caps=True, uv='v'):
        p,q=Vector(p),Vector(q); d=q-p; M=d.to_track_quat('Z','Y').to_matrix(); L=d.length; r2=r if r2 is None else r2
        s.sheet(lambda u,v: p+M@Vector(((r+(r2-r)*v)*math.cos(u*2*pi),(r+(r2-r)*v)*math.sin(u*2*pi),L*v)), n, 1, m, uv=uv)
        if caps:
            for e,rr,sg in ((p,r,-1),(q,r2,1)):
                if rr<.004: continue
                V=[e+M@Vector((rr*math.cos(i/n*2*pi),rr*math.sin(i/n*2*pi),0)) for i in range(n)]+[e]; su,sv=s.sz(m)
                F=[[i,(i+1)%n,n] if sg>0 else [(i+1)%n,i,n] for i in range(n)]
                P=lambda i:(rr*math.cos(i/n*2*pi)/su,rr*math.sin(i/n*2*pi)/sv) if i<n else (0,0)
                s.add(V,F,[[P(i) for i in f] for f in F],m)
    def tube(s, pts, r, m, n=10):
        pts=[Vector(p) for p in pts]; R=[]; prev=None
        for i,p in enumerate(pts):
            d=((pts[min(i+1,len(pts)-1)]-p).normalized()+(p-pts[max(i-1,0)]).normalized()).normalized()
            x = prev-d*prev.dot(d) if prev else d.orthogonal(); x.normalize(); prev=x; y=d.cross(x)
            R.append([p+r*(x*math.cos(a/n*2*pi)+y*math.sin(a/n*2*pi)) for a in range(n+1)])
        s.sheet(lambda u,v:R[round(v*(len(pts)-1))][round(u*n)],n,len(pts)-1,m,uv='v')
    def arc(s, a, b, h, n=8):
        """точки дуги от a к b с подъёмом h (вектор)"""
        a,b,h=Vector(a),Vector(b),Vector(h); return [a.lerp(b,i/n)+h*math.sin(pi*i/n) for i in range(n+1)]
    def ball(s, c, r, m, nu=16, nv=10):
        c=Vector(c); r=(r,r,r) if isinstance(r,(int,float)) else r
        s.sheet(lambda u,v: c+Vector((r[0]*math.sin(v*pi)*math.cos(u*2*pi),r[1]*math.sin(v*pi)*math.sin(u*2*pi),-r[2]*math.cos(v*pi))),nu,nv,m)
    def rbox(s, a, b, r, m, n=3, puff=0, skip=''):
        """мягкая коробка со скруглением r; puff выпуклость граней (подушки)"""
        lo=Vector([min(p,q) for p,q in zip(a,b)]); hi=Vector([max(p,q) for p,q in zip(a,b)]); ct=(lo+hi)/2
        def ticks(i): return [lo[i]+r*k/n for k in range(n+1)]+[ct[i]]+[hi[i]-r+r*k/n for k in range(n+1)]
        for ax in range(3):
            i,j=(ax+1)%3,(ax+2)%3; ti,tj=ticks(i),ticks(j)
            for sg in (0,1):
                if 'xyz'[ax] in skip and not sg or 'XYZ'[ax] in skip and sg: continue
                def fn(u,v):
                    p=Vector((0,0,0)); a_=round((u if sg else 1-u)*(len(ti)-1)); b_=round(v*(len(tj)-1)); p[i]=ti[a_]; p[j]=tj[b_]; p[ax]=hi[ax] if sg else lo[ax]
                    c=Vector([min(max(p[k],lo[k]+r),hi[k]-r) for k in range(3)]); d=p-c
                    q=c+d.normalized()*r if d.length>1e-6 else p
                    if puff:
                        e=(1-abs(2*(p[i]-ct[i])/(hi[i]-lo[i]))**3)*(1-abs(2*(p[j]-ct[j])/(hi[j]-lo[j]))**3); q[ax]+=puff*e*(1 if sg else -1)
                    return q
                s.sheet(fn,len(ti)-1,len(tj)-1,m)
    def live(s, a, b, m, g, w='z', amp=.022, n=26, both=True):
        """доска с необрезным волнистым краем: g ось длины, w ось волны"""
        L,Wv='xyz'.index(g),'xyz'.index(w); Th=3-L-Wv; lo=[min(p,q) for p,q in zip(a,b)]; hi=[max(p,q) for p,q in zip(a,b)]
        ph=[s.R.random()*9 for _ in range(6)]; ln=hi[L]-lo[L]
        wv=lambda t,k: amp*(math.sin(t*ln*3.1+ph[k])*.6+math.sin(t*ln*7.3+ph[k+1])*.35+math.sin(t*ln*17+ph[k+2])*.13)
        ring=[]
        for i in range(n+1):
            t=i/n; r=[]
            for wi,th in ((0,0),(1,0),(1,1),(0,1)):
                p=[0,0,0]; p[L]=lo[L]+ln*t; p[Wv]=(hi[Wv]+wv(t,0)) if wi else (lo[Wv]+(wv(t,3) if both else 0)); e=.012 if th==1 and w!='z' else 0
                p[Th]=hi[Th] if th else lo[Th]; r.append(p)
            ring.append(r)
        su,sv=s.sz(m); o=(s.R.random(),s.R.random()); V=[p for r in ring for p in r]; F=[]; U=[]; c=1+s.R.uniform(-.1,.1)
        for i in range(n):
            for k in range(4): F.append([i*4+k,(i+1)*4+k,(i+1)*4+(k+1)%4,i*4+(k+1)%4])
        F+=[[0,1,2,3],[n*4+3,n*4+2,n*4+1,n*4]]
        cen=Vector([(lo[k]+hi[k])/2 for k in range(3)])
        # правильная ориентация
        f=F[0]; nrm=(Vector(V[f[1]])-Vector(V[f[0]])).cross(Vector(V[f[3]])-Vector(V[f[0]])); mid=sum((Vector(V[k]) for k in f),Vector())/4
        out=Vector((0,0,0)); out[Th]=(mid-cen)[Th]
        if nrm.dot(out)<0: F=[q[::-1] for q in F]
        for f in F: U.append([(V[k][L]/su+o[0],(V[k][Wv]+V[k][Th])/sv+o[1]) for k in f])
        s.add(V,F,U,m,c)
    def wall(s, ax, pos, a, b, m, holes=(), inward=1, g='z', top=None):
        """стена поперёк оси ax ('x'/'y') в точке pos; a=(u0,z0), b=(u1,z1); holes [(u0,z0,u1,z1)]; top(u) верх по скату"""
        us=sorted({a[0],b[0],*[h[0] for h in holes],*[h[2] for h in holes],*([a[0]+(b[0]-a[0])*i/10 for i in range(11)] if top else [])}); zs=sorted({a[1],b[1],*[h[1] for h in holes],*[h[3] for h in holes]})
        su,sv=s.sz(m); o=(s.R.random(),s.R.random()); V=[];F=[];U=[]
        P=lambda u,z:(pos,u,z) if ax=='x' else (u,pos,z)
        for i in range(len(us)-1):
            for j in range(len(zs)-1):
                cu,cz=(us[i]+us[i+1])/2,(zs[j]+zs[j+1])/2
                if any(h[0]<cu<h[2] and h[1]<cz<h[3] for h in holes): continue
                q=[[us[i],zs[j]],[us[i+1],zs[j]],[us[i+1],zs[j+1]],[us[i],zs[j+1]]]
                if top:
                    for p in q:
                        if p[1]==b[1]: p[1]=top(p[0])
                k=len(V); V+=[P(*p) for p in q]; f=[k,k+1,k+2,k+3]; uv=[(p[1]/su+o[0],p[0]/sv+o[1]) if g=='z' else (p[0]/su+o[0],p[1]/sv+o[1]) for p in q]
                fl=(ax=='x')!=(inward>0)
                if fl: f=f[::-1]; uv=uv[::-1]
                F.append(f);U.append(uv)
        s.add(V,F,U,m,1)
    def logs(s, ax, pos, u0, u1, z0, z1, m, r=.11, inward=1, holes=(), top=None, ext=0, n=5):
        """сруб: горизонтальные полубрёвна"""
        z=z0+r; 
        while z<z1+(9 if top else 0):
            a,b=u0-ext,u1+ext
            if top:
                k=[a+(b-a)*i/60 for i in range(61)]; k=[u for u in k if top(u)>z+r*.3]
                if len(k)<3: break
                a,b=k[0],k[-1]
            segs=[(a,b)]
            for h in holes:
                if h[1]<z+r*.4 and h[3]>z-r*.4: segs=[t for p,q in segs for t in ((p,min(q,h[0])),(max(p,h[2]),q)) if t[1]-t[0]>.02]
            for p,q in segs:
                def fn(u,v,p=p,q=q):
                    t=-pi/2+pi*v; w=p+(q-p)*u; d=pos+inward*r*.62*math.cos(t); zz=z+r*math.sin(t); return (d,w,zz) if ax=='x' else (w,d,zz)
                f2=fn if (ax=='x')==(inward>0) else (lambda u,v,f=fn:f(1-u,v))
                s.sheet(f2,1,n,m)
            z+=2*r
    def rock(s, c, r, m):
        c=Vector(c); ph=[s.R.random()*9 for _ in range(6)]; k=(s.R.uniform(.8,1.15),s.R.uniform(.7,1),s.R.uniform(.55,.8)); rz=s.R.random()*6
        def fn(u,v):
            d=Vector((math.sin(v*pi)*math.cos(u*2*pi),math.sin(v*pi)*math.sin(u*2*pi),-math.cos(v*pi)))
            q=[round(x*1.6+math.sin(ph[i])*.3)/1.6 for i,x in enumerate(d)]; e=d.lerp(Vector(q),.45)*(1+.13*math.sin(d.x*4+ph[3])*math.cos(d.y*5+ph[4]))
            e=Vector((e.x*k[0],e.y*k[1],e.z*k[2])); return c+Matrix.Rotation(rz,3,'Z')@e*r
        s.sheet(fn,8,5,m)
    def light(s, kind, loc, power, col, size=.3, to=None, sizey=None): s.lights.append((kind,tuple(s.T@Vector(loc)),power,col,size,to,sizey))
    def seat(s, x, y, z, yaw, pose='sit'): s.seats.append((x,y,z,yaw,pose))
    def view(s, x, y, z, tx, ty, tz, fov=62): s.views.append((x,y,z,tx,ty,tz,fov))

class _At:
    def __init__(s,k,m): s.k,s.m=k,m
    def __enter__(s): s.o=s.k.T; s.k.T=s.o@s.m; return s.k
    def __exit__(s,*a): s.k.T=s.o
def _lerp(prof,v,f):
    i=round(v*(len(prof)-1)); return f(*prof[i])

def bake(k, name, out, res=1024, spp=160, env_at=None, world=('#000000',0), threads=4, sky=None):
    """собирает меш, запекает свет, снимает панораму отражений, пишет .bin/.json и raw-карты"""
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.render.threads_mode='FIXED'; S.render.threads=threads
    me=bpy.data.meshes.new(name); me.from_pydata(k.V,[],k.F); names=list(k.mats); 
    ob=bpy.data.objects.new(name,me); S.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    img=bpy.data.images.new('lm',res,res,float_buffer=True); img.colorspace_settings.name='Non-Color'
    for n in names:
        d=k.mats[n]; m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
        c=lin(d['col']); t=1 if not d['tex'] else .72; b.inputs['Base Color'].default_value=(*[x*t for x in c],1); b.inputs['Roughness'].default_value=d['rough']; b.inputs['Metallic'].default_value=d['metal']
        if d['emit']: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=d['emit']
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=img; nt.nodes.active=i; me.materials.append(m)
    me.polygons.foreach_set('material_index',[names.index(m) for m in k.M]); me.polygons.foreach_set('use_smooth',[True]*len(k.F)); 
    uv0=me.uv_layers.new(name='UV0'); uv0.data.foreach_set('uv',[c for u in k.U for p in u for c in p])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5) if False else None; bm.free()
    me.validate(); me.set_sharp_from_angle(angle=math.radians(38))
    uv1=me.uv_layers.new(name='UV1'); me.uv_layers.active=uv1; uv1.active_render=True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=0); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='FRACTION',margin=2.2/res,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    for kind,loc,pw,col,size,to,sy in k.lights:
        d=bpy.data.lights.new('l',kind); d.energy=pw; d.color=lin(col)
        if kind=='AREA':
            d.size=size
            if sy: d.shape='RECTANGLE'; d.size_y=sy
        elif kind=='SUN': d.angle=size
        else: d.shadow_soft_size=size
        o=bpy.data.objects.new('l',d); o.location=loc
        if to: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        S.collection.objects.link(o)
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(*lin(world[0]),1); bg.inputs[1].default_value=world[1]
    if sky:
        n,l=w.node_tree.nodes,w.node_tree.links; tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; cr=n.new('ShaderNodeValToRGB')
        l.new(tc.outputs['Generated'],sx.inputs[0]); l.new(sx.outputs['Z'],mr.inputs[0]); l.new(mr.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],bg.inputs[0]); e=cr.color_ramp.elements
        while len(e)<len(sky): e.new(.5)
        for i,(p,c) in enumerate(sky): e[i].position=p; e[i].color=(*lin(c),1)
    C=S.cycles; C.samples=spp; C.use_adaptive_sampling=False; C.max_bounces=6; C.diffuse_bounces=5; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False
    S.render.bake.margin=3; S.render.bake.use_pass_direct=True; S.render.bake.use_pass_indirect=True; S.render.bake.use_pass_color=False
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
    px=np.empty(res*res*4,np.float32); img.pixels.foreach_get(px); np.save(f'{out}/{name}_lm.npy',px.reshape(res,res,4)[::-1,:,:3].astype(np.float16))
    if env_at:
        cd=bpy.data.cameras.new('c'); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; co=bpy.data.objects.new('c',cd); co.location=env_at; ob.hide_render=bool(sky); co.rotation_euler=(pi/2,0,0); S.collection.objects.link(co); S.camera=co
        S.render.resolution_x,S.render.resolution_y=512,256; C.samples=96; C.use_denoising=True; S.render.image_settings.file_format='OPEN_EXR' if False else 'PNG'; S.view_settings.view_transform='Standard'; S.render.filepath=f'{out}/{name}_env.png'; bpy.ops.render.render(write_still=True)
    # экспорт
    nl=len(me.loops); nrm=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',nrm); nrm=nrm.reshape(-1,3)
    vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]
    a0=np.empty(nl*2,np.float32); me.uv_layers['UV0'].data.foreach_get('uv',a0); a1=np.empty(nl*2,np.float32); me.uv_layers['UV1'].data.foreach_get('uv',a1); a0=a0.reshape(-1,2); a1=a1.reshape(-1,2)
    me.calc_loop_triangles(); nt=len(me.loop_triangles); tr=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',tr); tr=tr.reshape(-1,3); tp=np.empty(nt,np.int32); me.loop_triangles.foreach_get('polygon_index',tp)
    mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); cv=np.array(k.C,np.float32); lp=np.empty(nl,np.int32)
    for p in me.polygons: lp[p.loop_start:p.loop_start+p.loop_total]=p.index
    a0-=np.floor(a0.min(0)); 
    write(f'{out}/{name}',names,k.mats,co,nrm,a0,a1,cv[lp] if len(cv)==len(me.polygons) else np.ones(nl,np.float32),tr,mi[tp],
          dict(seats=k.seats,views=k.views,info=k.info))
    print(name,'tris',nt)
