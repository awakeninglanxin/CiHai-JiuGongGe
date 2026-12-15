# -*- coding: utf-8 -*-
import sys, json, importlib.util
sys.path.insert(0, r'D:/AAA我的文件/慈海九宫格_整合版/核心引擎')
import nine_palace_core_v5 as n
spec = importlib.util.spec_from_file_location('oldv5', r'D:/AAA我的文件/慈海九宫格_整合版/核心引擎/_bak_v5_20261215_original.py')
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)

dates = ['2003/02/02', '1991/12/24', '2002/02/12', '1995/07/18', '2012/12/21', '2014/02/28',
         '2000/02/24', '2000/11/15', '2000/01/07', '2001/11/14', '2011/12/12', '1901/01/07']
out = []
for ds in dates:
    y, m, d = [int(x) for x in ds.split('/')]
    r = n.calc(ds, '午时', 'male')
    yp = r['阳格结构']
    ro = old.calc(ds, '午时', 'male')
    yy = n.yangParts(y, m, d)
    oy = old.yangCalc(y, m, d)
    out.append(dict(date=ds, y=y, m=m, d=d, sy=yy['sy'], sm=yy['sm'], sd=yy['sd'], total=yy['total'], root=yy['root'],
                    route=yy['route'], body=yy['body'], sec=yy['sec'], extra=yy['extra'], mainBlock=yy['main_block'], bodyParts=yy['body_parts'],
                    grid=yy['grid'], yin=r['阴格'], old_grid=oy[0], old_route=(oy[3] if len(oy) > 3 else ''),
                    diff=(yy['grid'] != oy[0]), leap=('1' == (r['阴格'] or '')[:1] and False)))
for o in out:
    print(o['date'], 'total', o['total'], 'route', o['route'], 'new', o['grid'], 'old', o['old_grid'], 'oldRoute', o['old_route'], 'diff', o['diff'], 'yin', o['yin'])
json.dump(out, open(r'C:/Users/ThinkPad/WorkBuddy/2026-10-10-18-09-11/_cases12.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
