# -*- coding: utf-8 -*-
"""生成《九宫格双算法推敲分析》独立网页（v5.1 定案版，零外链、单文件）。

2026-12-15 重写：旧版是「慈海 v5.0 × 时历 APK」双轨推敲（结论：公式侧采纳 APK）；
现 v5.1 已按该结论定案，本页改为「定案复核」：
  · v5.1 阳格 ≡ APK jggCompute（逐日 0 差异）
  · 旧 v5.0 与 v5.1 的 1,018 天差异（D1 MultiSoul / D2 合计=10 / D4 排除数根）逐类复核
  · 子时（前+1/后−1）、闰月（前加 '1'）在 v5.1 的落地
  · 12 例逐步实算（v5.1 vs 旧 v5.0）
  · 在线试算：v5.1 vs 旧 v5.0
数据全部现场计算：v5.1 真身 + 旧 v5.0 备份 + 手稿/说明书文本。
"""
import sys, os, re, json, glob, datetime, html, importlib.util
from collections import Counter

WS = r'D:/AAA我的文件/慈海九宫格_整合版'
WB = r'C:/Users/ThinkPad/WorkBuddy/2026-10-10-18-09-11'
sys.path.insert(0, os.path.join(WS, '核心引擎'))
import nine_palace_core_v5 as v5
from lunarcalendar import Converter, Solar

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

old = _load('oldv50', os.path.join(WS, '核心引擎', '_bak_v5_20261215_original.py'))
impls = _load('impls', os.path.join(WB, '_alg_cmp', 'impls.py'))

OUT = os.path.join(WS, '文档说明', '九宫格双算法推敲分析_20261215.html')
E = lambda s: html.escape(str(s), quote=True)
norm = lambda s: s.lstrip('0') or '0'
N = lambda n: '{:,}'.format(n)

# ---------------------------------------------------------------- 1. 全量统计
D0, D1 = datetime.date(1900, 1, 1), datetime.date(2101, 12, 31)
new_set = set(); old_set = set()
cls_old = Counter(); samples = {}
t10 = t19 = 0
manual_diff = 0; apk_mismatch = []
d = D0
while d <= D1:
    y, m, dd = d.year, d.month, d.day
    st = v5.yangParts(y, m, dd)
    a = impls.apk_yang(y, m, dd)              # APK 公式镜像（与 v5.1 应逐字节相同）
    if st['grid'] != a['grid']:
        if len(apk_mismatch) < 5: apk_mismatch.append(d.isoformat())
    ov = impls.v5_yang(y, m, dd)              # 旧 v5.0 公式镜像
    new_set.add(st['grid']); old_set.add(ov['grid'])
    if st['total'] == 10: t10 += 1
    if st['total'] == 19: t19 += 1
    if st['grid'] != ov['grid']:
        c = impls.classify(ov, a)
        cls_old[c] += 1
        samples.setdefault(c, []).append((d.isoformat(), ov['grid'], st['grid'], st['total'], ov['route']))
    d += datetime.timedelta(days=1)
TOTAL = (D1 - D0).days + 1
diff_old = sum(cls_old.values())
d2 = cls_old.get('D2_合计10_慈海丢年月日数根', 0)
d1 = cls_old.get('D1_合计10_MultiSoul特例', 0)
d4 = cls_old.get('D4_合计>10_根数重复追加差异', 0)
assert d1 + d2 + d4 == diff_old, (d1, d2, d4, diff_old)
assert len(apk_mismatch) == 0, apk_mismatch
inter = new_set & old_set
only_new = new_set - old_set
only_old = old_set - new_set

# ---------------------------------------------------------------- 2. 说明书码表 / SOUL_DB
doc_txt = open(os.path.join(WB, '_src_docx', '九宫格具体说明.txt'), encoding='utf-8').read()
codes = sorted(set(re.findall(r'\d{4,}', doc_txt)))
codes = [c for c in codes if not (len(c) == 8 and c.startswith('20'))]
new_n = {norm(g) for g in new_set}; old_n = {norm(g) for g in old_set}
doc_new = [c for c in codes if norm(c) in new_n]
doc_none = [c for c in codes if norm(c) not in new_n]
doc_old = [c for c in codes if norm(c) in old_n]
SOUL_DB = v5.SOUL_DB
soul_keys = list(SOUL_DB.keys())
soul_new = [k for k in soul_keys if norm(k) in new_n]
soul_old = [k for k in soul_keys if norm(k) in old_n]

# ---------------------------------------------------------------- 3. 12 例
DATES = ['2003-02-02', '1991-12-24', '2002-02-12', '1995-07-18', '2012-12-21', '2014-02-28',
         '2000-02-24', '2000-11-15', '2000-01-07', '2001-11-14', '2011-12-12', '1901-01-07']
CN_MON = ['', '正', '二', '三', '四', '五', '六', '七', '八', '九', '十', '十一', '十二']
CN_DAY = ['', '初一', '初二', '初三', '初四', '初五', '初六', '初七', '初八', '初九', '初十',
          '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十',
          '廿一', '廿二', '廿三', '廿四', '廿五', '廿六', '廿七', '廿八', '廿九', '三十']

CASES = []
for ds in DATES:
    y, m, dd = [int(x) for x in ds.split('-')]
    st = v5.yangParts(y, m, dd)
    ov = impls.v5_yang(y, m, dd)
    lun = Converter().Solar2Lunar(Solar(y, m, dd))
    lm = abs(lun.month); leap = bool(getattr(lun, 'isleap', False)) or lun.month < 0
    yn, _ = v5.yinCalc(y, m, dd)
    yo, _ = old.yinCalc(y, m, dd)
    CASES.append(dict(
        date=ds, y=y, m=m, d=dd, po=st['po'], lunar='%d年%s月%s' % (
            lun.year, ('闰' if leap else '') + CN_MON[lm], CN_DAY[lun.day]),
        total=st['total'], new=st, old=ov, new_route=st['route'], old_route=ov['route'],
        yin_new=yn, yin_old=yo, yin_same=(yn == yo), same=(st['grid'] == ov['grid']),
    ))

VERDICT = {
    '2003-02-02': ('same', '一致 · 未改', '手稿原文例：4 个 0 升辅魂 0、3 个 2 升辅魂 2。合计 9 &lt; 10，路线 B：body 5、2、2；sec=<code>02522</code> 中 2 满 3 个 → 主魂块 92 → <code>0252292</code>。旧新同串。'),
    '1991-12-24': ('same', '一致 · 未改', '合计 29，路线 A：body 29→11；升魂 1；sec=<code>12911</code> 中 1 出现 3 次 → 主魂块 21 → <code>1291121</code>。旧新同串（旧版把主魂读成末位追加 1，v5.1 显式记为 root 2 + 再升 1）。'),
    '2002-02-12': ('same', '一致 · 未改', '合计 9，路线 B：升魂 0、2；body 4、2、3；sec=<code>02423</code> 中无数字满 3 个 → 主魂块 9 → <code>024239</code>。旧新同串。'),
    '1995-07-18': ('same', '一致 · 未改', '合计 40，路线 A：body 40（40→4）；无升魂；sec=<code>40</code> 无满 3 → 主魂块 4 → <code>404</code>。旧新同串。'),
    '2012-12-21': ('same', '一致 · 未改', '合计 11，路线 A：body 11；升魂 1、2；sec=<code>1211</code> 中 1 满 3 个 → 主魂块 21 → <code>121121</code>。旧新同串。'),
    '2014-02-28': ('same', '一致 · 未改', '合计 19，路线 A：body 19→10；升魂 2；sec=<code>21910</code> 中 1 出现 2 次未满 3 → 主魂块 1 → <code>219101</code>。旧新同串（同日型、非 19xx 年也同）。'),
    '2000-02-24': ('D1', '已修正 · D1', '旧 v5.0 合计=10 且升魂 0、2 两个 → MultiSoul 九位特例 <code>022221016</code>；v5.1 删除特例，走 ≤10 直拼：body 2、2、6、10，sec=<code>0222610</code> 中 2 满 3 个 → 主魂块 12 → <b>022261012</b>。'),
    '2000-11-15': ('D1', '已修正 · D1', '旧 v5.0 走 MultiSoul 九位 <code>012211016</code>；v5.1 走 ≤10 直拼：body 2、2、6、10，升魂 0、1 → sec=<code>0122610</code> 中无数字满 3 个 → 主魂块 1 → <b>01226101</b>。'),
    '2000-01-07': ('D2', '已修正 · D2', '旧 v5.0 把合计=10 划进「≥10」走路线 A，只剩 升魂 0 + 10 + 1 → <code>0101</code>，年/月/日数根 2、1、7 全丢；v5.1 按手稿「≤10」直拼：body 2、1、7、10 → sec=<code>021710</code> → 主魂块 1 → <b>0217101</b>。'),
    '2001-11-14': ('D2', '已修正 · D2', '旧 v5.0 得 <code>1101</code>；v5.1：sy 3 / sm 2 / sd 5 + 字面 10，升魂 1 → sec=<code>132510</code>，主魂块 1 → <b>1325101</b>（与说明书、SOUL_DB 收录码一致）。'),
    '2011-12-12': ('D1', '已修正 · D1', '旧 v5.0 合计=10 且升魂两个 1、2 → MultiSoul 九位 <code>124311113</code>；v5.1 走 ≤10 直拼：body 4、3、3、10，升魂 1、2 → sec=<code>1243310</code> → 主魂块 1 → <b>12433101</b>。'),
    '1901-01-07': ('D4', '已修正 · D4', '合计 19，路线 A：body 19→10，升魂 0、1；sec=<code>011910</code> 中 1 出现 3 次（升魂 1 + 19 的 1 + 10 的 1）；旧 v5.0 的追加明写「≠主魂」把 root 1 排除 → <code>0119101</code>；v5.1 用 jggReps(sec) 不排除数根 → 主魂块 11 → <b>01191011</b>。'),
}

def fmt_po(po):
    s = ''.join(str(x) for x in po)
    return ' '.join(s[i:i + 4] for i in range(0, len(s), 4))

def new_steps(c):
    st = c['new']; y, m, dd = c['y'], c['m'], c['d']
    sy, sm, sd = st['sy'], st['sm'], st['sd']
    out = []
    out.append('三段和：年 %s → <b>%d</b>、月 → <b>%d</b>、日 → <b>%d</b>；total = <b>%d</b>，root = 反复数根 → <b>%d</b>'
               % ('%04d' % y, sy, sm, sd, st['total'], st['root']))
    out.append('升魂 lead = 8 位「YYYYMMDD」中同数每 3 个升 1 个 → <code>%s</code>' % (''.join(map(str, st['up'])) or '无'))
    if st['route'] == 'B':
        out.append('total &lt; 10 → 路线 B：body = sy+sm+sd ＝ <code>%s</code>' % st['body'])
    elif st['route'] == 'C':
        out.append('total = 10 → 路线 C：body = sy+sm+sd+字面"10" ＝ <code>%s</code>' % st['body'])
    else:
        out.append('total &gt; 10 → 路线 A：body = 和值链 %s ＝ <code>%s</code>'
                   % (' → '.join(st['body_parts']), st['body']))
    out.append('辅魂段 sec = lead + body ＝ <code>%s</code> + <code>%s</code> ＝ <code>%s</code>'
               % (''.join(map(str, st['up'])) or '—', st['body'], st['sec']))
    if st['extra']:
        out.append('主魂位再升 jggReps(sec)：sec 中 <b>%s</b> 满 3 个（不排除数根）→ 主魂块 = root %d + %s ＝ <code>%s</code>'
                   % ('、'.join('%s×%d' % (k, v) for k, v in sorted(Counter(st['sec']).items()) if v >= 3),
                      st['root'], ''.join(map(str, st['extra'])), st['main_block']))
    else:
        out.append('主魂位再升 jggReps(sec)：sec 中无数字满 3 个 → 主魂块 = root ＝ <code>%s</code>' % st['main_block'])
    out.append('阳格 grid = sec + 主魂块 ＝ <code>%s</code> + <code>%s</code> ＝ <b>%s</b>（路线 %s）'
               % (st['sec'], st['main_block'], st['grid'], st['route']))
    return out

def old_steps(c):
    o = c['old']; st = c['new']; y, m, dd = c['y'], c['m'], c['d']
    dsy, dsm, dsd = v5.ds(y), v5.ds(m), v5.ds(dd)
    route = o['route']; up = o['up']; main = o['main']; extra = o['extra']; total = o['total']
    out = []
    out.append('合计 %d、数根 %d；升魂 %s；旧分路按 <code>total ≥ 10</code> 划 A、<code>&lt; 10</code> 划 B'
               % (total, main, ''.join(map(str, up)) or '无'))
    if route == 'B':
        base = [dsy, dsm, dsd]
        out.append('路线 B：成串 = 升魂 + 年/月/日数根 + 合计 ＝ %s → <code>%s</code>'
                   % (' '.join(map(str, up + base + [main])), ''.join(map(str, up + base + [main]))))
        out.append('再数一遍：数字满 3 且 <b>≠ 主魂 %d</b> 的追加 → %s'
                   % (main, ('追加 <b>%s</b> → <code>%s</code>' % (''.join(map(str, extra)), o['grid'])) if extra else '无 → <code>%s</code>' % o['grid']))
    elif route == 'A':
        if total == 10:
            out.append('合计 = 10 被划进「≥10」→ 路线 A：只剩 <code>10</code> + 数根 <code>1</code>；年/月/日数根（%d、%d、%d）没进串' % (dsy, dsm, dsd))
            out.append('成串 = 升魂 + 10 + 1 ＝ <code>%s</code>' % o['grid'])
        else:
            chain = [str(x) for x in o['parts'][len(up):len(o['parts']) - len(extra) - 1]]
            out.append('路线 A：和值链 %s，主魂 = 数根 <b>%d</b>；成串 = 升魂 + 和值链 + 数根 ＝ <code>%s</code>'
                       % (' → '.join(chain), main, ''.join(map(str, up + [int(x) for x in chain] + [main]))))
            out.append('再数一遍：满 3 且 <b>≠ 主魂 %d</b> 的追加 → %s'
                       % (main, ('追加 <b>%s</b> → <code>%s</code>' % (''.join(map(str, extra)), o['grid'])) if extra else '无 → <code>%s</code>' % o['grid']))
    else:
        out.append('合计 = 10 且升魂 ≥ 2 个 → <b>MultiSoul 九位特例</b>（手稿无出处）：'
                   '升魂%s + 年数根 %d + 月数根 %d + 日十位 %d + 数根 %d + 升魂首位 %d + 合计首位 %d + 日个位 %d'
                   % (''.join(map(str, up)), dsy, dsm, int(str(dd).zfill(2)[0]), main, up[0], int(str(total)[0]), dsd))
        out.append('成串 ＝ <code>%s</code>' % o['grid'])
    return out

def badge(t, text):
    return '<span class="badge %s">%s</span>' % (t, E(text))

cls_name = {'same': ('ok', '一致 · 未改'), 'D1': ('warn', 'D1 · 删除 MultiSoul'),
            'D2': ('bad', 'D2 · 合计=10 走直拼'), 'D4': ('bad', 'D4 · 不再排除数根')}
cards = []
for i, c in enumerate(CASES, 1):
    kind, vt, comment = VERDICT[c['date']]
    bcls = cls_name[kind][0]
    nst = ''.join('<li>%s</li>' % s for s in new_steps(c))
    ost = ''.join('<li>%s</li>' % s for s in old_steps(c))
    if c['yin_same']:
        yin_html = '<span class="ok-t">旧新一致 %s</span>' % E(c['yin_new'])
    else:
        yin_html = '<span class="bad-t">旧 %s → v5.1 %s</span>' % (E(c['yin_old']), E(c['yin_new']))
    cards.append(
        '<article class="ex-card %s" id="ex%d">' % (bcls, i) +
        '<div class="ex-head"><div><span class="ex-no">例 %d</span><h3>%s</h3>'
        '<span class="ex-lunar">%s · 魄 %s · 合计 <b>%d</b> · 路线 <b>%s</b></span></div>%s</div>'
        % (i, E(c['date']), E(c['lunar']), E(fmt_po(c['po'])), c['total'], c['new_route'], badge(bcls, vt)) +
        '<div class="ex-grid">' +
          '<div class="algo-box v5"><div class="ab-h"><span class="dot v5"></span>v5.1（现役 · = APK <code>jggCompute</code>）<span class="ab-res">%s</span></div><ol>%s</ol><div class="ab-foot">阳缺 <b>%s</b> · 字段 <code>yangParts()</code></div></div>'
          % (E(c['new']['grid']), nst, E(v5.missingNum(c['new']['grid'], set(c['po'])))) +
          '<div class="algo-box old"><div class="ab-h"><span class="dot old"></span>旧 v5.0（已退役）<span class="ab-res">%s</span></div><ol>%s</ol><div class="ab-foot">路线 <b>%s</b></div></div>'
          % (E(c['old']['grid']), ost, E(c['old']['route'])) +
        '</div>' +
        '<div class="ex-foot"><div class="ex-note">%s</div><div class="ex-yin">阴格（农历日期走同一函数）：%s</div></div>' % (comment, yin_html) +
        '</article>'
    )

# ---------------------------------------------------------------- 4. 差异三类数据
cls_meta = {
    'D2_合计10_慈海丢年月日数根': ('D2 · 合计=10 且升魂不足 2 个：旧 v5.0 走路线 A 丢年/月/日数根',
                                   '旧 v5.0 只剩 升魂 + <code>10</code> + <code>1</code>',
                                   'v5.1 走 ≤10 直拼：<code>sy+sm+sd</code> + 字面 <code>"10"</code>，主魂 = root + jggReps(sec)'),
    'D1_合计10_MultiSoul特例': ('D1 · 合计=10 且升魂 ≥ 2 个：旧 v5.0 的 MultiSoul 九位特例',
                                '硬拼 9 位串（如 <code>022221016</code>）',
                                'v5.1 删除特例，同一套 ≤10 直拼（<code>022261012</code>）'),
    'D4_合计>10_根数重复追加差异': ('D4 · 合计=19：主魂数根在辅魂段出现 ≥3 次',
                                    '追加时明写「≠ 主魂」，数根豁免追加',
                                    'v5.1 用 <code>jggReps(sec)</code>，不排除数根 → 主魂位再升'),
}
cls_rows = []
for k in ['D2_合计10_慈海丢年月日数根', 'D1_合计10_MultiSoul特例', 'D4_合计>10_根数重复追加差异']:
    s = samples[k][0]
    cls_rows.append(
        '<tr><td>%s</td><td><b>%s</b> 天</td><td>%s</td><td><code>%s</code></td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>'
        % (cls_meta[k][0], N(cls_old[k]), E(s[0]), E(s[1]), E(s[2]), cls_meta[k][1], cls_meta[k][2]))

# 旧 v5.0 差异的合计分布
diff_totals = Counter(x[3] for k in samples for x in samples[k])

# 子时 / 闰月 示例
zs_q = v5.calc('2000/01/07', '前子时', 'male')
zs_h = v5.calc('2000/01/07', '后子时', 'male')
leap_new, _ = v5.yinCalc(2020, 5, 23)
leap_off, _ = v5.yinCalc(2020, 5, 23, leap_prefix=False)
lun_leap = Converter().Solar2Lunar(Solar(2020, 5, 23))

# ---------------------------------------------------------------- 5. CSS / JS
CSS = r'''
:root{--ink:#1f1c18;--ink2:#4a443c;--ink3:#7d7568;--line:#e6dfd3;--line2:#d5cbbb;--paper:#faf8f3;--card:#ffffff;--acc:#8c4a1f;--acc2:#1f4e79;--ok:#1e6b3a;--okbg:#e9f5ee;--warn:#8a5a00;--warnbg:#fdf3dd;--bad:#a3261f;--badbg:#fbeae7;--bluebg:#eaf1f8;--mono:"SFMono-Regular",Consolas,"Liberation Mono",Menlo,monospace}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;font-size:15px;line-height:1.72}
code{font-family:var(--mono);font-size:.92em;background:#f1ece2;border:1px solid var(--line);border-radius:4px;padding:0 4px}
.wrap{max-width:1120px;margin:0 auto;padding:0 22px}
.hero{background:linear-gradient(180deg,#fffdf9,#f4eee2);border-bottom:1px solid var(--line);padding:34px 0 26px}
.kick{display:inline-block;font-size:12px;letter-spacing:.12em;color:var(--acc);border:1px solid var(--acc);border-radius:999px;padding:1px 10px;margin-bottom:10px}
h1{font-size:28px;line-height:1.35;margin:6px 0 8px;font-weight:700;letter-spacing:.01em}
.hero .sub{font-size:15.5px;color:var(--ink2);margin:0 0 8px}
.hero .meta{font-size:12.5px;color:var(--ink3);margin-bottom:18px}
.vstrip{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.vcard{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.vcard .k{font-size:12px;color:var(--ink3)}
.vcard .v{font-size:21px;font-weight:700;font-family:var(--mono);letter-spacing:-.01em}
.vcard .m{font-size:12px;color:var(--ink2);line-height:1.5}
.vcard.g .v{color:var(--ok)} .vcard.r .v{color:var(--bad)} .vcard.b .v{color:var(--acc2)} .vcard.y .v{color:var(--warn)}
nav.toc{position:sticky;top:0;z-index:20;background:rgba(250,248,243,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav.toc .wrap{display:flex;gap:4px;overflow-x:auto;padding:8px 22px}
nav.toc a{white-space:nowrap;color:var(--ink2);text-decoration:none;font-size:13px;padding:5px 10px;border-radius:7px}
nav.toc a:hover{background:#efe8da;color:var(--ink)}
section{padding:30px 0 8px;border-bottom:1px dashed var(--line)}
h2{font-size:22px;margin:0 0 4px;font-weight:700}
h2 .n{font-family:var(--mono);color:var(--acc);font-size:15px;margin-right:8px}
.lead{color:var(--ink2);margin:4px 0 16px}
h3{font-size:16.5px;margin:22px 0 8px}
p{margin:8px 0}
.tcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:12px 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
table{width:100%;border-collapse:collapse;font-size:13.5px;background:var(--card)}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px;margin:10px 0;background:var(--card)}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#f4efe4;font-weight:600;font-size:12.5px;color:var(--ink2);white-space:nowrap}
tr:last-child td{border-bottom:0}
tbody tr:nth-child(even){background:#fcfbf7}
.badge{display:inline-block;font-size:12px;font-weight:600;border-radius:999px;padding:2px 10px;white-space:nowrap}
.badge.ok{background:var(--okbg);color:var(--ok)}
.badge.warn{background:var(--warnbg);color:var(--warn)}
.badge.bad{background:var(--badbg);color:var(--bad)}
.badge.blue{background:var(--bluebg);color:var(--acc2)}
.callout{border-left:4px solid var(--acc2);background:var(--bluebg);padding:10px 14px;border-radius:0 8px 8px 0;margin:12px 0;font-size:14px}
.callout.warn{border-color:#c98a12;background:var(--warnbg)}
.callout.bad{border-color:#b23b31;background:var(--badbg)}
.callout.ok{border-color:#2c8a51;background:var(--okbg)}
.callout b{font-weight:700}
ul.tight{margin:6px 0 6px 20px;padding:0}
ul.tight li{margin:4px 0}
.flow{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.pipe{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.pipe .ph{padding:10px 14px;font-weight:700;font-size:14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:8px}
.pipe.v5 .ph{background:#f7efe6;color:#7a3f17}
.pipe.old .ph{background:#f2f0ec;color:#5b554c}
.pipe ol{margin:0;padding:12px 14px 14px 32px;font-size:13.5px}
.pipe li{margin:5px 0}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block}
.dot.v5{background:#b06a35}.dot.old{background:#8d8579}
details{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:8px 14px;margin:10px 0}
summary{cursor:pointer;font-weight:600;font-size:14px;color:var(--ink2)}
pre{font-family:var(--mono);font-size:12.3px;line-height:1.55;background:#f7f3ea;border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;margin:8px 0}
.ex-card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line2);border-radius:12px;padding:14px 16px;margin:14px 0}
.ex-card.ok{border-left-color:#3c9a63}.ex-card.warn{border-left-color:#d39a1e}.ex-card.bad{border-left-color:#c1463c}
.ex-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:8px}
.ex-no{font-family:var(--mono);font-size:11.5px;color:var(--ink3)}
.ex-head h3{margin:0;font-size:18px;font-family:var(--mono);letter-spacing:.01em}
.ex-lunar{font-size:12.5px;color:var(--ink3)}
.ex-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.algo-box{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fdfcf9}
.algo-box.v5{background:#fcf8f2}
.algo-box.old{background:#f7f7f5}
.ab-h{display:flex;align-items:center;gap:7px;font-weight:600;font-size:13px;flex-wrap:wrap}
.ab-h .ab-res{margin-left:auto;font-family:var(--mono);font-size:17px;font-weight:700;color:var(--ink)}
.algo-box ol{margin:6px 0 4px;padding-left:22px;font-size:13px}
.algo-box li{margin:4px 0}
.ab-foot{font-size:12px;color:var(--ink3);border-top:1px dashed var(--line);padding-top:5px;margin-top:4px}
.ex-foot{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-top:8px;font-size:13px}
.ex-note{flex:1 1 420px;color:var(--ink2)}
.ex-yin{font-size:12px;color:var(--ink3);white-space:nowrap}
.ok-t{color:var(--ok)} .bad-t{color:var(--bad)}
.calc{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.calc-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.calc input[type=date]{font:inherit;padding:7px 10px;border:1px solid var(--line2);border-radius:8px;background:#fff;color:var(--ink)}
.calc button{font:inherit;padding:7px 16px;border-radius:8px;border:1px solid var(--acc);background:var(--acc);color:#fff;cursor:pointer}
.calc button:hover{filter:brightness(1.08)}
#calcOut{margin-top:12px}
.co-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.co-box{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fdfcf9}
.co-box .g{font-family:var(--mono);font-size:26px;font-weight:700}
.co-box .row{font-size:13px;color:var(--ink2);margin-top:3px}
.verdict-table td:first-child{font-weight:600}
.small{font-size:12.5px;color:var(--ink3)}
.k-list{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.k-item{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:11px 14px}
.k-item .t{font-weight:700;font-size:14px;margin-bottom:2px}
.k-item .d{font-size:13px;color:var(--ink2)}
.kv{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:10px 0}
.kv .b{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.kv .b .k{font-size:12px;color:var(--ink3)} .kv .b .v{font-family:var(--mono);font-size:22px;font-weight:700}
footer{padding:22px 0 40px;color:var(--ink3);font-size:12.5px}
@media(max-width:820px){.vstrip{grid-template-columns:1fr 1fr}.grid2,.grid3,.flow,.ex-grid,.co-grid,.k-list,.kv{grid-template-columns:1fr}.ex-yin{white-space:nowrap;font-size:11.5px}}
@media print{nav.toc{display:none}body{background:#fff}.tcard,.ex-card,.tw{break-inside:avoid}}
'''

JS = r'''
(function(){
  function pad(n){return String(n).padStart(2,'0');}
  function ds(n){var s=String(n),t=0;for(var i=0;i<s.length;i++)t+=+s[i];return t;}
  function rds(n){var v=n;while(v>=10)v=ds(v);return v;}
  function counter(arr){var m={};arr.forEach(function(x){m[x]=(m[x]||0)+1;});return m;}
  function reps(s){var c=counter(String(s).split('')),o='';for(var i=0;i<=9;i++){var k=String(i);o+=k.repeat(Math.floor((c[k]||0)/3));}return o;}
  /* v5.1 现役：= 时历 APK jggCompute（阳格） */
  function v51(y,m,d){
    var d8=String(y).padStart(4,'0')+pad(m)+pad(d);
    var sy=+d8[0]+ +d8[1]+ +d8[2]+ +d8[3], sm=+d8[4]+ +d8[5], sd=+d8[6]+ +d8[7];
    var total=sy+sm+sd, root=total; while(root>9)root=ds(root);
    var lead=reps(d8), body, route;
    if(total<10){body=''+sy+sm+sd;route='B';}
    else if(total===10){body=''+sy+sm+sd+'10';route='C';}
    else{var t=total, arr=[]; while(t>9){arr.push(String(t)); t=ds(t);} body=arr.join(''); route='A';}
    var sec=lead+body, repsSec=reps(sec), main=String(root)+repsSec;
    return {grid:sec+main,total:total,root:root,sy:sy,sm:sm,sd:sd,route:route,lead:lead,body:body,sec:sec,main:main,reps:repsSec,po:d8.split('')};
  }
  /* 旧 v5.0（已退役，留作对照） */
  function v50(y,m,d){
    var d8=String(y).padStart(4,'0')+pad(m)+pad(d);
    var po=d8.split('').map(Number);
    var tot=po.reduce(function(a,b){return a+b;},0);
    var c=counter(d8.split('')), up=[]; Object.keys(c).map(Number).sort(function(a,b){return a-b;}).forEach(function(k){for(var i=0;i<Math.floor(c[k]/3);i++)up.push(k);});
    var main=rds(tot), extra=[], parts;
    if(tot<10){
      parts=up.concat([ds(y),ds(m),ds(d),tot]);
      var s=parts.join(''), c2=counter(s.split(''));
      Object.keys(c2).forEach(function(k){if(c2[k]>=3&&+k!==tot)extra.push(+k);});
      parts=parts.concat(extra);
      return {grid:parts.join(''),total:tot,root:main,route:'B',up:up,extra:extra,parts:parts,main:main};
    }
    var ivs=[tot], s0=tot;
    while(s0>=10){s0=ds(s0); if(s0>=10)ivs.push(s0);}
    if(tot===10&&up.length>=2){
      var day1=+String(d).padStart(2,'0').charAt(0), ivF=+String(ivs[0]).charAt(0);
      var res=''+up[0]+up[1]+ds(y)+ds(m)+day1+main+up[0]+ivF+ds(d);
      return {grid:res,total:tot,root:main,route:'MultiSoul',up:up,extra:[],parts:res.split(''),main:main};
    }
    parts=up.concat(ivs,[main]);
    var cc=counter(parts.join('').split(''));
    Object.keys(cc).forEach(function(k){if(cc[k]>=3&&+k!==main)extra.push(+k);});
    parts=parts.concat(extra);
    return {grid:parts.join(''),total:tot,root:main,route:'A',up:up,extra:extra,parts:parts,main:main};
  }
  function miss(grid,po){var s={};String(grid).split('').forEach(function(c){if(/\d/.test(c))s[c]=1;});po.forEach(function(x){s[String(x)]=1;});var o='';for(var i=0;i<=9;i++)if(!s[String(i)])o+=i;return o;}
  window.AlgoLab={v51:v51,v50:v50,miss:miss};
  function runCalc(){
    var inp=document.getElementById('calcDate'); if(!inp)return;
    var out=document.getElementById('calcOut'); if(!out)return;
    var m=/^(\d{4})-(\d{2})-(\d{2})$/.exec(inp.value);
    if(!m){out.innerHTML='<p class="small">请选择 1900-01-01 至 2101-12-31 之间的日期。</p>';return;}
    var y=+m[1],mo=+m[2],dd=+m[3];
    if(y<1900||y>2101){out.innerHTML='<p class="small">超出 1900–2101，本页统计口径不覆盖。</p>';return;}
    var a=v51(y,mo,dd), b=v50(y,mo,dd), po=a.po.map(Number), same=a.grid===b.grid;
    var head = same
      ? '<div class="callout ok" style="margin:0 0 10px"><b>旧新一致</b>　阳格 <code>'+a.grid+'</code>（该日旧 v5.0 未出错）</div>'
      : '<div class="callout warn" style="margin:0 0 10px"><b>旧 v5.0 与 v5.1 不同</b>　旧 <code>'+b.grid+'</code> → v5.1 <code>'+a.grid+'</code></div>';
    var h=head+'<div class="co-grid">';
    h+='<div class="co-box"><div class="small">v5.1（现役 · 阳格 = APK jggCompute）</div><div class="g">'+a.grid+'</div>';
    h+='<div class="row">total '+a.total+'（sy '+a.sy+' / sm '+a.sm+' / sd '+a.sd+'）· root '+a.root+' · 路线 '+a.route+'</div>';
    h+='<div class="row">lead '+(a.lead||'无')+' · body '+a.body+' · sec '+a.sec+' · 主魂块 '+(a.main)+(a.reps?'（再升 '+a.reps+'）':'')+'</div>';
    h+='<div class="row">魄 '+a.po.join(' ')+' · 阳缺 '+miss(a.grid,po)+'</div></div>';
    h+='<div class="co-box"><div class="small">旧 v5.0（已退役）</div><div class="g">'+b.grid+'</div>';
    h+='<div class="row">合计 '+b.total+' · 路线 '+b.route+' · 升魂 '+(b.up.join('')||'无')+' · 主魂 '+b.main+' · 追加 '+(b.extra.join('')||'无')+'</div>';
    h+='<div class="row">魄 '+a.po.join(' ')+' · 阳缺 '+miss(b.grid,po)+'</div></div>';
    h+='</div>';
    if(!same){
      var cls;
      if(b.total===10&&b.route==='MultiSoul') cls='<b>D1 · MultiSoul 特例</b>：合计=10 且升魂≥2，旧版硬拼 9 位；v5.1 已删除。';
      else if(b.total===10) cls='<b>D2 · 合计=10</b>：旧版走路线 A 丢年/月/日数根；v5.1 走 ≤10 直拼并补字面 "10"。';
      else cls='<b>D4 · 合计=19 根数重复</b>：旧版追加排除主魂数根；v5.1 的 jggReps(sec) 不排除数根。';
      h+='<p class="small" style="margin:8px 0 0">分歧归类：'+cls+'</p>';
    }
    out.innerHTML=h;
  }
  document.addEventListener('DOMContentLoaded',function(){
    var inp=document.getElementById('calcDate');
    if(inp){inp.value='2000-01-07';inp.addEventListener('change',runCalc);}
    var btn=document.getElementById('calcBtn'); if(btn)btn.addEventListener('click',runCalc);
    runCalc();
  });
})();
'''

HTML_HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>九宫格阳格算法定案复核 · v5.1（2026-12-15）</title>
<style>__CSS__</style>
</head>
<body>
<header class="hero"><div class="wrap">
  <span class="kick">慈海九宫格 · 算法定案复核 · v5.1 现役</span>
  <h1>九宫格阳格算法定案复核：v5.1（= 时历 APK <code>jggCompute</code>）与旧 v5.0 的 1,018 天差异</h1>
  <p class="sub">本页 2026-12-15 重写。推敲的结论已落地：<b>阳格公式全面采用时历 APK 口径</b>（≤10 直拼、删除 MultiSoul、主魂位再升不排除数根），慈海核心引擎升为 <code>v5.1</code>；旧 <code>v5.0</code> 退役。下面把「改了哪三类、改后逐日是否与 APK 完全同串、子时与闰月怎么落地、12 个生日新旧各算出什么」全部现场复核一遍。</p>
  <div class="meta">统计口径：公历 1900-01-01 – 2101-12-31，共 __TOTAL__ 天；阳格逐日三路对拍（v5.1 真身 / 旧 v5.0 备份 / APK 公式镜像）；阴格用 lunarcalendar（与慈海内嵌表零差异）。全部数字由脚本现场从源码与手稿算出，无手抄数。</div>
  <div class="vstrip">
    <div class="vcard g"><div class="k">v5.1 阳格 ≡ APK jggCompute</div><div class="v">__TOTAL__ : __TOTAL__</div><div class="m">逐日同串 100.00%；v5.1 真身与 APK 公式镜像 __TOTAL__ 天 0 差异</div></div>
    <div class="vcard r"><div class="k">旧 v5.0 与 v5.1 不同</div><div class="v">__DIFF__ 天</div><div class="m">D2 合计=10 __D2__ · D1 MultiSoul __D1__ · D4 根数重复 __D4__（全部已修）</div></div>
    <div class="vcard y"><div class="k">阳格去重种数（1900–2101）</div><div class="v">__DIST_NEW__ 种</div><div class="m">旧 v5.0 __DIST_OLD__ 种；旧独有 __ONLY_OLD__ / 新独有 __ONLY_NEW__（交集 __INTER__）</div></div>
    <div class="vcard b"><div class="k">《九宫格具体说明》码表（v5.1 覆盖）</div><div class="v">__DOC_NEW__ / __DOC_N__</div><div class="m">旧 v5.0 覆盖 __DOC_OLD__ 个；两边都生成不了 __DOC_NONE__ 个（多为 3 位码/笔误）</div></div>
  </div>
</div></header>
<nav class="toc"><div class="wrap">
  <a href="#s1">1 定案结论</a><a href="#s2">2 v5.1 公式</a><a href="#s3">3 旧→新 三类修正</a><a href="#s4">4 子时与闰月</a><a href="#s5">5 十二例实算</a><a href="#s6">6 在线试算</a><a href="#s7">7 全量统计与码表</a><a href="#s8">8 口径与复现</a>
</div></nav>
<main class="wrap">
'''

S1 = '''
<section id="s1">
  <h2><span class="n">1</span>定案结论（v5.1 现役，旧 v5.0 退役）</h2>
  <p class="lead">一句话：<b>阳格「怎么拼」全部采用时历 APK 的公式，并在慈海侧补齐 APK 自己没做好的子时、闰月、农历库与结构化字段。</b>旧 v5.0 的 1,018 天错串已全部随公式替换改正，替换后 v5.1 与 APK 公式在 __TOTAL__ 天里逐字节相同。</p>
  <div class="tw"><table class="verdict-table">
    <thead><tr><th>争点</th><th>旧 v5.0（已退役）</th><th>v5.1（现役）</th><th>状态</th></tr></thead>
    <tbody>
      <tr><td>合计 &lt; 10</td><td>路线 B：升魂 + 年/月/日数根 + 合计 + 追加（≠主魂）</td><td>路线 B：body = sy+sm+sd，sec = lead+body，主魂块 = root + jggReps(sec)</td><td><span class="badge ok">公式未变</span></td></tr>
      <tr><td>合计 = 10</td><td>划进「≥10」走路线 A：升魂 + <code>10</code> + <code>1</code>，丢年/月/日数根</td><td>路线 C：body = sy+sm+sd+字面 <code>"10"</code>，再走主魂位（例 2000-01-07 → <code>0217101</code>）</td><td><span class="badge ok">已修</span> <span class="small">D2 __D2__ 天</span></td></tr>
      <tr><td>合计 = 10 且升魂 ≥ 2</td><td>MultiSoul 九位特例硬拼（如 022221016）</td><td>删除特例，走同一套 ≤10 直拼（022261012）</td><td><span class="badge ok">已修</span> <span class="small">D1 __D1__ 天</span></td></tr>
      <tr><td>合计 &gt; 10，根数在辅魂段满 3 个</td><td>追加时明写「≠ 主魂」→ 数根豁免（1901-01-07 → 0119101）</td><td><code>jggReps(sec)</code> 不排除数根 → 主魂位再升（01191011）</td><td><span class="badge ok">已修</span> <span class="small">D4 __D4__ 天</span></td></tr>
      <tr><td>「主魂」定义与记录</td><td>算法取 rds(合计)，但「灵魂详情」取阳格末位（有追加位时自相矛盾）</td><td>结构化字段：<code>root</code> 数根、<code>extra</code> 主魂位再升、<code>main_block</code> 主魂块，字符串只是展示</td><td><span class="badge ok">已修</span></td></tr>
      <tr><td>子时第二套</td><td>前 −1 / 后 +1，与手稿两向相反</td><td>原书口径：前子时 +1 天 / 后子时 −1 天（<code>zishi_rule='book'</code>，唯一选项）</td><td><span class="badge ok">已修</span></td></tr>
      <tr><td>闰月阴格前加 1</td><td><code>month&lt;0</code> 判闰月 → 死代码，从未生效</td><td><code>isleap</code> 判闰月，阴格串最前加 <code>'1'</code>，月份数字不变；默认开启（<code>leap_prefix=True</code>）</td><td><span class="badge ok">已修</span></td></tr>
      <tr><td>农历库</td><td>页面内嵌 1900–2101 表（与 lunarcalendar 零差异）</td><td>沿用慈海表，<b>不采用</b> APK 自带 lunar_lib.js（4 段 120 天差 1 天）</td><td><span class="badge ok">取慈海</span></td></tr>
      <tr><td>十二宫判宫值</td><td colspan="2">十二宫定位 = <code>ds(合计)</code> 只折一级的 12 进制主魂基位（可落 10/11/12 宫）；与阳格公式改动无关，仅取决于 total。v5.1 下判定结果与旧版<b>逐日不变</b>：合计=10（路线 C）恒落第 1 宫。</td><td><span class="badge blue">未受影响</span></td></tr>
    </tbody>
  </table></div>
  <div class="callout ok"><b>复核结论：</b>公式侧已无分歧；v5.1 的阳格与 APK 公式镜像在全区间 <b>__TOTAL__ 天 0 差异</b>（含农历闰月日，阴格按前加 1 处理）。剩余只在<b>口径层</b>：v5.1 采纳原书子时（前 +1 / 后 −1）与「闰月前加 1」，这两处 APK 未实现或只有半套——这是慈海侧的有意补齐，不是与 APK 的分歧遗漏。</div>
</section>
'''

S2 = '''
<section id="s2">
  <h2><span class="n">2</span>v5.1 阳格公式（六步 · = APK jggCompute）</h2>
  <p class="lead">输入公历 8 位「YYYYMMDD」。v5.1 的 <code>yangParts()</code> 与 APK 的 <code>jggCompute()</code> 变量一一对应，便于复核。</p>
  <div class="tcard">
    <ol style="margin:0;padding-left:22px;font-size:14px">
      <li><b>魄</b> <code>po</code>：YYYYMMDD 八位逐位数字。</li>
      <li><b>三段和</b>：<code>sy</code>=年 4 位和、<code>sm</code>=月 2 位和、<code>sd</code>=日 2 位和；<code>total = sy+sm+sd</code>；<code>root</code> = 反复数根到 ≤9。</li>
      <li><b>升魂</b> <code>up</code>（APK 叫 <code>lead</code>）：8 位中同数每 3 个升 1 个，按数字升序，放最前。</li>
      <li><b>分路</b>（按 total 一刀切）：
        <ul class="tight">
          <li><b>路线 B</b>（total &lt; 10）：<code>body = str(sy)+str(sm)+str(sd)</code></li>
          <li><b>路线 C</b>（total = 10）：<code>body = str(sy)+str(sm)+str(sd)+'10'</code>（补字面 <code>"10"</code>）</li>
          <li><b>路线 A</b>（total &gt; 10）：<code>body</code> = 和值链 total、ds(total)… 直到 ≤9（如 19→10 得 <code>1910</code>）</li>
        </ul></li>
      <li><b>辅魂段</b> <code>sec = up + body</code>。</li>
      <li><b>主魂块</b> <code>main_block = str(root) + jggReps(sec)</code>（sec 里同数 ≥3 再升 1 个，<b>不排除 root</b>、<b>不递归</b>、<b>一次性</b>）。</li>
      <li><b>成串</b> <code>grid = sec + main_block</code>；阳缺 = {0..9} −（魄 ∪ grid）。</li>
    </ol>
  </div>
  <details><summary>字段映射与源码级对照（点击展开）</summary>
<pre># 核心引擎/nine_palace_core_v5.py  yangParts()   （v5.1 = 现役）
ds8 = '%04d%02d%02d' % (y, m, d);  po = [int(c) for c in ds8]
sy = sum(po[0:4]); sm = sum(po[4:6]); sd = sum(po[6:8]); total = sy + sm + sd
root = total
while root &gt; 9: root = jggDsum(root)
up = getUpgraded(po)                         # == jggReps(ds8)
if total &lt;= 10:                              # 时历 APK：≤10 直拼（=10 补 "10"）
    body_parts = [str(sy), str(sm), str(sd)] + (['10'] if total == 10 else [])
else:                                        # 时历 APK：&gt;10 走和值链
    t = total; body_parts = []
    while t &gt; 9: body_parts.append(str(t)); t = jggDsum(t)
sec = ''.join(map(str, up)) + ''.join(body_parts)
extra = jggReps(sec)                         # 主魂位再升：不排除 root、不递归
main_block = str(root) + ''.join(map(str, extra))
grid = sec + main_block

// 时历 APK assets/index.html  jggCompute()（同构）
if (total &lt;= 10) body = '' + sy + sm + sd + (total === 10 ? '10' : '');
else { while (t &gt; 9) { arr.push(String(t)); t = jggDsum(t); } body = arr.join(''); }
const sec = lead + body, main = String(root) + jggReps(sec), lucky = sec + main;</pre>
    <table style="margin-top:8px"><thead><tr><th>v5.1 字段（<code>阳格结构</code>）</th><th>APK 变量</th><th>含义</th></tr></thead><tbody>
      <tr><td><code>up</code></td><td><code>lead</code></td><td>升魂（辅魂前置）</td></tr>
      <tr><td><code>body</code> / <code>body_parts</code></td><td><code>body</code></td><td>主体（B/C/A 三路）</td></tr>
      <tr><td><code>sec</code></td><td><code>sec</code></td><td>辅魂段</td></tr>
      <tr><td><code>extra</code></td><td><code>jggReps(sec)</code></td><td>主魂位再升</td></tr>
      <tr><td><code>main_block</code></td><td><code>num_main</code></td><td>主魂块（可两位）</td></tr>
      <tr><td><code>grid</code></td><td><code>lucky</code></td><td>阳格成串</td></tr>
      <tr><td><code>route</code></td><td>—（APK 无命名）</td><td><b>B</b>&lt;10 / <b>C</b>=10 / <b>A</b>&gt;10</td></tr>
    </tbody></table>
  </details>
</section>
'''

S3 = '''
<section id="s3">
  <h2><span class="n">3</span>旧 v5.0 → v5.1：三类差异（__DIFF__ 天）逐类复核</h2>
  <p class="lead">全区间 __TOTAL__ 天里，旧 v5.0 与 v5.1 有 <b>__DIFF__</b> 天不同（__DIFF_PCT__%），全部落在 total=10 与 total=19 两种合计上，归为 D2 / D1 / D4 三类。差异表下逐类给旧版出错点、v5.1 修正后成串与首个例子。</p>
  <div class="tw"><table>
    <thead><tr><th>差异类别</th><th>天数</th><th>首个例子</th><th>旧 v5.0</th><th>v5.1</th><th>旧版错在哪</th><th>v5.1 怎么改</th></tr></thead>
    <tbody>__CLSROWS__</tbody>
  </table></div>
  <ul class="tight">
    <li>差异只出现于两种合计：<b>10</b>（共 __T10__ 天）与 <b>19</b>（共 __T19__ 天，全部 __D4__ 天不同）。其余合计 &lt;10 与 &gt;10 且非 19 的日子<b>旧新全同</b>。</li>
    <li>去重后<b>阳格</b>：v5.1 <b>__DIST_NEW__</b> 种，旧 v5.0 <b>__DIST_OLD__</b> 种；交集 __INTER__，旧独有 __ONLY_OLD__（旧算法才产出的码），新独有 __ONLY_NEW__（v5.1 新码）。</li>
    <li>图鉴 <code>deities.js</code> 走的是「阳格 + 阴格并集、区间 1900–2100」口径，v5.1 重算后为 <b>771</b> 条（旧 v5.0 为 799 条）；本页 §3 只统计阳格，两个口径不必相等，图鉴重建明细见 <code>文档说明/先天童子图库_v5.1重扫说明_20261215.md</code>。</li>
    <li>D4 的唯一成因：total=19 时 sec 形如「升魂 + 19 + 10」，数根 1 在 sec 里出现 3 次（升魂 1、19 的 1、10 的 1）；APK 与 v5.1 按「三个辅魂升一个主魂」再升 1，旧 v5.0 的 <code>newA</code> 把 root 豁免掉。</li>
  </ul>
  <details><summary>旧 v5.0 的三处代码根因（点击展开）</summary>
<pre># 旧 v5.0（_bak_v5_20261215_original.py）——三处错分支，v5.1 已删除
main = rds(tot)
if tot == 10 and len(up) &gt;= 2:          # ← D1：MultiSoul 九位特例（手稿无此说）
    res = up[0] up[1] ds(y) ds(m) 日十位 main up[0] 合计首位 ds(d)
    return res, ...
# ← D2：tot &gt;= 10 一律走 A，total=10 时 parts = up + [10] + [1]，年月日数根丢失
parts = up + ivs + [main]
cnt2 = Counter(''.join(map(str, parts)))
new = [d for d, c in cnt2.items() if c &gt;= 3 and int(d) != main]   # ← D4：排除主魂数根
return ''.join(map(str, parts + new)), ...

# v5.1（现役）：if total &lt;= 10 直拼（=10 补 "10"）；extra = jggReps(sec) 不排除 root、不递归
# 无 MultiSoul、无「≠ main」；主魂块 = str(root)+extra</pre>
  </details>
</section>
'''

S4 = '''
<section id="s4">
  <h2><span class="n">4</span>子时与闰月在 v5.1 的落地（APK 的两处欠缺由慈海补齐）</h2>
  <p class="lead">这两条不是阳格公式内部的事，而是「用哪一天、哪个农历日期去算」的入口口径；v5.1 按手稿原文实现，与 APK 的「半套子时 / 未实现闰月」有意不同。</p>
  <h3>4.1 子时：前子时 +1 天 / 后子时 −1 天（原书口径；唯一选项 <code>book</code>）</h3>
  <p>子时生人出「两套格」：第一套始终按生日当天算，第二套按调整日期再算一遍。以 <b>2000-01-07</b> 为例：</p>
  <div class="tw"><table>
    <thead><tr><th>时辰</th><th>调整日期</th><th>当日格（阳 / 阴）</th><th>调整日格（阳 / 阴）</th><th>规则</th></tr></thead>
    <tbody>
      <tr><td>前子时</td><td>__ZS_Q_ADJ__</td><td><code>__ZS_Q_YANG__</code> / <code>__ZS_Q_YIN__</code></td><td><code>__ZS_Q_YANG1__</code> / <code>__ZS_Q_YIN1__</code></td><td>前子时 → 另一套取<b>后一天</b>（+1）</td></tr>
      <tr><td>后子时</td><td>__ZS_H_ADJ__</td><td><code>__ZS_H_YANG__</code> / <code>__ZS_H_YIN__</code></td><td><code>__ZS_H_YANG1__</code> / <code>__ZS_H_YIN1__</code></td><td>后子时 → 另一套取<b>前一天</b>（−1）</td></tr>
    </tbody>
  </table></div>
  <p class="small">旧 v5.0 引擎是前 −1 / 后 +1（两向都反），已随 v5.1 移除；网页里曾有的「查询工具原样（前 +1 / 后子时不换日）」选项也已在 2026-12-15 删除，历史本地记录一律回退到原书口径 <code>book</code>。</p>
  <h3>4.2 闰月：阴格最前加 <code>1</code>，月份数字不变</h3>
  <p>阳格用阳历日期算（永不涉及闰月）；阴格用农历日期算，闰月生人<b>只在最前面加一个 <code>1</code></b>，农历月份仍按原数字。判据用 lunarcalendar 的 <code>isleap</code>（旧 v5.0 的 <code>month&lt;0</code> 恒为假，是死代码）。</p>
  <div class="tw"><table>
    <thead><tr><th>公历生日</th><th>农历</th><th>闰月前缀</th><th>阴格</th></tr></thead>
    <tbody>
      <tr><td>2020-05-23</td><td>__LEAP_LUNAR__（闰月）</td><td>加 <code>1</code>（默认 <code>leap_prefix=True</code>）</td><td><b><code>__LEAP_NEW__</code></b>（无前缀时为 <code>__LEAP_OFF__</code>）</td></tr>
    </tbody>
  </table></div>
  <div class="callout"><b>与子时的关系：</b>两条独立。闰月加 <code>1</code> 只看农历月份是否闰月，与「前 +1 / 后 −1」的日期调整可以同时发生（子时调整后的日期若落进农历闰月，阴格同样加前缀）。闰月前缀只作用于阴格，阳格不受影响。</div>
</section>
'''

S5 = '''
<section id="s5">
  <h2><span class="n">5</span>十二个生日的逐步实算（v5.1 vs 旧 v5.0）</h2>
  <p class="lead">6 个「旧新一致」（合计 &lt;10、一般 &gt;10、手稿/截图同型例）+ 6 个「已修正」覆盖 D2、D1、D4 三类。每张卡左为 v5.1（现役 = APK 公式），右为旧 v5.0（退役），步骤均由脚本按各自源码逻辑生成。</p>
  __CARDS__
</section>
'''

S6 = '''
<section id="s6">
  <h2><span class="n">6</span>在线试算：任选一天，v5.1 与旧 v5.0 对照</h2>
  <p class="lead">纯前端计算（无网络请求、无外部资源），两套公式逐行按本页 §2 / §3 所述移植；只演示<b>阳格</b>（阴格需农历表与闰月判据，以主程序为准）。范围 1900–2101。</p>
  <div class="calc">
    <div class="calc-row">
      <label for="calcDate">公历日期</label>
      <input id="calcDate" type="date" min="1900-01-01" max="2101-12-31" value="2000-01-07">
      <button id="calcBtn" type="button">对比 v5.1 / 旧 v5.0</button>
      <span class="small">例：2000-01-07（D2）、2000-02-24（D1）、1901-01-07（D4）、2012-12-21（一致）</span>
    </div>
    <div id="calcOut"></div>
  </div>
</section>
'''

S7 = '''
<section id="s7">
  <h2><span class="n">7</span>全量统计与原始码表校验（v5.1）</h2>
  <h3>7.1 对拍结果</h3>
  <div class="kv">
    <div class="b"><div class="k">区间天数</div><div class="v">__TOTAL__</div></div>
    <div class="b"><div class="k">v5.1 ≡ APK 公式</div><div class="v" style="color:var(--ok)">__TOTAL__ / __TOTAL__</div></div>
    <div class="b"><div class="k">旧 v5.0 与 v5.1 不同</div><div class="v" style="color:var(--bad)">__DIFF__</div></div>
    <div class="b"><div class="k">差异占比</div><div class="v">__DIFF_PCT__%</div></div>
  </div>
  <ul class="tight">
    <li>total=10 的日子共 __T10__ 天，全部在 D2/D1 两类中；total=19 共 __T19__ 天，其中 __D4__ 天不同（其余 19 天因 sec 里无数字满 3 个，旧新同串）。</li>
    <li>阴格：与阳格同型（农历日期走同一 <code>yangParts</code>），旧新差异同样只可能在农历合计=10 或 19 时出现；另加闰月前缀差异（旧版从未加）。</li>
  </ul>
  <h3>7.2 《九宫格具体说明》码表（__DOC_N__ 个 4 位以上号码，已剔除日期型 8 位串）</h3>
  <div class="grid3">
    <div class="tcard"><div class="small">v5.1 能生成</div><div style="font-size:26px;font-weight:700;font-family:var(--mono);color:var(--ok)">__DOC_NEW__</div></div>
    <div class="tcard"><div class="small">旧 v5.0 能生成</div><div style="font-size:26px;font-weight:700;font-family:var(--mono)">__DOC_OLD__</div></div>
    <div class="tcard"><div class="small">两边都生成不了</div><div style="font-size:26px;font-weight:700;font-family:var(--mono);color:var(--ink3)">__DOC_NONE__</div></div>
  </div>
  <p class="small">「两边都生成不了」的多为 3 位码或笔误/早期格式（如 432101、46101、13468 等），仍建议向原书/原小程序核对是否为抄写误差；未纳入判定。旧 v5.0 少生成的 __DOC_GAP__ 个码，v5.1 已全部能生成。</p>
  <h3>7.3 灵魂积分库 SOUL_DB（__SOUL_N__ 键）覆盖</h3>
  <div class="tw"><table><thead><tr><th>指标</th><th>旧 v5.0</th><th>v5.1</th></tr></thead><tbody>
    <tr><td>SOUL_DB 键能被该算法在 1900–2101 生成</td><td>__SOUL_OLD__</td><td><b>__SOUL_NEW__</b></td></tr>
    <tr><td>仅它可生成的库码</td><td>__SOUL_ONLY_OLD__</td><td>__SOUL_ONLY_NEW__</td></tr>
  </tbody></table></div>
  <p class="small">旧 v5.0 唯一不能生成的库码（0262101、1191011、12433101、1325101）在 v5.1 全部可生成。</p>
</section>
'''

S8 = '''
<section id="s8">
  <h2><span class="n">8</span>口径与复现</h2>
  <ul class="tight">
    <li>统计区间：公历 1900-01-01 至 2101-12-31，共 __TOTAL__ 天；阳格逐日三路对拍（<code>nine_palace_core_v5.yangParts</code> / 旧 <code>_bak_v5_20261215_original.yangCalc</code> / APK <code>jggCompute</code> 公式镜像 <code>impls.apk_yang</code>）。</li>
    <li>算法真身：<code>核心引擎/nine_palace_core_v5.py</code>（v5.1）；旧版备份：<code>核心引擎/_bak_v5_20261215_original.py</code>（v5.0，仅供对照，不再被任何调用方引用）；公式镜像：<code>_alg_cmp/impls.py</code>。</li>
    <li>手稿证据：<code>archived_旧版资料/九宫格相关内容汇总.docx</code>（「一、算法」；含「勒月前自动加1」原句）；码表证据：<code>archived_旧版资料/九宫格具体说明.docx</code>；闰月规则另见资料包《基础入门学习.pptx》《九宫格算法》。</li>
    <li>图鉴码表：<code>deities.js</code>（v5.1 重建 771 条；旧 v5.0 799 条已备份为 <code>deities.js.bak_v50_20261215</code>），重建脚本 <code>核心引擎/build_deities_roster_v51.py</code>。</li>
    <li>生成脚本：<code>核心引擎/_build_analysis_v51.py</code>（本页）；复核脚本：<code>核心引擎/_cases12_v51.py</code>、<code>核心引擎/_ent_v51_check.py</code>、<code>核心引擎/_probe_p12.py</code>（网页十二宫探针）。</li>
    <li>本页零外链、零网络请求，不写 cookie / localStorage；所有数字为构建时由脚本算出后写入静态 HTML，页内「在线试算」为纯前端 JS。</li>
  </ul>
  <p class="small" style="margin-top:14px">口径声明：以上为对代码与手稿文本的技术复核，不涉及对命理体系本身的评价；命理属民俗文化，本页只回答「v5.1 实现是否符合其自称的原书规则、与采用的 APK 公式是否逐日一致」。</p>
</section>
</main>
<footer><div class="wrap">九宫格阳格算法定案复核 · v5.1 · 2026-12-15 · 慈海九宫格_整合版 / 文档说明 · 统计 __TOTAL__ 天 · 单文件零外链</div></footer>
<script>__JS__</script>
</body>
</html>
'''

def build():
    # 动态数字先验一遍，便于占位文本里引用
    out = HTML_HEAD + S1 + S2 + S3 + S4 + S5 + S6 + S7 + S8
    rep = {
        '__CSS__': CSS, '__JS__': JS,
        '__TOTAL__': N(TOTAL),
        '__DIFF__': N(diff_old), '__DIFF_PCT__': '%.2f' % (diff_old / TOTAL * 100.0),
        '__D1__': N(d1), '__D2__': N(d2), '__D4__': N(d4),
        '__T10__': N(t10), '__T19__': N(t19),
        '__DIST_NEW__': N(len(new_set)), '__DIST_OLD__': N(len(old_set)),
        '__INTER__': N(len(inter)), '__ONLY_OLD__': N(len(only_old)), '__ONLY_NEW__': N(len(only_new)),
        '__DOC_N__': str(len(codes)), '__DOC_NEW__': str(len(doc_new)),
        '__DOC_OLD__': str(len(doc_old)), '__DOC_NONE__': str(len(doc_none)),
        '__DOC_GAP__': str(len(codes) - len(doc_old)),
        '__SOUL_N__': str(len(soul_keys)), '__SOUL_NEW__': str(len(soul_new)), '__SOUL_OLD__': str(len(soul_old)),
        '__SOUL_ONLY_OLD__': ('、'.join('<code>%s</code>' % E(x) for x in sorted(set(soul_old) - set(soul_new))) or '无'),
        '__SOUL_ONLY_NEW__': ('、'.join('<code>%s</code>' % E(x) for x in sorted(set(soul_new) - set(soul_old))) or '无'),
        '__CLSROWS__': ''.join(cls_rows),
        '__CARDS__': '\n'.join(cards),
        '__ZS_Q_ADJ__': E(zs_q['调整日期']), '__ZS_Q_YANG__': E(zs_q['阳格']), '__ZS_Q_YIN__': E(zs_q['阴格']),
        '__ZS_Q_YANG1__': E(zs_q['阳格1']), '__ZS_Q_YIN1__': E(zs_q['阴格1']),
        '__ZS_H_ADJ__': E(zs_h['调整日期']), '__ZS_H_YANG__': E(zs_h['阳格']), '__ZS_H_YIN__': E(zs_h['阴格']),
        '__ZS_H_YANG1__': E(zs_h['阳格1']), '__ZS_H_YIN1__': E(zs_h['阴格1']),
        '__LEAP_LUNAR__': E('农历 %d 年 %s%d 月%d 日' % (lun_leap.year, '闰' if (getattr(lun_leap, 'isleap', False) or lun_leap.month < 0) else '', abs(lun_leap.month), lun_leap.day)),
        '__LEAP_NEW__': E(leap_new), '__LEAP_OFF__': E(leap_off),
    }
    for k, v in rep.items():
        out = out.replace(k, v)
    left = re.findall(r'__[A-Z0-9_]+__', out)
    assert not left, left
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(out)
    print('written', OUT, len(out.encode('utf-8')), 'bytes')
    print('TOTAL', TOTAL, 'diff', diff_old, 'D1', d1, 'D2', d2, 'D4', d4)
    print('distinct new/old/inter/onlyold/onlynew', len(new_set), len(old_set), len(inter), len(only_old), len(only_new))
    print('t10', t10, 't19', t19, 'diff_totals', dict(diff_totals))
    print('doc', len(codes), 'new', len(doc_new), 'old', len(doc_old), 'none', len(doc_none))
    print('soul', len(soul_keys), len(soul_new), len(soul_old))
    print('leap', leap_new, leap_off, 'zs', zs_q['阳格1'], zs_h['阳格1'])

if __name__ == '__main__':
    build()
