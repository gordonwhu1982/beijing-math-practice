# 11. R5 收口记录：迁移结论、证据与未结项

日期：2026-12-11

## 迁移结论

**GO。** 用户定案走路线 A：把 ux-v2 作为正式页迁进 `runtime/web`，不再让 ux-v2 长期停在 `design/` 下的独立原型。

执行时间与提交：

- 2026-11-19，提交 `2b22beb`：`runtime/web` 与 `design/ux-redesign/prototype` 换成 ux-v2 最新界面。
- 2026-11-19，提交 `2ccf2c5`：四处界面入口收成一份，由 `tools/sync_ui.py` 同步；旧三道 web 闸门退役。
- 2026-12-11 本轮维护：旧 `js/views` 架构与旧闸门文件从工作区删除，文档按 2026-12-10 实测数字刷新；随 2026-12-11 维护轮分组提交入库。

## 证据

### 界面闸门

- 2026-12-10 实测：ux-v2 smoke 打 `runtime/web`，38 条路由 × 3 视口 = 114 次，0 失败；日志：`out/smoke_audit_1210.log`。
- 2026-12-11 复跑：`MSYS_NO_PATHCONV=1 python tools/check_commit.py --web` 退出码 0；其中 ux-v2 smoke 114 次、失败 0 条。日志：`out/check_commit_20261211.log`。
- 2026-12-11 完整闸门：`MSYS_NO_PATHCONV=1 bash tools/check_all.sh --web` 退出码 0，结尾 `===== 失败步骤数: 0 =====`。日志：`out/check_all_20261211.log`。

### 数据与质量闸门

2026-12-11 的 `check_all.sh --web` 链路整体 rc=0。该链路包含 schema_check、questions_check、rubric_check、math_text_check、KaTeX selftest、关系表与方法先后等检查；界面闸门为 114 次 0 失败。

既有内容规模按 2026-12-10 实测口径记录：rubric 为 546 题 / 3179 个评分点；math_text_check 存量 303、新增 0；可自动判题 427/2642≈16%。

### 四处同步与缓存串

2026-12-11 复验：

- `python tools/sync_ui.py`（dry-run）退出码 0，输出 9 条 `[同]`，`dry-run：0 个文件有差异`；日志：`out/sync_ui_dryrun_20261211.log`。
- `node design/ux-v2/tools/qa/bust.mjs --check` 退出码 0，设计稿 4 条 `[ok]`；日志：`out/bust_design_20261211.log`。
- `UXV2_APP=D:/个人/知识图谱/math-coach/runtime/web node design/ux-v2/tools/qa/bust.mjs --check` 退出码 0，8 条 `[ok]`，包括 `js/fig.js` 与 `data/*.js`；日志：`out/bust_runtime_20261211.log`。
- `UXV2_APP=D:/个人/知识图谱/beijing-math-practice/math-coach/runtime/web node design/ux-v2/tools/qa/bust.mjs --check` 退出码 0，8 条 `[ok]`；日志：`out/bust_beijing_20261211.log`。

缓存串规则自本轮起固定为：每个 `?v=` 取被引用文件内容 sha256 hex 前 8 位。设计稿同目录文件由 `design/ux-v2/tools/qa/bust.mjs` 写入；`../../../runtime/web/` 下的 `fig.js` 与 `data/*.js` 由 `tools/sync_ui.py` 写入。产品版 `app.js` 的 DATA_ROOT/PAPER_ROOT 会被替换，按设计沿用设计稿 `app.js` 的哈希；验算产品版时 `bust.mjs` 先把两行路径常量还原再比对。

## 本轮维护（2026-12-11）

- `tools/sync_ui.py`：修复 app.css 错用 app.js 指纹的问题；所有 `?v=` 改为逐引用按文件内容哈希，删除单串覆盖、`source_ver()` 与 `--ver`。
- `design/ux-v2/tools/qa/bust.mjs`：验算产品版 `app.js` 时还原 DATA_ROOT/PAPER_ROOT 后取哈希。
- 删除旧架构：`runtime/web/js/views/`、`runtime/web/js/{boot,data,router,store}.js`。保留 `js/fig.js`、`js/core.js`、`js/state.js`，因为 ux-v2 正式页仍加载它们。
- 删除旧闸门与旧探针：`tools/{ux_asserts,web_smoke,web_detail_probe,sc_probe,preview_seeded_today}.js`。
- `tools/check_commit.py`：冒烟固定走 `design/ux-v2/tools/qa/smoke.mjs`，删除 `new_shell()` 与旧分支；`tools/map_contract.js` 只保留 ux-v2 图谱契约；`tools/check_all.sh` 注释标明旧三门已于 2026-12-11 删除；`tools/css_token_check.js` 补扫 `runtime/web/app.js`。
- `.gitignore`：不跟踪 `design/ux-v2/shots/base/` 与 `design/ux-v2/shots/strict-now.json`；误提交的 `smoke-bare.json` 已 `git rm`。

## qa-review2 两条闸门缺陷核查

核查对象：`design/ux-v2/reviews/qa-review2.md` 与当前 `design/ux-v2/tools/qa/smoke.mjs`。

### (a) 路径/环境错误退出 99 与失败计数共用退出码通道

结论：**部分已修，退出码通道仍未完全修。**

已修部分：`--json` 写报告的目录崩溃问题已修。当前 `smoke.mjs:6` 导入 `dirname, resolve`；`smoke.mjs:428-430` 先 `resolve(jsonOut)`，再 `mkdir(dirname(target), { recursive: true })`，最后 `writeFile(target, ...)`。裸文件名不再走旧式字符串替换得到空目录。

未修部分：退出码仍可能共通道。`smoke.mjs:435` 用 `process.exit(Math.min(99, report.failures.length))`，`smoke.mjs:438` 的 crash 分支仍 `process.exit(99)`。因此「脚本崩溃」与「失败条数达到或超过 99」在退出码上仍不可区分。本轮没有改这条语义，照实记录。

### (b) 12 条负例中 6 条假绿、越界元素跳过自身检查

结论：**判据已补多项，但不能声称 12 条负例全部修复；越界元素跳过自身检查仍未修。**

已补的判据证据：

- 三视口扩为 `1180×820 / 1024×768 / 1366×1024`：`smoke.mjs:272`。
- `minChars` 与每路由 `seen` 判据进入失败条件：`smoke.mjs:365-370`。
- 步骤点不动会失败：`smoke.mjs:372-375`。
- 透明与低对比度文字进入 `ghost` 判据：`smoke.mjs:169-184`、失败输出在 `smoke.mjs:381`。
- 结果数字加总自洽、节号与题号一致性检查：`smoke.mjs:386-390`；对应正负例自测在 `smoke.mjs:248-259`。
- 空态必须说明原因或下一步：`smoke.mjs:392-395`。
- 出口、裁切、小字、触点、公式跨行、纯数字公式过大、分数公式过小等都有失败分支：`smoke.mjs:376-385`。

未修/未核实部分：

- 越界元素仍跳过自身后续检查：`smoke.mjs:163-165` 先按 `r.right > vw + 1 || r.left < -1` 记录横向越界，`smoke.mjs:187` 仍是 `if (off) continue;`，因此同一个越界元素不会再做裁切与触点检查。并且这里的 `off` 仍只看横向，不看 `top/bottom` 纵向越界。
- 本轮没有重新跑 qa-review2 原来的 12 条负例矩阵，所以不能声称那 6 条假绿已经全部修复。准确状态是：**判据层面多项已补，原负例矩阵未复测；越界跳过自身检查确认未修。**

## 仍开着的问题

1. `11.2_bas_01` 的答案键与解析矛盾（FD-05），因此未自动判。
2. 27 道选择题缺选项，不能排进自动判队列。
3. 题目 2708 道全部在 801；701 / 702 / 802 / 901 / 902 五册零题。
4. 49 套真题卷里 45 套缺题量、满分、时长元数据。
5. 试卷目前能整卷作答与对答案，但不能逐题自动判，也没有挂知识点。
6. 可自动判题只有 427/2642≈16%。
7. `runtime/web/app.js` 仍有 8286 行，拆分只进行到 S2；后续拆分必须以 smoke、sync_ui 与 bust 三道证据守门。
8. smoke 退出码 99 共通道与越界元素免检两条判据缺陷未完全修，见上文。
