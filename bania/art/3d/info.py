"""Обновляет места гостей, ракурсы и яркость в готовых json без нового расчёта света: python info.py <папка>"""
import sys, os, json, importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); d=sys.argv[1]
for b in ('prytulok','silver','mayachok','bilyi'):
    m=importlib.import_module(b)
    for p in ('steam','lounge','outside'):
        k=getattr(m,p)(); f=f'{d}/{b}_{p}.json'; j=json.load(open(f)); j.update(info=k.info,seats=k.seats,views=k.views); json.dump(j,open(f,'w'),separators=(',',':'))
