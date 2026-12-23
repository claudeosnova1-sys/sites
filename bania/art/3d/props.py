"""Общие предметы и материалы бань."""
from kit import *
def std(k):
    m=k.mat
    m('honey','#b8743a','wood',.38); m('alder','#c79a70','wood',.55); m('pine','#d9ab72','wood',.5); m('lime','#d3b083','wood',.5)
    m('limev','#cbb08c','vag',.55); m('pinev','#d3b083','vag',.5); m('blackv','#231b1b','vag',.34); m('whitev','#d9d3c8','vag',.5); m('ceilv','#d3b48c','vag',.5)
    m('pineY','#d9a040','wood',.6); m('dark','#33211b','wood',.5); m('oak','#8a5a36','wood',.5); m('blackw','#1c1615','wood',.4)
    m('brick','#b98d74','brick',.85); m('brickd','#7d6a5c','brick',.85); m('slate','#3c3d42','slate',.45); m('checker','#ffffff','checker',.35)
    m('lam','#6d4a34','lam',.4); m('lamd','#4b362c','lam',.4); m('concrete','#5b5a58','stucco',.8); m('stone','#77736e','stucco',.85); m('stoneL','#a8aeb4','stucco',.8)
    m('steel','#c9c9cc',None,.28,1,var=0); m('steeld','#6d6660',None,.4,1,var=0); m('chrome','#e6e6ea',None,.12,1,var=0); m('iron','#18171a',None,.5,.3,var=.03); m('gold','#b08a45',None,.35,1,var=0)
    m('white','#ece8e0',None,.4,var=.02); m('cream','#e6dcc4','fabric',.42,var=.03); m('whitef','#eceae6','fabric',.45,var=.03); m('blackl','#201c1c','fabric',.4,var=.03)
    m('tv','#08090b',None,.08,var=0); m('glass','#9fb6bd',None,.05,var=0); m('green','#3f5a34',None,.8,var=.35); m('red','#9d1f1c',None,.35,var=.03); m('water','#2a4a52',None,.05,var=0)
    m('redwood','#8a3428','wood',.45); m('logr','#73402f','wood',.6); m('logd','#4a2d24','wood',.6); m('logy','#c79350','wood',.5); m('grey','#77736f','wood',.55); m('greyd','#4b4543','wood',.55); m('sage','#7d9a88','vag',.5); m('green2','#a5cf33','fabric',.4,var=.02); m('relief','#f0ebe2','relief',.8); m('bamboo','#a5642f','bamboo',.6); m('mosaic','#ffffff','mosaic',.2); m('whwood','#e6d6c2','vag',.6); m('whw','#ddd6ca','wood',.6); m('plaster','#e9e6e0','stucco',.85); m('roofb','#4a3a34','roof',.4); m('roofr','#6e2f28','roof',.4); m('shing','#4a4c50','shingle',.95); m('blackb','#2b292c','deck',.45); m('deckr','#8a4630','deck',.55); m('decko','#b06a35','deck',.5); m('deckg','#6b625a','deck',.7); m('hull','#d8d8d4','stucco',.7); m('hullg','#7c838a','stucco',.6); m('grass','#5a6238','shingle',1); m('ground','#5a4c3e','shingle',1); m('buoy','#d8401f',None,.5); m('blind','#8f1a26','fabric',.7); m('tent','#262a36',None,.35); m('curtain','#dccfb8','fabric',.9); m('winw','#ffc070',None,.8,emit=5,var=0); m('leather','#e8dcc0',None,.32,var=.02); m('chairr','#6e241f','wood',.35); m('blackfl','#17151a','lam',.25); m('snow','#dfe6ee','stucco',.9)
    m('steamdoor','#a8703f','p_door',.35,emit=1.2,var=0); m('glassb','#4a3226',None,.08,var=0); m('mirror','#dfe4e6',None,.03,1,var=0)
    m('flower','#d9577a',None,.7,var=.3); m('hot','#ff7a2a',None,.8,emit=9,var=.25); m('led','#ff2a12',None,.8,emit=9,var=0); m('ledb','#a9d6ff',None,.8,emit=9,var=0); m('bulb','#ffd9a0',None,.8,emit=14,var=0)
    m('winb','#ffffff','p_winter',.8,emit=2.6,var=0); m('wind','#ffffff','p_river',.8,emit=3,var=0); m('salt','#ffb060','salt',.8,emit=4,var=0)
    for d in ('map','ship','roger','sunset','sea','tiles','sign','flower','glass'): m('p_'+d,'#ffffff','p_'+d,.3 if d in('map','sunset','glass') else .6,var=0)
    m('rug','#e8e6e2','rug',.95,var=0); return k
def slats(k,a,b,m,g,w=.085,gap=.013,h=.03):
    """настил из реек вдоль g на высоте b.z (верх)"""
    i='xyz'.index(g); j=1-i; lo=[min(a[t],b[t]) for t in (0,1)]; hi=[max(a[t],b[t]) for t in (0,1)]; L=hi[j]-lo[j]; n=max(1,round((L+gap)/(w+gap))); ww=(L+gap)/n-gap
    for q in range(n):
        s=lo[j]+q*(ww+gap); p=[0,0,b[2]-h]; r=[0,0,b[2]]; p[i],r[i]=lo[i],hi[i]; p[j],r[j]=s,s+ww; k.box(p,r,m,g,skip='z')
def board(k,a,b,m,g): k.box(a,b,m,g)
def bucket(k,x,y,z,r=.13,h=.17,m='pine',hoop='steeld',water=True,ladle=True):
    k.lathe((x,y,z),[(0.001,0),(r*.88,0),(r,h),(r*.9,h),(r*.82,h*.75 if water else .03)],m,18)
    for t in (.2,.75): k.lathe((x,y,z),[(r*(.88+.12*t)+.004,h*t-.012),(r*(.88+.12*t)+.005,h*t+.012)],hoop,18)
    if water: k.lathe((x,y,z+h*.76),[(r*.86,0),(.001,0)],'water',14)
    if ladle: k.tube([(x+r*.2,y,z+h*.8),(x+r*.9,y+r*.3,z+h*1.25),(x+r*2.2,y+r*.8,z+h*1.9)],.011,m,6); k.ball((x+r*.1,y,z+h*.85),(.045,.045,.035),m,10,6)
def leaves(k,c,r,m,n=90,sz=.05):
    c=Vector(c); R=k.R
    for _ in range(n):
        d=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); d.z=abs(d.z)*.8+.05; p=c+Vector((d.x*r[0],d.y*r[1],d.z*r[2]))*R.uniform(.75,1.05); t=d.orthogonal().normalized(); t.rotate(Matrix.Rotation(R.random()*6.3,3,d)); q=d.cross(t); s=sz*R.uniform(.7,1.2)
        nn=(d+Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(-.2,.5)))).normalized(); t=(t-nn*t.dot(nn)).normalized(); q=nn.cross(t)
        k.add([p-t*s,p-q*s*.45+nn*.004,p+t*s,p+q*s*.45+nn*.004],[[0,1,2,3],[3,2,1,0]],[[(0,0)]*4]*2,m)
def stones(k,x0,y0,x1,y1,z,m='stone',r=.07,n=26,hot=0):
    for i in range(n):
        x,y=k.R.uniform(x0,x1),k.R.uniform(y0,y1); d=max(abs(x-(x0+x1)/2)/(x1-x0),abs(y-(y0+y1)/2)/(y1-y0))*2; k.rock((x,y,z+(1-d)*r*1.6*k.R.random()),r*k.R.uniform(.75,1.2),'hot' if k.R.random()<hot else m)
def window(k,ax,pos,u0,z0,u1,z1,frame,pane,inward,fw=.05,fd=.05,mull=(),glass_in=.02):
    """рама и светящееся стекло в стене; inward +1 если комната в сторону роста координаты"""
    P=(lambda d,u,z:(pos+inward*d,u,z)) if ax=='x' else (lambda d,u,z:(u,pos+inward*d,z))
    for a,b in (((u0-fw,z0-fw),(u1+fw,z0)),((u0-fw,z1),(u1+fw,z1+fw)),((u0-fw,z0),(u0,z1)),((u1,z0),(u1+fw,z1))): k.box(P(-.02,*a),P(fd,*b),frame)
    for m_ in mull: k.box(P(-.02,m_-.03,z0),P(fd*.7,m_+.03,z1),frame)
    q=[P(.012,u0,z0),P(.012,u1,z0),P(.012,u1,z1),P(.012,u0,z1)]
    if (ax=='x')==(inward<0): uv=[(1,0),(0,0),(0,1),(1,1)]; q=[q[1],q[0],q[3],q[2]]; uv=[(0,0),(1,0),(1,1),(0,1)]
    else: uv=[(0,0),(1,0),(1,1),(0,1)]
    k.quad(q,pane,uv,1)
    c=P(.06,(u0+u1)/2,(z0+z1)/2); t=P(1,(u0+u1)/2,(z0+z1)/2-.25); return c,t,(u1-u0),(z1-z0)
def picture(k,ax,pos,u0,z0,u1,z1,m,frame,inward,fw=.05,d=.03):
    P=(lambda d,u,z:(pos+inward*d,u,z)) if ax=='x' else (lambda d,u,z:(u,pos+inward*d,z))
    if fw:
        for a,b in (((u0-fw,z0-fw),(u1+fw,z0)),((u0-fw,z1),(u1+fw,z1+fw)),((u0-fw,z0),(u0,z1)),((u1,z0),(u1+fw,z1))): k.box(P(0,*a),P(d,*b),frame)
    else: k.box(P(0,u0,z0),P(d-.004,u1,z1),frame)
    e=d*.5 if fw else d; q=[P(e,u0,z0),P(e,u1,z0),P(e,u1,z1),P(e,u0,z1)]
    if (ax=='x')!=(inward>0): q=[q[1],q[0],q[3],q[2]]
    k.decal(q,m)
def lantern(k,x,y,z,m='iron',s=1.):
    k.box((x-.05*s,y-.05*s,z),(x+.05*s,y+.05*s,z+.16*s),'bulb'); k.lathe((x,y,z+.16*s),[(.09*s,0),(.03*s,.07*s),(.001,.09*s)],m,8); k.lathe((x,y,z-.03*s),[(.001,0),(.07*s,.03*s)],m,8)
    for a in range(4): 
        X=x+.055*s*(1 if a&1 else -1); Y=y+.055*s*(1 if a&2 else -1); k.box((X-.006,Y-.006,z),(X+.006,Y+.006,z+.16*s),m)
def headrest(k,m='pine'):
    """подголовник, строится в начале координат: 0.45 x 0.3"""
    n=9
    for i in range(n):
        t=i/(n-1); z=.02+.13*math.sin(pi*min(1,t*.72+.05)); k.box((-.22,-.15+t*.3,z),(.22,-.15+t*.3+.03,z+.014),m,'x')
    for x in (-.21,.19): k.box((x,-.15,0),(x+.02,.16,.05),m); k.box((x,-.08,.05),(x+.02,.12,.12),m)
def mug(k,x,y,z,m='white'): k.lathe((x,y,z),[(.001,0),(.036,0),(.038,.09),(.032,.09),(.03,.02),(.001,.02)],m,12); k.tube(k.arc((x+.037,y,z+.075),(x+.037,y,z+.02),(.035,0,0),6),.006,m,6)
def sofa(k,L,m,seat=.42,depth=.62,back=.88,arms=(1,1),n=3,base='blackl'):
    """диван вдоль x от 0 до L, спинка у y=0, сиденье в сторону +y"""
    k.box((0,.03,.04),(L,depth-.05,.2),base); a0=.16*arms[0]; a1=.16*arms[1]; w=(L-a0-a1)/n
    for i in range(n):
        k.rbox((a0+i*w,.12,.2),(a0+(i+1)*w,depth,seat),.05,m,puff=.03); k.rbox((a0+i*w,0,.3),(a0+(i+1)*w,.24,back),.08,m,puff=.04)
    if arms[0]: k.rbox((0,0,.1),(.18,depth,.62),.07,m,puff=.02)
    if arms[1]: k.rbox((L-.18,0,.1),(L,depth,.62),.07,m,puff=.02)

def gable(k,hx,y0,y1,ez,rz,m,edge,over=.45,th=.09,uv=None,x0=0):
    """двускатная крыша, конёк вдоль y; hx половина ширины дома"""
    s_=(rz-ez)/hx; X=hx+over; e=ez-over*s_
    for sg in (-1,1):
        a,b=(x0+sg*X,y0,e+th),(x0+sg*X,y1,e+th); c,d=(x0,y1,rz+th),(x0,y0,rz+th)
        q=[b,a,d,c] if sg<0 else [a,b,c,d]; L=(Vector(b)-Vector(a)).length; h=(Vector(d)-Vector(a)).length; su,sv=k.sz(m)
        k.sheet(lambda u,v,q=q:Vector(q[0]).lerp(Vector(q[1]),u).lerp(Vector(q[3]).lerp(Vector(q[2]),u),v),6,4,m); q2=[(p[0],p[1],p[2]-th) for p in q]; k.sheet(lambda u,v,q=q2:Vector(q[1]).lerp(Vector(q[0]),u).lerp(Vector(q[2]).lerp(Vector(q[3]),u),v),6,4,edge)
        for y,f in ((y0,-1),(y1,1)):
            p=[(x0+sg*X,y,e-.07),(x0,y,rz-.07),(x0,y,rz+th+.01),(x0+sg*X,y,e+th+.01)]; p=p if (sg<0)==(f<0) else p[::-1]; k.quad(p,edge)
        k.box((x0+sg*X-.02,y0,e-.03),(x0+sg*X+.02,y1,e+th),edge)
    k.cyl((x0,y0,rz+th),(x0,y1,rz+th),.07,edge,n=8)
def rail(k,a,b,z,h,posts,m,boards=(),cap=True,pr=.03):
    """ограждение от a до b (x,y)"""
    a,b=Vector((*a,z)),Vector((*b,z)); n=max(1,round((b-a).length/posts)); d=(b-a).normalized(); w=Vector((-d.y,d.x,0))
    for i in range(n+1): p=a.lerp(b,i/n); k.box((p.x-pr,p.y-pr,z),(p.x+pr,p.y+pr,z+h),m)
    for z0,z1 in boards:
        t=.018; q=[a-w*t,b-w*t,b+w*t,a+w*t]; ang=math.atan2(d.y,d.x)
        with k.at(a.x,a.y,z,ang): k.box((0,-t,z0),((b-a).length,t,z1),m,'x')
    if cap:
        with k.at(a.x,a.y,z,math.atan2(d.y,d.x)): k.box((0,-.05,h),((b-a).length,.05,h+.04),m,'x')
def ladder(k,x,y,z,m='chrome',ry=0,w=.5,down=1.1):
    with k.at(x,y,z,ry):
        for s_ in (-w/2,w/2): k.tube([(s_,-.55,0),(s_,-.55,.55),(s_,-.45,.8),(s_,-.25,.92),(s_,-.05,.8),(s_,.05,.4),(s_,.08,-down)],.022,m,8)
        for i in range(4): k.box((-w/2,.04,-.25-i*.25),(w/2,.12,-.22-i*.25),m)
def buoy(k,c,r=.3,ax='y',inward=-1):
    c=Vector(c)
    for i in range(8):
        def fn(u,v,i=i):
            a=(i+u)*pi/4; b=v*2*pi; R_=r+.06*math.cos(b); p=(R_*math.cos(a),.06*math.sin(b),R_*math.sin(a)); p=p if ax=='y' else (p[1],p[0],p[2]); return c+Vector(p)
        k.sheet((lambda u,v,f=fn:f(1-u,v)) if ax=='x' else fn,4,8,'buoy' if i%2 else 'white')
def bent_chair(k,m='chairr'):
    """венский стул, сидит лицом к +y"""
    k.lathe((0,0,.43),[(.001,0),(.2,0),(.215,.015),(.21,.035),(.001,.03)],m,20)
    for x,y in ((-.15,-.13),(.15,-.13),(-.15,.15),(.15,.15)): k.tube([(x,y,.43),(x*1.15,y*1.15,.2),(x*1.4,y*1.4,0)],.016,m,7)
    k.tube([(.19*math.cos(a/14*2*pi),.19*math.sin(a/14*2*pi),.2) for a in range(15)],.009,m,6)
    k.tube([(-.24,.12,.43),(-.27,.1,.64),(-.26,-.05,.69)]+[(.27*math.cos(pi+a/10*pi),-.05+.2*math.sin(pi+a/10*pi),.7+.06*math.sin(a/10*pi)) for a in range(11)]+[(.26,-.05,.69),(.27,.1,.64),(.24,.12,.43)],.02,m,8)
    for a in range(-3,4): k.tube([(a*.03,-.17,.44),(a*.05,-.24,.74)],.009,m,6)
def barrel(k,x,y,r=.3,h=.8,m='oak',hoop='iron',top=None,z=0):
    k.lathe((x,y,z),[(.001,0),(r*.84,0),(r*.95,h*.25),(r,h*.5),(r*.95,h*.75),(r*.85,h),(r*.79,h),(r*.77,h-.03),(.001,h-.03)],m,24)
    for t in (.06,.3,.7,.93): q=r*(.84+.16*math.sin(pi*t))+.006; k.lathe((x,y,z+h*t),[(q-.002,-.018),(q+.003,-.018),(q+.003,.018),(q-.002,.018)],hoop,24)
def sinkbarrel(k,x,y,r=.3,h=.78,m='oak',ang=pi/2):
    barrel(k,x,y,r,h,m); k.lathe((x,y,h),[(r*.9,-.01),(r*.92,.015),(r*.72,.018),(r*.6,-.08),(.001,-.1)],'chrome',24); c,s_=math.cos(ang),math.sin(ang); b=Vector((x-c*r*.78,y-s_*r*.78,h)); k.tube([b,b+Vector((0,0,.2)),b+Vector((c*.05,s_*.05,.26)),b+Vector((c*.14,s_*.14,.23))],.014,'chrome',8)
def tv(k,ax,pos,u0,z0,u1,z1,inward):
    P=(lambda d,u,z:(pos+inward*d,u,z)) if ax=='x' else (lambda d,u,z:(u,pos+inward*d,z)); k.box(P(.02,u0,z0),P(.055,u1,z1),'iron'); k.box(P(.05,u0+.012,z0+.02),P(.058,u1-.012,z1-.012),'tv')
def herb(k,c,m='green',n=60,r=(.09,.09,.2)): leaves(k,c,r,m,n,.045)

def bank(k,y,w=9,depth=6):
    """кусочек берега у трапа"""
    k.sheet(lambda u,v:((.5-u)*w*(1.0+.25*math.sin(v*5)),y-v*depth+.35*math.sin(u*9)*(1-v),-.35+.85*min(1,v*3.2)+.07*math.sin(u*13+v*7)),18,8,'ground'); R=k.R
    for i in range(150):
        x,yy=R.uniform(-w*.45,w*.45),y-R.uniform(.7,depth*.95)
        if abs(x)<.9: continue
        h=R.uniform(.12,.34); a=R.random()*3; d=Vector((math.cos(a)*.05,math.sin(a)*.05,0)); b=Vector((x,yy,.42)); t=b+Vector((R.uniform(-.08,.08),R.uniform(-.08,.08),h)); k.add([b-d,b+d,t],[[0,1,2],[2,1,0]],[[(0,0)]*3]*2,'grass')
