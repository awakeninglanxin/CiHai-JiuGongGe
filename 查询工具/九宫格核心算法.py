# -*- coding: utf-8 -*-
"""
九宫格完整算法
包含: 阳格/阴格/子时/半补
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
from collections import Counter
from lunarcalendar import Converter, Solar

def ds(n):
    return sum(int(c) for c in str(n) if c.isdigit())

def rds(n):
    s = n
    while s >= 10:
        s = ds(s)
    return s

def jgg_dsum(n):
    return sum(int(c) for c in str(n))

def jgg_reps(s):
    """同数每 3 个升 1 个，按 0..9 升序（= 时历 APK jggReps，不排除任何数）"""
    s = str(s)
    out = []
    for i in range(10):
        c = s.count(str(i))
        if c >= 3:
            out.extend([i] * (c // 3))
    return out

def yang_grid_calc(year, month, day):
    """阳格计算（v5.1 = 时历 APK jggCompute 口径，2026-12-15 改）
    合计 ≤10 直拼（=10 补字面 10）；>10 和值链；sec=升魂+body；主魂块=root+jggReps(sec)（不排除、不递归）。
    旧 v5.0 的 MultiSoul 特例与「追加排除主魂」已删除。"""
    ds8 = '%04d%02d%02d' % (year, month, day)
    po = [int(c) for c in ds8]
    sy, sm, sd = sum(po[0:4]), sum(po[4:6]), sum(po[6:8])
    total = sy + sm + sd
    root = total
    while root > 9:
        root = jgg_dsum(root)
    up = []
    cnt = Counter(po)
    for dgt, c in sorted(cnt.items()):
        if c >= 3:
            up.extend([dgt] * (c // 3))
    if total <= 10:
        body = ''.join(str(x) for x in ([sy, sm, sd] + ([10] if total == 10 else [])))
    else:
        parts, t = [], total
        while t > 9:
            parts.append(str(t))
            t = jgg_dsum(t)
        body = ''.join(parts)
    sec = ''.join(str(x) for x in up) + body
    extra = jgg_reps(sec)
    main_block = str(root) + ''.join(str(x) for x in extra)
    return sec + main_block

def yin_grid_calc(year, month, day):
    """阴格计算: 转农历后同样算法（闰月 isleap 判据，闰月阴格前加 1）"""
    try:
        solar = Solar(year, month, day)
        lunar = Converter().Solar2Lunar(solar)
        ly = lunar.year
        lm = abs(lunar.month)
        ld = lunar.day
        leap = bool(getattr(lunar, 'isleap', False)) or lunar.month < 0
        result = yang_grid_calc(ly, lm, ld)
        if leap:
            result = '1' + str(result)
        return result
    except:
        return '0'

def missing_numbers(grid_str):
    """计算缺数（0–9 中未出现者）"""
    present = set(int(c) for c in grid_str if c.isdigit())
    missing = {0,1,2,3,4,5,6,7,8,9} - present
    return ''.join(str(x) for x in sorted(missing))

if __name__ == '__main__':
    print("=" * 60)
    print("阳格算法验证（v5.1 = 时历 APK jggCompute 口径）")
    print("=" * 60)
    tests = [
        (1991, 12, 24, '1291121'),
        (2002, 2, 12, '024239'),
        (1995, 7, 18, '404'),
        (2000, 1, 1, '02114'),
    ]
    for y, m, d, expected in tests:
        result = yang_grid_calc(y, m, d)
        print(f"  {y}/{m:02d}/{d:02d}: {result} | 期望: {expected} | {'OK' if result == expected else 'FAIL'}")
    print("\n" + "=" * 60)
    print("验证 2026-03-25（二月七）")
    print("=" * 60)
    yg = yang_grid_calc(2026, 3, 25)
    yg2 = yin_grid_calc(2026, 3, 25)
    print(f"  阳格={yg} (期望: 2202)")
    print(f"  阴格={yg2} (期望: 0219101)")
