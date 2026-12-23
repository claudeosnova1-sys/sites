"""python run.py <баня> <steam|lounge|outside> <папка> [res] [spp] [threads]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib, kit
b,p,out=sys.argv[1:4]; res=int(sys.argv[4]) if len(sys.argv)>4 else 1024; spp=int(sys.argv[5]) if len(sys.argv)>5 else 128; th=int(sys.argv[6]) if len(sys.argv)>6 else 4
k=getattr(importlib.import_module(b),p)(); 
if p=='outside':
    k.light('SUN',(0,0,9),2.6,'#ff9a58',.12,(9,7.5,5.6)); k.light('SUN',(0,0,9),1.1,'#8fb0e8',.9,(-4,9,1))
    kit.bake(k,f'{b}_{p}',out,res,spp,(0,-12,2.2),threads=th,sky=[(.0,'#22303a'),(.49,'#33434c'),(.505,'#f0a468'),(.56,'#b7a2ac'),(.7,'#7f9cc0'),(1,'#4a6a9a')],world=('#000000',1.15))
else: W,D,H=k.info['size']; kit.bake(k,f'{b}_{p}',out,res,spp,(W*.5,D*.45,min(1.35,H*.6)),threads=th)
