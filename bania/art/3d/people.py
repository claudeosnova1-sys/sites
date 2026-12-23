"""Гости бани: стилизованные фигуры в простынях и войлочных шапках (сглаженные SDF -> сетка).
python people.py <папка вывода>"""
import sys, json, base64, numpy as np, os
from skimage.measure import marching_cubes
import fast_simplification as fs
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from pack import write
OUT=sys.argv[1]; V=lambda *a:np.array(a,float)
def cap(a,b,ra,rb=None):
    a,b=V(*a),V(*b); rb=ra if rb is None else rb
    def f(p): d=b-a; h=np.clip(((p-a)@d)/max(d@d,1e-9),0,1); return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
    return f
def ell(c,r,rot=None):
    c,r=V(*c),V(*r)
    def f(p):
        q=(p-c) if rot is None else (p-c)@rot
        k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
    return f
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def uni(L,k=.03):
    def f(p):
        d=L[0](p)
        for g in L[1:]: d=smin(d,g(p),k)
        return d
    return f
def cut(f,g): return lambda p:np.maximum(f(p),-g(p))
def shell(f,lo): return lambda p:np.maximum(f(p),lo(p))
rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def figure(pose,sex):
    f=sex=='f'; H=.0; sh=.165 if f else .20
    # таз в начале координат (низ), лицом к -y
    if pose=='stand': hip=.86; lean=0
    else: hip=.09; lean=.05 if pose=='sit' else -.05
    pel=V(0,0,hip); chest=pel+V(0,lean*.7,.30); neck=pel+V(0,lean,.50 if not f else .47); head=neck+V(0,-.015,.185)
    S=[]; ar=[]; legs=[]
    S+=[ell(pel+V(0,0,.05),(.155 if f else .15,.115,.13)),ell(pel+V(0,lean*.4,.18),(.125 if f else .145,.095,.14)),ell(chest+V(0,0,.03),(.15 if f else .185,.10,.16)),cap(neck-V(sh*.72,0,.045),neck+V(sh*.72,0,-.045),.05 if f else .062)]
    S+=[cap(neck-V(0,0,.05),neck+V(0,-.01,.09),.05 if f else .06,.046 if f else .055)]
    if f: S+=[ell(chest+V(s*.065,-.075,.045),(.062,.05,.06)) for s in(-1,1)]
    kn=[]; 
    for s in (-1,1):
        h=pel+V(s*.085,0,0)
        if pose=='stand': k=h+V(s*.015,-.02 if s<0 else -.06,-.40); a=k+V(s*.005,.03,-.40); toe=a+V(s*.03,-.13,-.035)
        else:
            sp=.055 if f else .11; k=h+V(s*sp,-.44,.03); a=k+V(s*-.01,-.02 if pose=='sit' else .06,-.43); toe=a+V(s*.03,-.13,-.03)
        kn.append(k); legs+=[cap(h,k,.082 if f else .085,.055),cap(k,a,.054,.034),ell((k+a)/2+V(0,.02,.06),(.05,.052,.12)),cap(a+V(0,.03,-.02),toe,.036,.028)]
        S0=neck+V(s*sh,0,-.055)
        if pose=='sit': e=S0+V(s*.09,-.09,-.245); w=kn[-1]+V(s*-.01,.10,.085); 
        elif pose=='table': e=S0+V(s*.07,-.17,-.20); w=S0+V(s*-.04 if s<0 else -.02,-.38,-.17)
        else: e=S0+V(s*.07,.03,-.26); w=(e+V(-s*.05,-.20,.07)) if s>0 else S0+V(s*.05,-.06,-.50)
        d=(w-e)/np.linalg.norm(w-e); ar+=[cap(S0,e,.048 if f else .058,.038 if f else .044),cap(e,w,.037 if f else .043,.025),ell(w+d*.045,(.03,.045,.028) if pose!='stand' or s>0 else (.022,.03,.05))]; 
        if s>0: hand=w+d*.05
    skin=uni([uni(S,.06),uni(legs,.035),uni(ar,.035)],.045)
    hd=uni([ell(head,(.098,.112,.125)),ell(head+V(0,-.03,-.055),(.075 if f else .084,.08,.07)),ell(head+V(0,-.112,-.012),(.017,.024,.022)),*[ell(head+V(s*.099,.012,-.005),(.014,.024,.034)) for s in(-1,1)]],.03)
    skinall=lambda p:smin(skin(p),hd(p),.02)
    # простыня: тело и бёдра с припуском
    pad=.022; T=[ell(pel+V(0,0,.05),(.17,.13,.15)),ell(pel+V(0,lean*.4,.18),(.145 if f else .16,.112,.15))]
    top=pel[2]+(.40 if f else .19)
    if f: T+=[ell(chest+V(0,0,.03),(.168,.118,.17))]+[ell(chest+V(s*.065,-.078,.045),(.072,.058,.066)) for s in(-1,1)]
    if pose=='stand': T+=[cap(pel+V(0,-.02,0),pel+V(0,-.035,-.40),.15,.165)]; cut_=lambda p:np.maximum(p[...,2]-top-.02*np.sin(p[...,0]*9),(pel[2]-.40)-p[...,2])
    else: T+=[cap(pel+V(s*.08,0,0),kn[i]*.86+pel*.14+V(0,0,0),.10,.082) for i,s in enumerate((-1,1))]+[ell(pel+V(0,-.2,.0),(.14,.2,.075))]; ky=kn[0][1]*.86; cut_=lambda p:np.maximum(p[...,2]-top-.02*np.sin(p[...,0]*9),ky-p[...,1])
    fold=lambda p:.006*np.sin(np.arctan2(p[...,0],-p[...,1]+.1)*17+p[...,2]*8)*np.clip((top-p[...,2])*5,0,1)+.004*np.sin(p[...,1]*38+p[...,0]*21)
    tb=uni(T,.05); cloth=lambda p:np.maximum(tb(p)+fold(p),cut_(p))
    hem=lambda p:np.maximum(np.abs(p[...,2]-(top-.03)-.02*np.sin(p[...,0]*9))-.013,np.abs(tb(p)+fold(p)-.004)-.006)
    P=dict(skin=(skinall,.0115,2600),cloth=(cloth,.0115,2200),trim=(hem,.0075,500))
    # волосы и шапка
    crown=head+V(0,.008,.045); tilt=rx(-.10)
    cone=uni([ell(crown+V(0,.012,.03),(.118,.130,.10)),cap(crown+V(0,.012,.07),crown+V(.012,.03,.235),.085,.018)],.06); brim=ell(crown+V(0,.0,.004),(.138,.150,.026)); tip=ell(crown+V(.014,.032,.25),(.022,.022,.022))
    hat=uni([shell(cone,lambda p:crown[2]-p[...,2]),brim,tip],.035); P['hat']=(hat,.0095,1100)
    P['trim2']=(lambda p:np.maximum(np.abs(p[...,2]-crown[2]-.045)-.011,np.abs(cone(p)-.006)-.007),.007,420)
    face=lambda p:np.maximum(-(p[...,1]-(head[1]-.045)),-(9*np.ones(p.shape[:-1])))
    if f: hr=uni([ell(head+V(0,.018,.005),(.112,.118,.128)),ell(head+V(0,.10,-.08),(.075,.055,.10)),*[cap(head+V(s*.092,.0,.02),head+V(s*.10,-.035,-.13),.026,.016) for s in(-1,1)]],.03); hair=lambda p:np.maximum(hr(p),-ell(head+V(0,-.10,-.02),(.084,.10,.115))(p))
    else:
        hr=ell(head+V(0,.012,.0),(.106,.116,.118)); hb=lambda p:np.maximum(np.maximum(hr(p),head[1]-.03-p[...,1]),head[2]-.045-p[...,2]); be=ell(head+V(0,-.045,-.075),(.086,.085,.075)); bd=lambda p:np.maximum(np.maximum(be(p),p[...,2]-(head[2]-.052)-1.2*np.abs(p[...,0])*.35),-ell(head+V(0,-.125,-.056),(.03,.03,.010))(p)); hair=lambda p:np.minimum(hb(p),bd(p))
    P['hair']=(hair,.009,1000)
    ey=head[1]-.106; P['eye']=(lambda p:np.minimum(*[ell((s*.038,ey,head[2]+.012),(.0145,.010,.018))(p) for s in(-1,1)]),.0036,260)
    P['hair2']=(lambda p:np.minimum(*[cap((s*.022,ey-.002,head[2]+.042),(s*.056,ey+.010,head[2]+.040),.0048,.0035)(p) for s in(-1,1)]),.0036,200)
    sm=[V(x,head[1]-.121+abs(x)*.55,head[2]-.052+x*x*14) for x in np.linspace(-.026,.026,6)]; P['lip']=(uni([cap(sm[i],sm[i+1],.0062) for i in range(5)],.004),.0036,220)
    if pose!='sit':
        m=hand+V(-.0,-.045,.03); P['mug']=(lambda p:np.maximum(np.maximum(np.linalg.norm((p-m)[...,:2],axis=-1)-.036,np.abs(p[...,2]-m[2])-.048),-np.maximum(np.linalg.norm((p-m)[...,:2],axis=-1)-.030,m[2]-.035-p[...,2])),.0055,420)
    allf=lambda p:np.minimum.reduce([skinall(p),cloth(p),hat(p),hair(p)])
    return P,allf
def mesh(f,st,nt,bb=((-.42,-.80,-.55),(.42,.32,1.75))):
    c=.045; lo=V(*bb[0]); hi=V(*bb[1]); ax=[np.arange(lo[i],hi[i],c) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=f(G); m=np.abs(d)<c*2.2
    if not m.any(): return None
    lo2=G[m].min(0)-c; hi2=G[m].max(0)+c; ax=[np.arange(lo2[i],hi2[i],st) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=f(G); v,t,_,_=marching_cubes(d,0); v=v*st+lo2
    if len(t)>nt: v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_reduction=1-nt/len(t))
    e=.0025; g=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],-1); n=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    a=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (a*n[t].mean(1)).sum()<0: t=t[:,::-1]
    return v,n,t
L=[]
for pose in ('sit','table','stand'):
    for sex in 'fm':
        P,allf=figure(pose,sex); co=[];nr=[];tr=[];tm=[];b=0; names=['skin','cloth','trim','hat','hair','eye','lip','mug']
        for n,(f,st,nt) in P.items():
            r=mesh(f,st,nt)
            if r is None: print('пусто',n); continue
            v,nn,t=r; co.append(v);nr.append(nn);tr.append(t+b);tm+= [names.index(n.rstrip('2'))]*len(t);b+=len(v)
        co=np.concatenate(co).astype(np.float32);nr=np.concatenate(nr);tr=np.concatenate(tr);ao=np.zeros(len(co))+1.
        for d in (.03,.07,.13): ao-=np.clip(d-allf(co+nr*d),0,d)/d*.27
        q=f'{OUT}/p_{pose}_{sex}'; z=np.zeros((len(co),2),np.float32); write(q,names,{n:{} for n in names},co,nr,z,z,np.clip(ao,.22,1).astype(np.float32),tr,np.array(tm),dict(pose=pose))
        j=json.load(open(q+'.json')); L.append(dict(j=j,bin=base64.b64encode(open(q+'.bin','rb').read()).decode())); print(pose,sex,len(tr),os.path.getsize(q+'.bin')//1024,'KB')
json.dump(dict(list=L),open(f'{OUT}/people.json','w'),separators=(',',':'))
