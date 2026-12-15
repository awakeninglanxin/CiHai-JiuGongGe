# -*- coding: utf-8 -*-
"""
慈海九宫格完整计算器 v5.1
来源: IMA"卢先生经典语录资料包"
更新时间: 2026-03-30（v5.0）/ 2026-12-15（v5.1 阳格算法定案）
新增功能：
- 性别输入（必需）
- 阴阳格周期切换计算
- 数字阴阳属性：阴(脏)13468 / 阳(腑)25790

v5.1（2026-12-15 定案）：阳格成串改用「时历 APK jggCompute()」逻辑（与 APK 逐字节一致）
  · 合计 ≤ 10：body = 年数根 + 月数根 + 日数根（合计 == 10 再补字面 "10"）
  · 合计 > 10：body = 和值链 total → ds(total) … 直到 ≤ 9
  · sec = 魄升魂(lead) + body；主魂块 = 数根(root) + jggReps(sec)（不排除数根）；成串 = sec + 主魂块
  相对 v5.0 去掉的三处旧分支：① 合计=10 不再走「升魂+10+1」丢年/月/日数根；② 删除 MultiSoul 九位特例；
  ③ 追加位不再排除主魂数根。
其余仍按 v5.0 原版处理（APK 原版在这几处不完整，故不搬）：
  · 子时两套：前子时 / 后子时都算两套格（APK 只有前子时 +1）；换日方向按原书改为「前 +1 天 / 后 −1 天」
    （旧 v5.0 是前 −1 / 后 +1，可用 zishi_rule='v5' 复现，'query' 为查询工具口径）
  · 闰月：沿用 yinCalc 的闰月判据（改用 lunarcalendar 的 isleap；APK 的 yinLeap 传而未用），
    「闰月前加 1」按手稿做成开关 leap_prefix（默认关，未证实）
  · 农历库：沿用 lunarcalendar（不搬 APK 的 lunar_lib.js，其 1933 等 4 段 120 天差 1 天）
  · 主魂 / 升魂 / 追加全部结构化（不靠截字符，避开 APK num_main 两位时取 charAt(0) 的 bug）
  · body 分段保存（不靠无分隔符字符串反解）；路线名与升魂/追加显式记录（见 yangParts）
  · 拿不准的规则全部做成开关，见 DEFAULT_OPTS（zishi_rule / leap_prefix / exclude_root / multi_soul）
"""
import sys, json as jsonmod
try:
    sys.stdout.reconfigure(encoding='utf-8')
except:
    pass
from collections import Counter
from datetime import datetime, timedelta
try:
    from lunarcalendar import Converter, Solar
    HAS_LUNAR = True
except:
    HAS_LUNAR = False

# ═══════════════════════════════════════════════════════════════
# 数字阴阳属性（卢先生体系）
# ═══════════════════════════════════════════════════════════════
DIGIT_YIN = {'1':'肺','3':'心','4':'肝','6':'肾','8':'脾'}  # 阴（五脏）
DIGIT_YANG = {'2':'大肠','5':'胆','7':'胃','9':'膀胱','0':'小肠'}  # 阳（六腑）

# ═══════════════════════════════════════════════════════════════
# 可选项（v5.1 / 2026-12-15）：拿不准的规则都做成开关，默认取「已证实 / 最贴原书」的一侧
#   可改这里的默认值，或在 calc() 传关键字，或用 CLI 开关（--zishi-rule / --leap-prefix …）
# ═══════════════════════════════════════════════════════════════
DEFAULT_OPTS = {
    # 子时换日（调整格取哪天）：
    #   'book'  = 前子时 +1 天 / 后子时 −1 天（卢先生原书三份资料一致，默认）
    #   'v5'    = 旧核心引擎：前子时 −1 天 / 后子时 +1 天（两个分支都与原书相反，仅供复现历史 .md）
    #   'query' = 查询工具：前子时 +1 天 / 后子时不换日（两套格退化成同一套）
    'zishi_rule': 'book',
    # 闰月：True = 农历闰月的阴格前加 '1'（手稿「闰月前自动加1」，未经证实 → 默认 False）
    #   旧 v5.0 的判据 month<0 是死代码（lunarcalendar 的 month 恒为正、闰月看 isleap），这里改用 isleap
    'leap_prefix': False,
    # 主魂位再升（jggReps(辅魂段)）是否排除数根 root：False = 不排除（时历 APK，默认）；True = 排除（旧 v5.0）
    'exclude_root': False,
    # 合计=10 且魄升魂 ≥2：True = 走旧 v5.0 的 MultiSoul 九位特例（手稿无出处，待原书核；默认 False）
    'multi_soul': False,
}

# ═══════════════════════════════════════════════════════════════
# 阴阳格周期参数（卢先生体系）
# ═══════════════════════════════════════════════════════════════
CYCLE_PARAMS = {
    'male': {
        'yang_years': 11.9,   # 男性阳格周期
        'yin_years': 9.7,     # 男性阴格周期
        'transition': 2.3,    # 换魂过渡期
        'desc': '男性固定周期制'
    },
    'female': {
        'yang_years': 9.7,    # 女性阳格周期
        'yin_years': 11.9,    # 女性阴格周期
        'transition': 2.3,    # 换魂过渡期
        'desc': '女性生育影响制'
    }
}

def calc_life_cycle(birth_year, gender, current_year=None, has_children=False, children_count=0):
    """
    计算阴阳格生命周期
    
    参数:
        birth_year: 出生年份
        gender: 'male' 或 'female'
        current_year: 当前年份（默认今年）
        has_children: 是否生育（仅女性有效）
        children_count: 孩子数量（仅女性有效）
    
    返回:
        dict: 包含当前阶段、年龄、下次换魂等信息
    """
    if current_year is None:
        current_year = datetime.now().year
    
    age = current_year - birth_year
    params = CYCLE_PARAMS[gender]
    yang_y = params['yang_years']
    yin_y = params['yin_years']
    trans = params['transition']
    
    cycles = []
    current_age = 0
    cycle_num = 0
    
    # 构建周期表
    while current_age < 120:
        # 阳格
        cycles.append({
            'phase': f'阳格{cycle_num+1}',
            'start': current_age,
            'end': current_age + yang_y,
            'type': '阳格'
        })
        current_age += yang_y
        
        # 换魂
        cycles.append({
            'phase': f'换魂{cycle_num+1}',
            'start': current_age,
            'end': current_age + trans,
            'type': '换魂'
        })
        current_age += trans
        
        # 阴格
        cycles.append({
            'phase': f'阴格{cycle_num+1}',
            'start': current_age,
            'end': current_age + yin_y,
            'type': '阴格'
        })
        current_age += yin_y
        
        # 换魂
        cycles.append({
            'phase': f'换魂{cycle_num+2}',
            'start': current_age,
            'end': current_age + trans,
            'type': '换魂'
        })
        current_age += trans
        
        cycle_num += 1
    
    # 找到当前阶段
    current_phase = None
    for c in cycles:
        if c['start'] <= age < c['end']:
            current_phase = c
            break
    
    # 找到下一个换魂期
    next_transition = None
    for c in cycles:
        if c['type'] == '换魂' and c['start'] > age:
            next_transition = c
            break
    
    return {
        '年龄': age,
        '当前阶段': current_phase['phase'] if current_phase else '未知',
        '当前类型': current_phase['type'] if current_phase else '未知',
        '当前阶段开始': current_phase['start'] if current_phase else 0,
        '当前阶段结束': current_phase['end'] if current_phase else 0,
        '下次换魂': next_transition['phase'] if next_transition else '无',
        '下次换魂年龄': next_transition['start'] if next_transition else 0,
        '距下次换魂': (next_transition['start'] - age) if next_transition else 0,
        '周期参数': params
    }

def get_digit_yin_yang(digit):
    """获取数字的阴阳属性"""
    d = str(digit)
    if d in DIGIT_YIN:
        return {'属性': '阴（脏）', '脏腑': DIGIT_YIN[d]}
    elif d in DIGIT_YANG:
        return {'属性': '阳（腑）', '脏腑': DIGIT_YANG[d]}
    return {'属性': '未知', '脏腑': '未知'}

def analyze_grid_yin_yang(grid):
    """分析格子的阴阳分布"""
    yin_count = 0
    yang_count = 0
    yin_digits = []
    yang_digits = []
    
    for d in str(grid):
        if d in DIGIT_YIN:
            yin_count += 1
            yin_digits.append(f"{d}({DIGIT_YIN[d]})")
        elif d in DIGIT_YANG:
            yang_count += 1
            yang_digits.append(f"{d}({DIGIT_YANG[d]})")
    
    total = yin_count + yang_count
    if total == 0:
        tendency = '无'
    else:
        yin_ratio = yin_count / total
        if yin_ratio > 0.6:
            tendency = '偏阴'
        elif yin_ratio < 0.4:
            tendency = '偏阳'
        else:
            tendency = '平衡'
    
    return {
        '阴数': yin_count,
        '阳数': yang_count,
        '阴数字': yin_digits,
        '阳数字': yang_digits,
        '阴阳倾向': tendency
    }

# ═══════════════════════════════════════════════════════════════
# 灵魂数据库（保持不变）
# ═══════════════════════════════════════════════════════════════
SOUL_DB = {
    '033393':{'s':'★★★★★+','l':'先天神圣本源（十二维+）','n':'太上老君','d':'全知全觉者，道家最高神','t':'道法自然、与宇宙合一','m':'开道传法','n2':'极罕见'},
    '0123':{'s':'★★★★★','l':'先天神圣本源','n':'最强大心神','d':'改写物理场','t':'心灵感应','m':'创造新维度','n2':'伏羲女娲'},
    '0161181':{'s':'★★★★★','l':'先天神圣本源','n':'玉皇+统帅双主魂','d':'最高神圣本源','t':'宇宙治理','m':'统领多维度','n2':'极罕见'},
    '1325101':{'s':'★★★★☆','l':'多维创世管理层','n':'新维度播种玉皇','d':'新维度播种任务','t':'维度创造','m':'播种生命','n2':'创世管理层'},
    '12433101':{'s':'★★★★☆','l':'多维创世管理层','n':'新维度播种玉皇','d':'维度播种','t':'播种协调','m':'维度创造','n2':'创世管理层'},
    '0262101':{'s':'★★★★☆','l':'多维创世管理层','n':'新一代玉皇','d':'先天童子七魂','t':'维度播种','m':'新维度演化','n2':'先天童子体系'},
    '946101':{'s':'★★★★☆','l':'多维创世管理层','n':'宇宙拆迁总工程师','d':'旧结构拆迁重建','t':'系统重组','m':'宇宙拆解重建','n2':'维度更替'},
    '939123':{'s':'★★★★','l':'多维创世管理层','n':'天琴萨满院长','d':'天琴座高维萨满','t':'萨满教导','m':'星际灵性教育','n2':'天琴座连接'},
    '019101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'一清玉皇先天体','d':'一清层次先天童子','t':'清净心','m':'一清修行','n2':'先天童子入门'},
    '028101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'二清玉皇先天体','d':'二清层次先天童子','t':'二重清净','m':'二清修行','n2':'先天童子进阶'},
    '37101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'37101系列','d':'三魂七魄完整配置','t':'三魂七魄协调','m':'完成先天序列','n2':'核心先天童子'},
    '737101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'737101净化版','d':'37101净化','t':'纯净三魂七魄','m':'净化修行','n2':'净化优于原版'},
    '1937101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'1937101净化版','d':'净化版本','t':'纯净结构','m':'净化修行','n2':'净化优于原版'},
    '46101':{'s':'★★★☆☆','l':'先天童子（七维）','n':'46101系列','d':'四六配置与肝胆相关','t':'肝胆协调','m':'肝胆系统','n2':'木系统相关'},
    '029112':{'s':'★★★☆☆','l':'先天童子（七维）','n':'先天财富显化体','d':'29112净化版','t':'财富显化','m':'财富修行','n2':'净化29112'},
    '29112':{'s':'★★★☆☆','l':'先天童子（七维）','n':'图特/宇宙记录官','d':'后天未净化','t':'记录能力','m':'记录因果','n2':'宇宙档案管理员'},
    '102191011':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'十魂先天童子','d':'十魂配置','t':'多魂协调','m':'多魂协作','n2':'后天精英较高级'},
    '938112':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'938112系列','d':'多魂后天','t':'多魂协调','m':'后天任务','n2':'后天精英'},
    '19381121':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'19381121','d':'多魂天琴萨满','t':'多魂+天琴','m':'跨维度','n2':'后天精英'},
    '838112':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'838112','d':'多魂后天配置','t':'多魂协调','m':'后天修行','n2':'后天精英'},
    '7437':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'7437系列','d':'财富+协调后天','t':'财富+协调','m':'财富修行','n2':'后天精英'},
    '437':{'s':'★★★☆☆','l':'先天童子（七维）','n':'437先天财神','d':'先天财神配置','t':'先天财富吸引','m':'先天福报','n2':'优于347'},
    '325':{'s':'★★★☆☆','l':'先天童子（七维）','n':'取经唐僧','d':'325是现在的主角','t':'取经使命','m':'完成取经','n2':'325时代'},
    '347':{'s':'★★★☆☆','l':'先天童子（七维）','n':'347牛魔王后天财神','d':'后天财神≈南极仙翁','t':'后天财富创造','m':'创造财富','n2':'需努力获得'},
    '123':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'大心神基础体','d':'0123后天版','t':'心神协调','m':'心神修行','n2':'0123后天'},
    '213':{'s':'★★★☆☆','l':'多魂后天精英（五维）','n':'大心神逆位局','d':'逆位版本跨维度疗愈','t':'逆位心智','m':'疗愈','n2':'疗愈能力强'},
    '112':{'s':'★★☆☆☆','l':'多魂后天精英（五维）','n':'天地人财神','d':'三才配置财神','t':'三维财富协调','m':'财富矩阵','n2':'财富矩阵专家'},
    '219101':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'玉皇组','d':'玉皇基础配置','t':'初步玉皇能量','m':'基础任务','n2':''},
    '1191011':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'玉皇组','d':'玉皇组变体','t':'玉皇能量','m':'基础协调','n2':''},
    '19101':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'玉皇组','d':'占人口约8%','t':'玉皇能量','m':'基础任务','n2':'占人口8%'},
    '01202':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'服务执行组','d':'服务执行系列','t':'执行能力','m':'执行任务','n2':''},
    '0202':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'服务执行组','d':'服务执行标准','t':'执行服务','m':'执行任务','n2':''},
    '09303':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'心神统帅组','d':'心神统帅系列','t':'心神控制','m':'心神管理','n2':''},
    '19303':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'心神统帅组','d':'心神统帅变体','t':'心神能力','m':'心神管理','n2':''},
    '09347':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'财富天使组','d':'财富天使系列','t':'财富感知','m':'财富任务','n2':''},
    '9347':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'财富天使组','d':'财富天使标准','t':'财富能量','m':'财富任务','n2':''},
    '666336':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'特殊功能组','d':'六六六系列','t':'特殊功能','m':'特定功能','n2':''},
    '1336':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'特殊功能组','d':'一三三六配置','t':'特殊能力','m':'特定任务','n2':''},
    '1134':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'权威课题系列','d':'权威属性需处理','t':'权威领导力','m':'处理权威课题','n2':'需重点清理'},
    '0134':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'先天净化系列','d':'已经净化清理','t':'净化能力','m':'先天净化','n2':'净化优于原版'},
    '0224':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'弥勒佛','d':'弥勒佛配置','t':'未来视角','m':'传播弥勒','n2':'弥勒配置'},
    '1224':{'s':'★★☆☆☆','l':'基础职能层（三维）','n':'迷路弥勒','d':'有弥勒缘分未找到方向','t':'弥勒能量','m':'找到弥勒道路','n2':'需要方向'},
    '4314':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'效率强化系列','d':'注重效率','t':'效率优化','m':'提升效率','n2':''},
    '1314':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'金刚手版','d':'金刚手变体','t':'护法能量','m':'护法','n2':''},
    '0145':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'童子唐僧','d':'襁褓中的唐僧','t':'唐僧初始能量','m':'唐僧初始','n2':'唐僧版'},
    '1145':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'权威课题','d':'权威课题','t':'权威能量','m':'处理权威','n2':''},
    '0156':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'哪吒/石猴','d':'哪吒石猴配置','t':'反抗变革','m':'打破旧框架','n2':''},
    '2156':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'服务官版','d':'服务型低层级','t':'服务能力','m':'基础服务','n2':''},
    '-02167':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'服务强化版','d':'强化服务配置','t':'强化服务','m':'强化服务','n2':''},
    '0167':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'水财神','d':'水系统财神与肾膀胱相关','t':'水财富','m':'水系统修行','n2':'肾膀胱相关'},
    '1257':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'金刚手版','d':'金刚手变体','t':'金刚手能量','m':'护法','n2':''},
    '0257':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'童子土财神','d':'土系统童子和财神','t':'土财富','m':'土系统','n2':'土财神'},
    '09358':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'先天净化','d':'先天净化低配版','t':'初步净化','m':'基础净化','n2':''},
    '1358':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'金刚手版','d':'金刚手变体','t':'金刚手能量','m':'护法','n2':''},
    '9448':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'院长导航系列','d':'448最难事业心重','t':'事业导向','m':'平衡事业修行','n2':'最难度过'},
    '448':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'大器晚成','d':'需要时间沉淀','t':'长期积累','m':'长期修行','n2':'大器晚成'},
    '1189':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'权威课题','d':'权威课题','t':'权威能量','m':'处理权威','n2':''},
    '189':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'一清天使','d':'一清层次天使','t':'一清能量','m':'一清天使','n2':''},
    '3279':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'读心术版','d':'读心能力配置','t':'读心能力','m':'发展读心','n2':''},
    '0279':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'先天净化','d':'先天净化与肾气相关','t':'先天净化','m':'先天净化','n2':'与肾相关'},
    '9459':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'九天玄女院长','d':'九天玄女配置','t':'玄女能量','m':'玄女法门','n2':''},
    '8459':{'s':'★☆☆☆☆','l':'基础职能层（三维）','n':'思虑过重','d':'需要放松思维','t':'思维能力','m':'减少思虑','n2':'需放松'},
    '9325':{'s':'★☆☆☆☆','l':'特殊课题组','n':'9325系列','d':'需重点清理','t':'清理任务','m':'重点清理','n2':'需重点清理'},
    '1325':{'s':'★☆☆☆☆','l':'特殊课题组','n':'1325系列','d':'需重点清理','t':'需大量清理','m':'深度清理','n2':'需重点清理'},
    '1268':{'s':'★☆☆☆☆','l':'特殊课题组','n':'1268系列','d':'需重点清理','t':'需清理','m':'清理课题','n2':'需重点清理'},
    '0268':{'s':'★☆☆☆☆','l':'特殊课题组','n':'0268系列','d':'需重点清理','t':'需清理','m':'清理修行','n2':'需重点清理'},
    '0314':{'s':'★☆☆☆☆','l':'特殊课题组','n':'0314系列','d':'需重点清理与腰椎相关','t':'需清理','m':'清理+腰椎','n2':'需重点清理'},
}

def lookupSoul(grid):
    if grid in SOUL_DB: return SOUL_DB[grid]
    for k in SOUL_DB:
        if grid.startswith(k) or k.startswith(grid): return SOUL_DB[k]
    if len(grid) >= 4:
        p = grid[:4]
        for k in SOUL_DB:
            if k.startswith(p[:3]): return SOUL_DB[k]
    return None

def calc_soul_detail(yang, po, up, struct=None):
    """计算灵魂详细信息 - 主魂/辅魂/魄详解/UP说明

    2026-12-15：成串改用 APK jggCompute 后，主魂块 = 数根(root) + 主魂位再升(jggReps(辅魂段))，
    可能为两位（如 2012-12-21 的 '21'）。这里不再用 yang[-1] 取主魂（APK 原版在该处取 charAt(0)、
    并按整串查穴位表会落空），而是把 main_block 作为整体，root 与 extra 分开给出。
    """
    if not yang: return {}

    if struct is None:
        # 兼容旧签名：由 po 反推回 YYYYMMDD 再算结构（po = 8 位魄）
        try:
            s8 = ''.join(str(x) for x in po)
            struct = yangParts(int(s8[0:4]), int(s8[4:6]), int(s8[6:8]))
        except Exception:
            struct = None

    if struct is not None:
        main_soul = struct['main']            # 数根（单字）
        aux_soul = struct['sec']              # 辅魂段 = 魄升魂 + body
        extra = list(struct['extra'])         # 主魂位再升
        main_block = struct['main_block']     # = APK num_main
    else:
        main_soul = yang[-1]
        aux_soul = yang[:-1] if len(yang) > 1 else ''
        extra, main_block = [], main_soul

    # 魄升魂说明
    cnt = Counter(po)
    up_detail = []
    for num, c in sorted(cnt.items()):
        if c >= 3:
            up_detail.append(f"{num}出现{c}次→升级为辅魂{num}")

    # 主魂位再升说明（辅魂段里同数 ≥3）
    extra_detail = []
    sec_cnt = Counter(aux_soul)
    for num, c in sorted(sec_cnt.items()):
        if c >= 3:
            extra_detail.append(f"辅魂段{num}出现{c}次→主魂位再升{num}")

    return {
        '主魂': main_soul,
        '主魂块': main_block,
        '主魂位再升': extra,
        '主魂位再升说明': '; '.join(extra_detail) if extra_detail else '无',
        '辅魂': aux_soul,
        '辅魂说明': (f"共{len(aux_soul)}位辅助能量（魄升魂{len(up)}位 + 主体{len(aux_soul)-len(up)}位）"
                    if aux_soul else "无辅魂"),
        '升魂': list(up),
        'UP': up,
        'UP说明': '; '.join(up_detail) if up_detail else "无魄升级为辅魂",
        '魄数': len(po),
        '魄列表': list(po)
    }

def ds(n): return sum(int(c) for c in str(n) if c.isdigit())
def rds(n):
    s = n
    while s >= 10: s = ds(s)
    return s

def getUpgraded(po):
    cnt = Counter(po)
    up = []
    for d, c in sorted(cnt.items()):
        if c >= 3: up.extend([d] * (c // 3))
    return up

# ═══════════════════════════════════════════════════════════════
# 阳格成串 —— 2026-12-15 定案：改用「时历 APK jggCompute()」逻辑
#   逐字对应 _apk_shili/assets/index.html 的 jggCompute / jggDsum / jggReps
#   但与 APK 的差别：结构化返回（不截字符、不靠无分隔字符串反解），并保留路线名
# ═══════════════════════════════════════════════════════════════
def jggDsum(n):
    """时历 APK jggDsum：各位数字求和（单次，不折到一位）"""
    return sum(int(c) for c in str(n))

def jggReps(s):
    """时历 APK jggReps：同数每 3 个升 1 个，按 0..9 升序返回数字列表（不排除任何数）"""
    s = str(s)
    out = []
    for i in range(10):
        c = s.count(str(i))
        if c >= 3:
            out.extend([i] * (c // 3))
    return out

def yangParts(y, m, d, exclude_root=None, multi_soul=None):
    """阳格结构（时历 APK jggCompute 口径，显式记录每一步）

    可选项（默认取 DEFAULT_OPTS）：exclude_root=True 主魂位再升排除数根（旧 v5.0）；
    multi_soul=True 合计=10 且升魂≥2 时启用旧 v5.0 的 MultiSoul 九位特例（手稿无出处）。

    返回 dict：
      grid       成串 = sec + 主魂块（与 APK jggCompute 的 lucky 逐字节一致）
      po         8 位魄（YYYYMMDD 逐位）
      up         魄升魂（= APK lead，升序，可多枚）
      sy/sm/sd   年/月/日三段数根（各位和）
      total      合计 = sy+sm+sd
      root       数根（合计反复折到 ≤9）= v5 口径的「主魂」
      body       辅魂主体串（≤10：sy+sm+sd[+'10']；>10：和值链）
      body_parts 主体分段（['sy','sm','sd'(,'10')] 或 [total, ds(total)…]），拼接得 body，可逐段反解
      sec        辅魂段 = 升魂 + body
      extra      主魂位再升（= APK jggReps(sec)，不排除 root；exclude_root=True 时剔除 root）
      main       数根（单字）
      main_block 主魂块 = str(root)+extra（= APK num_main，可两位）
      route      'B' 合计<10 直拼 / 'C' 合计=10 直拼+字面10 / 'A' 合计>10 和值链 / 'MultiSoul' 可选特例
    """
    if exclude_root is None: exclude_root = DEFAULT_OPTS['exclude_root']
    if multi_soul is None: multi_soul = DEFAULT_OPTS['multi_soul']

    ds8 = '%04d%02d%02d' % (y, m, d)
    po = [int(c) for c in ds8]
    sy = sum(po[0:4])
    sm = sum(po[4:6])
    sd = sum(po[6:8])
    total = sy + sm + sd

    root = total
    while root > 9:
        root = jggDsum(root)

    up = getUpgraded(po)                      # 与 APK lead 等价（升序、同数每 3 个升 1）

    # 可选项：旧 v5.0 的 MultiSoul 九位特例（手稿无据，默认关；开着仅供对照原书/原小程序核 9 位码）
    if multi_soul and total == 10 and len(up) >= 2:
        ds_y, ds_m, ds_d = ds(y), ds(m), ds(d)
        day1 = int(str(d).zfill(2)[0])
        res = (str(up[0]) + str(up[1]) + str(ds_y) + str(ds_m) + str(day1) + str(root)
               + str(up[0]) + '1' + str(ds_d))
        return {
            'grid': res, 'po': po, 'up': up,
            'sy': sy, 'sm': sm, 'sd': sd, 'total': total, 'root': root,
            'body': res[:-1], 'body_parts': [res[:-1]], 'sec': res[:-1], 'extra': [],
            'main': res[-1], 'main_block': res[-1], 'route': 'MultiSoul',
        }

    if total <= 10:                           # 时历 APK：≤10 直拼（=10 补字面 "10"）
        body_parts = [str(sy), str(sm), str(sd)] + (['10'] if total == 10 else [])
        route = 'C' if total == 10 else 'B'
    else:                                     # 时历 APK：>10 走和值链
        t = total
        body_parts = []
        while t > 9:
            body_parts.append(str(t))
            t = jggDsum(t)
        route = 'A'
    body = ''.join(body_parts)

    sec = ''.join(str(x) for x in up) + body
    extra = jggReps(sec)                      # 主魂位再升（默认不排除数根）
    if exclude_root:
        extra = [x for x in extra if str(x) != str(root)]
    main_block = str(root) + ''.join(str(x) for x in extra)
    grid = sec + main_block

    return {
        'grid': grid, 'po': po, 'up': up,
        'sy': sy, 'sm': sm, 'sd': sd, 'total': total, 'root': root,
        'body': body, 'body_parts': body_parts, 'sec': sec, 'extra': extra,
        'main': str(root), 'main_block': main_block, 'route': route,
    }

def yangCalc(y, m, d, exclude_root=None, multi_soul=None):
    """阳格：返回 (成串, 魄, 魄升魂, 路线)
    路线：'B' 合计<10 直拼 / 'C' 合计=10 直拼+字面10 / 'A' 合计>10 和值链
    """
    st = yangParts(y, m, d, exclude_root=exclude_root, multi_soul=multi_soul)
    return st['grid'], st['po'], st['up'], st['route']

def yinCalc(y, m, d, leap_prefix=None, exclude_root=None, multi_soul=None):
    """阴格：公历 → 农历（lunarcalendar），农历年月日走同一 yangParts

    可选项 leap_prefix=True：农历闰月的阴格前加 '1'（手稿「闰月前自动加1」，未证实，默认 False）
    闰月判据用 lunarcalendar 的 isleap（旧 v5.0 的 month<0 恒为假，属死代码）
    """
    if not HAS_LUNAR: return '0', []
    if leap_prefix is None: leap_prefix = DEFAULT_OPTS['leap_prefix']
    try:
        sol = Solar(y, m, d)
        lun = Converter().Solar2Lunar(sol)
        ly, lm, ld = lun.year, abs(lun.month), lun.day
        leap = bool(getattr(lun, 'isleap', False)) or lun.month < 0
        po = [int(c) for c in str(ly)] + [int(c) for c in str(lm).zfill(2)] + [int(c) for c in str(ld).zfill(2)]
        res, _, _, _ = yangCalc(ly, lm, ld, exclude_root=exclude_root, multi_soul=multi_soul)
        if leap and leap_prefix: res = '1' + res
        return res, po
    except: return '0', []

def missingNum(g, po_set=None):
    if not g or g == '0': return '0123456789'
    p = set(int(c) for c in g if c.isdigit())
    if po_set: p |= po_set
    return ''.join(str(x) for x in sorted({0,1,2,3,4,5,6,7,8,9} - p))

HB_MAP = {'申时':'12','酉时':'12','寅时':'45','卯时':'45','亥时':'06','子时':'06','前子时':'06','后子时':'06','巳时':'3','午时':'3','辰时':'789','戌时':'789','丑时':'789','未时':'789'}

def halfSup(s):
    if not s or s in ['未知时辰','','unknown']: return None
    return HB_MAP.get(s)

def calc(date_str, shichen=None, gender=None, is_qianz=True,
         zishi_rule=None, leap_prefix=None, exclude_root=None, multi_soul=None):
    """
    计算九宫格

    参数:
        date_str: 日期字符串
        shichen: 时辰
        gender: 性别 'male' 或 'female'（必需）
        is_qianz: 兼容旧参数；实际按 shichen 里是否含「前子时」判断
        zishi_rule: 子时换日口径：'book' 前子时+1天/后子时−1天（原书，默认）
                    'v5' 旧核心引擎 前−1/后+1（仅供复现旧 .md）；'query' 前+1/后子时不换日
        leap_prefix: 闰月阴格前加 '1'（手稿口径，未证实；默认取 DEFAULT_OPTS = False）
        exclude_root: 主魂位再升时排除数根（旧 v5.0；默认 False = 时历 APK 不排除）
        multi_soul: 合计=10 且升魂≥2 启用旧 MultiSoul 九位特例（默认 False）
        以上选项传 None 表示取 DEFAULT_OPTS 里的默认值。
    """
    o = dict(DEFAULT_OPTS)
    for k, v in (('zishi_rule', zishi_rule), ('leap_prefix', leap_prefix),
                 ('exclude_root', exclude_root), ('multi_soul', multi_soul)):
        if v is not None:
            o[k] = v

    try:
        dt = datetime.strptime(date_str.replace('/','-'), '%Y-%m-%d')
    except:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
    y, m, d = dt.year, dt.month, dt.day
    is_zishi = shichen and '子时' in shichen
    is_qian = shichen and '前子时' in shichen
    res = {
        '日期':date_str,
        '时辰':shichen or '未知',
        '性别':gender or '未指定',
        '类型':'子时双格' if is_zishi else '普通阴阳双格',
        '选项': o,
    }

    def calcOne(yr, mo, da):
        st = yangParts(yr, mo, da, exclude_root=o['exclude_root'], multi_soul=o['multi_soul'])
        yang = st['grid']
        po = st['po']
        up = st['up']
        route = st['route']
        yin, yin_po = yinCalc(yr, mo, da, leap_prefix=o['leap_prefix'],
                              exclude_root=o['exclude_root'], multi_soul=o['multi_soul'])
        soul = lookupSoul(yang)
        return {
            '阳格':yang,
            '阴格':yin,
            '阳缺':missingNum(yang,set(po)),
            '阴缺':missingNum(yin,set(yin_po) if yin_po else None),
            '半补':halfSup(shichen),
            '灵魂':soul,
            '灵魂详情': calc_soul_detail(yang, po, up, st),
            '魄':po,
            'up':up,
            '路线':route,
            '阳格结构':st,
            '阳格阴阳分析':analyze_grid_yin_yang(yang),
            '阴格阴阳分析':analyze_grid_yin_yang(yin)
        }

    if is_zishi:
        r1 = calcOne(y, m, d)
        rule = o['zishi_rule']
        if rule == 'v5':          # 旧核心引擎：前 −1 / 后 +1（两分支都与原书相反，仅复现旧 .md）
            delta = -1 if is_qian else 1
            note_tpl = '前子时实际属于前一天(%s)' if is_qian else '后子时属于后一天(%s)'
        elif rule == 'query':     # 查询工具：前 +1 / 后子时不换日
            delta = 1 if is_qian else 0
            note_tpl = '前子时：另一套取后一天(%s)' if is_qian else '后子时：查询工具不换日，与当天格相同(%s)'
        else:                     # 'book' 原书口径（默认）：前 +1 / 后 −1
            delta = 1 if is_qian else -1
            note_tpl = '前子时：另一套取后一天(%s)' if is_qian else '后子时：另一套取前一天(%s)'
        adj = dt + timedelta(days=delta)
        adj_str = '%d/%02d/%02d' % (adj.year, adj.month, adj.day)
        r2 = calcOne(adj.year, adj.month, adj.day)
        res.update({
            '阳格':r1['阳格'],'阴格':r1['阴格'],'阳缺':r1['阳缺'],'阴缺':r1['阴缺'],
            '半补':r1['半补'],'灵魂':r1['灵魂'],
            '阳格1':r2['阳格'],'阴格1':r2['阴格'],'阳缺1':r2['阳缺'],'阴缺1':r2['阴缺'],
            '半补1':r2['半补'],'灵魂1':r2['灵魂'],
            '调整日期':adj_str,
            '说明': note_tpl % adj_str,
            '阳格阴阳分析':r1['阳格阴阳分析'],
            '阴格阴阳分析':r1['阴格阴阳分析']
        })
    else:
        r = calcOne(y, m, d)
        res.update(r)
    
    # 计算阴阳格周期
    if gender:
        res['生命周期'] = calc_life_cycle(y, gender)
    
    return res

def fmt(res):
    o = []
    o.append('='*60)
    o.append('日期: %s  时辰: %s  性别: %s  类型: %s' % (res['日期'],res['时辰'],res['性别'],res['类型']))
    o.append('-'*60)

    def pg(label, r, note=''):
        o.append('【%s】%s' % (label, note))
        o.append('  阳格: %s  阳缺: %s' % (r['阳格'], r['阳缺']))
        o.append('  阴格: %s  阴缺: %s' % (r['阴格'], r['阴缺']))
        o.append('  半补: %s' % (r['半补'] or 'null'))
        
        # 阴阳分析
        if '阳格阴阳分析' in r:
            yy = r['阳格阴阳分析']
            o.append('  阳格阴阳: 阴%d个(%s) 阳%d个(%s) → %s' % (
                yy['阴数'], ' '.join(yy['阴数字']), 
                yy['阳数'], ' '.join(yy['阳数字']),
                yy['阴阳倾向']
            ))
        
        if r.get('灵魂'):
            s = r['灵魂']
            o.append('  灵魂: %s %s' % (s['s'], s['n']))
            o.append('      %s' % s['l'])
            if s.get('d'): o.append('      %s' % s['d'][:40])
            if s.get('t'): o.append('  天赋: %s' % s['t'])
            if s.get('m'): o.append('  使命: %s' % s['m'])
            if s.get('n2') and s['n2']: o.append('  注意: %s' % s['n2'])

    if res['类型'] == '子时双格':
        r1 = dict((k, res[k]) for k in ['阳格','阴格','阳缺','阴缺','半补','灵魂','阳格阴阳分析','阴格阴阳分析'])
        r2 = dict((k.replace('1',''), res[k]) for k in ['阳格1','阴格1','阳缺1','阴缺1','半补1','灵魂1'])
        pg('当天格', r1)
        o.append('')
        pg('调整格', r2, '(%s)' % res.get('调整日期',''))
        o.append('')
        o.append('  说明: %s' % res.get('说明',''))
    else:
        pg('阴阳双格', res)
    
    o.append('')
    o.append('半补: 金12 木45 水06 火3 土789 | 申12酉12 寅45卯45 亥06子06 巳3午3 辰戌丑未789')
    
    # 生命周期
    if '生命周期' in res:
        lc = res['生命周期']
        o.append('')
        o.append('='*60)
        o.append('【阴阳格周期】%s' % lc['周期参数']['desc'])
        o.append('-'*60)
        o.append('  当前年龄: %d岁' % lc['年龄'])
        o.append('  当前阶段: %s (%.1f-%.1f岁)' % (lc['当前阶段'], lc['当前阶段开始'], lc['当前阶段结束']))
        o.append('  下次换魂: %s (%.1f岁，距今%.1f年)' % (lc['下次换魂'], lc['下次换魂年龄'], lc['距下次换魂']))
        if lc['当前类型'] == '换魂':
            o.append('  ⚠️ 当前处于换魂期！身体能量重组，需特别养护')
    
    o.append('='*60)
    return '\n'.join(o)

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(
        description='慈海九宫格 v5.1（阳格成串用时历 APK jggCompute 逻辑；性别必需）',
        epilog='不确定规则的开关：--zishi-rule / --leap-prefix / --exclude-root / --multi-soul；默认取 DEFAULT_OPTS')
    p.add_argument('date', help='日期 YYYY/MM/DD')
    p.add_argument('-s','--shichen', default=None, help='时辰（子时可细分为 前子时 / 后子时）')
    p.add_argument('-g','--gender', required=True, choices=['male','female','男','女'], help='性别（必需）：male/female 或 男/女')
    p.add_argument('--json', action='store_true', help='输出JSON格式')
    p.add_argument('--zishi-rule', default=None, choices=['book','v5','query'],
                   help='子时换日口径：book 前+1/后−1（默认，原书）；v5 旧引擎 前−1/后+1；query 前+1/后不换日')
    p.add_argument('--leap-prefix', action='store_true', default=None,
                   help='闰月阴格前加 1（手稿口径，未证实；默认关）')
    p.add_argument('--exclude-root', action='store_true', default=None,
                   help='主魂位再升时排除数根（旧 v5.0 口径；默认关＝时历 APK 不排除）')
    p.add_argument('--multi-soul', action='store_true', default=None,
                   help='合计=10 且升魂≥2 时启用旧 MultiSoul 九位特例（默认关）')
    args = p.parse_args()
    
    # 处理性别输入
    gender = args.gender
    if gender in ['男', 'male']:
        gender = 'male'
    elif gender in ['女', 'female']:
        gender = 'female'
    
    r = calc(args.date, args.shichen, gender,
             zishi_rule=args.zishi_rule, leap_prefix=args.leap_prefix,
             exclude_root=args.exclude_root, multi_soul=args.multi_soul)
    if args.json:
        def conv(x):
            if isinstance(x, set): return sorted(x)
            if isinstance(x, dict): return dict((k,conv(v)) for k,v in x.items())
            return x
        print(jsonmod.dumps(conv(r), indent=2, ensure_ascii=False))
    else:
        print(fmt(r))
