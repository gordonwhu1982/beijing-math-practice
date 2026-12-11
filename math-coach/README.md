# math-coach

北京初中数学个人教辅工具（自家孩子用）。**接手先读 [docs/STATE.md](docs/STATE.md)** —— 那里有当前进度、怎么跑、闸门各挡什么、参考源与踩过的坑；本 README 讲的是「现在有什么」。设计规格见 [docs/superpowers/specs/2026-10-26-math-coach-design.md](docs/superpowers/specs/2026-10-26-math-coach-design.md)（v1，历史存档，现行架构见 [docs/plan/2026-10-27-architecture-v4.md](docs/plan/2026-10-27-architecture-v4.md)），
数据契约见 [content/registry/schema.json](content/registry/schema.json) 与 [docs/plan/2026-10-26-data-architecture-v3.md](docs/plan/2026-10-26-data-architecture-v3.md)（字段设计的历史来源）。
本仓已有私有远端 `github.com/gordonwhu1982/math-coach`；`beijing-math-practice` 是公开镜像仓。

## 现在有什么

| 层 | 内容 | 状态 |
| --- | --- | --- |
| 六册骨架 | 北京版 701/702/801/802/901/902 → 26 章 143 节 | 801 已对 2024 版教材核过；其余五册版次待核（`status=stub_edition`/`content_draft`） |
| 知识点 | **715** 个知识点 | 每条都有定义/条件/边界，`review_status` 一律 `ai_draft`：按教材正文起草，未经教研复核 |
| 解题方法与错因 | **732** 条方法，按 tier 分为 core **589** / extend **101** / olympiad **42**；另有 `misconceptions/801/ch{10,11,12,13}.jsonl` 127 条错因 | 方法 steps 带依据、failure_signals、desc、boundaries、thought_refs；`tools/skills_auto_check.py` 守每点 core 覆盖与双向引用。边界声明是防「当成万能解法」的关键字段 |
| 思想与核心素养 | 数学思想 **16** 条；核心素养 6 条 | 6 条上位思想 + 10 条方法族；素养认定与派生推断在界面分层写明，不冒充教研认定 |
| 关系表 | `content/relations/edges.jsonl` 统一一张表 **7335** 条边 | 由 `tools/edges_build.py` 从权威源派生，`tools/relations_check.py` 守端点存在、无自环、双向一致、无环、sequence 覆盖等不变量 |
| 题库 | **2708** 题，全部在 801；其余五册零题 | 2642 题有答案；点级映射覆盖 2576 题。题目本体、答案、结构化 spec、选择题选项和评分点分侧车存放 |
| 评分点 | `content/rubric/801/ch12.jsonl` **3179** 个评分点 / 546 题（每题合计 100） | 全部 `ai_draft`，`basis` 字段未建；第 10/11/13 章还没做评分点 |
| 几何图示 | **27** 张 | 平面几何定义下的点线标注图，由 `figures.json` 驱动、`runtime/web/js/fig.js` 画成 SVG |
| 真题卷 | **49** 套 / 727 页（期末 25 / 期中 24） | 只有 4 套填了题量/满分/时长；43 套 645 页已用 OCR 落定答案边界 |
| KaTeX | `assets/vendor/katex/` 0.16.11 MIT | 数学式真渲染自检通过；存量书写不规范片段由 `math_text_check` 棘轮控制 |
| 数据契约 | `content/registry/schema.json`（17 类实体）+ `tools/schema_check.py` | v3.1：含 `thought` 与 `competency`；`edge.relation` 12 种，`evidence` 必填数组 |
| 前端应用 | `runtime/web/`：ux-v2 单页（`app.js + app.css + js/core.js + js/state.js + js/fig.js`）+ 数据切片 `runtime/web/data/` | 主导航「今天 / 练法 / 课本 / 图谱 / 回顾 / 我的记录」。2026-11-19 起为正式页；旧 `js/views` 架构已于 2026-12-11 删除。同一套界面由 `tools/sync_ui.py` 同步到产品版、prototype 镜像与公开仓镜像 |
| 练习判题 | **2642** 题进池；可自动判 **427/2642≈16%** | 自动判依赖结构化答案 spec；其余答案落 manual，宁可不判不假判。200 道选择题有可点选项，27 道缺选项不排进自动判队列。判错后给知识点级方向；不能定位时给节级兜底并明说不是这题专考 |

## 目录

```
content/
  registry/schema.json        17 类实体的字段契约（必填/可选/legacy/枚举/别名/ID 规则/接口）
  registry/competencies.json  六大核心素养（CP-01..CP-06）
  thoughts.jsonl              思维层 16 条：6 条上位思想 + 10 条方法族（desc / boundaries / parent / competencies）
  relations/edges.jsonl       统一关系表 7335 条边（权威，前端与校验都读它）
  curriculum/standards.jsonl  课标条目 314 条（义务教育 4 个学段 + 高中；数学 cms-*）
  curriculum/kp_standards.json 节 → 课标条目的映射（143 节 981 条链接，2 节显式标「课标无对应」）
  framework/
    volumes/<册>.json         章 / 单元 / 节 目录（含教材页码）
    knowledge_points/<册>.json 每节的知识点（provenance 标来源与置信）
    knowledge_points/<册>.detail.jsonl 知识点富化侧车（定义/条件/边界/目标/别名）
    prerequisites.json        人工节级先修边 159 条（from=先修 → to=后继，每条带 why）
    kp_prerequisites.json     人工知识点级先修边 183 条（第 12 章为主，每条带 why）
  skills/<册>/<章>.jsonl      解题方法 732 条（core 589 / extend 101 / olympiad 42；steps 带依据，供 L3 提示与错因诊断）
  misconceptions/<册>/<章>.jsonl 错因实例（8 类 category，带补救建议）
  questions/<册>/ch<章>.jsonl 题目权威层（一行一题）
  questions/<册>/ch<章>.answer.jsonl  教材习题的答案（8 键，由 AI 逐题推导，未经教师核对）
  questions/<册>/ch12.spec.jsonl      结构化答案侧车（判题器消费，303 题）
  questions/<册>/ch<章>.options.jsonl  选择题选项侧挂（200 parsed / 27 missing，题干原文不动）
  rubric/<册>/*.jsonl         评分点（一行一点）
  papers/meta.json            49 套区县真题的卷面索引（id / 年份 / 区县 / 页数 / bodyPages 答案起始页）
  papers/<id>/pNNN.webp       卷面页图 727 页（源数据，随仓发布；已去水印、已剔末页广告页）
assets/vendor/katex/          本地 KaTeX（不依赖 CDN）
tools/
  assets/ad-template.webp     卷尾平台广告页的版式指纹（papers_clean 用它认广告页；工具资源，不是试卷数据）
  framework_extract/          从教材 PDF 抽目录（parse_toc.py / mkvolumes.py）
  framework_gen.py            框架 → build/framework/{nodes,edges}.jsonl + report.txt（含环检测）
  questions_ingest_ch12.py    ch12_index.json → content/questions/801/ch12.jsonl
  legacy_html_import.py       旧工程 chXX_generated/answers.html → 第 10/11/13 章 1466 题（六档 + 综合测试，选项拼进题干）
  questions_check.py          题库对框架的引用完整性校验
  questions_kp_map.py         题 → 知识点候选映射（整章候选 + 判别词遮蔽匹配，出 build/questions/kp_map.jsonl）
  kp_terms.json               第 12 章判别词表（169 条术语，覆盖 93/99 个知识点）
  questions_kp_writeback.py   只把 auto 档写成侧挂 ch<章>.kp.jsonl（标 ai_draft）
  questions_kp_check.py       映射校验：题号/编号/primary 唯一/置信字段 + 切片落盘数
  rubric_seed.py / rubric_check.py   评分点播种与合计校验
  katex_selftest.js           全部数学式真渲染体检
  ch12_math_audit.py          $$ / 混中文 / 裸 LaTeX 三项体检（可 --apply 修）
  schema_check.py             按 registry 校验字段/枚举/引用/先修 DAG，输出 gaps.csv（题库只认 ch<章>.jsonl）
answer_spec_build.py        从答案文本机械抽取结构化答案（保守，拿不准标 unknown）
answer_spec_merge.py        合并「机械 draft + 逐题精修」→ ch12.spec.jsonl，interval 边界从 note 补齐
answer_spec_prune.js        自判剪枝：判题器自己构造标准答案判不 correct 的 spec 降级 unknown
judge_spec_test.js          answer_spec 判题回归 39 条（铁律用例）
judge_spec_audit.js         spec 与判题器一致性体检（覆盖率 / 判对 / 错值判错）
  framework_status.py         → docs/framework-status.md（规模、颗粒度、先修边来源）
  textbook_exercise_extract.py 教材 PDF → 习题块（状态机：组/块标签/严格题号/页眉陷阱）
  textbook_span_rebuild.py   第 10 章分式重建：用 span 的 y 重叠判据把拆开的分子分母配回来
  textbook_map_sec.py        习题组 → 节（12 章 5 组跨 12 节，靠判别词，定不下来落章末）
  textbook_ingest.py         教材题并入 ch<章>.jsonl（按 id 幂等，--refresh 覆盖，缺图但可答照入）
  edges_build.py              八处权威源 → content/relations/edges.jsonl（7335 条，12 种关系；方法→方法前置读 content/framework/skill_prerequisites.json 的草稿，规则反推那条路已废除、原因写在脚本注释里；含思想→素养的 supports）
  analogies_doc.py            横向依赖（可以类比 / 容易混淆）渲染成 docs/analogies-table.md，供人工审
  standards_import.py         旧仓课标 JSON → content/curriculum/standards.jsonl（314 条，review_status=stub）
  question_options_extract.py 题干抽 A./B./C./D. 四段 → ch<章>.options.jsonl（--check 只比对不写，供闸门查 drift）
  question_purpose.py         题目用途五分类（只标有证据的 490 题，其余留空不猜）
  relations_check.py          关系表 10 条不变量闸门（端点/自环/双向一致/无环/sequence 覆盖…）
  skill_prereq_check.py       方法先后起草的校验闸门（uid 真实/同册/自环/重复/成环/按册覆盖率）
  prereq_dist.py              prerequisite_of 的三个口径（端点类型 / 空间位置 / 来源规则）
  skill_enrich.py             给 801 的 125 条方法补 desc / boundaries / thought_refs（边界声明偏模板，待用 802 的标准回填）
  skills_auto_check.py        方法库闸门：字段必填、uid 规则、每点是否有 core 方法覆盖
  check_all.sh               一次跑完上面全部闸门（加 --web 跑界面闸门：uv-x2 smoke 38 路由 × 3 视口 = 114 次）
  math_text_check.js         公式文本检查：全库扫 $ 配对/裸命令/控制字符，对 tools/math_baseline.json 做棘轮（--staged 只看暂存，--write-baseline 重冻）
  fix_math_escapes.js        修被 JSON 转义吃掉的反斜杠（$\frac → $<FF>rac），默认 dry-run，--apply 才写盘
  sync_ui.py                 把设计稿同步到三处运行入口（产品版 / 镜像 / 公开仓镜像）：改 DATA_ROOT、PAPER_ROOT 与 index 前缀三处；`?v=` 逐引用按被引用文件内容 sha256 前 8 位，默认 dry-run，--write 才写，--remote 带公开仓
  papers_build.py            试卷装配：读 content/papers/meta.json，把清单写成 runtime/web/data/papers/index.js（页图本身在 content/papers/<id>/，源数据进仓；--index 只重建清单；缩略图不在这里生成，见 papers_clean）
  papers_clean.py            试卷清洗：去水印（5×5 中值判灰、只抹平坦灰不碰笔画）、按末页模板指纹剔广告页（corr≥0.6 只认最后三页）并删掉目录里的旧页、从去水印后的第一页重生成 thumb.webp；原地写 content/papers/<id>/
  papers_ocr.py              答案边界：rapidocr 逐页扫【答案】/【参考答案】等标记，取首次命中页 -1 写 meta.bodyPages（含「标记须在页顶 45% 内」校验、写 meta、重建 index），--dry / --recheck
  enum_scan.py               从 content/ 抽「作为字段值出现的短英文串」→ tools/enum_values.json（历史词表；旧 ux_asserts 已删除）
  enum_values.json           上面那份词表（生成物，入库，方便看这版扫了哪些词）
  team_roster_prune.py       清理旧 teammate 与修它们的模型路由（DSH 关掉后才生效）：默认摘 3 个 agency-* 老成员；--list 打印每个成员实际用的 provider/model/effort；--set-model provider/model/effort --all-kept 把成员改回跟主 agent 一样。先写 .bak，改前会拒绝在 DSH 运行时动手
check_commit.py            提交钩子：前端语法/导图契约/判题回归/方法先后/关系表闸门/公式文本；动了前端或加 `--web` 就跑 ux-v2 界面闸门 `design/ux-v2/tools/qa/smoke.mjs`（--no-web 显式跳过）
runtime/
  shared/judge.js             判题器（唯一一份）：normalize / 有理数 / 多重集 / 宁可 manual 不假判 correct
  web/index.html              壳：只放 header/main/nav/toast 与 script 引用
  web/app.css                 纸白主题，窄屏优先（--maxw 760px）
  web/js/core.js              工具层（esc / mathHtml 走 KaTeX / mathCheck 公式体检 / mathFails 渲染失败清单 / clip / toast / BAND_CN）
  web/app.js                  ux-v2 单页主体（路由、视图与交互）
  web/js/state.js             作答记录与本地状态（localStorage）
  web/js/core.js              工具层（esc / mathHtml 走 KaTeX / mathCheck 公式体检 / clip / toast / BAND_CN）
  web/js/fig.js               几何图示 SVG 绘制
  web/data/                   构建产物（git 忽略）：catalog.js graph.js qkp.js sec/<册>-<节>[.items|.ex].js
assets/vendor/                katex（0.16.11）+ cytoscape/dagre（图谱视图）
build/                        全部是派生产物（git 忽略），重跑即恢复
```

## 怎么跑

```bash
python tools/framework_gen.py                    # 框架派生：955 节点 / 1597 边 / 先修环 0
python tools/questions_check.py                  # 题库校验：2708 题 / 0 错误
python tools/legacy_html_import.py --dry-run     # 旧工程 HTML 导入预演（不写盘）
python tools/rubric_check.py                     # 评分点：546 题 / 3179 点 / 合计 100
node   tools/katex_selftest.js                   # 数学式渲染与混中文体检
node   tools/math_text_check.js                  # 公式文本全库扫描（默认按基线只报新增；--write-baseline 重冻基线）
python tools/ch12_math_audit.py                  # LaTeX 三项体检（加 --apply 才改文件）
python tools/schema_check.py                     # 字段契约：错误 0；--strict 看 v3 缺口；gaps.csv 在 build/report/schema/
python tools/framework_status.py                 # 刷新 docs/framework-status.md（依赖 framework_gen）

node   tools/judge_prep.js                       # 预判每题可判性 → build/questions/judge_prep.json
python tools/answer_spec_build.py --write        # 机械抽结构化答案 → ch12.spec.draft.jsonl
python tools/answer_spec_merge.py                # draft + 逐题精修 → ch12.spec.jsonl
node   tools/answer_spec_prune.js --write        # 自判剪枝：判不了的降级 unknown
node   tools/judge_spec_test.js                  # 判题回归 39 条
node   tools/judge_spec_audit.js                 # spec 与判题器一致性体检
python tools/textbook_exercise_extract.py        # 教材 PDF → out/textbook/draft.jsonl（含 text_quality 分级）
python tools/textbook_ingest.py                  # 教材题并入 ch<章>.jsonl（按 id 幂等，--dry-run 先看统计）
python tools/question_options_extract.py          # 选择题选项侧挂（--check 只比对，drift 报错）
python tools/build_web.py                        # 生成前端数据切片 → runtime/web/data/（目录/图谱/每节）
env UXV2_PRE=/runtime/web/ node design/ux-v2/tools/qa/smoke.mjs   # 界面闸门：38 路由 × 3 视口，逐条量 ovf/off/clip/tiny/tap/ghost/kx，退出码=失败条数
python tools/sync_ui.py --write --remote        # 设计稿 → 产品版 / 镜像 / 公开仓镜像（dry-run 省 --write）

bash   tools/check_all.sh                        # 一次跑完上面全部闸门（加 --web 跑界面闸门 smoke 114 次）
```

教材习题那条管线的原理、分级与「第 11 章为什么不可救」写在 [docs/textbook-extraction.md](docs/textbook-extraction.md)。

错题怎么攒、为什么一次只排 6 道、为什么不再按难度挑题，写在 [docs/retry-queue.md](docs/retry-queue.md)。

作答记录怎么存、怎么带走、怎么合并回来写在 [docs/records-schema.md](docs/records-schema.md)（M4a 同步桥：只做 JSONL 文件交换，幂等导入，不做账号与服务端）。

外部参考：一份高中数学知识图谱产品的逆向分析（五层信息架构、虚实两种边、方法节点的边界声明、五步核对闭环，含 19 张关键帧截图与可借/不可借清单）在 [docs/analysis-2026-10-teacher-kg.md](docs/analysis-2026-10-teacher-kg.md)；其 §11 是手机版迭代复盘（思想升格成第一等公民、课标要求下沉到知识点、题目按用途五分），另附 9 张截图。

图谱现在怎么画，以 [docs/STATE.md](docs/STATE.md) §11 为准。从知识点或方法点进一道题先看这一题，返回回到刚才的讲解，也写在 §11。平面几何目前有 27 张重画的图，标注在 `content/framework/figures.json`，不贴讲义页。为什么曾经「乱、看不到整体」写在 [docs/plan/2026-10-28-ux-overview-redesign.md](docs/plan/2026-10-28-ux-overview-redesign.md)；其中 A4 容器树与 A7 跨章聚合已否决。全景当首页已否决，否决记录在 [docs/plan/2026-10-28-ux-mindmap.md](docs/plan/2026-10-28-ux-mindmap.md)。[docs/plan/2026-10-28-competitor-parity.md](docs/plan/2026-10-28-competitor-parity.md) 只保留数据和边，不再当现行画面。

打开方式：在仓库根目录执行 `python -m http.server 8080`，浏览器打开 `http://127.0.0.1:8080/runtime/web/`。`file://` 下页面会拒绝加载。改了 `content/` 之后先跑 `python tools/build_web.py` 再刷新。作答记录存在浏览器 localStorage，点「档案 → 导出」拿到 JSONL，一行一条作答事件。

## 诚实分级（别把草稿当定稿）

- **已核**：801 的章节目录与教材 2024 版逐节对过；先修图无环；题库引用零错；评分点合计零错；数学式零渲染错误。
- **未核**：715 条知识点都有定义（全部 `draft`，title_only 归零），但定义由 AI 按教材正文/目录起草，未经教研复核；五册（701/702/802/901/902）版次仍是旧版，2024 新版到手后重核。全库 732 条方法同样全部 `ai_draft`（core 589 / extend 101 / olympiad 42），没有一条过教研；extend 与 olympiad 层尤其需要教研把关，因为其中包含教材外的培优与竞赛模型。
- **自动判 427 / 2642 题（16.2%），不是 100%**：四章的 `ch<章>.spec.jsonl` 里共 427 题有判题器能消费的结构化答案（exact_value 171 / value_set 102 / judgement 145 / interval 9），审计两条硬指标都过——标准答案必须判 correct（427/427）、构造的错值必须判 wrong（232 条，零漏）。这是设计取舍的边界：解答题与证明题的答案文本里混着推导过程，抽出来的「值」会把孩子写对的判错，所以一律落 `manual`（孩子自评或家长看）。三条铁律都有回归用例（`tools/judge_spec_test.js` 54 条）：只有唯一值才敢判 wrong、多值少写多写都是 manual、区间只写半边不算错；关系式（`x=2` / `x≠3` / `x≠±1`）走独立的 L3 路径，形状不同就交回 `manual`。
- **题库覆盖八上四章、27 节全部有题，五册仍是零**：2708 题 = 第 12 章 1242 + 第 10 章 482 + 第 11 章 614 + 第 13 章 370。八上 27 个教材节（10.1–10.5 / 11.1–11.7 / 12.1–12.12 / 13.1–13.3）每节都有题，另有 4 份章末/综合卷 513 题。**剩下 116 个教材节零题**：另外五册 701/702/802/901/902 共 29+32+19+25+11 节，一题都没有。
- **题库有两个来源，质量不同**：第 12 章来自旧工程的结构化 index（1242 题，判题用得上）；第 10/11/13 章是从旧工程渲染出来的 HTML 反解析回来的（1466 题，答案是人读的文本——其中 144 题已能按结构化答案判，其余仍是人读文本、也没有评分点）。教材 PDF 直接抽取只拿到 158 题——169 页里第 11 章的根号是矢量图形、文字层里没有被开方数，第 10 章的乘除分式被拆成多行配对不上。

- **课标是公开转写，作用是「可回指」不是「有权威」**：314 条课标条目（义务教育四学段 + 高中，数学 `cms-*`）从旧仓的公开转写 JSON 导入，`review_status=stub`，**没有与教育部 PDF 逐页核对**。它的作用是让孩子一眼看到「这条知识点凭什么站得住」并能顺着条目号回查，不是宣称我们拿到了标准原文。映射按**节**做；上一轮口径是 143 节 981 条链接，细分覆盖率未按 2026-12-10 的 715 个知识点重新统计。第 13.1 节（必然/不可能/随机事件）在 2022 版第四学段里**确实没有对应条目**，已在数据里显式标 `unmapped_reason`，前端显示「这一节没有对应条目」而不是留空白；另一节是 701 的 3.11（用计算机绘图），属信息技术应用，课标没有数学内容要求。
- **题目用途只标了 490 题（18.1%），其余留空不猜**：五类 purpose（方法对照 2 / 概念辨析 9 / 教材原题 152 / 方法应用 209 / 情境应用 118）每一条都有 `why` 说明依据——要么是教材原题，要么题干明说要多解，要么能沿「题→知识点→方法」回指到具体方法。**剩下 2218 题的用途就是空的，前端不显示徽章**，比猜一个分类更值得信；覆盖要涨得先把题→知识点的高置信映射做上去，那是同一件事的上游。
- **题 → 知识点标了 2576 题（95.1%），全部 ai_draft**：2708 题里 2576 题有 KP 级映射（ch10 427 / ch11 607 / ch12 1176 / ch13 366），指向 139/151 个知识点，其中 2355 条真的进了前端切片。两条路线并存：第 12 章的 243 条来自词表法（分层抽 40 条人工判过：严格 25/29 = 86.2%、宽松 29/29）；其余 2333 条来自逐节任务包 + AI 辅助人工核——`tools/questions_kp_task_split.py` 按节拆包（每包只给本节候选点），判不准整题留空，再用 `out/kp_task_leftover.py` 把留空的题放宽到全章候选点重标一次，`out/kp_lint.py` 自检 + `out/kp_merge.py` 幂等合并，`tools/questions_kp_check.py` 在闸门里再核一遍（映射错误 0 处）。**留空的 132 题都是章内没有对应点的超纲题**：中位线、斜边上的中线、30° 角所对边、海伦/塞瓦/梅涅劳斯、角平分线定理、费马点、坐标斜率求最值、黄金分割、黄金比例面积法，以及 7 道答案本身空白的 err 题——宁可留空也不硬挂一个邻近的点。**抽检 48 题（每章 12 题、随机）：严格吻合 37/48 = 77.1%**，方向对但主挂偏的 4 题，明显错的 7 题（已按抽检结论重修，basis 里标 reviewed=spot-check-48）。两种错误模式：被表面名词带走（对称式求值挂成约分、分式最值挂成乘法、无理方程挂成平方根定义、比较大小挂成算术平方根）、同节相邻点错位（求角 BHC 挂成「三条高的位置」、抛硬币观念挂到 13.3 的概率公式）。**够当提示，不拿它算掌握度**——约 1/7 的题会指到相邻的错误点上，四行卡也只是「先得会 / 做法」的方向。做法、天花板与复现命令见 [docs/question-kp-mapping.md](docs/question-kp-mapping.md)。
- **素养分两层，两层都还不硬**：**认定层**是「这一点的课标条目对到哪些素养」——先按条目的内容领域（图形与几何→直观想象、数与代数→数学运算、统计与概率→数据分析、综合与实践→建模）与原文动词规则初判，再把 125 条被引条目逐条看一遍，改了 17 条：补漏的 16 条（命题定义与反例反证法补逻辑推理、sinA 与位似与实数概念补抽象、函数图象与数轴与频数直方图补直观想象、树状图补有序枚举）与改过宽的 1 条（综合与实践总纲原文里的性质、图形、数据分析都是内容名词，被规则当成素养了）。多数知识点有，依据是条目号（可回指课标原句），每条改动都写在 `competency_note` 里、规则原值留在 `competencies_rule` 里可 diff，但**判词仍是我写的，不是教研认定**（`competency_basis = rule:domain+verb+ai_review`）；**派生层**是「方法 → 思想 → 素养」两跳推出来的，覆盖更宽、也更不准（CP-03 覆盖 350 点）。筛选与计数用认定层优先、没有才退回派生层，两条链混算会让「勾这个素养出来 30 个点」说不清是哪来的。抽检过的四条：乘法公式→逻辑推理+运算、方差→运算+数据、角→抽象+运算+直观、边角边基本事实→只直观（原文只有「探索并证明」）。要更硬只能请教研对那 125 条逐条签字。
- **方法之间的先后有草稿，但覆盖率未按新总量重算**：上一轮形成 385 条方法级先修草稿（support / inferred、`review_status=ai_draft`），见 [docs/skill-prerequisites.md](docs/skill-prerequisites.md)。这批草稿是逐条起草的线索，不是教研结论；随着方法总数刷新到 732 条，「覆盖多少方法」尚未重新统计。曾经用「点级先修一跳反推」批量生成，抽检方向错误太多，整段规则已废除。界面上方法详情的「先练哪个」块里写着「按要做这一步得先会什么逐条起草，还没有教研复核，当线索用」。
- **缺**（机器可查，见 `build/report/schema/gaps.csv`）：`answer_spec` / `difficulty` 四轴 / `validation` 三轴 0 条；评分点 `basis` 0 条；resource / asset 两类实体一行都没有（curriculum_standard 已补 314 条，见下）。

## 许可

本仓自有内容为 AI 起草草稿；外部题源一律 cite-only（不进仓、不进发布包）。题库里 `trace_possible=true` 的 336 题可能含网搜真题成分。题目上不再逐行写露出范围和再分发标记，默认只公开题干、不可再分发。
