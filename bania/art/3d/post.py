"""Шумоподавление карт света и сборка 3D-пакетов. python post.py <папка> <сцена...>"""
import sys, json, base64, numpy as np, cv2, os
d=sys.argv[1]
def denoise(a):
    try:
        import pyoidn; return np.asarray(pyoidn.denoise(a,hdr=True,filter_type='RTLightmap'))
    except Exception as e: print('oidn',e); return cv2.bilateralFilter(a,5,.2,2)
for s in sys.argv[2:]:
    a=np.ascontiguousarray(np.load(f'{d}/{s}_lm.npy').astype(np.float32)); m=a.sum(2)>0
    b=denoise(a); 
    # расширяем островки, чтобы не было тёмных швов
    k=m.astype(np.float32); e=b*k[...,None]
    from scipy.ndimage import distance_transform_edt as edt
    ij=edt(~m,return_distances=False,return_indices=True); e=e[ij[0],ij[1]]
    K=float(np.percentile(e[m].max(1),99.7)); q=np.clip(e/K,0,1)**(1/2.2); cv2.imwrite(f'{d}/{s}_lm.webp',(q*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])
    en=cv2.imread(f'{d}/{s}_env.png'); cv2.imwrite(f'{d}/{s}_env.webp',en,[cv2.IMWRITE_WEBP_QUALITY,80])
    j=json.load(open(f'{d}/{s}.json')); j['K']=K; j['mean']=float(e[m].mean()); json.dump(j,open(f'{d}/{s}.json','w'),separators=(',',':'))
    print(s,'K %.2f'%K,'mean %.3f'%e[m].mean(),'fill %.2f'%m.mean(),[os.path.getsize(f'{d}/{s}{x}')//1024 for x in ('.bin','_lm.webp','_env.webp')],'KB')
