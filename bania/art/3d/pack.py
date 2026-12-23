"""Запись сетки в компактный бинарный формат (позиции u16, нормали i8, две развёртки u16)."""
import json, numpy as np
def write(path,names,mats,co,nrm,a0,a1,c,tr,tm,extra):
    P=np.stack([co[:,0],co[:,2],-co[:,1]],1); N=np.stack([nrm[:,0],nrm[:,2],-nrm[:,1]],1); lo,hi=P.min(0),P.max(0); um=max(1e-6,np.abs(a0).max())
    q=np.zeros((len(P),),dtype=[('p','<u2',3),('c','u1'),('_','u1'),('n','i1',3),('_2','i1'),('u','<u2',2),('l','<u2',2)])
    q['p']=np.round((P-lo)/(hi-lo)*65535); q['n']=np.round(N*127); q['u']=np.round(np.clip(a0/um,0,1)*65535); q['l']=np.round(np.clip(a1,0,1)*65535); q['c']=np.clip(c*170,0,255)
    u,inv=np.unique(q,return_inverse=True); idx=inv[tr].astype(np.uint32); order=np.argsort(tm,kind='stable'); idx=idx[order]; tm=tm[order]
    # порядок вершин по первому использованию
    fl=idx.ravel(); _,first=np.unique(fl,return_index=True); seq=fl[np.sort(first)]; rm=np.empty(len(u),np.uint32); rm[seq]=np.arange(len(seq)); u=u[seq]; idx=rm[idx]
    g=[]; 
    for i in np.unique(tm): w=np.where(tm==i)[0]; g.append([names[i],int(w[0]*3),int(len(w)*3)])
    open(path+'.bin','wb').write(u.tobytes()+idx.astype(np.uint32 if len(u)>65535 else np.uint16).tobytes())
    json.dump(dict(nv=len(u),ni=int(idx.size),lo=lo.tolist(),hi=hi.tolist(),um=float(um),g=g,m={n:mats[n] for n in names if any(x[0]==n for x in g)},**extra),open(path+'.json','w'))
