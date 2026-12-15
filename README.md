# 慈海九宫格 — 整合版

> 2026-06-28 整合。原 4 个分散目录合并为 1 个，旧版代码已用 GDV 项目最新版替换。

## 目录说明

```
慈海九宫格_整合版/
├── 核心引擎/       ← GDV 项目最新版 (2026-05)
│   ├── nine_palace_core_v5.py        九宫格核心引擎
│   ├── 完整综合命理报告v3.9.py       命理报告 (May 24 最新)
│   ├── 食疗动功生成器v3.3.py         食疗动功
│   ├── 倪海厦中医建议生成器.py       中医建议 (May 7 最新)
│   └── 通用报告生成器.py             通用框架
├── 查询工具/       ← 原"查询与信息说明" + "基础版"
│   ├── nine_palace_query.py          查询引擎
│   ├── grid_interpretations.py       解释库
│   ├── lu_fall_paths.py              落宫路径
│   ├── add_combo.py                  组合工具
│   ├── 九宫格完整查询.py             完整查询
│   ├── 九宫格核心算法.py             算法 (与 algorithm_core.py 重复，已去重)
│   ├── 九宫格查询工具.py             基础查询
│   └── calc_new.py                   计算辅助
├── 诊断辅助/       ← 原"慈海九宫格报告工具"
│   ├── case_diagnosis_module.py      诊断模块
│   └── send_to_qq.py                 QQ发送
├── 文档说明/
│   ├── README_*.md                   各模块说明
│   ├── 完整综合命理报告_使用说明.md
│   └── 子时特殊规则.md
├── 参考资料/
│   ├── 阴阳格详解.html
│   └── 蓝馨命理报告.md (示例)
└── legacy_旧版备份/  ← 原始目录备份
```

## 版本变更

| 文件 | 旧版本 | 新版本 | 来源 |
|------|--------|--------|------|
| 完整综合命理报告v3.9.py | Apr 24 | **May 24** | GDV 项目 |
| 倪海厦中医建议生成器.py | Apr 24 | **May 7** | GDV 项目 |
| nine_palace_core_v5.py | Apr 24 | Apr 24 (相同) | GDV=旧 |
| 食疗动功生成器v3.3.py | Apr 24 | Apr 24 (相同) | GDV=旧 |

## 变更记录

- 2026-06-28: 整合 4 目录 → 1 目录，去重，GDV 新版替换
- 2026-12-15: `核心引擎/nine_palace_core_v5.py` 升 **v5.1** —— 阳格成串改用「时历 APK `jggCompute()`」逻辑（合计 ≤10 直拼，合计=10 补字面 `10`；合计 >10 和值链；主魂块 = 数根 + `jggReps(辅魂段)`，不排除数根）；去掉三处旧分支（合计=10 丢年/月/日数根、MultiSoul 九位特例、追加排除主魂）。子时两套改为原书口径「前子时 +1 天 / 后子时 −1 天」（旧 v5.0 是前 −1 / 后 +1）；闰月判据改用 `isleap`；农历库、结构化字段仍按 v5.0；主魂块/升魂/追加/body 分段全部显式记录。
  - **可选项开关**（`DEFAULT_OPTS`，也可 `calc(..., zishi_rule=, leap_prefix=, exclude_root=, multi_soul=)` 或 CLI `--zishi-rule/--leap-prefix/--exclude-root/--multi-soul`）：`zishi_rule` book(默认)/v5/query；`leap_prefix` 闰月阴格前加 1（默认关，影响 2,195 天）；`exclude_root` 主魂位再升排除数根（默认关，影响 638 天）；`multi_soul` 合计=10 且升魂≥2 走旧九位特例（默认关，影响 114 天）。
  - 全量 1900–2101 共 73,779 天阳格与 APK 逐字节一致；原件备份 `核心引擎/_bak_v5_20261215_original.py`；待定清单见 `文档说明/nine_palace_core_v5.1_可选项与待定清单_20261215.md`。未同步的派生数据：`grid_frequency_data.json`、`网页版/_build/freq*.json`、`九宫格数字组合生日日期/`（799 码）、`0先天童子原图备份/` 的 `code_*` 命名、网页 JS 的「慈海 v5」分支（仍是旧 v5.0 口径）与报告生成器的历史输出。

## 2026-12-15 晚 · 网页正典改用 v5.1（APK jggCompute 公式）

- 网页 `网页版/慈海九宫格_即时解读.html`：删除旧 v5 分支，`cihai` 改用 `yangParts`（≤10 直拼 / =10 补 10 / >10 和值链；mainBlock = root + jggReps(sec)，不递归、不排除 root）；只保留闰月加 1 开关（默认开）；频次库按 v5.1 重算（阳 634 / 阴 769 / 双格 13,059）；灵魂详情与结构卡改按结构取。旧 v5.0 的 MultiSoul / 排除数根 / v5 子时选项已删。
- 查询工具两份副本（`nine_palace_query.py`、`九宫格核心算法.py`）改为 v5.1；派生数据全部重算（`grid_frequency_data.json`、`_build/freq*.json`、`data.json`、`golden.json`、`report_golden.json`、`九宫格数字组合生日日期/` 771 码、先天图库重扫说明）。
- `lunar_extended.py`（PyEphem）抽测 19/36 不一致且闰月恒 False → 不接入，继续用 lunarcalendar。
- `核心引擎/nine_palace_core_v5.py`：`DEFAULT_OPTS.leap_prefix` 改为 True（与网页一致；关掉即与 APK 全量 0 差异）。
- 闰月依据（IMA 知识库）：《基础入门学习》《九宫解译历史人物》《九宫格相关内容汇总》一致写「闰月九宫格前加 1，放所有数字最前面」；视频「闰二月带个一，后面又带二」⟹ 月份数字不变、只影响农历算出的阴格。
