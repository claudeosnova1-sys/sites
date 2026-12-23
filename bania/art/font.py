"""Собственный шрифт заголовков «Zrub»: прописные буквы, вырубленные топором.
Запуск: python font.py ../fonts/zrub.woff2 (нужны fonttools, brotli, shapely)."""
import sys, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
H, S, B, F = 700, 112, 84, 15   # высота, стойка, перекладина, расширение на концах
U = unary_union
def P(*p): return Polygon(p).buffer(0)
def q(a, c, b, n=8): return [((1-t)**2*a[0]+2*t*(1-t)*c[0]+t*t*b[0], (1-t)**2*a[1]+2*t*(1-t)*c[1]+t*t*b[1]) for t in [i/n for i in range(n+1)]]
def stroke(p, r, w=S, w2=None, f0=F, f1=F, cut0=0, cut1=0):
    """Штрих с вогнутыми боками: к концам расширяется, торец срублен под углом."""
    w2 = w2 or w; dx, dy = r[0]-p[0], r[1]-p[1]; L = math.hypot(dx,dy); ux, uy = dx/L, dy/L; nx, ny = -uy, ux
    A=lambda c,t,s: (c[0]+ux*t+nx*s, c[1]+uy*t+ny*s); m=((p[0]+r[0])/2,(p[1]+r[1])/2); wm=(w+w2)/2
    left=q(A(p,cut0,w/2+f0),A(m,0,wm/2-(f0+f1)/2),A(r,cut1,w2/2+f1)); right=q(A(r,-cut1,-w2/2-f1),A(m,0,-wm/2+(f0+f1)/2),A(p,-cut0,-w/2-f0))
    return P(*left,*right)
def V(x, y0=0, y1=H, w=S, **k):
    k.setdefault('cut0',6); k.setdefault('cut1',9); return stroke((x+w/2,y0),(x+w/2,y1),w,**k)
def D(x0,y0,x1,y1,w=S,**k):   # диагональ, обрезанная по высоте строки
    dx,dy=x1-x0,y1-y0; e=.25
    return stroke((x0-dx*e,y0-dy*e),(x1+dx*e,y1+dy*e),w,f0=8,f1=8,**k).intersection(box(-500,min(y0,y1),2000,max(y0,y1)))
def Bar(x0,x1,y,h=B,wl=0,wr=0):   # перекладина; wl/wr: клин на свободном конце
    m=(x0+x1)/2
    top=q((x0,y+h+wl),(m,y+h-4),(x1,y+h+wr)); bot=q((x1-(10 if wr else 0),y-wr),(m,y+4),(x0+(10 if wl else 0),y-wl)); return P(*top,*bot)
def lens(x0,x1,y0,y1,k=.30):   # просвет, острый сверху и снизу, как след стамески
    m=(x0+x1)/2; h=y1-y0
    return P((m,y1),*q((m,y1),(x1,y1-h*k*.55),(x1,y1-h*k*1.25)),*q((x1,y0+h*k*1.25),(x1,y0+h*k*.55),(m,y0)),*q((m,y0),(x0,y0+h*k*.55),(x0,y0+h*k*1.25)),*q((x0,y1-h*k*1.25),(x0,y1-h*k*.55),(m,y1)))
def oval(x0,x1,y0,y1,r=.34):
    m=(x0+x1)/2; h=y1-y0; a=h*r
    return P(*q((m,y1+10),(x1-8,y1+4),(x1,y1-a)),*q((x1,y0+a),(x1-8,y0-4),(m,y0-10)),*q((m,y0-10),(x0+8,y0-4),(x0,y0+a)),*q((x0,y1-a),(x0+8,y1+4),(m,y1+10)))
def ring(x0,x1,y0=0,y1=H,w=S): return oval(x0,x1,y0,y1).difference(lens(x0+w,x1-w,y0+B-14,y1-B+14))
def bowl(x0,x1,y0,y1,w=S,hb=B):   # полукруглая чаша справа от стойки
    h=y1-y0; a=h*.40; m=x0+(x1-x0)*.45
    out=P((x0,y1),(m,y1),*q((m,y1),(x1,y1-2),(x1,y1-a)),*q((x1,y0+a),(x1,y0+2),(m,y0)),(x0,y0))
    ix=x1-w; iy0,iy1=y0+hb,y1-hb; ih=iy1-iy0
    inn=P((x0,iy1+4),(x0+(ix-x0)*.35,iy1),*q((x0+(ix-x0)*.35,iy1),(ix,iy1-6),(ix,(iy0+iy1)/2+ih*.10)),*q((ix,(iy0+iy1)/2-ih*.10),(ix,iy0+6),(x0+(ix-x0)*.35,iy0)),(x0,iy0-4))
    return out.difference(inn)
def mir(g,w): return affinity.scale(g,-1,1,origin=(w/2,0))
def flip(g): return affinity.scale(g,1,-1,origin=(0,H/2))
def mv(g,x,y=0): return affinity.translate(g,x,y)
def dia(cx,cy,r): return P((cx,cy+r*1.12),(cx+r,cy+4),(cx,cy-r*1.12),(cx-r,cy-4))
G={}
W=440; R=W-S
def openC(w,mid=False):   # С и Є: раскрыто вправо, концы срублены
    g=ring(0,w).difference(P((w*.56,455),(w+60,520),(w+60,190),(w*.56,245)))
    return U([g,Bar(S-30,w*.80,H/2-B*.42,B*.84,0,12)]) if mid else g
def E_(w=370): return U([V(0),Bar(S-20,w,H-B,B,0,0),P((w-34,H),(w+4,H),(w-6,H-B-46),(w-50,H-B+4)),Bar(S-20,w-40,H/2-B/2+12,B*.92,0,12),Bar(S-20,w+6,0,B),P((w-40,0),(w+14,0),(w+4,B+48),(w-46,B-4))])
def A_():
    w=500; t=w/2; g=U([D(S*.52,0,t-10,H,S*.92),D(w-S*.52,0,t+10,H,S*1.04)]); return U([g,box(130,150,w-130,150+B*.9).intersection(P((S*.3,0),(t,H+60),(w-S*.3,0)))]),w
def La_(w=450): return U([V(R+w-W),Bar(150,w,H-B,B),stroke((150+S*.42,H),(S*.46,0),S*.9,f0=2,f1=14,cut1=-8)])
def I_(): return V(0)
G['О']=(ring(0,470),470); G['С']=(openC(430),425); G['Є']=(openC(430,True),425); G['Э']=(mir(openC(430,True),430),430)
G['А']=A_(); G['Н']=(U([V(0),V(R),Bar(60,R+40,H/2-B/2+14)]),W); G['П']=(U([V(0),V(R),Bar(30,R+60,H-B)]),W)
G['І']=(I_(),S); G['Е']=(E_(),375)
G['Г']=(U([V(0),Bar(S-20,350,H-B),P((310,H),(354,H),(342,H-B-52),(300,H-B+4))]),350)
G['Ґ']=(U([G['Г'][0],P((282,H-20),(354,H-20),(350,H+92),(300,H+84))]),350)
G['Р']=(U([V(0),bowl(S-20,430,278,H)]),425)
G['Ь']=(U([V(0),bowl(S-20,430,0,420)]),425)
G['Б']=(U([V(0),bowl(S-20,430,0,420),Bar(S-20,396,H-B),P((354,H),(400,H),(388,H-B-46),(346,H-B+4))]),425)
G['В']=(U([V(0),bowl(S-20,410,330,H),bowl(S-20,440,0,404)]),435)
G['З']=(U([bowl(150,400,330,H),bowl(150,430,0,404)]).difference(box(-50,-50,150,800)),0)
def Ze():
    g=U([bowl(120,400,332,H),bowl(120,428,0,402)]); g=g.difference(box(0,B-6,190,332)).difference(box(0,402,190,H-B+6)).difference(box(0,332,150,402))
    return U([g,P((120,H),(20,H-26),(8,H-150),(60,H-150),(120,H-B)),P((120,0),(14,26),(0,158),(54,158),(120,B))]),428
G['З']=Ze()
G['Л']=(La_(),450)
g,w=La_(470),470; G['Д']=(U([mv(affinity.scale(g,1,(H-B+10)/H,origin=(0,H)),24),Bar(0,w+52,0),P((0,B),(0,-118),(62,-128),(86,4)),P((w+52,B),(w+52,-118),(w-10,-128),(w-34,4))]),w+52)
G['И']=(U([V(0),V(R+20),P((S-24,0),(S-24,205),(R+44,H),(R+44,H-205))]),W+20)
br=P((W/2-92,H+148),(W/2-28,H+136),*q((W/2-28,H+136),(W/2+10,H+92),(W/2+48,H+136)),(W/2+112,H+148),*q((W/2+112,H+148),(W/2+10,H-32),(W/2-92,H+148)))
G['Й']=(U([G['И'][0],br]),W+20)
G['Ї']=(U([I_(),dia(-10,H+92,50),dia(S+10,H+92,50)]),S); G['Ё']=(U([E_(),dia(120,H+92,50),dia(260,H+92,50)]),375)
def K_(): return U([V(0),stroke((S-14,330),(400,H),S*.86,S*.98,f0=0,f1=8).intersection(box(0,0,900,H)),stroke((200,400),(428,-30),S*.86,S*1.06,f0=0,f1=10).intersection(box(0,0,900,H)),box(S-20,310,S+80,390)]),440
G['К']=K_()
def Zh():
    cut=box(0,0,900,H); r=U([stroke((330,330),(566,H),S*.8,S*.92,f0=0,f1=8).intersection(cut),stroke((370,400),(588,-30),S*.8,S*.98,f0=0,f1=10).intersection(cut),box(310,315,420,392)])
    return U([r,mir(r,640),V(320-S/2)]),640
G['Ж']=Zh()
def M_():
    w=560; return U([V(0),V(w-S),P((8,H),(S+20,H),(w/2+34,190),(w/2-34,190)),P((w-8,H),(w-S-20,H),(w/2-34,190),(w/2+34,190))]),w
G['М']=M_()
def T_(w=430): return U([V(w/2-S/2,f1=4),Bar(0,w,H-B),P((0,H),(44,H),(54,H-B+4),(12,H-B-52)),P((w,H),(w-44,H),(w-54,H-B+4),(w-12,H-B-52))]),w
G['Т']=T_()
def U_():
    w=470; b=D(120,0,w-S*.52,H,S*.92); return U([b.difference(box(-300,-10,150,20)),stroke((S*.5,H),(w/2+8,232),S*1.04,S*.8,f0=10,f1=0,cut0=6),P((60,0),(196,0),(228,104),(150,108),(72,92))]),w
G['У']=U_()
G['Ф']=(U([ring(0,600,96,H-96),V(300-S/2,-20,H+20)]),600)
def X_():
    w=480; return U([D(S*.56,0,w-S*.62,H,S*.94),D(w-S*.56,0,S*.62,H,S*1.06)]),w
G['Х']=X_()
tail=lambda x: P((x-10,B),(x+58,B),(x+58,-128),(x+4,-118),(x-26,0))
G['Ц']=(U([V(0),V(R),Bar(30,W+30,0),tail(W)]),W+50)
G['Ч']=(U([V(R-10),V(0,300,H),Bar(40,R+40,262),P((0,340),(0,300),(60,262),(120,262),(120,360))]),W-10)
G['Ш']=(U([V(0),V(212),V(424),Bar(30,500,0)]),424+S); G['Щ']=(U([G['Ш'][0],Bar(480,566,0),tail(424+S)]),424+S+50)
G['Ю']=(U([V(0),Bar(60,220,H/2-B/2+10),ring(184,610)]),610)
G['Я']=(U([mir(G['Р'][0],430),stroke((250,330),(S*.5,0),S*.84,S*.98,f0=0,f1=12).intersection(box(-50,0,900,400))]),430)
G['Ы']=(U([mv(G['Ь'][0],0),V(476)]),476+S)
G['Ъ']=(U([mv(G['Ь'][0],96),Bar(0,150,H-B),P((0,H),(44,H),(54,H-B+4),(12,H-B-52))]),521)
# латиница
for a,b in zip('ABCEHIKMOPTX','АВСЕНІКМОРТХ'): G[a]=G[b]
G['D']=(U([V(0),bowl(S-20,450,0,H)]),448); G['F']=(U([V(0),Bar(S-20,350,H-B),P((310,H),(354,H),(342,H-B-46),(300,H-B+4)),Bar(S-20,310,H/2-B/2,B*.92,0,12)]),350)
G['G']=(U([openC(440),V(440-S,0,330,f0=2),Bar(250,440,262,B*.9,12,0)]),440)
G['J']=(U([V(230,140,H,f0=0),P(*q((230,190),(230,70),(130,96)),(22,150),(0,40),*q((0,40),(120,-22),(230,-6)),*q((230,-6),(342,20),(342,190)))]),342)
G['L']=(U([V(0),Bar(S-20,350,0),P((306,0),(356,0),(346,B+50),(300,B-4))]),350); G['N']=(mir(G['И'][0],W+20),W+20)
G['Q']=(U([ring(0,470),stroke((270,180),(440,-70),S*.6,S*.8,f0=0,f1=6)]),470)
G['R']=(U([G['Р'][0],stroke((210,330),(404,0),S*.84,S*1.02,f0=0,f1=12).intersection(box(0,0,900,400))]),440)
def S_():
    w=420; a=ring(0,w-10,318,H,S*.94).difference(P((w*.5,402),(w+60,402),(w+60,H-150),(w*.5,H-150))); b=ring(0,w,0,402,S*.98).difference(P((-60,150),(w*.5,150),(w*.5,318),(-60,318)))
    return U([a.difference(box(w*.55,300,w+20,402)),b.difference(box(-20,318,w*.45,420)),P((70,390),(150,402),(350,330),(270,318))]),w
G['S']=S_(); G['U']=(U([V(0,170,H,f0=0),V(R,170,H,f0=0),ring(0,W,0,520).difference(box(-9,260,600,900))]),W)
G['V']=(flip(U([D(S*.52,0,240,H,S*.92),D(480-S*.52,0,240,H,S*1.04)])),480)
G['W']=(U([flip(U([D(S*.5,0,190,H,S*.9),D(330,0,200,H,S*.86)])),mv(flip(U([D(S*.5+10,0,190,H,S*.86),D(340,0,200,H,S*.98)])),262)]),660)
G['Y']=(U([stroke((S*.5,H),(235,300),S*1.02,S*.86,f1=0),stroke((420,H),(235,300),S*.9,S*.8,f1=0),V(235-S/2,0,330)]),470)
G['Z']=(U([Bar(10,420,H-B),Bar(0,430,0),D(70,0,360,H,S*.98),P((10,H),(54,H),(60,H-B),(22,H-B-46)),P((430,0),(386,0),(380,B),(418,B+46))]),430)
# цифры и знаки
G['0']=(ring(0,420),420); G['1']=(U([V(120),P((120,H),(0,H-120),(30,H-196),(140,H-130))]),232)
G['2']=(U([bowl(120,400,300,H).difference(box(0,0,215,H-B-2)).difference(P((0,300),(400,300),(258,300-1),(215,384),(0,500))),stroke((330,420),(70,40),S*.9,f0=0,f1=0).intersection(box(0,0,400,430)),Bar(0,404,0),P((404,0),(360,0),(352,B),(394,B+46)),P((140,H),(24,H-34),(8,H-170),(62,H-170),(140,H-B))]),404)
G['3']=Ze(); G['4']=(U([V(250),D(60,200,300,H,S*.86),Bar(0,420,150,B),P((0,150),(0,234),(130,234),(90,150))]),420)
G['5']=(U([bowl(120,410,0,424).difference(box(0,B,170,340)),V(40,340,H,S*.9,f0=0),Bar(60,376,H-B),P((376,H),(334,H),(326,H-B),(366,H-B-44)),P((130,0),(14,26),(0,150),(54,150),(130,B)),box(48,340,160,424)]),410)
G['6']=(U([ring(0,420,0,430),P(*q((0,260),(0,610),(290,H+10)),(340,H-80),*q((340,H-80),(S+4,560),(S,260)))]),420); G['7']=(U([Bar(0,390,H-B),D(110,0,330,H,S),P((0,H),(44,H),(54,H-B+4),(12,H-B-52))]),390)
G['8']=(U([ring(16,404,322,H,S*.92),ring(0,420,0,402,S)]),420); G['9']=(affinity.rotate(G['6'][0],180,origin=(210,H/2)),420)
G['.']=(dia(60,58,62),120); G[',']=(U([dia(60,58,62),P((20,50),(116,60),(60,-110),(16,-90))]),120); G[':']=(U([dia(60,58,62),dia(60,400,62)]),120)
G['-']=(Bar(0,210,280,B,8,8),210); G['–']=(Bar(0,350,280,B,8,8),350); G['—']=(Bar(0,520,280,B,8,8),520)
G['/']=(D(40,-60,270,H+40,S*.62),310); ap=P((0,H),(104,H+10),(60,H-190),(24,H-184)); G["'"]=(ap,104); G['’']=(ap,104)
G['!']=(U([P((4,H+6),(120,H),(84,220),(40,220)),dia(60,58,62)]),120); G['?']=(U([mv(affinity.scale(G['2'][0].intersection(box(0,300,500,900)),1,.9,origin=(0,H)),0),V(130,190,400,S*.86),dia(180,58,62)]),400)
G['+']=(U([Bar(0,340,280,B,6,6),V(170-B/2,150,494,B,f0=6,f1=6)]),340)
an=P((0,340),(120,560),(200,560),(104,340),(200,120),(120,120)); G['«']=(U([an,mv(an,170)]),370); G['»']=(mir(G['«'][0],370),370)
G['(']=(P(*q((180,H+30),(-60,H/2),(180,-60)),*q((230,-40),(70,H/2),(230,H+10))),220); G[')']=(mir(G['('][0],220),220)
SB={**{c:34 for c in 'ОСЄЭЮФCGOQ0689'},**{c:12 for c in 'ЖАХУТЧЛДЪЯAXTVWYZ147/'}}
names={}; glyphs={'.notdef':None}; cmap={}; metrics={}
def add(name,geom,w,l,r):
    pen=TTGlyphPen(None); polys=[] if geom is None else (list(geom.geoms) if geom.geom_type!='Polygon' else [geom])
    for p in polys:
        p=p.simplify(1.2)
        if p.geom_type!='Polygon' or p.area<200: continue
        for ring_,cw in [(p.exterior,True)]+[(i,False) for i in p.interiors]:
            c=list(ring_.coords)[:-1]
            if ring_.is_ccw==cw: c=c[::-1]
            pen.moveTo((round(c[0][0]+l),round(c[0][1]))); [pen.lineTo((round(x+l),round(y))) for x,y in c[1:]]; pen.closePath()
    glyphs[name]=pen.glyph(); metrics[name]=(round(w+l+r),0)
add('.notdef',box(0,0,300,700),300,50,50); add('space',None,190,0,0); cmap[32]=cmap[0xA0]='space'
for ch,(g,w) in G.items():
    n='u%04X'%ord(ch); l=SB.get(ch,46); r={'Г':4,'Ґ':4,'Р':26,'Ь':26,'Б':26,'В':28,'З':30,'К':26,'R':22,'Ж':22,'Д':44,'Л':30,'P':26,'F':4,'L':8,'Е':20,'E':20,'Я':46,'Ч':46,'K':26,'D':34,'B':28,'Ю':34}.get(ch,l)
    if ch in 'З3': l=32
    add(n,g,w,l,r); cmap[ord(ch)]=n
    if ch.lower()!=ch: cmap[ord(ch.lower())]=n
fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
gl=fb.font['glyf']; fb.setupHorizontalMetrics({n:(m[0],getattr(gl[n],'xMin',0) or 0) for n,m in metrics.items()})
fb.setupHorizontalHeader(ascent=900,descent=-180); fb.setupNameTable({'familyName':'Zrub','styleName':'Regular'}); fb.setupOS2(sTypoAscender=900,sTypoDescender=-180,usWinAscent=900,usWinDescent=180,sCapHeight=700,sxHeight=700,usWeightClass=700); fb.setupPost()
def k(a,b,v): return ' '.join(['pos [',*['u%04X'%ord(c) for c in a],'] [',*['u%04X'%ord(c) for c in b],'] %d;'%v])
fea='feature kern {'+'\n'.join([k('ГҐТРУFTPYV','АЛДЯA.,',-62),k('АЛAL','ТУЧTYVW',-34),k('ТУГTYV','ОСЄЗЕOCEaeoS'.replace('a','').replace('e','').replace('o',''),-22),k('ОСЄРЬOCDP','АХУТAXYTV',-22),k('КХKX','ОСЄOCG',-26),k('ОО','Д',-14)])+'} kern;'
addOpenTypeFeaturesFromString(fb.font,fea)
fb.font.flavor='woff2'; fb.save(sys.argv[1]); print(len(G),'glyphs')
