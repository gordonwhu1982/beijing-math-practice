# 北京数学练习

个人用的多学科知识图谱与自适应诊断工程：知识点先修图 + 题库 + 出题诊断引擎 + 数据校验闸门，纯静态、零依赖、本地即可调试。

当前数据规模：4376 个知识点、7008 条先修边、17672 道题、1122 条课标条目。

线上地址：https://gordonwhu1982.github.io/beijing-math-practice/

打开就是新版练习。页面顶部可以切到原来的站点。

完整中文技术文档见 [docs/WIKI.zh-CN.md](docs/WIKI.zh-CN.md)（项目概览、仓库布局、诊断引擎、数据集、图谱浏览器、math-coach、脚本流水线与术语表）。

| 入口 | 地址 |
| --- | --- |
| 新版练习 | `/` 或 `/#new` |
| 原来的站点 | `/#old`，也可以直接开 `/classic.html` |
| 新版页面本身 | `/math-coach/design/ux-redesign/prototype/#/map` |

`math-coach/` 是现在这套练习和图谱。公开页面要直接打开，所以把生成后的 `runtime/web/data/` 也放进了仓库。`out/` 没有放进来。

## 快速开始

```bash
python -m http.server 8000        # 或 dev/start-server.bat（页面靠 fetch 读 data/*.json，不能用 file:// 打开）
./dev/check.sh                     # 前端/数据回归测试 + 数据校验 + 题目 verify 核验
```

| 入口 | 地址 |
| --- | --- |
| 原来的首页 | `/classic.html` |
| 原来的学科页 | `classic.html?subject=` 后接 `chinese`、`science`、`morality`、`history`、`geography`、`biology`、`chemistry`、`english`、`physics`、`politics` |
| 知识图谱 | `/explore/` |
| 自适应诊断 | `/diagnose/`（演示 `/diagnose/?target=cnm_221&demo=1`） |
| 学习档案 | `/children/` |
| 错题本与到期复测 | `/wrongbook/` |
| 期末补漏计划 | `/finals/` |
| 英语每日一句 | `/english/` |

## 结构

```
data/          图谱与题库（topics / dependencies / questions / cn-curriculum-standards / id-aliases）
diagnose/      自适应回溯算法 engine.js（纯函数，浏览器与 Node 通用）+ 页面与判题 UI
explore/       Cytoscape + dagre 图谱可视化
children/      本机学习档案
wrongbook/     错题本与 1/3/7/15 天到期复测
finals/        期末补漏计划
english/       英语每日一句与复习
assets/        站点脚本、样式、已本地化的第三方库（Cytoscape / dagre / qrcode-generator，均 MIT）
scripts/       数据闸门：validate.py + check_figures.py + verify_questions.py
tests/         引擎、页面与数据回归测试（由 dev/check.sh 逐个执行）
dev/           体检 / 启动 / 推送脚本，见 dev/README.md
sw.js          PWA 离线缓存（命名空间 bmp-pwa-*）
```

## 改数据前必须知道的硬约束

1. **`scripts/validate.py` 是入库闸门**：题目 `id` 必须形如 `<topicId>_q<N>`；字段只能取 `Q_FIELDS` 白名单内的键
   （`id, topicId, difficulty, type, prompt, answer, choices, accept, explanation, verify, figure, unordered, percent, fixed_from_source, hideChoiceText`）。
   新增字段会直接判 `VALIDATION FAILED`，需同步改白名单。
2. **难度只有三档** `basic / standard / challenge`（旧名 `advanced` 仍视为 `challenge`）；每个知识点有题数下限要求（现约 4 题/点）。
3. **判题可靠性**：`diagnose/engine.js` 只能自动判 `choice` 与 `numeric`（数值走 NFKC 归一 + 精确有理数比较），
   `short / self` 一律人工自评；`verify` 不参与前端判题，只被 `verify_questions.py` 在 AST 白名单沙箱内求值。
4. **知识点编号规则** `cnm_`、`cne_`、`cnp_`、`cnc_`、`cns_`、`cnd_`、`cnh_`、`cng_`、`cnb_`、`cnk_`、`cnz_h` 加固定位数，`Q_ID_RE` 会校验；`external: true` 的节点不出题。

## 数据说明

图谱与题库源自 [xiaoyang111222/cn-math-taxonomy](https://github.com/xiaoyang111222/cn-math-taxonomy) 的知识共享 **CC BY-NC 4.0** 数据集（详见 `LICENSE` 与 `assets/vendor/VENDOR.md`），
本轮同步到上游 `b4fb5bf`（数据）与 `6cb36a8^`（前端最后一版网站快照），
且为 AI 生成的初稿、未经教师逐条审核：先修关系、题目答案、解析文本都可能有错，
用于教学结论前请人工复核。本工程仅作个人学习与调试使用，不得商用。
