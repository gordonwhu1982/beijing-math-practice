# beijing-math-practice 中文 Wiki

> 本文档把仓库现有英文 wiki（`wiki/en/*.md` 及基于仓库生成的 DeepWiki 章节）翻译、合并并整理为一份中文文档，并逐项对照代码核实。
> 文件路径、命令、API 名称、字段名、标识符保持原文不翻译。
> 数字均为撰写时在本仓库实测或引自带日期的权威文档（如 `math-coach/docs/STATE.md`）；数据仍在变化，以代码和数据文件为准。
>
> 线上地址：<https://gordonwhu1982.github.io/beijing-math-practice/>

## 目录

1. [项目概览](#1-项目概览)
2. [仓库布局与入口](#2-仓库布局与入口)
3. [本地开发与部署](#3-本地开发与部署)
4. [诊断引擎子系统](#4-诊断引擎子系统)
   - [4.1 DiagEngine 核心算法](#41-diagengine-核心算法)
   - [4.2 答案判定与归一化](#42-答案判定与归一化)
   - [4.3 diagnose/ UI](#43-diagnose-ui)
   - [4.4 学生档案与分享](#44-学生档案与分享)
   - [4.5 引擎测试](#45-引擎测试)
5. [数据集与知识图谱](#5-数据集与知识图谱)
   - [5.1 topics 与依赖](#51-topics-与依赖)
   - [5.2 题库 schema](#52-题库-schema)
   - [5.3 课标对齐](#53-课标对齐)
6. [explore/ 图谱浏览器](#6-explore-图谱浏览器)
7. [math-coach 子系统](#7-math-coach-子系统)
   - [7.1 UX 原型](#71-ux-原型)
   - [7.2 内容模型](#72-内容模型)
   - [7.3 Web 运行时与 data/sec/ 数据负载](#73-web-运行时与-datasec-数据负载)
   - [7.4 构建与 QA 工具](#74-构建与-qa-工具)
   - [7.5 交付文档](#75-交付文档)
8. [Python 脚本与数据流水线](#8-python-脚本与数据流水线)
9. [术语表](#9-术语表)
10. [相关文档](#10-相关文档)

---

## 1. 项目概览

**beijing-math-practice** 是一个个人用的 K-12 知识图谱与自适应练习工程：知识点先修图 + 题库 + 出题诊断引擎 + 数据校验闸门。全部内容是静态文件，没有后端、没有账号、没有数据库，起一个普通 HTTP 服务即可在本地运行。

仓库里有**两代产品**：

| 代际 | 位置 | 内容 |
| --- | --- | --- |
| 经典站点 | `classic.html`、`data/`、`diagnose/`、`explore/`、`children/`、`assets/` | 多学科（数学 + 其他 9 个学科）知识图谱，带先修边、自适应诊断引擎、Cytoscape 图谱浏览器和本机孩子学习档案。仍完整可用，入口为 `/#old`。 |
| 新版教辅 | `index.html` → `math-coach/` | 围绕北京版初中数学重建的教辅：六册（`701`–`902`）、约 700 个知识点、约 700 条解题方法、16 条数学思想、统一关系图、801 册 2708 道题，以及静态单页应用。 |

### 1.1 总体架构

```mermaid
graph TD
    subgraph "入口"
        IDX["index.html 入口切换器"]
    end
    subgraph "经典站点"
        CL["classic.html 多学科首页"]
        EX["explore/ 图谱浏览器"]
        DG["diagnose/ 自适应诊断"]
        CH["children/ 学习档案"]
        DATA["data/*.json 图谱与题库"]
        ENG["diagnose/engine.js 诊断引擎"]
    end
    subgraph "新版教辅 math-coach/"
        PROTO["design/ux-redesign/prototype/ 界面"]
        RT["runtime/web/ 产品运行时"]
        SLICE["runtime/web/data/*.js 数据切片"]
        CONT["content/ 权威文本数据"]
        TOOLS["tools/ 构建与闸门"]
    end
    IDX -->|"#new（默认）"| PROTO
    IDX -->|"#old"| CL
    IDX -->|"知识点 ID 哈希"| EX
    CL --> EX
    CL --> DG
    CL --> CH
    EX --> DATA
    DG --> ENG
    ENG --> DATA
    CONT --> TOOLS
    TOOLS --> SLICE
    SLICE --> PROTO
    SLICE --> RT
```

### 1.2 设计原则

- **纯静态、本地优先**：数据是 JSON / JSONL / 生成的 JS 文件；第三方库（Cytoscape、dagre、cytoscape-dagre、qrcode-generator、KaTeX）全部 vendored 在本地，页面不发外网请求。
- **文本即权威**：经典站点直接读 `data/*.json`；math-coach 以 `math-coach/content/` 为唯一真相，其余都是派生产物。
- **判不准就不判**：诊断引擎和 math-coach 练习判题都采用三态 `correct` / `wrong` / `manual`，不能可靠判定时交给学习者自评，永不把「判不准」显示成「错」。
- **闸门先行**：数据改动必须通过 `dev/check.sh`（经典）或 `math-coach/tools/check_all.sh`（新版）。

### 1.3 许可与诚实分级

- 经典 `data/` 的图谱与题库源自知识共享 **CC BY-NC 4.0** 数据集（见 `LICENSE`、`assets/vendor/VENDOR.md`），且为 **AI 生成的初稿、未经教师逐条审核**：先修关系、题目答案、解析文本都可能有错，用于教学结论前请人工复核。仅供个人学习与调试，不得商用。
- math-coach 的知识点定义、方法、错因、评分点、题→知识点映射均为 `review_status=ai_draft`，未经教研复核；课标条目为 `review_status=stub`。
- 题目纠错入口：`.github/ISSUE_TEMPLATE/question-fix.yml`。

---

## 2. 仓库布局与入口

### 2.1 目录地图

```
/                         仓库根 = GitHub Pages 站点根
├── index.html            入口切换器：#new → 新版界面，#old → classic.html
├── classic.html          经典多学科首页
├── manifest.webmanifest  PWA 清单
├── sw.js                 Service Worker（缓存命名空间 bmp-pwa-*）
├── .nojekyll             让 Pages 原样发布
├── data/                 经典图谱与题库
│   ├── topics.json               知识点（约 3.1 MB）
│   ├── dependencies.json         先修边（约 1.0 MB）
│   ├── questions.json            题库（约 7.5 MB）
│   ├── cn-curriculum-standards.json  课标条目（约 0.4 MB）
│   ├── id-aliases.json           旧 ID → 现行知识点
│   └── mappings/                 教材版本映射（苏教、沪教、五四制、译林等）
├── diagnose/             engine.js（诊断引擎）+ index.html / app.js（界面）+ share.js（分享图）
├── explore/              index.html + app.js（Cytoscape + dagre 图谱浏览）
├── children/             index.html / page.js（档案）+ history.html / history.js（盲区与历史）
├── assets/               site.css、explore.css、pwa.css/pwa.js、home.js、children.js、
│                         blindspots.js、stem-compat.js、icons/、vendor/
├── scripts/              数据闸门与数据工具（validate.py、verify_questions.py 等）
├── tests/                Node 单元测试 + fixtures/
├── dev/                  check.sh、start-server.bat、push-github.sh、README.md
├── wiki/                 en/ 与 zh/ 分章文档
├── docs/                 本文档 WIKI.zh-CN.md
├── .github/ISSUE_TEMPLATE/question-fix.yml
└── math-coach/           新版教辅（自成体系）
    ├── AGENTS.md             Agent 工作规则
    ├── DELIVERY_MAP.json     交付文档实际位置
    ├── README.md             「现在有什么」+ 诚实分级
    ├── content/              权威文本数据
    ├── tools/                构建与闸门脚本
    ├── runtime/web/          产品静态前端（含 data/ 数据切片）
    ├── design/               ux-redesign/（原型与设计包）、ux-v2/（第二轮工程文档）
    ├── docs/                 STATE.md、delivery/、plan/、review/、各类规格
    └── assets/vendor/        KaTeX、cytoscape、dagre（MIT）
```

`out/`、`math-coach/build/`、`math-coach/private/` 不入库（`.gitignore`）。

### 2.2 根入口 `index.html`

`index.html` 是一个很薄的切换器，用 `<iframe>` 承载两代产品，并处理知识点深链：

```mermaid
graph TD
    A["打开 / "] --> B{"location.hash"}
    B -->|"以知识点前缀开头，如 #cnm_221"| C["跳转 explore/ 对应学科"]
    B -->|"#old"| D["iframe 加载 classic.html"]
    B -->|"空 或 #new"| E["iframe 加载 math-coach/design/ux-redesign/prototype/#/map"]
```

`show(which)` 的实现：`which !== "old"` 时加载 `math-coach/design/ux-redesign/prototype/#/map`，否则加载 `classic.html`。知识点前缀路由表 `topicRoutes`：

| 前缀 | 学科 | 跳转目标 |
| --- | --- | --- |
| `cnm_` | 数学 | `explore/#` |
| `cne_` | 英语 | `explore/?subject=english#` |
| `cnp_` | 物理 | `explore/?subject=physics#` |
| `cnc_` | 语文 | `explore/?subject=chinese#` |
| `cns_` | 科学 | `explore/?subject=science#` |
| `cnd_` | 道德与法治 | `explore/?subject=morality#` |
| `cnh_` | 历史 | `explore/?subject=history#` |
| `cng_` | 地理 | `explore/?subject=geography#` |
| `cnb_` | 生物 | `explore/?subject=biology#` |
| `cnk_` | 化学 | `explore/?subject=chemistry#` |

`classic.html` 的 `<head>` 内联脚本做同样的前缀识别，`assets/home.js` 遇到这种哈希会直接让路。

### 2.3 页面入口一览

| 入口 | 地址 |
| --- | --- |
| 新版练习 | `/` 或 `/#new` |
| 新版页面本身 | `/math-coach/design/ux-redesign/prototype/#/map` |
| math-coach 产品运行时 | `/math-coach/runtime/web/` |
| 经典站点 | `/#old` 或 `/classic.html` |
| 经典学科页 | `classic.html?subject=` + `chinese`、`science`、`morality`、`history`、`geography`、`biology`、`chemistry`、`english`、`physics`（缺省为数学） |
| 知识图谱 | `/explore/` |
| 自适应诊断 | `/diagnose/`（演示：`/diagnose/?target=cnm_221&demo=1`） |
| 学习档案 | `/children/`、`/children/history.html` |

---

## 3. 本地开发与部署

### 3.1 必须走 HTTP

页面通过 `fetch()` 读 `data/*.json`；`file://` 下浏览器会按跨域拒绝 `fetch` 与 ES module，因此必须起静态服务。（math-coach 的数据切片刻意做成普通脚本 `window.MC.put(...)`，就是为了绕开这一限制，见 [7.3](#73-web-运行时与-datasec-数据负载)。）

```bash
# 经典站点 + diagnose + explore（仓库根）
python -m http.server 8000          # Windows 可用 dev/start-server.bat（默认 8000，可传端口）

# math-coach 前端
cd math-coach && python -m http.server 8080
# 浏览器打开 http://127.0.0.1:8080/runtime/web/
```

### 3.2 一条命令的闸门

```bash
./dev/check.sh          # 经典：node tests/test_engine.js + scripts/validate.py + scripts/verify_questions.py
./dev/check.sh quick    # 跳过较慢的 verify 核验

cd math-coach
bash tools/check_all.sh          # math-coach 全部数据闸门（约 1 分钟）
bash tools/check_all.sh --web    # 再加界面闸门（需要本机 Chrome）
```

`dev/check.sh` 三步：

1. 引擎测试 `node tests/test_engine.js`（日志写 `/tmp/bmp_test.log`）；
2. 结构与数据校验 `python scripts/validate.py`；
3. 题目 verify 自动核验 `python scripts/verify_questions.py --report out/verify-report.json`（`quick` 时跳过）。

规则：**任何 `data/*.json` 改动在提交前都必须通过 `dev/check.sh`。**

math-coach 改了 `content/` 后要重建数据切片再刷新页面，完整重建顺序见 [7.4](#74-构建与-qa-工具)。运行环境：Python 3.11+、Node（`math-coach/docs/STATE.md` 写明 Node 24），不需要 `npm install`。

### 3.3 Git 约定（来自 `dev/README.md`）

- 全仓 LF 换行（`.gitattributes`）；Windows 上**不要**开 `core.autocrlf`，否则会产生整文件的假 diff。
- 一个逻辑改动一次提交，提交信息写清「改了什么数据 / 为什么」（历史提交信息为中文）。
- `data/questions.json` 只做文本级定点插入，保持 2 空格缩进，不要整库重新序列化。
- 页面新增外链会破坏离线能力，体检会检查「无外网请求」。
- 远端：`origin` = GitHub（发布目标）；本机另有 `upstream`（原上游项目镜像）和 `taxonomy`（cn-math-taxonomy 内容源）。`dev/push-github.sh` 把 main 推到 GitHub。

### 3.4 部署

- GitHub Pages 直接发布仓库根（有 `.nojekyll`），无构建步骤。
- 因此 math-coach 生成的 `runtime/web/data/` 也提交进本仓（虽然 `math-coach/.gitignore` 列出了该目录，本仓仍跟踪其中 453 个文件；`papers/index.js` 在根 `.gitignore` 注释中注明是 force-add 入库）。
- PWA：`manifest.webmanifest` + `sw.js` + `assets/icons/`。`sw.js` 的缓存名为 `'bmp-pwa-' + VERSION`（当前 `VERSION = 'v14'`），激活时删除其他 `bmp-pwa-*` 旧缓存；改了 SHELL / DATA 列表或数据结构时要把 `VERSION` 加一。`assets/pwa.js` 负责注册 Service Worker 与「添加到桌面」提示（`cnmPwa.dismissed.v1`、`cnmPwa.installed.v1`）。

---

## 4. 诊断引擎子系统

### 4.1 DiagEngine 核心算法

`diagnose/engine.js` 是经典站点的核心：**纯函数、无 DOM、无依赖**的 UMD 模块——浏览器中暴露为 `window.DiagEngine`，Node 中直接 `require()`（`tests/test_engine.js` 就是这样用的）。

#### API（文件头注释）

```
buildGraph(topics, deps, questions?) -> graph
createSession(graph, targets, {limit, seed, avoid}) -> session
nextQuestion(graph, session) -> topicId | null
nextItem(graph, session) -> {topicId, question, attempt} | null
applyAnswer(graph, session, id, 'correct'|'wrong'|'skip', {text, prompt, pin, qid}) -> 新 session（不修改入参）
summarize(graph, session) -> 结果（根因、学习路径、掌握/不稳/薄弱/未测）
gradeTargets(graph, '一年级'|'七上'|'高一'|'选必二', subject?) -> {ids, volumes, label} | null
createSession(graph, ids, {mode:'screen', confirm}) -> 筛查会话
chapterSummary(graph, session) -> 按章汇总（薄弱章节在前）
layout(graph, session, summary) -> 路径图的分层布局
judgeQuestion(question, userText) -> {verdict:'correct'|'wrong'|'manual', reason}
judgeAnswer(user, reference) -> 同上（只按参考答案文本判，旧接口）
```

模块还导出：`DEFAULT_LIMIT`、`SCREEN_LIMIT`、`DEFAULT_CONFIRM`、`CONFIRM_CHOICES`、`clampConfirm`、`normalizeConfirm`、`needConfirm`、`subjectOf`、`questionById`、`pickQuestion`、`isUnconfirmed`、`mulberry32`、`ancestors`、`topoSort`、`subgraph`、`isTestable`、`replay`、`statusOf`、`parseChapter`、`gradeRank` 等。

#### 关键常量

| 常量 | 值 | 含义 |
| --- | --- | --- |
| `DEFAULT_LIMIT` | `16` | 目标模式默认题量上限 |
| `SCREEN_LIMIT` | `40` | 筛查模式默认题量上限 |
| `DEFAULT_CONFIRM` | `3` | 判定掌握所需连续答对题数 |
| `CONFIRM_CHOICES` | `[2, 3, 5]` | UI 可选的确认题数（引擎内部允许 1–10，供测试） |
| `DIFF_RANK` | `{ basic: 0, standard: 1, challenge: 2, advanced: 2 }` | 难度序；旧名 `advanced` 等同 `challenge` |

#### 图构建 `buildGraph`

```mermaid
graph TD
    subgraph "数据源"
        T["data/topics.json"]
        D["data/dependencies.json"]
        Q["data/questions.json"]
    end
    subgraph "图构建：diagnose/engine.js"
        BG["buildGraph(topics, deps, questions)"]
        ID["建立 byId 与 index 索引"]
        PR["建立 prereqs 与 dependents 邻接表"]
        SORT["先修排序：hard 在前，同强度按 topics 顺序"]
        BANK["建立题库 bank，按 _qN 排序；无题时回退 diagnostic_question"]
    end
    T --> BG
    D --> BG
    Q --> BG
    BG --> ID
    BG --> PR
    PR --> SORT
    BG --> BANK
    ID --> OUT["运行时图对象 {topics, byId, index, prereqs, dependents, bank, hasBank}"]
    SORT --> OUT
    BANK --> OUT
```

要点：丢弃端点不存在的边并去重；`hard` 先修优先于 `soft`；同强度按 `topics` 文件中的顺序；题目按 `_q<N>` 题号排序；某知识点在题库中无题时，回退到它自带的 `diagnostic_question`；`hasBank` 表示是否加载了题库文件；`_anc` 缓存祖先集合。

#### 图算法

- `ancestorSet` / `ancestors`：递归求严格祖先（所有可达先修），同时检测环。
- `hardAncestorSet`：只沿 `hard` 边求祖先。
- `topoSort`：确定性拓扑排序（先修在前），子图有环时报错。
- `subgraph`：目标及其祖先构成的先修子图，作为会话的出题范围。
- `isTestable`：节点存在、非 `external`、且有可出的题。

#### 会话与状态转移

会话是可 JSON 序列化的普通对象：`targets`、`limit`、`confirm`、`order`（子图拓扑序）、`status`、`stack`、`answers`、`attempts`、`mode`（`'target'` / `'screen'`）、`scope`、`seed`、`avoid`。`applyAnswer` 返回**新**会话而不修改入参，因此整个诊断确定、可重放（`replay(graph, targets, answers, opts)` 用答题记录重建会话）。随机性来自 `seed` + `mulberry32` 伪随机，`avoid` 用于避开最近做过的题号。

```mermaid
graph TD
    S["选知识点：栈顶目标 / 待回溯先修"] --> Q1["出题：首题优先 standard"]
    Q1 -->|"答对"| C["连续答对计数 +1，必要时升到 challenge"]
    C -->|"未满 confirm 题"| Q1
    C -->|"满 confirm 题"| M["mastered 掌握，并推断祖先掌握"]
    Q1 -->|"答错 / 不会"| B["再出一道更基础的确认题（优先 basic）"]
    B -->|"确认题对"| SH["shaky 不稳，不向先修回溯"]
    B -->|"确认题也错"| W["weak 薄弱"]
    W --> BT["沿先修回溯：hard 先于 soft，压入待测栈"]
    BT --> S
    M --> S
    SH --> S
```

- 每个知识点需**连续答对 `confirm` 题**（默认 3，可选 2/3/5；题库更少时以题库为准）才判掌握；掌握会向上推断祖先也掌握。
- 选题：第一题优先 `standard`（提高）；连续答对再出 `challenge`（拓展）确认掌握；答错先补 `basic`。
- 两种模式：
  - **目标模式**（默认）：范围 = 目标 + 全部祖先，题量上限 `DEFAULT_LIMIT`。
  - **筛查模式** `mode: 'screen'`：范围 = 目标本身，回溯不出范围，题量上限 `SCREEN_LIMIT`；用于整册 / 整年级筛查。
- `gradeTargets(graph, label, subject?)` 把 `一年级`、`七上`、`高一`、`选必二` 这类年级 / 册标签映射为知识点集合。默认 `subject` 为 `math`（不把英语卷进数学整册）；`'english'` 只取英语（含九全），`'physics'` 只取物理（八上、八下、九全），`'all'` 不限学科。

#### 汇总

- `summarize(graph, session)` 返回 `mode`、`targets`、`asked`、`limit`、`finished`、`limitReached`，以及 `mastered` / `shaky` / `weak` / `unconfirmed` / `untested` 分组、`roots`（根因：最深的薄弱先修）和 `path`（按年级与拓扑序排列的学习路径）。
- `chapterSummary` 按章汇总，薄弱章节在前。
- `layout` 为结果页的路径图计算分层布局。

### 4.2 答案判定与归一化

自动判定**刻意保守**：能可靠判定才给 `correct` / `wrong`，否则返回 `manual`。

#### `normalizeText`

Unicode NFKC（全角转半角）后统一：上标、度数符号、负号、顿号 / 句号 / 引号等标点、乘除号、不等号、空白与大小写、「答案：」之类前缀、千分位逗号。`scripts/engine_norm.py` 是同一思路的 Python 版本，供离线核验工具使用，使 Python 与 JS 的归一化一致。

#### 数值解析

`parseAnswer` / `parseNumeric` 把答案拆成若干部分，用 `BigInt` 有理数精确表示：整数、小数、分数、带分数、百分数、括号、坐标元组都能比较（所以 `1/2`、`0.5`、`½` 等价）。单位通过 `UNIT_ALIASES` 归一（如 `米`→`m`、`厘米`→`cm`、`千克`/`公斤`→`kg`、`分钟`→`min`、`平方米`→`m^2` 等）。`compareParsed` 给出 `equal` / `different` / 不确定三种关系。

#### `judgeQuestion` 按题型分派

| `type` | 判定方式 |
| --- | --- |
| `choice` | `judgeChoice`：接受选项字母（`A`、`(A)`、`A.` 等写法）或与选项文字归一后相同的文本 |
| `numeric` | `judgeNumeric`：数值等价；支持 `accept` 备选答案、`unordered` 无序多值；`percent: true` 时先去掉百分号 |
| `short` | `judgeShort`：与 `answer` / `accept` 归一后完全相同 → `correct`；按 `judgeAnswer` 可证等价 → `correct`；否则 `manual`（文字 / 代数式写法太多，让用户对照参考答案自评） |
| `self` | 永远 `{ verdict: 'manual', reason: 'self' }` |
| 其他（旧数据） | 回退到 `judgeAnswer(user, q.answer)` |

`judgeAnswer` 的 `reason`：`empty`（空答，`manual`）、`identical`（归一后相同）、`no-reference`（参考答案无法解析，`manual`）、`equivalent`（数值等价）、`numeric-mismatch`（数值不同，`wrong`）、`unsure`（`manual`）。

`short` 永远不会被判 `wrong`；`verify` 字段**不参与**前端判题，只被 `scripts/verify_questions.py` 离线求值。

### 4.3 diagnose/ UI

`diagnose/index.html` 的脚本加载顺序：

```
assets/vendor/cytoscape.min.js → dagre.min.js → cytoscape-dagre.js
→ engine.js → assets/stem-compat.js → assets/children.js → assets/blindspots.js
→ assets/vendor/qrcode.js → share.js → app.js → assets/pwa.js
```

`diagnose/app.js`（IIFE + 严格模式）只负责数据加载、渲染与本地存储，核心逻辑全部调用 `window.DiagEngine`：

- **学科识别**：`detectSubject()` 根据 URL 参数确定学科，每个学科一个会话存储键：`cnmDiagnose.session.v2`（数学）、`cneDiagnose.session.v2`（英语）、`cnpDiagnose.session.v2`（物理）、`cncDiagnose.session.v2`（语文）、`cnsDiagnose.session.v1`（科学）、`cndDiagnose.session.v1`（道德与法治）、`cnhDiagnose.session.v1`（历史）、`cngDiagnose.session.v1`（地理）、`cnbDiagnose.session.v1`（生物）、`cnkDiagnose.session.v1`（化学）。设置存 `cnmDiagnose.settings.v2`，做过的题号存 `cnmDiagnose.seen.v1`（作为 `avoid`）。
- **题量范围**：目标模式 `LIMIT_MIN = 8` 至 `LIMIT_MAX = 30`；筛查模式 `SCREEN_MIN = 20` 至 `SCREEN_MAX = 60`。
- **视图**：`render()` 分派到 `renderStart`（选目标 / 年级册 / 题量 / 确认题数）、`renderQuestion`（题卡、作答、判定反馈、`manual` 时自评）、`renderResult`（根因链、学习路径图、按章汇总）。路径节点超过 `PATH_FOLD_AT = 40` 时折叠。
- **DOM 辅助**：`h()` 创建元素，`append()` 递归插入节点或文本；`figureEl()` 只接受安全的内联 SVG，拒绝脚本、`foreignObject`、图片与外部 URL。
- **导出**：`exportJson()` 下载 `diagnosis-YYYY-MM-DD.json`；结束时通过 `CnmChildren.saveRecord` 把结果写入当前孩子档案。

### 4.4 学生档案与分享

#### 孩子档案 `assets/children.js`（`window.CnmChildren`）

诊断页和档案页共用，全部存本机 `localStorage`，不上传、不需要账号：

| 项 | 值 |
| --- | --- |
| 档案键 | `cnmChildren.v1`（孩子列表与当前孩子） |
| 记录键 | `cnmChildren.records.v1`（每个孩子的诊断记录） |
| 上限 | `MAX_CHILDREN = 8`、`MAX_RECORDS = 40`（导入的更长历史会保留）、`MAX_BACKUP_BYTES = 10 MB` |
| 年级 | 一年级 … 九年级、高一、高二、高三 |
| 教材 | 人教版、北师大版、苏教版、沪教版、外研版、译林版、其他 |

`children/page.js`：添加、编辑、删除孩子，切换当前孩子，备份导出 / 导入。`children/history.js`：盲区与历史页，按学科筛选，汇总 `weak` / `shaky` 知识点并按章一键再测，列出诊断记录；必要时回退到 `window.CnmBlind.list()`。

#### 盲区汇总 `assets/blindspots.js`（`window.CnmBlind`）

把本机各学科诊断会话（读上面那组 `*Diagnose.session.*` 键）里的薄弱 / 不稳按知识点聚合，存 `cnmBlind.local.v1`（`MAX_TOPICS = 200`），供首页、诊断页、档案页一键再测。

#### 题干兼容 `assets/stem-compat.js`（`window.StemCompat`）

同一题号题干被改写后，没有题干快照的旧作答不能算到新题上；目前只处理 `cnc_p124_q3` / `q4`。

#### 分享图 `diagnose/share.js`（`window.ShareCard`）

```mermaid
graph LR
    R["诊断结果 summary"] --> M["分享模型：站点、范围、学科、日期、统计、薄弱点、根因"]
    M --> D["ShareCard.draw(canvas, model)"]
    D --> C["1080 × 1920 竖版 canvas"]
    Q["本地 qrcode-generator"] --> D
    C --> P["下载 知识图谱诊断分享.png"]
```

- 画布 `W = 1080`、`H = 1920`，系统中文字体栈。
- 内容：站点名、诊断范围、学科、日期，`mastered` / `shaky` / `weak` / `untested` 统计卡，薄弱知识点与根因列表。
- 二维码用本地 `assets/vendor/qrcode.js` 绘制，指向 `SHARE_URL = 'https://gordonwhu1982.github.io/beijing-math-practice/'`。
- 导出对象：`{ draw, url, width, height }`。

### 4.5 引擎测试

`tests/` 下是无框架的 Node 测试（只用 `assert`）：

| 测试 | 覆盖 |
| --- | --- |
| `test_engine.js` | 诊断引擎：手造小图（含外部节点、hard/soft 边）上的建图、会话、回溯、判题、汇总 |
| `test_question_ids.js` | 题目 ID `<topicId>_q<N>` 契约与纠错模板 |
| `test_blindspots.js` | 本机盲区汇总（不访问真实浏览器存储） |
| `test_children.js` | 档案备份恢复 |
| `test_children_browser.js` | 备份恢复浏览器测试（需 Node 22+ 与 Chrome/Chromium，可用 `CHROME` 指定） |
| `test_home.js` | 首页题库异步加载（假 DOM + 可控 fetch） |
| `test_jmor_frontend.js` | 道德与法治初中入口 |
| `test_stem_compat.js` | `cnc_p124_q3/q4` 题干改写后的历史兼容 |
| `test_report_link.js` | 纠错报告链接 |

`tests/fixtures/` 存测试数据。另外：

- `scripts/demo_grade.js` 用真实 `data/*.json` 跑一遍整年级筛查并打印按章汇总（引擎冒烟）。
- `dev/check.sh` 在每次数据改动后运行 `test_engine.js`。

---

## 5. 数据集与知识图谱

经典站点把整张知识图谱和题库存成浏览器运行时直接 `fetch` 的普通 JSON：没有数据库，也没有构建步骤，JSON 本身就是产品。

| 文件 | 大小 | 作用 |
| --- | --- | --- |
| `data/topics.json` | 约 3.1 MB | 全部学科的知识点（实测 3421 个） |
| `data/dependencies.json` | 约 1.0 MB | 先修边（实测 4913 条） |
| `data/questions.json` | 约 7.5 MB | 题库（实测 13831 道） |
| `data/cn-curriculum-standards.json` | 约 0.4 MB | 课标条目，用于溯源 |
| `data/id-aliases.json` | 很小 | 旧 ID → 现行知识点的别名表 |
| `data/mappings/` | 目录 | 教材版本映射：`sujiao_math.json`、`hujiao_math.json`、`sd54_math.json`、`yilin_english.json` 等 |

```mermaid
graph TD
    subgraph "自然语言空间"
        NL_TP["教育部课程标准条目"]
        NL_KP["知识点描述与教学目标"]
        NL_QB["练习题与考卷"]
    end
    subgraph "代码实体空间"
        JSON_STD["data/cn-curriculum-standards.json"]
        JSON_TOP["data/topics.json 与 data/dependencies.json"]
        JSON_Q["data/questions.json"]
        ENG["diagnose/engine.js (buildGraph)"]
        VAL["scripts/validate.py"]
    end
    NL_TP -->|"结构化转录"| JSON_STD
    NL_KP -->|"知识点节点与先修边"| JSON_TOP
    NL_QB -->|"题库 schema"| JSON_Q
    JSON_STD --> VAL
    JSON_TOP --> ENG
    JSON_Q --> ENG
    VAL -->|"质量闸门"| JSON_TOP
    VAL -->|"质量闸门"| JSON_Q
```

### 5.1 topics 与依赖

#### 知识点 ID

ID = 学科前缀 + 学段字母（可选）+ 至少 3 位数字，由 `scripts/validate.py` 中的正则校验：

```
^(?:cnm_(?:p|h)?|cne_[pjh]|cnp_h?|cnc_[pj]|cns_p|cnd_[pj]|cnh_j|cng_j|cnb_j|cnk_j)\d{3,}$
```

学段字母：`p` 小学、`j` 初中、`h` 高中；数学初中不带字母（如 `cnm_221`）。实测各学科知识点数：

| 前缀 | 学科 | 数量 |
| --- | --- | --- |
| `cnm_` | 数学 | 870 |
| `cne_` | 英语 | 791 |
| `cnc_` | 语文 | 683 |
| `cnp_` | 物理 | 269 |
| `cns_` | 科学 | 260 |
| `cnd_` | 道德与法治 | 244 |
| `cnh_` | 历史 | 134 |
| `cnb_` | 生物 | 66 |
| `cng_` | 地理 | 59 |
| `cnk_` | 化学 | 45 |

#### 知识点字段（`topics.json` 每条记录）

| 字段 | 含义 |
| --- | --- |
| `id` | 规范 ID，如 `cnm_p001` |
| `name` | 知识点名称 |
| `domain` | 学科领域，如数学的 `数与代数`、`图形与几何`、`统计与概率`、`综合与实践` |
| `grade` / `semester` | 年级（数字）与学期（`上` / `下` / `全`） |
| `chapter` | 教材章节字符串 |
| `type` | 认知类型：`conceptual`、`procedural`、`reasoning`、`application`、`modeling` |
| `description` | 描述 |
| `mastery_criteria` | 掌握判据（字符串数组） |
| `diagnostic_question` | 回退诊断题 `{question, answer}`，题库无题时使用 |
| `standards` | 课标映射数组 `{id, confidence}`，`confidence` 为 `exact` 或 `inferred` |
| `external` | 为 `true` 时是外部锚点，只作结构参考，不出题 |
| `root_reason` | 没有先修时的说明 |

示例：

```json
{"id": "cnm_p001", "name": "1到5各数的认识", "domain": "数与代数", "grade": 1, "semester": "上",
 "type": "conceptual", "mastery_criteria": ["能按顺序数出 1 到 5", "能说出一个数的前一个和后一个"],
 "diagnostic_question": {"question": "3 的后面一个数是几？", "answer": "4"},
 "external": false, "standards": [{"id": "cms-2022:1.NA.01", "confidence": "exact"}]}
```

#### 先修边（`dependencies.json`）

| 字段 | 含义 |
| --- | --- |
| `topicId` | 后续（依赖方）知识点 |
| `prerequisiteId` | 必须先学的知识点 |
| `strength` | `hard`（必须先掌握；诊断失败时沿它回溯）或 `soft`（有帮助） |
| `reason` | 教学理由 |

```json
{"topicId": "cnm_p002", "prerequisiteId": "cnm_p001", "strength": "hard",
 "reason": "学习「5以内数的大小」需要先掌握「1到5各数的认识」。"}
```

#### ID 别名

`data/id-aliases.json` 记录被删除节点的去向。例如 18 个 `cnm_ext_*` 外部节点已从 `topics.json` 删除；诊断或浏览遇到旧 ID（如 `?target=cnm_ext_002`）时，按 `targets` 跳到对应的小学正式知识点。

### 5.2 题库 schema

`scripts/validate.py` 是**入库闸门**，违反即输出 `VALIDATION FAILED` 并以退出码 1 结束：

- `id` 必须匹配 `Q_ID_RE`，即 `<topicId>_q<N>`（`N` 从 1 开始），且对应知识点存在。
- 字段只能取 `Q_FIELDS` 白名单：

  ```
  id, topicId, difficulty, type, prompt, answer, choices, accept,
  explanation, verify, figure, unordered, percent, fixed_from_source, hideChoiceText
  ```

  新增字段要同步修改 `validate.py` 中的白名单。
- `difficulty` 只有三档 `basic / standard / challenge`，旧名 `advanced` 仍接受并视为 `challenge`。
- 每个可出题知识点题数下限：代码中 `MIN_QUESTIONS_PER_TOPIC = 3`（README 写的「约 4 题/点」是实际分布，不是闸门值）。
- `external: true` 的知识点不出题。

| 字段 | 含义 |
| --- | --- |
| `id` / `topicId` | 题号与所属知识点 |
| `difficulty` | 难度档 |
| `type` | `choice` / `numeric` / `short` / `self`（判法见 [4.2](#42-答案判定与归一化)） |
| `prompt` | 题干 |
| `choices` | 选项数组 `{key, text}`（`choice` 必填） |
| `answer` / `accept` | 参考答案 / 可接受的等价写法 |
| `explanation` | 解析 |
| `verify` | Python 表达式，仅供 `verify_questions.py` 离线核验答案 |
| `figure` | 内联 SVG（由 `check_figures.py` 检查：能解析、不引外网、图形选项不把名称画进图里） |
| `unordered` / `percent` | 多值无序 / 百分数答案 |
| `fixed_from_source`、`hideChoiceText` | 来源修订标记、隐藏选项文字（图形选项） |

实测分布：`choice` 10953、`numeric` 2849、`short` 23、`self` 6；`basic` 6803、`standard` 5362、`challenge` 1311、`advanced` 355。

```json
{"id": "cnm_p001_q1", "topicId": "cnm_p001", "difficulty": "basic", "type": "numeric",
 "prompt": "3 的后面一个数是几？", "answer": "4", "explanation": "从 1 往后数，3 的后面是 4。", "verify": "3+1"}
```

编辑规则：

1. 改完 `data/*.json` 必跑 `./dev/check.sh`。
2. `questions.json` 只做文本级定点插入，保持原有 2 空格缩进，不要整库重新序列化。
3. `scripts/add_figures.py` 会用 `json.dump(indent=2)` 整份重写 `questions.json`，在 Windows 上还会把行尾变成 CRLF；用完先 `git diff --stat` 确认，必要时 `git checkout -- data/questions.json`。

### 5.3 课标对齐

- `data/cn-curriculum-standards.json` 顶层含 `source`、`items`（数学）以及 `english`、`physics`、`physics_senior`、`chinese`、`science`、`morality` 等分学科条目。每条有 `id`（如 `cms-2022:1.NA.01`）、`domain`、`section`、`clause`、`text`、`page_or_ref`、`verbatim`、`text_status`。
- 该文件导入自上游项目的公开转录（math-coach 把同一来源导入为 `content/curriculum/standards.jsonl`），标注 `review_status=stub`：可用于溯源（「这条知识点有哪条课标支撑」），不是教育部原文的权威副本。
- `validate.py` 的课标规则：文件存在时，`topic.standards[].id` 必须出现在条目中，`confidence` 只能是 `exact` / `inferred`；正式知识点 `standards` 为空只打印 WARNING（最多列 30 个），设置环境变量 `STRICT_STANDARDS=1` 时视为错误。
- `scripts/moe2025_check.py` 对照 2025 修订版课标全文出「条款数 / 相似度 / 漏收」报告，只读。

---

## 6. explore/ 图谱浏览器

`explore/index.html` + `explore/app.js` + `assets/explore.css`，用 **Cytoscape.js + dagre**（`assets/vendor/` 下的 `cytoscape.min.js`、`dagre.min.js`、`cytoscape-dagre.js`，MIT）渲染知识点先修图。它与诊断的线性会话互补，用于「看整体先修结构」。

### 6.1 页面结构

- `aside#side`：搜索框、学段（`p` 小学 / `j` 初中 / `h` 高中）、年级、领域筛选和知识点树列表。
- `section.graph-pane`：图画布、上溯深度切换、缩放与图例。
- `div.detail`：知识点详情（年级、领域、认知类型 `TYPE_ZH`、掌握判据、课标映射、示例题）。

### 6.2 状态与数据

`explore/app.js`（IIFE + 严格模式）维护 `topics`、`deps`、`aliases`、`byId`、`indexOf`、`pre`（先修表）、`post`（后续表）、`stdById`（课标）、`selected`，以及筛选状态 `stage`、`grade`、`domain`、`query` 和上溯深度 `upDepth`（`1` / `2` / `3` / `'all'`，默认 2，记住用户上次选择）。各学科有自己的领域顺序（`DOMAIN_ORDER`、`SCI_DOMAIN_ORDER`、`HIS_DOMAIN_ORDER`、`ZH_DOMAIN_ORDER` 等）。`readSubject()` 读取 `?subject=`；`readHash()` 读取 `#<topicId>` 深链（支持别名）。

### 6.3 渲染流程

```mermaid
graph TD
    A["加载 data/topics.json、dependencies.json、id-aliases.json、课标"] --> B["建立 byId / pre / post 索引"]
    B --> C["renderList()：按学段、年级、领域、搜索词过滤知识点树"]
    C --> D["select(id)：点击列表或读取 #哈希"]
    D --> E["renderDetail()：详情面板"]
    D --> F["renderGraph()：按 upDepth 上溯先修，向下取直接后续"]
    F --> G{"upDepth 为 all 且节点数超过 FOLD_AT？"}
    G -->|"是"| H["折叠祖先，提供展开按钮"]
    G -->|"否"| I["完整子图"]
    H --> J["cytoscape + dagre 布局（rankDir: TB）"]
    I --> J
```

- 硬先修用实线，软先修用虚线；选中节点高亮。
- dagre 库未加载时降级提示（`dagreReady` 检查 `window.cytoscape`、`window.dagre`、`window.cytoscapeDagre`）。
- 选中知识点会写回 `location.hash`，链接可分享。

---

## 7. math-coach 子系统

`math-coach/` 是现在的主力产品：给作者孩子用的初中数学教辅（北京版，主线是八年级上册 2024 版教材第 12 章三角形），图谱框架覆盖初中六册。纯静态站点：**Git 跟踪的文本是权威数据**，其余一切都是派生。

> 必读入口：`math-coach/README.md`（现在有什么 + 诚实分级）、`math-coach/docs/STATE.md`（现状、怎么跑、闸门覆盖；凡是数字冲突以它为准）、`math-coach/AGENTS.md` + `docs/delivery/`（多 Agent 交付治理）。
> 注意：`STATE.md` 等文档写于作者本机私有仓（路径如 `D:\个人\知识图谱\math-coach`，`tools/build_web.py` 默认 `MC_REPO` 也指向该路径），本仓中的 `math-coach/` 是它的公开镜像。

### 7.0 三层架构与规模

```mermaid
graph TD
    subgraph "权威内容层"
        CS["content/**/*.json, *.jsonl"]
    end
    subgraph "确定性构建流水线"
        EB["tools/edges_build.py 关系边派生"]
        RC["tools/relations_check.py 关系表闸门"]
        FG["tools/framework_gen.py 框架派生"]
        BW["tools/build_web.py 前端切片"]
    end
    subgraph "运行层"
        JS["runtime/web/data/*.js 数据切片"]
        UI["runtime/web/index.html 与 design/ux-redesign/prototype/index.html"]
    end
    CS --> EB --> RC --> FG --> BW --> JS --> UI
```

三层职责不能混：

1. **权威层**：`content/**/*.json`、`*.jsonl`，人可读、可 diff、可评审。
2. **构建层**：`build/**`（gitignore），全部可重跑。
3. **运行层**：`runtime/web/data/` 静态切片，按册按节切，前端按需用 `<script>` 注入。

规模（`STATE.md` 实测 2026-10-29；括号内为本仓撰写时实测）：

| 项 | 数量 |
| --- | --- |
| 册 / 章 / 节 | 6 / 26 / 144 |
| 知识点 | 687（`*.detail.jsonl` 共 715 行） |
| 方法 | 674（技能文件共 700 条：`core` 588 / `extend` 73 / `olympiad` 39） |
| 思想 | 16（`TH-01..06` 上位思想 + `TH-07..16` 方法族） |
| 核心素养 | 6（`CP-01` 数学抽象 … `CP-06` 数据分析） |
| 关系边 | 6924（`edges.jsonl` 共 7335 条） |
| 题 | 2708，全部在 801 册：第 10 章 482 / 11 章 614 / 12 章 1242 / 13 章 370 |
| 可自动判的题 | 427（约 16%），其余落 `manual` |
| 题→知识点映射 | 2576（95.1%） |
| 课标条目 | 314 |
| 评分点 | 3179（`rubric/801/`） |
| 试卷 | 50 套（`content/papers/`，期末 `f*` 25 套、期中 `m*` 25 套） |

### 7.1 UX 原型

`math-coach/design/` 分两代：

```mermaid
graph TD
    UX["design/ UX 设计程序"] --> RD["ux-redesign/ 设计包与可操作原型"]
    UX --> V2["ux-v2/ 第二轮优化工程文档"]
    RD --> P1["prototype/index.html"]
    RD --> P2["prototype/app.js 单文件控制器"]
    RD --> P3["prototype/js/state.js 全局状态"]
    RD --> P4["prototype/js/core.js 纯文本与公式工具"]
    RD --> P5["prototype/app.css 设计令牌与样式"]
    V2 --> C1["00_CHARTER.md … 10_GATE.md"]
```

#### 设计包 `design/ux-redesign/`

`00_DESIGN_OVERVIEW.md` 是执行状态入口（M1 至 M8 都有独立通过结论，见 `22_REVIEW_M1.md`、`23_REVIEW_M2.md`、`23_REVIEW_M3.md`、`18_REVIEW_M4.md`、`24_REVIEW_M5.md`、`24_REVIEW_M6.md`、`24_REVIEW_M7.md`、`22_REVIEW_M8.md`）。按顺序读：

| 要看的事 | 文件 |
| --- | --- |
| 产品是什么、用户是谁、做什么不做什么 | `01_REQUIREMENT_BASELINE.md` |
| 历史资料索引 | `02_RESEARCH_INDEX.md` |
| 功能、页面和已实现能力 | `03_CURRENT_PRODUCT_MAP.md` |
| 现状问题 | `04_CURRENT_UI_AUDIT.md`（截图在 `screenshots/`） |
| 竞品依据 | `05_COMPETITOR_SOURCE_NOTE.md` |
| 信息架构 | `06_INFORMATION_ARCHITECTURE.md` |
| 交互（进入、操作、反馈、取消、结束、状态） | `07_INTERACTION.md` |
| 视觉令牌与版面（画布 iPad Air 11 英寸 2360×1640） | `08_DESIGN_SYSTEM.md` |
| 评审轮次 | `09_REVIEW_ROUND1.md` 至 `15_REVIEW_ROUND7.md`，以及 `18_`–`24_REVIEW_M*.md` |
| 对照缺口 | `16_ACCEPTANCE_GAPS.md`、`16_FLOW_GAPS.md`、`16_JOURNEY_GAPS.md` |

#### 原型 `design/ux-redesign/prototype/`

根 `index.html` 默认就加载这个原型。加载顺序：

1. 内联脚本初始化 `window.MC` 命名空间、`window.MC.put` 与 `window.MC.core.esc`；
2. `../../../runtime/web/js/fig.js`、`../../../runtime/web/data/figures.js`、`graph.js`、`catalog.js`；
3. `../../../assets/vendor/katex/katex.min.js`；
4. `js/state.js`、`js/core.js`；
5. `app.js`。

- `js/state.js`：唯一的可变状态容器，顶层 `const state`，与 `app.js` 共享全局词法作用域，所以必须先加载。字段分组：路由与导航（`route`、`nav`、`rail`、`bookOpen`、`bookVol`、`volId`、`chNo`、`secId`）、练习与队列（`queue`、`index`、`ord`、`mode`、`source`、`picked`、`revealed`、`hintOpen`、`blank`、`answers`、`drafts`）、图谱（`mapMode`、`mapPoint`、`mapZoom`、`kpBand` 等）、题库分页筛选（`bankPage`、`bankBand` 等）。
- `js/core.js`：无 DOM、无状态的纯函数，如 `firstSentence`、`formName`（`choice`/`fill`/`proof`/`solution`/`draw`）、`bandLabel` / `bandClass`（`basic`/`standard`/`advanced`/`challenge`/`competition`）、`kpTypeName` / `kpTypeClass`、`plainMath` / `texPlain`、`mathHtml` / `mathBlocks`（调用 `window.katex.renderToString`）。
- `app.js`（约 8300 行）：单文件控制器。`onHash()` 解析路由，`viewsHas()` 列出可绘制的路由：`today`、`ways`、`paper`、`book`、`chapter`、`section`、`kp`、`method`、`q`、`map`、`brief`、`drill`、`practice`、`test`、`result`、`review`、`record`、`evidence`、`notfound`，每个对应一个 `view*()` 函数（如 `viewToday`、`viewBook`、`viewMap`、`viewPractice`、`viewReview`、`viewRecord`）。数据通过 `ensureSlice(key, src)` 按需注入（见 [7.3](#73-web-运行时与-datasec-数据负载)）。
- 草稿持久化：练习状态写入 `localStorage` / `sessionStorage` 的 `mc-proto-drafts`，按 `bucket(source, scope, queue)` 区分；有未提交作答时离开会确认，`beforeunload` / `pagehide` 自动保存。

#### 设计系统 `prototype/app.css`

`:root` 定义设计令牌：主色 `--c-primary: #2F62E6`（按下 `#234CC0`、浅底 `#E8EFFE`、焦点 `--c-focus: #9DB7F5`），背景 `--c-bg: #F7F8FC`、表面 `--c-surface: #FFFFFF`、分隔线 `--c-line: #E3E7EF`，反馈色 `--c-ok: #17805A`、`--c-bad: #C23A24`、`--c-peek: #9A5B00`、`--c-skip`、`--c-weak`；字号 `--fs-hero: 28px` 至 `--fs-small: 14px`（题干 `--fs-question: 16px`、正文 `--fs-body: 15px`）；圆角 `--r-md: 12px`、`--r-lg: 16px`、`--r-pill: 999px`；导航宽 `--nav-w: 168px` / 收起 `--nav-w-rail: 84px`。布局容器 `.stage` → `.app` → `.nav` / `.main` → `.card`；组件有 `.chip`、`.choice`（`.picked`）、`.feedback.ok` / `.feedback.bad`、进度点 `.dot`（`.now` / `.ok` / `.bad` / `.peek`）。`runtime/web/app.css` 与它内容相同。

#### 第二轮工程 `design/ux-v2/`

2026-11-12 起用的界面优化工程目录，以上一阶段原型为冻结基准（tag `ux-baseline-20261112`，`app.js` v215、`app.css` v181，原件只读）。文档：

| 文件 | 内容 |
| --- | --- |
| `00_CHARTER.md` | 为什么开、边界 |
| `01_BASELINE_FREEZE.md` | 基准是什么、怎么跑 |
| `02_REQUIREMENTS.md` | 需求口径 |
| `03_FINDINGS.md` | 已知问题盘点（`FD-*` 编号：假宣称、死胡同、工程债、闸门发现） |
| `04_ROADMAP.md` | 分轮 R1–R5：先验证再迁内容、先打工程地基再接数据 |
| `05_TASK_DAG.md` | 任务、依赖、可改路径 |
| `06_ACCEPTANCE.md` | 验收：视口 P1 1180×820 / P2 1024×768 / P3 1366×1024；数据状态 D0–D4；机器判据 A1–A12 |
| `07_TEAM.md` | 谁在做 |
| `08_DATA_CONTRACT.md` | 数据片契约（`graph`、`sec:`、`items:`） |
| `09_RECORD_CONTRACT.md` | 记录契约：原型草稿 `mc-proto-drafts` 与产品记录 `mc.records.v1` |
| `10_GATE.md` | 界面闸门（含 N1–N4 反例：故意注入溢出、截断、小字、小热区，验证闸门会报错） |

`README.md` 描述的可改副本 `app/` 和零依赖 QA 工具 `tools/qa/`（`smoke.mjs`、`bust.mjs`、`sync_baseline.mjs`、`cdp.mjs`、`serve.mjs`、`probe-*.mjs`）**不在本公开仓中**，只有文档。

### 7.2 内容模型

`math-coach/content/` 是唯一真相，数据契约是 `content/registry/schema.json`，定义 **17 类实体**：`volume`、`chapter`、`section`、`knowledge_point`、`knowledge_point_detail`、`skill`、`misconception`、`resource`、`asset`、`question`、`rubric_point`、`curriculum_standard`、`edge`、`alias`、`learner_evidence`、`thought`、`competency`，由 `tools/schema_check.py` 校验。

```mermaid
graph TD
    subgraph "自然语言空间"
        TB["北京版初中数学教材 701–902"]
    end
    subgraph "content/ 代码实体空间"
        VOL["framework/volumes/{vol}.json 册章节骨架"]
        KPJ["framework/knowledge_points/{vol}.json 知识点摘要"]
        KPD["framework/knowledge_points/{vol}.detail.jsonl 知识点详情"]
        SK["skills/{vol}/ch*.jsonl 解题方法"]
        QS["questions/{vol}/ch*.jsonl 题目与侧挂文件"]
        TH["thoughts.jsonl 数学思想"]
        ED["relations/edges.jsonl 统一边表"]
    end
    TB -->|"抽取与编写"| VOL
    VOL --> KPJ
    KPJ -->|"详情扩展"| KPD
    KPD -->|"先修映射"| ED
    KPD -->|"方法关联"| SK
    SK -->|"thought_refs"| TH
    KPD -->|"题目打标"| QS
    SK --> ED
    QS --> ED
```

#### 目录

| 路径 | 内容 |
| --- | --- |
| `framework/volumes/701.json` … `902.json` | 六册教材骨架：册 → 章 → 节 |
| `framework/knowledge_points/{vol}.json` | 各节知识点摘要 |
| `framework/knowledge_points/{vol}.detail.jsonl` | 知识点详情，一行一个 |
| `framework/prerequisites.json` | 节级先修（STATE 记 159 条） |
| `framework/kp_prerequisites.json` | 点级先修（每条带 `why`） |
| `framework/skill_prerequisites.json` | 方法级先后草稿 |
| `framework/analogies.json` | 横向对照（生成 `docs/analogies-table.md`） |
| `framework/question_types.json` | 题型目录 |
| `framework/figures.json` | 图示点线标注（等腰三角形、三线合一、将军饮马） |
| `skills/{vol}/ch*.jsonl` | 解题方法 |
| `misconceptions/801/ch*.jsonl` | 错因实例（8 类，带补救建议） |
| `questions/801/ch*.jsonl` | 题目 + 侧挂文件 |
| `rubric/801/ch*.jsonl` | 评分点（每题合计 100） |
| `curriculum/standards.jsonl`、`curriculum/kp_standards.json` | 课标条目、节级课标映射 |
| `thoughts.jsonl` | 16 条数学思想 |
| `registry/competencies.json`、`registry/schema.json` | 核心素养、数据契约 |
| `relations/edges.jsonl` | 统一边表（由 `edges_build.py` 派生，不可手改） |
| `papers/{id}/`、`papers/meta.json` | 试卷页图与元数据 |

#### 知识点

UID 形如 `K{册}-{章}.{节}-{序号}`，如 `K801-12.1-01`（正则 `K\d{3}-\d+\.\d+-\d+`）。`*.detail.jsonl` 字段：

| 字段 | 含义 |
| --- | --- |
| `uid` | 知识点 UID |
| `kp_type` | `concept`、`property`、`theorem`、`method`、`model`、`skill`、`formula` 等 |
| `definition` | 严格的数学表述 |
| `conditions` | 成立条件 |
| `boundaries` | 边界与易错边界 |
| `objectives` | 目标数组（`ability`、`text`） |
| `aliases` | 同义词，供检索 |
| `textbook` | 教材页码，如 `{"page": 2}` |
| `review_status` | 审核状态，目前为 `ai_draft` |

#### 方法（技能）

UID 形如 `SK-{册}-{章}.{节}-{序号}`（正则 `SK-\d{3}-\d+\.\d+-\d+`）。字段：`uid`、`name`、`desc`、`tier`（`core` 教材内 / `extend` 培优 / `olympiad` 竞赛·拓展）、`grade_band`、`thought_refs`、`kp_refs`、`conditions`、`boundaries`（防「万能方法」声明）、`steps`（每步带依据 `basis`）、`failure_signals`、`alternatives`、`review_status`。

#### 思想与素养

`thoughts.jsonl` 每条有 `uid`（`TH-01` …）、`name`、`level`、`parent`、`desc`、`boundaries`、`evidence`、`competencies`。素养关联分两层：**断言层**（来自映射的课标条款，规则 + AI 复核）与**派生层**（方法 → 思想 → 素养两跳）；界面会标明结论来自哪一层（派生层标「按方法推断」）。

#### 关系边

每条边：`uid`、`src`、`dst`、`relation`、`strength`、`confidence`、`evidence`（必填，引用来源文件与原文）、`review`、`ext`。本仓实测 7335 条，按关系类型：

| `relation` | 条数 | `relation` | 条数 |
| --- | --- | --- | --- |
| `prerequisite_of` | 1803 | `misconception_of` | 254 |
| `applies_to` | 1144 | `sequence` | 139 |
| `uses_skill` | 1144 | `supports` | 24 |
| `assessed_by` | 1021 | `contrast_with` | 16 |
| `belongs_to` | 891 | `equivalent_to` | 13 |
| `is_part_of` | 886 | | |

按依据分三档：`inferred` 4190 / `manual` 2120 / `exact` 1025，前端据此定线宽与透明度，悬停显示依据。

#### 题目与侧挂文件

题目（`questions/801/ch*.jsonl`）主要字段：`id`（如 `12.1_bas_01`）、`volume_id`、`chapter_no`、`section_no`、`stem`、`stem_plain`、`form`（`choice` / `fill` / `proof` / `solution` / `draw`）、`answer`、`answer_status`、`band`（`basic` 769 / `standard` 742 / `advanced` 499 / `challenge` 383 / `competition` 315）、`figure`、`license`、`redistributable`、`visibility`、`review_status`、`source`。同名侧挂文件：

| 侧挂 | 内容 |
| --- | --- |
| `ch*.answer.jsonl`、`ch*.textbook.answer.jsonl`、`ch*.review.answer.jsonl` | 教材 / 复习答案 |
| `ch*.spec.jsonl` | 机器可读的答案规格（自动判题依据） |
| `ch*.options.jsonl` | 从题干抽出的选择题选项 |
| `ch*.kp.jsonl` | 题→知识点映射（`kp_tags`、`basis`、`review_status`） |
| `ch*.meta.jsonl` | 每题元数据 |

公式统一用 `$...$` LaTeX 分隔，`$` 内不允许换行（KaTeX 自检会抓）。

### 7.3 Web 运行时与 data/sec/ 数据负载

#### 运行入口与界面同步

`math-coach/runtime/web/index.html` 是产品版入口，加载顺序与原型相同，只是路径前缀不同：

```
内联 window.MC 初始化 → js/fig.js → data/figures.js → data/graph.js → data/catalog.js
→ ../../assets/vendor/katex/katex.min.js → js/state.js → js/core.js → app.js
```

2026-11-19 起，`runtime/web/` 换成了 ux-v2 那一版单文件 `app.js`，与 `design/ux-redesign/prototype/` 同源，由 `tools/sync_ui.py` 保证各入口一致：

```mermaid
graph LR
    SRC["design/ux-v2/app（设计稿活水，本仓未收录）"] -->|"sync_ui.py --write"| PUB["runtime/web/ 产品版"]
    SRC -->|"sync_ui.py --write"| PROT["design/ux-redesign/prototype/ 冻结基准"]
    SRC -->|"sync_ui.py --write --remote"| MIR["beijing-math-practice 公开镜像"]
```

各目标之间只允许两处差异：`DATA_ROOT`（原型读 `../../../runtime/web/data/`，产品版读 `data/`）和 `index.html` 中的路径前缀。两份 `app.css` 完全相同；两份 `app.js` 只差 `DATA_ROOT` 与 `PAPER_ROOT`（卷面页图根路径）两个常量。

`runtime/web/js/` 下的 `data.js`、`router.js`、`boot.js`、`store.js` 和 `js/views/*.js`（`today`、`toc`、`section`、`practice`、`retry`、`weak`、`map`、`rel`、`thoughts`、`evidence`、`archive`、`kp`）是此前的**模块化架构**，仍在仓库中，但当前 `index.html` 不再加载它们。旧架构的路由为 `#/today`、`#/toc`、`#/sec/<vol>/<no>`、`#/practice/<vol>/<no>`、`#/retry`、`#/weak`、`#/map`、`#/rel/<kid>`、`#/thoughts`、`#/evidence`、`#/archive`、`#/kp/<uid>`（见 `STATE.md` §2）；作答记录存 `localStorage` 的 `mc.records.v1`（只追加，`store.js`），可导出 / 导入 JSONL（档案页 M4a，`docs/records-schema.md`）。

#### `window.MC.put` 与按需加载

`tools/build_web.py` 的设计约束：`file://` 直接双击打开也要能用，所以**不能用 ES module、不能用 fetch**。因此每个数据片都是普通脚本：

```javascript
/* 自动生成，勿手改 —— tools/build_web.py */
window.MC.put("sec:801-12.1", { "vol": "801", "no": "12.1", "title": "三角形", "chapter": 12, "kps": [ ... ] });
```

`index.html` 的内联脚本定义 `window.MC.put(key, value)` 把数据放进缓存；`app.js` 的 `ensureSlice(key, src)` 往 `<head>` 插入 `<script src>`，等 `onload` 后取数据：

```mermaid
graph TD
    V["视图需要某节数据，如 viewSection()"] --> E["ensureSlice('sec:801-12.1', DATA_ROOT + 'sec/801-12.1.js')"]
    E --> C{"缓存里已有该 key？"}
    C -->|"有"| R["直接返回数据"]
    C -->|"没有"| S["插入 script 标签"]
    S --> P["切片执行 window.MC.put(key, data)"]
    P --> R
    R --> D["视图渲染"]
```

界面代码与数据完全分离：改一道题的答案只需重建数据片，JS 一个字节都不动。

#### 数据产物

| 文件 | 键 | 内容 |
| --- | --- | --- |
| `data/catalog.js` | `catalog` | 六册 → 章 → 节目录，每级带知识点 / 方法 / 错因 / 题计数（首屏唯一必需） |
| `data/graph.js` | `graph` | 图谱节点与边（约 1.3 MB；节点带度数、计数与检索串） |
| `data/qkp.js` | `qkp` | 题 id → 主挂知识点（按知识点汇总作答记录用，避免为一题加载整节） |
| `data/qtypes.js` | `qtypes` | 题型目录（来自 `framework/question_types.json`） |
| `data/figures.js` | `figures` | 图示标注（来自 `framework/figures.json`，由 `js/fig.js` 画成 SVG） |
| `data/papers/index.js` | `papers` | 试卷清单（由 `tools/papers_build.py` 生成） |
| `data/sec/<vol>-<no>.js` | `sec:<vol>-<no>` | 节元数据 + 知识点定义 + 方法 steps + 错因 |
| `data/sec/<vol>-<no>.items.js` | `items:<vol>-<no>` | 该节全部题目（练习时才加载） |
| `data/sec/<vol>-<no>.ex.js` | `ex:<vol>-<no>` | 例题精选（带完整解析） |

`data/sec/` 本仓共 447 个文件（约 9.4 MB）：144 节 × 3 片，加上章末复习 `ch-end-10` 至 `ch-end-13` 和 `M` 各 3 片。这些文件**已提交入库**，供 GitHub Pages 直接使用；它们是 `build_web.py` 的产物，不要手改，改内容后重跑构建。

#### 练习与判题

- **判题三态**：`correct` / `wrong` / `manual`。判不了就写「这题我判不了」并让孩子自评。只有带结构化答案规格（`ch*.spec.jsonl`，由 `answer_spec_build.py` + `answer_spec_merge.py` + `answer_spec_prune.js` 产生）的题会自动判。三条铁律有回归测试：只有唯一值可判错；集合缺值 / 多值判 `manual`；半写区间不判错。
- 选择题选项从 `ch*.options.jsonl` 渲染为可点卡片。
- **提示分级**：L1 重述 → L2 定位 → L3 方法方向 → L4 给第一步；用过提示再做对记「带提示通过」，不计独立做对。
- **判错四行卡**：卡在哪（知识点）/ 先得会（直接先修）/ 做法（一条方法）/ 回到图上（带节点 id 的链接）。题目没有点级映射时只出两行：「这道题还没标到具体知识点，先看这一节」。
- **错题重练**：一次最多约 6 道，理由见 `docs/retry-queue.md`。
- **公式**：KaTeX 0.16.11 本地 vendored，全库公式真渲染零报错（`katex_selftest.js`）。

#### 试卷子系统

扫描版 PDF 试卷没有文字层，朴素 OCR 会弄坏根号、分数和几何图，所以试卷以整页图片「卷面」呈现：

```mermaid
graph LR
    PDF["源 PDF 目录"] --> B["tools/papers_build.py：pypdfium2 渲染页面为 WebP，解析年份、区、期中/期末、是否带答案"]
    B --> CL["tools/papers_clean.py：中值滤波去水印，模板比对丢弃广告页"]
    CL --> O["tools/papers_ocr.py：RapidOCR 找【答案】等标记，确定正文页数 bodyPages"]
    O --> M["content/papers/{id}/p001.webp…、thumb.webp 与 content/papers/meta.json"]
    M --> I["runtime/web/data/papers/index.js：window.MC.put('papers', …)"]
    I --> UI["#/paper 卷面视图"]
```

答案起始页只在标记出现在页面上部 45%（`TOP_SHARE = 0.45`）时才认定，避免「参考答案见第 X 页」这类页脚误判。

### 7.4 构建与 QA 工具

#### 完整重建（顺序不能乱）

边依赖内容，框架依赖边，前端依赖框架产物：

```bash
cd math-coach
python tools/edges_build.py          # content/** → content/relations/edges.jsonl
python tools/relations_check.py      # 边表闸门：成环 / 悬挂 / 语义 / 计数
python tools/skill_prereq_check.py   # 方法先后草稿校验
python tools/framework_gen.py        # → build/framework/nodes.jsonl（派生节点，含 title）
python tools/build_web.py            # → runtime/web/data/*.js
```

```mermaid
graph TD
    C["content/**"] --> EB["edges_build.py"]
    EB --> E["content/relations/edges.jsonl"]
    E --> RC["relations_check.py"]
    RC --> SP["skill_prereq_check.py"]
    SP --> FG["framework_gen.py"]
    FG --> N["build/framework/nodes.jsonl"]
    N --> BW["build_web.py"]
    BW --> D["runtime/web/data/catalog.js、graph.js、qkp.js、sec/*.js"]
```

#### `tools/check_all.sh`：15 步全量闸门

任何一步非零即计入「失败步骤数」，最后以是否有失败决定退出码。它会重写边表和前端切片，所以不放进提交钩子。

| 步 | 命令 | 挡什么 |
| --- | --- | --- |
| 关系表派生 | `python tools/edges_build.py` | 边表由内容派生，不能手改 |
| 关系表闸门 | `python tools/relations_check.py` | 成环、悬挂端点、关系与端点类型不匹配、计数漂移 |
| 方法先后起草 | `python tools/skill_prereq_check.py` | uid 真实、无自环 / 重复 / 成环 |
| 框架派生 | `python tools/framework_gen.py` | 骨架 → `nodes.jsonl` |
| 横向对照表 | `python tools/analogies_doc.py --check` | `docs/analogies-table.md` 与 `analogies.json` 不一致 |
| 选择题选项 | `python tools/question_options_extract.py --check` | 侧挂 options 与重抽结果不一致（防漂移） |
| 字段契约 | `python tools/schema_check.py` | 17 类实体的必填 / 枚举 / 引用存在性 |
| 题库校验 | `python tools/questions_check.py` | 题字段、难度、答案存在性、禁词 |
| 评分点 | `python tools/rubric_check.py` | 评分点合计与满分、序号连续 |
| 数学式 | `node tools/katex_selftest.js` | 全库 KaTeX 真渲染，抛错即红 |
| 判题回归 | `node tools/judge_spec_test.js` | 54 条判题用例 |
| 判题一致性 | `node tools/judge_spec_audit.js` | 每条 spec 的标准答案必须判 `correct`，构造的错值必须判 `wrong` |
| 框架报告 | `python tools/framework_status.py` | 生成 `docs/framework-status.md` |
| 前端切片 | `python tools/build_web.py` | 切片大小预算、节点 / 边计数 |
| 题→知识点 | `python tools/questions_kp_check.py` | 映射的 uid 存在性、每点 primary 唯一 |

`--web` 再加一步「界面闸门」：`node design/ux-v2/tools/qa/smoke.mjs`（`UXV2_PRE=/runtime/web/`，多路由 × 多视口，逐路由量溢出 / 截断 / 小字 / 热区等）。该脚本目录不在本公开仓中，所以在本仓里 `--web` 这一步无法运行。旧的三道界面闸门 `ux_asserts.js`（38 个视觉判据）、`web_smoke.js`（63 条无头 Chrome 断言）、`web_detail_probe.js`（13 项详情探针）针对的是 `js/views` 架构，换架构后已从 `check_all.sh` 移除，脚本仍保留在 `tools/`。

#### 提交钩子与只读检查

- `tools/hooks/pre-commit` 调用 `python tools/check_commit.py`（约半分钟，只读）：前端语法、图谱契约、判题回归、方法先后、关系表、公式文本；暂存里有前端文件时自动加跑界面检查。新克隆要自己把它拷到 `.git/hooks/pre-commit`；不要随意 `--no-verify`。
- `node tools/math_text_check.js`：公式文本**棘轮**，按 `tools/math_baseline.json` 冻结历史问题，只有新写入的问题算失败；`--staged` 只查暂存文件，`--write-baseline` 重新冻结（数字只能往下走）。
- `node tools/css_token_check.js`：`app.css` 中每个 `var(--x)` 必须有定义。
- `node tools/contrast_check.js`：按 WCAG 逐对计算前景 / 背景对比度。
- `node tools/sc_probe.js`：图谱规模探针。

#### 内容生产工具族

| 流水线 | 工具 |
| --- | --- |
| 答案规格 | `answer_spec_build.py`（机械抽取）→ `answer_spec_merge.py`（与手工精修合并）→ `answer_spec_prune.js`（判题器不能用自己的参考答案确认的 spec 降级为 `unknown`）；`answer_shape.py`、`judge_prep.js` |
| 选项抽取 | `question_options_extract.py`：从题干抽 `A./B./C./D.` 到侧挂文件 |
| 题→知识点 | `questions_kp_*.py` 系列：按节任务包 → 别名 / 术语匹配 → `ch*.kp.jsonl`（`ai_draft`） |
| 教材习题抽取 | `textbook_exercise_extract.py`（PDF → 带 `text_quality` 的草稿块）→ `textbook_span_rebuild.py`（拼回被拆开的分数）→ `textbook_map_sec.py`（按区分性术语归节）→ `textbook_ingest.py`（幂等并入 `ch*.jsonl`）；见 `docs/textbook-extraction.md`（第 11 章根式是矢量图形，文字层基本无法恢复） |
| 题库导入 | `legacy_html_import.py`（第 10/11/13 章从经典项目渲染 HTML 反解析）、`questions_ingest_ch12.py`（第 12 章来自结构化索引） |
| 框架与方法 | `framework_extract/`、`skill_enrich.py`、`skills_auto_check.py`、`competency_tag.py`、`standards_import.py`、`prereq_dist.py` |
| 试卷 | `papers_build.py`、`papers_clean.py`、`papers_ocr.py` |
| 公式修复 | `fix_math_cjk.py`、`fix_math_escapes.js`、`fix_math_lost.py`、`audit_math_text.py`、`ch12_math_audit.py` |
| 其他 | `sync_ui.py`、`vendor_katex.py`、`enum_scan.py`、`team_roster_prune.py`、`preview_seeded_today.js`、`map_contract.js` |

### 7.5 交付文档

math-coach 采用 `multi-agent-software-delivery` Skill 组织工作。`math-coach/AGENTS.md` 规定开展实质性工作前要：

1. 加载该 Skill；
2. 阅读 `docs/delivery/PROJECT_GOVERNANCE.md`、`docs/delivery/PROJECT_BRIEF.md`、`docs/delivery/AGENT_REGISTRY.md` 和 `docs/STATE.md`；
3. 接着上次工作时，先读 `docs/delivery/PROJECT_STATE.json` 的 `next_actions` 和 `docs/delivery/ITERATION_LOG.md` 最后几行；
4. 判断进度时先看 git 提交、`docs/STATE.md` 和代码（`BACKLOG.md` 的 TASK-001 至 TASK-003 与 v4 计划不能单独当成当前进度，见 ADR-009）；
5. 重要工作写入项目文档并关联需求或任务编号；没有真实证据时不得声称测试或验收已通过。

`math-coach/DELIVERY_MAP.json` 记录交付文档的实际位置（`docs_dir: docs/delivery`，`evidence_dir: docs/delivery/agent-validation`）：

| 文档 | 作用 |
| --- | --- |
| `PROJECT_GOVERNANCE.md` | 全体 Agent 强制规则（规则变更登记在 `DECISIONS.md`） |
| `PROJECT_BRIEF.md` | 项目简介：目标、用户、范围、约束（项目状态 `EXECUTING`） |
| `AGENT_REGISTRY.md` / `AGENT_REGISTRY.json` | 角色登记：项目经理（主会话）、产品分析师、UX、UI、交互、架构、开发、QA；子 Agent 目前均为「已配置未验证」 |
| `PROJECT_STATE.json` | 机器可读状态：`project_status`、`current_iteration`、`backlog`、`blockers`、`next_actions` |
| `ITERATION_LOG.md` | 迭代日志 |
| `DECISIONS.md` | 架构决策记录（ADR-001、ADR-009、ADR-010、ADR-011 等） |
| `BACKLOG.md`、`ISSUES.md`、`RISK_REGISTER.md` | 待办、问题、风险 |
| `REQUIREMENTS.md`、`RESEARCH_INDEX.md`、`UX_AUDIT.md`、`UI_DESIGN_SPEC.md`、`INTERACTION_SPEC.md` | 需求与设计规格 |
| `TEST_PLAN.md`、`ACCEPTANCE_REPORT.md`、`TRACEABILITY_MATRIX.md`、`USER_FEEDBACK.md` | 测试、验收、追溯、用户反馈 |
| `team-cards/` | 各角色卡（developer、interaction-designer、product-analyst、qa-engineer、system-architect、ui-designer、ux-designer） |
| `reviews/`、`design/`、`agent-validation/` | 评审记录、设计材料、Agent 验证证据 |

`docs/` 其他内容：

| 路径 | 内容 |
| --- | --- |
| `docs/STATE.md` | 现状入口：一句话、怎么跑、可用页面、数据与代码真相、目录地图、闸门、参考源、不可推翻的决策、未做事项、文档地图（现行 / 已取代 / 历史证据）、踩过的坑、变更记录 |
| `docs/plan/` | 架构与设计计划（如 `2026-10-27-architecture-v4.md`，被 `DELIVERY_MAP.json` 采纳为 ARCHITECTURE） |
| `docs/review/` | 架构 / 产品 / UX 评审 |
| `docs/records-schema.md`、`docs/retry-queue.md`、`docs/math-text.md`、`docs/ux-asserts.md`、`docs/visual-baseline.md` | 记录格式、错题重练、公式文本、视觉判据与基线 |
| `docs/framework-status.md`、`docs/framework-completeness.md`、`docs/question-kp-mapping.md`、`docs/skill-prerequisites.md`、`docs/textbook-extraction.md`、`docs/analogies-table.md` | 内容覆盖与流水线说明（部分由工具生成） |

---

## 8. Python 脚本与数据流水线

仓库有两套工具链：根 `scripts/`（Python + Node，作用于 `data/*.json`）和 `math-coach/tools/`（作用于 `math-coach/content/` → `runtime/web/data/`，见 [7.4](#74-构建与-qa-工具)）。

```mermaid
graph TD
    subgraph "经典数据流"
        SRC["上游数据集 / 登记表 DSL"] --> DJ["data/*.json"]
        DJ --> VAL["scripts/validate.py 入库闸门"]
        DJ --> VQ["scripts/verify_questions.py AST 沙箱核验"]
        DJ --> CF["scripts/check_figures.py 图形检查"]
        DJ --> SP["scripts/second_pass.py 盲解复核"]
        DJ --> PR["scripts/primary_recheck.py 独立重算"]
        VQ --> REP["out/verify-report.json"]
        DJ --> PAGE["explore/、diagnose/、children/ 运行时 fetch"]
    end
    subgraph "math-coach 数据流"
        MC["math-coach/content/"] --> MT["math-coach/tools/ 构建与闸门"]
        MT --> MD["math-coach/runtime/web/data/"]
    end
    DJ -.->|"legacy_html_import.py 反解析经典题"| MC
```

### 8.1 闸门

| 脚本 | 作用 |
| --- | --- |
| `validate.py` | **入库闸门**：题目 ID 形状、`Q_FIELDS` 白名单、三档难度、每点最少题数、课标映射、图形问题（调用 `check_figures.question_figure_problems`）。全部通过打印 `VALIDATION PASSED`，否则退出码 1。 |
| `verify_questions.py` | 在 **AST 白名单沙箱**中求值每题的 `verify` 表达式，独立核对答案，报告写 `out/verify-report.json` |
| `check_figures.py` | 带 `figure` 的题：SVG 能解析、不引用外网、图形选项没把名称写进图里 |

`verify_questions.py` 的沙箱：只允许四则、`**`、`//`、`%`、比较、推导式、元组 / 列表、下标；没有属性访问、`import`、赋值。可用名字包括 `Fraction`、`sqrt`、`pi`、`sin`/`cos`/`tan`、`log`、`factorial`、`comb`、`perm`、`gcd`、`lcm`、`floor`、`ceil`、`mean`、`median` 等，以及 `solve2(a1,b1,c1,a2,b2,c2)`（精确解二元一次方程组）和 `roots2(a,b,c)`（升序实根）。比较规则：结果是 `int` / `Fraction` 时精确比较，`float` 时容差 `1e-9`；`choice` 题与正确选项内容比较，并检查没有第二个选项数值相同。没有 `verify` 的题计入 unverifiable，由第二遍独立复核覆盖。

### 8.2 可复用数据工具

从上游约 90 个脚本中按「能否独立运行 + 是否会覆写主数据」筛出，均实测通过：

| 脚本 | 用途 | 写文件？ |
| --- | --- | --- |
| `fig_draw.py` | 内联 SVG 几何图元库（cuboid / cylinder / cone / sphere / angle_arc / right_mark 等 54 个），只用 `currentColor`、不引外网 | 否 |
| `add_figures.py` | 用 `fig_draw` 给指定题目写 `figure` 字段（121 题 / 60 知识点） | ⚠ 整份重写 `data/questions.json` |
| `primary_recheck.py` | 从题干**独立重算**数值答案，核对 `answer` 是否算错（纯标准库） | 否 |
| `second_pass.py` | 盲解复核：`prepare` 导出无答案题块 → 人 / 模型作答写 `ans_NN.json` → `compare` 找出不一致 | 写 `data/_second_pass/`（gitignore） |
| `engine_norm.py` | `diagnose/engine.js` 中 `normalizeText` 的 Python 版 | 否 |
| `moe2025_check.py` | 2025 修订版课标覆盖报告 | 否 |
| `demo_grade.js` | 用真实数据跑整年级筛查，打印按章汇总 | 否 |
| `make_pwa_icons.py` | 重新生成 PWA 图标（需 Pillow） | 写 `assets/icons/` |
| `hs_common.py`、`hs_sel_common.py`、`phy_lib.py`、`en_lib.py`、`primary_qgen.py` | 上游「登记表 DSL」：topic / questions / edge / hard / soft 与出题模板函数，给图谱加内容时的写法参考 | 否 |

用法示例：

```bash
python scripts/second_pass.py prepare --chunk 80     # 导出盲解题块
python scripts/second_pass.py compare                 # 对比独立答案
node scripts/demo_grade.js                            # 引擎冒烟
python scripts/add_figures.py --preview out/fig.html  # 先预览，确认后再正式写入
```

**刻意没有恢复的脚本**（在 git 历史 `7d7748c` 里，可用 `git show 7d7748c:scripts/xxx.py` 取回）：`*_build.py` 整库重写脚本（依赖约 60 个已删除的数据登记模块，现在运行会毁掉当前数据）、纯数据录入模块（内容已在 `data/*.json` 中）、英语干扰项一次性批改脚本、上游截图与 Cloudflare 部署脚本。

### 8.3 数据来源

- 经典 `data/` 来自 CC BY-NC 4.0 知识共享数据集，AI 起草、未经教师审核；`cn-math-taxonomy`（`taxonomy` 远端）是持续同步的内容源。
- math-coach 第 10/11/13 章题目从经典项目渲染出的 HTML 反解析（`legacy_html_import.py`），第 12 章来自结构化索引（`questions_ingest_ch12.py`），教材习题经抽取流水线合并。
- 第 12 章 4★–5★ 题（336 道）可能包含网络来源的真实考题：`visibility=stem_public`、`redistributable=false`。

---

## 9. 术语表

| 术语 | 代码 / 原文 | 说明 |
| --- | --- | --- |
| 知识点 | topic / `kp` | 最小学习单元。经典站点 ID 如 `cnm_p001`（`data/topics.json`）；math-coach UID 如 `K801-12.1-01`（`content/framework/knowledge_points/`） |
| 先修边 | `dependencies.json` / `prerequisite_of` | 「先学 A 才能学 B」的有向边 |
| 硬 / 软先修 | `strength: "hard"` / `"soft"` | 硬先修必须先掌握，诊断回溯时优先；软先修只是有帮助 |
| 外部节点 | `external: true` | 只作结构锚点，不出题 |
| 掌握 / 不稳 / 薄弱 / 未测 | `mastered` / `shaky` / `weak` / `untested` | 诊断结论：连续答对满额；答错但确认题对；答错且确认题也错；未覆盖。另有 `unconfirmed`（已作答但未定论） |
| 确认题数 | `confirm` | 判定掌握所需的连续答对题数，默认 3，可选 2/3/5 |
| 根因 | `roots` | `summarize()` 找出的最深薄弱先修 |
| 目标模式 / 筛查模式 | `mode: 'target'` / `mode: 'screen'` | 目标 + 祖先范围（上限 16）/ 仅目标集合范围、不回溯出范围（上限 40） |
| 判定三态 | `correct` / `wrong` / `manual` | 不能可靠判定时为 `manual`，交给学习者自评 |
| 难度档（经典） | `basic` / `standard` / `challenge` | 旧名 `advanced` 等同 `challenge` |
| 难度带（math-coach） | `band` | `basic`、`standard`、`advanced`、`challenge`、`competition` |
| 题型（math-coach） | `form` | `choice`、`fill`、`proof`、`solution`、`draw` |
| 校验表达式 | `verify` | 题目中的 Python 表达式，只在 `verify_questions.py` 的 AST 沙箱里求值，不参与前端判题 |
| 掌握判据 | `mastery_criteria` | 可观察的掌握条件列表 |
| 课标 ID | `cms-2022:*` | 2022 年版义务教育数学课程标准条目 ID，如 `cms-2022:1.NA.01` |
| 册代码 | `701` … `902` | 七上、七下、八上、八下、九上、九下 |
| 方法 / 技能 | skill，`SK-*` | 结构化解题方法，`tier` 为 `core` / `extend` / `olympiad` |
| 数学思想 | thought，`TH-01` … `TH-16` | 6 条上位思想 + 10 条方法族 |
| 核心素养 | competency，`CP-01` … `CP-06` | 数学抽象 … 数据分析 |
| 统一边表 | `content/relations/edges.jsonl` | 11 种关系、每条带 `evidence`，由 `edges_build.py` 派生 |
| 依据档 | `confidence` | `exact` / `manual` / `inferred`，决定前端线宽与透明度 |
| 审核状态 | `review_status` | `ai_draft`（AI 草稿）、`stub`（占位转录）等 |
| 数据切片 | slice | `runtime/web/data/` 下的生成脚本，键如 `catalog`、`graph`、`sec:801-12.1`、`items:801-12.1`、`ex:801-12.1` |
| `window.MC.put` | — | 数据切片的注册函数；用普通脚本代替 `fetch`，使 `file://` 下也能加载 |
| `ensureSlice` | — | `app.js` 中按需插入切片脚本并等待加载的函数 |
| `DATA_ROOT` | — | `app.js` 中数据切片根路径，由 `sync_ui.py` 按入口改写（`data/` 或 `../../../runtime/web/data/`） |
| 原型草稿 | `mc-proto-drafts` | 原型 / 当前界面的练习草稿存储键，按 `bucket(source, scope, queue)` 分桶 |
| 作答记录 | `mc.records.v1` | 模块化架构 `store.js` 的只追加作答事件存储，可导出 JSONL |
| 卷面 | paper roll | 整页图片形式的历史试卷（`content/papers/{id}/p001.webp`…） |
| 闸门 | gate | 阻止坏数据入库的自动校验：`dev/check.sh`、`scripts/validate.py`、`tools/check_all.sh`、`tools/hooks/pre-commit` |
| 棘轮 | ratchet | `math_text_check.js` 的做法：冻结历史问题，只拦新增问题 |
| 反例 | `N1`–`N4` | ux-v2 闸门的负面测试：故意注入布局缺陷，证明闸门会失败 |
| 诚实分级 | honesty grading | 文档中对每类数据审核程度的如实标注 |

---

## 10. 相关文档

- 分章英文 wiki：`wiki/en/README.md`；分章中文 wiki：`wiki/zh/README.md`。
- 根 `README.md`、`dev/README.md`。
- math-coach：`math-coach/README.md`、`math-coach/docs/STATE.md`、`math-coach/AGENTS.md`、`math-coach/DELIVERY_MAP.json`。
- UX：`math-coach/design/ux-redesign/00_DESIGN_OVERVIEW.md`、`math-coach/design/ux-v2/README.md`。
