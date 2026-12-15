# -*- coding: utf-8 -*-
"""企业制度页 v5.1 补丁校验：把页面脚本在 node 里跑起来，与 Python v5.1 核心抽样对拍。"""
import sys, json, random
sys.path.insert(0, r'D:/AAA我的文件/慈海九宫格_整合版/核心引擎')
import nine_palace_core_v5 as core
from lunarcalendar import Converter, Solar
from datetime import date, timedelta

random.seed(7)
dates = ['2000/01/07', '2000/02/24', '1991/08/16', '2012/12/21', '2020/05/23', '1991/12/24',
         '2002/02/12', '1995/07/18', '2000/01/01', '1901/01/07', '2011/12/12', '2026/03/25',
         '1933/07/22', '1900/01/01', '2100/12/31', '2000/01/08', '2000/01/06']
d0 = date(1900, 1, 1)
for _ in range(600):
    dt = d0 + timedelta(days=random.randrange(0, 73414))
    dates.append(dt.strftime('%Y/%m/%d'))

def ds_root(n):
    # 12 进制主魂基位 = ds(合计) 只折一级（可落 10/11/12），不折到一位
    return sum(int(c) for c in str(n))

exp = []
for ds_ in dates:
    y, m, d = [int(x) for x in ds_.split('/')]
    r = core.calc(ds_, '午时', 'male')
    yp = r['阳格结构']
    lu = Converter().Solar2Lunar(Solar(y, m, d))
    ly, lm, ld = lu.year, lu.month, lu.day
    yinp = core.yangParts(ly, lm, ld)
    yin_grid = r['阴格']
    exp.append(dict(date=ds_, yg=r['阳格'], yin=yin_grid, y_route=yp['route'],
                    y_total=yp['total'], y_soul12=ds_root(yp['total']),
                    y_mainBlock=yp['main_block'],
                    leap=bool(lu.isleap),
                    yin_soul12=ds_root(yinp['total']) if yinp else None,
                    ly=ly, lm=abs(lm), ld=ld))

out = r'C:/Users/ThinkPad/WorkBuddy/2026-10-10-18-09-11/_ent_exp.json'
json.dump(exp, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('exp', len(exp), 'leap days', sum(1 for e in exp if e['leap']))
