"""Текстуры: процедурные (дерево, кирпич, черепица...) и куски настоящих фото бань (стол-карта, картины, плитка).
python tex.py <папка с фото> <папка вывода>"""
import sys, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
PH,OUT=sys.argv[1:3]; rs=np.random.RandomState(4)
def noise(h,w,fy,fx,oc=5,seed=0):
    """бесшовный шум: fy, fx число ячеек на плитку"""
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); a=1; t=0
    for k in range(oc):
        gy,gx=max(1,int(fy*2**k)),max(1,int(fx*2**k)); g=r.rand(gy,gx).astype(np.float32); g=np.pad(g,2,mode='wrap')
        y=(np.arange(h)+.5)/h*gy+1.5; x=(np.arange(w)+.5)/w*gx+1.5
        o+=a*cv2.remap(g,np.tile(x.astype(np.float32),(h,1)),np.tile(y.astype(np.float32)[:,None],(1,w)),cv2.INTER_CUBIC); t+=a; a*=.55
    return o/t
def norm(a,m=.72,s=.1): return m+(a-a.mean())/(a.std()+1e-6)*s
def save(n,a,q=80):
    a=np.clip(a,0,1); a=a if a.ndim==3 else np.dstack([a]*3); cv2.imwrite(f'{OUT}/{n}.webp',(a*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
def wood(h,w,seed,ky=14):
    """волокно вдоль x, годовые кольца, сучки"""
    n=noise(h,w,3,1,4,seed); y=np.arange(h)[:,None]/h; r=np.random.RandomState(seed)
    X,Y=np.meshgrid(np.arange(w)/w,np.arange(h)/h); f=Y*ky+n*7; kn=np.zeros((h,w))
    for _ in range(5):
        cx,cy=r.rand(2); s=r.uniform(.012,.022); dx=(X-cx+.5)%1-.5; dy=(Y-cy+.5)%1-.5; d=np.sqrt((dx*.55)**2+(dy*w/h*.5*.9)**2)
        f+=np.exp(-(d/(s*3.2))**2)*3*np.sign(dy+1e-9); kn=np.maximum(kn,np.exp(-(d/s)**2*1.6))
    ring=np.abs(((f%1)*2-1)); ring=ring**2.2; fib=noise(h,w,h/3,6,3,seed+9); big=noise(h,w,2,2,3,seed+5)
    a=.76-ring*.055+(fib-.5)*.10+(big-.5)*.12-kn*.05  # рисунок дерева спокойный, без ярких сучков
    return a
def warm(a,k=1.):
    """тёмные места теплее"""
    d=np.clip(.8-a,-.2,.7)*k; return np.dstack([a+d*.10,a-d*.04,a-d*.20])
def planks(h,w,nb,seed,gap=5,dark=.28,bevel=6,joint=0):
    a=np.zeros((h,w)); ph=h//nb; big=wood(h,w,seed); 
    for i in range(nb):
        s=rs.randint(0,w); t=np.roll(np.roll(big,s,1),rs.randint(0,h),0)[:ph]*(1+rs.uniform(-.07,.07))
        yy=np.arange(ph); e=np.minimum(yy,ph-1-yy); m=np.clip((e-gap/2)/bevel,0,1); hi=np.exp(-((yy-gap/2-bevel)/2.5)**2)*.10
        t=t*(dark+(1-dark)*m[:,None]**.6)+hi[:,None]
        if joint:
            x=rs.randint(0,w); d=np.abs((np.arange(w)-x+w//2)%w-w//2); t*=(.45+.55*np.clip(d/joint,0,1))[None]
        a[i*ph:(i+1)*ph]=t
    a[nb*ph:]=a[nb*ph-1]; return a
W=wood(512,1024,3); save('wood',warm(W))
save('vag',warm(planks(576,960,6,11,3,.42,5)*.85+.13))
save('deck',warm(planks(576,960,6,21,7,.10,3)))
save('lam',warm(planks(512,1024,6,31,2,.45,2,joint=2)))
# кирпич
def brick(h,w,rows,cols,seed,mort,col):
    a=np.zeros((h,w,3)); rh=h//rows; bw=w//cols; n=noise(h,w,12,12,6,seed); fine=noise(h,w,h/4,w/4,2,seed+1); big=noise(h,w,4,4,3,seed+2); D=np.zeros((h,w))
    for r in range(rows):
        for c in range(-1,cols+1):
            x0=c*bw+(bw//2 if r%2 else 0); y0=r*rh; v=rs.uniform(-.07,.07); tone=np.array(col)*(1+v)*np.array([1,1+rs.uniform(-.04,.04),1+rs.uniform(-.06,.04)])
            ys=np.arange(y0,y0+rh); xs=np.arange(x0,x0+bw); dy=np.minimum(ys-y0,y0+rh-1-ys); dx=np.minimum(xs-x0,x0+bw-1-xs); d=np.minimum(dy[:,None],dx[None]).astype(float); xs=xs%w
            d+=(n[np.ix_(ys,xs)]-.5)*9; k=np.clip((d-mort)/4,0,1); D[np.ix_(ys,xs)]=k
            t=tone*(1+(n[np.ix_(ys,xs)]-.5)*.25+(fine[np.ix_(ys,xs)]-.5)*.22)[...,None]; a[np.ix_(ys,xs)]=t*k[...,None]+(1-k[...,None])*np.array([.50,.47,.44])*(.8+.4*fine[np.ix_(ys,xs)])[...,None]
    sh=gf(D,1); sh=np.clip((np.roll(sh,2,0)-np.roll(sh,-2,0))*.5,-.25,.25); return np.clip(a*(1-sh[...,None])*(.86+.28*big[...,None]),0,1)
save('brick',brick(480,640,6,4,41,4,[.80,.74,.68]))
sl=noise(512,1024,5,8,6,51); cr=np.abs(noise(512,1024,4,6,5,52)-.5); a=.62+(sl-.5)*.5-np.exp(-(cr/.012)**2)*.12
for y in (0,256): a[y:y+4]*=.25
for r_,off in ((0,0),(256,340)):
    for x in range(off,1024+off,512): a[r_:r_+256,(x%1024):(x%1024)+4]*=.25
save('slate',a)
# металлочерепица: волна и ступень
h,w=448,672; X=np.arange(w)/w; Y=np.arange(h)/h; wv=.5+.5*np.sin(X*2*np.pi*5); st=(Y*2)%1
a=(.45+.42*wv[None]**1.2)*(1-.55*np.exp(-((1-st)/.07)**2)[:,None])*(1+.18*np.exp(-((st-.08)/.05)**2)[:,None])*(.93+.14*noise(h,w,8,12,5,61)); save('roof',a)
save('stucco',.80+(noise(512,512,40,40,4,71)-.5)*.10+(noise(512,512,3,3,3,72)-.5)*.05)
c=np.zeros((384,384)); c[:192,:192]=1; c[192:,192:]=1; n=noise(384,384,20,20,5,81); t=np.where(c[...,None]>0,[.86,.90,.92],[.20,.36,.50])*(.88+.24*n[...,None])
for g in (0,192): t[g:g+3]*=.6; t[:,g:g+3]*=.6
save('checker',t)
fa=noise(256,256,128,128,1,91); save('fabric',.8+(fa-.5)*.14+(noise(256,256,3,3,3,92)-.5)*.08)
# 3D-кирпич белый на потолке
re=np.zeros((512,768))+.9
for r in range(12):
    for q in range(-1,7):
        x0=q*128+(64 if r%2 else 0); hgt=rs.uniform(.70,1); y0=int(r*512/12); y1=int((r+1)*512/12)
        for x in range(x0,x0+128):
            g=(x-x0)/128; re[y0:y1,x%768]=hgt*(.84+.16*g)*(1-.45*np.exp(-(g/.03)**2))
        re[y0:y0+3]*=.75
save('relief',gf(re,.8)*(.93+.14*noise(512,768,60,90,3,95)))
bm=np.zeros((256,512)); yy=np.arange(256)
bm[:]=(.62+.33*np.abs(np.sin(yy/256*np.pi*16)))[:,None]; bm*=(.75+.5*noise(256,512,16*1,20,3,101)); 
for x in (90,346): bm[:,x:x+7]*=.45
save('bamboo',warm(bm*.95,1.4))
save('shingle',.62+(noise(512,512,200,200,2,111)-.5)*.55+(noise(512,512,5,5,4,112)-.5)*.2)
# мозаика душа, ковёр, соляное окно
mo=np.zeros((384,384,3)); pal=np.array([[.86,.88,.86],[.55,.62,.66],[.30,.36,.42],[.70,.72,.68],[.42,.50,.58],[.20,.24,.30]])
for r in range(16):
    for q in range(16): mo[r*24:r*24+24,q*24:q*24+24]=.62; mo[r*24+2:r*24+22,q*24+2:q*24+22]=pal[rs.randint(6)]*rs.uniform(.85,1.1)
save('mosaic',mo*(.92+.16*noise(384,384,30,30,3,121)[...,None]))
S_=512; X,Y=np.meshgrid(np.arange(S_)/S_,np.arange(S_)/S_); g=np.zeros((S_,S_))
for cx,cy,R in ((.5,.5,.42),(0,0,.27),(1,0,.27),(0,1,.27),(1,1,.27)):
    d=np.hypot(X-cx,Y-cy)/R; t=np.arctan2(Y-cy,X-cx); m=(d<1)*((np.sin(t*12+np.sin(d*9)*1.2)*np.cos(d*21)>.12)|(np.abs(d-.97)<.03)|(np.abs(d-.5)<.03)); g=np.maximum(g,m)
rg=np.array([.24,.25,.27])+g[...,None]*np.array([.52,.50,.46]); save('rug',rg*(.8+.4*noise(S_,S_,120,120,2,131)[...,None]))
v=noise(160,640,5,16,5,141); u=np.abs(noise(160,640,3,9,4,142)-.5); a=np.clip(1.25-np.abs(v-.5)*1.6-np.exp(-(u/.05)**2)*.55,0,1); save('salt',np.dstack([np.clip(a*1.1+.1,0,1),a*.72+.05,a*.42]))
# матовое стекло двери в парную: тёплый свет, пар
Y=np.linspace(0,1,256)[:,None]; n=noise(256,128,4,2,4,151); g=np.clip(.35+.75*np.exp(-((Y-.42)/.30)**2)*(.6+.8*n),0,1.0); save('p_door',np.dstack([g,g*.86,g*.72]))
# ---- фото
def quad(n,f,pts,size,gain=1,q=84,post=None):
    im=cv2.imread(f'{PH}/{f}.webp'); w,h=size; M=cv2.getPerspectiveTransform(np.float32(pts),np.float32([[0,0],[w,0],[w,h],[0,h]])); a=cv2.warpPerspective(im,M,size,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[...,::-1]/255.
    a=np.clip(a*gain,0,1); a=post(a) if post else a; save(n,a,q); return a
if __name__=='__main__':
    import json; 
    for n,v in json.load(open(sys.argv[3])).items(): quad(n,v['f'],v['p'],v['s'],v.get('g',1))
