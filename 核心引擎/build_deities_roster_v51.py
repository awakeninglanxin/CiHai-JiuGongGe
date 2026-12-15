# -*- coding: utf-8 -*-
"""
按 v5.1 重算结果重建 deities.js（图鉴数据源，index.html / game-roster.html 共用）。

- 码集：九宫格数字组合生日日期/ 下 771 个 v5.1 码（1900-01-01 ~ 2100-12-31）
- 频次：各码 md 的「出现总次数 / 阳格次数 / 阴格次数」
- 保留：旧 deities.js 里仍合法的 569 个码的 node / races / image / 所属层
- 移除：旧 v5.0 独有、v5.1 已不存在的 82 个码
- 新增：v5.1 新出现、旧图鉴没有的 202 个码 → 单列一层「v5.1 新增 · 待归档」
  （node 按机械规则推断：0 开头→13、101 结尾→10、末 3 位含两个 1→11、含 0→0、末 3 位含 1 与 2→12、否则末位数字）
- 旧文件备份：deities.js.bak_v50_20261215
"""
import io, os, re, shutil

BASE = r'D:/AAA我的文件/慈海九宫格_整合版'
ROSTER = os.path.join(BASE, 'deities.js')
MD_DIR = os.path.join(BASE, '九宫格数字组合生日日期')
IMG_DIR = os.path.join(BASE, 'generated-images')

raw = io.open(ROSTER, encoding='utf-8').read()
head, rest = raw.split('const LAYERS=[', 1)
old_layers_raw = 'const LAYERS=[' + rest

# 旧层元信息
layer_meta = []
for m in re.finditer(r'\{id:"([^"]+)",title:"([^"]+)",color:"([^"]+)",bg:"([^"]*)"', old_layers_raw):
    layer_meta.append(dict(id=m.group(1), title=m.group(2), color=m.group(3), bg=m.group(4)))

# 旧条目 → (layer_idx, fields)
old_entries = {}
chunks = re.split(r'\{id:"', old_layers_raw)[1:]
for li, chunk in enumerate(chunks):
    for cm in re.finditer(r'\{code:"(\d+)"(.*?)\}', chunk):
        code = cm.group(1)
        body = cm.group(2)
        def f(name):
            key = name + ':"'
            return body.split(key, 1)[1].split('"', 1)[0] if key in body else ''
        mnode = re.search(r',node:(\d+)', body)
        mraces = re.search(r',races:\[(.*?)\]', body)
        old_entries[code] = dict(
            layer=li, role=f('role'), image=f('image'),
            node=int(mnode.group(1)) if mnode else -1,
            races=mraces.group(1) if mraces else '')

# 新码 + md 数字
def md_stats(code):
    s = io.open(os.path.join(MD_DIR, code + '.md'), encoding='utf-8').read()
    def num(k):
        m = re.search(k + r'[^\d]*([\d,]+)', s)
        return int(m.group(1).replace(',', '')) if m else 0
    return num('出现总次数'), num('阳格次数'), num('阴格次数')

def classify(c):
    if c.startswith('0'):
        return 13
    if c.endswith('101'):
        return 10
    l3 = c[-3:]
    if l3.count('1') >= 2:
        return 11
    if '0' in c:
        return 0
    if '1' in l3 and '2' in l3:
        return 12
    return int(c[-1])

new_codes = sorted(f[:-3] for f in os.listdir(MD_DIR) if f.endswith('.md'))

def entry_js(code, role, image, node, races):
    return ('  {code:"%s",name:"%s",role:"%s",image:"%s",node:%d,races:[%s]},'
            % (code, code, role, image, node, races))

lines = [head + 'const LAYERS=[']
used = 0
for li, meta in enumerate(layer_meta):
    entries = []
    for code in sorted(old_entries):
        e = old_entries[code]
        if e['layer'] != li or code not in new_codes:
            continue
        tot, yg, yin = md_stats(code)
        role = '九宫格数字组合 · 频次%d次（阳%d/阴%d）' % (tot, yg, yin)
        entries.append(entry_js(code, role, e['image'], e['node'], e['races']))
        used += 1
    lines.append('  {id:"%s",title:"%s",color:"%s",bg:"%s",deities:[' % (meta['id'], meta['title'], meta['color'], meta['bg']))
    if entries:
        lines.append('\n'.join(entries))
        lines.append('  ]},')
    else:
        lines.append('  ]},')

# v5.1 新增层
new_only = [c for c in new_codes if c not in old_entries]
nl = []
for code in new_only:
    tot, yg, yin = md_stats(code)
    role = '九宫格数字组合 · 频次%d次（阳%d/阴%d）' % (tot, yg, yin)
    img = ''
    if os.path.exists(os.path.join(IMG_DIR, 'code_%s.jpg' % code)):
        img = 'generated-images/code_%s.jpg' % code
    nl.append(entry_js(code, role, img, classify(code), ''))
lines.append('  {id:"v51new",title:"v5.1 新增数字组合 · 待归档（2026-12-15 重算，旧 v5.0 无此码）",color:"cyan",bg:"",deities:[')
if nl:
    lines.append('\n'.join(nl))
lines.append('  ]},')
lines.append('];')
tail = 'window.LAYERS=LAYERS;window.BASHAR_NODES=BASHAR_NODES;window.BASHAR_RACES=BASHAR_RACES;window.BASHAR_RACE_IMAGES=BASHAR_RACE_IMAGES;\n'
out = '\n'.join(lines) + '\n' + tail

head2 = head.replace('(v3 · 799位)', '(v4 · 771位 · v5.1 重算 2026-12-15)')
out = head2 + out[len(head):]

if not os.path.exists(ROSTER + '.bak_v50_20261215'):
    shutil.copyfile(ROSTER, ROSTER + '.bak_v50_20261215')
io.open(ROSTER, 'w', encoding='utf-8', newline='\n').write(out)
print('layers', len(layer_meta) + 1, 'retained', used, 'new-only', len(nl), 'total', used + len(nl))
print('removed old codes', len([c for c in old_entries if c not in new_codes]))
