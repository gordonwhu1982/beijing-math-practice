#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 ux-v2 的界面同步到三处运行入口，一处改、三处一致。

为什么要有这个脚本：design/ux-v2/app 是设计稿的活水，runtime/web 是产品版，
design/ux-redesign/prototype 是 ux-v2 的镜像，beijing-math-practice 是公开仓里的镜像。
四份同一个界面，靠手工复制必然有一份是旧的（2026-11-19 就是这么发现 runtime/web
还停在 js/views 模块化架构上的）。

用法：
    python tools/sync_ui.py                    # 同步本地两处（dry-run 打印将改什么）
    python tools/sync_ui.py --write            # 真的写
    python tools/sync_ui.py --write --remote   # 连公开仓镜像一起同步

缓存串规则：index.html 里每条带 ?v= 的引用都用被引用文件内容的 sha256 前 8 位，
和 design/ux-v2/tools/qa/bust.mjs 的 hashOf 完全一致。设计稿同目录文件
（app.css、app.js、js/state.js、js/core.js）仍由 bust.mjs 写入；本脚本只验算，
不一致就停下，避免两套写串逻辑互相覆盖。runtime/web 下的 fig.js 与 data/*.js
由本脚本在同步前直接给设计稿 index.html 盖内容哈希。

每个目标的差异只有三处，别再加：
  DATA_ROOT   设计稿读 ../../../runtime/web/data/；产品版与镜像 runtime/web 读 data/
  PAPER_ROOT  卷面页图在 content/papers/（源数据）：设计稿 ../../../，产品版与镜像 ../../
  index.html 设计稿/基准用 ../../../ 前缀；runtime/web 用 js/ 与 data/、../../assets/

产品版 app.js 的内容和设计稿不同（DATA_ROOT / PAPER_ROOT 被替换过），但 index.html
沿用设计稿 app.js 的内容哈希。这是有意为之：版本串只表示「这一版界面」，
四处的串保持完全一致；同源设计稿一变，四处一起换串。
"""
import argparse
import hashlib
import os
import re
import sys
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "design", "ux-v2", "app")
REMOTE = r"D:\个人\知识图谱\beijing-math-practice"

DATA_ROOT_DESIGN = 'const DATA_ROOT = "../../../runtime/web/data/";'
DATA_ROOT_SELF = 'const DATA_ROOT = "data/";'
PAPER_ROOT_DESIGN = 'const PAPER_ROOT = "../../../content/papers/";'
PAPER_ROOT_SELF = 'const PAPER_ROOT = "../../content/papers/";'
RUNTIME_PREFIX = "../../../runtime/web/"
REF_RE = re.compile(r'(?:src|href)="([^"?#]+\.(?:css|js))\?v=([0-9A-Za-z_.-]+)"')


def read(p):
    with open(p, "rb") as f:
        return f.read().decode("utf-8")


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(s.encode("utf-8"))


def hash_of(path):
    """文件内容 sha256 的 hex 前 8 位；与 bust.mjs 的 hashOf 同一算法。"""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:8]


def refs(html):
    """index.html 里所有带 ?v= 的 css/js 引用，按出现顺序返回 (路径, 页面串)。"""
    return [(m.group(1), m.group(2)) for m in REF_RE.finditer(html)]


def check_local_versions(html):
    """验算设计稿同目录引用；这些串的写入权在 bust.mjs，不在本脚本。"""
    bad = []
    for path, have in refs(html):
        if path.startswith("../") or path.startswith("http"):
            continue
        file = os.path.join(SRC, path)
        want = hash_of(file) if os.path.isfile(file) else None
        if want is None or have != want:
            bad.append((path, have, want or "(文件不存在)"))
    if bad:
        for path, have, want in bad:
            print("[STALE] 设计稿同目录引用 %s 页面 %s / 文件 %s" % (path, have, want))
        raise SystemExit("设计稿同目录缓存串不一致；先跑 node design/ux-v2/tools/qa/bust.mjs")


def stamp_design_index(do_write):
    """给设计稿里 ../../../runtime/web/ 的引用盖内容哈希，返回同步所用的 index 文本。

    dry-run 不写盘，但返回「盖上新串之后」的文本，这样后面四个目标报出来的
    就是本轮真正会写进去的内容。
    """
    index = os.path.join(SRC, "index.html")
    html = read(index)
    check_local_versions(html)
    rows = []
    for path, have in refs(html):
        if not path.startswith(RUNTIME_PREFIX):
            continue
        rel = path[len(RUNTIME_PREFIX):]
        file = os.path.join(REPO, "runtime", "web", rel.replace("/", os.sep))
        if not os.path.isfile(file):
            raise SystemExit("设计稿引用的 runtime/web 文件不存在：" + path)
        want = hash_of(file)
        if have != want:
            rows.append((path, have, want))
    out = html
    for path, have, want in rows:
        print("[改] 设计稿 design/ux-v2/app/index.html  %s 页面 %s / 文件 %s" % (path, have, want))
        out = re.sub(re.escape(path) + r"\?v=[0-9A-Za-z_.-]+", path + "?v=" + want, out)
    if rows and do_write:
        write(index, out)
    if not rows:
        print("[同] 设计稿 design/ux-v2/app/index.html")
    return out, len(rows)


def variant(text, name, mode):
    """mode: 'design' 原样 | 'self' 产品版（app.js 的 DATA_ROOT 改 data/，index.html 去前缀）。
    只对 app.js 换 DATA_ROOT、只对 index.html 换路径：app.css 里两者都不存在，一视同仁地替换
    会在 app.css 上报「找不到 DATA_ROOT」，那是判断错了文件，不是文件改了写法。
    index.html 不做任何版本串重写：设计稿里每个文件各自的 v= 串原样保留。"""
    if mode == "self":
        if name == "app.js":
            if DATA_ROOT_DESIGN not in text:
                raise SystemExit("app.js 里找不到 DATA_ROOT 那行，先看文件是不是换了写法")
            text = text.replace(DATA_ROOT_DESIGN, DATA_ROOT_SELF)
            # 页图是源数据（content/papers/），从 web 根出发要往上两级
            if PAPER_ROOT_DESIGN not in text:
                raise SystemExit("app.js 里找不到 PAPER_ROOT 那行")
            text = text.replace(PAPER_ROOT_DESIGN, PAPER_ROOT_SELF)
        elif name == "index.html":
            text = text.replace('"../../../runtime/web/', '"').replace('"../../../assets/', '"../../assets/')
    return text


TARGETS = [
    # label, 目录, app.js 模式
    ("产品版 runtime/web", os.path.join(REPO, "runtime", "web"), "self"),
    ("镜像 prototype", os.path.join(REPO, "design", "ux-redesign", "prototype"), "design"),
]
REMOTE_TARGETS = [
    ("公开仓 prototype", os.path.join(REMOTE, "math-coach", "design", "ux-redesign", "prototype"), "design"),
    ("公开仓 runtime/web", os.path.join(REMOTE, "math-coach", "runtime", "web"), "self"),
]

# 只有这三件是界面的全部；js/core.js、js/state.js 设计稿与产品版本来就同一份
FILES = ("app.js", "app.css", "index.html")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="真的写盘（默认只打印差异）")
    ap.add_argument("--remote", action="store_true", help="连 beijing-math-practice 镜像一起同步")
    args = ap.parse_args()

    source_index, design_changed = stamp_design_index(args.write)
    targets = TARGETS + (REMOTE_TARGETS if args.remote else [])
    changed = design_changed
    for label, root, mode in targets:
        if not os.path.isdir(root):
            print("[跳过] %s：目录不存在 %s" % (label, root))
            continue
        for name in FILES:
            src = source_index if name == "index.html" else read(os.path.join(SRC, name))
            dst = variant(src, name, mode)
            path = os.path.join(root, name)
            old = read(path) if os.path.isfile(path) else None
            if old == dst:
                print("[同] %s / %s" % (label, name))
                continue
            changed += 1
            delta = ("新文件" if old is None else "%+d 字节" % (len(dst.encode("utf-8")) - len(old.encode("utf-8"))))
            print("[改] %s / %s  %s" % (label, name, delta))
            if args.write:
                write(path, dst)
    # 产品版与镜像还要 core.js / state.js（新架构的依赖，设计稿那份就是源头）
    for label, root, mode in targets:
        if mode != "self" or not os.path.isdir(root):
            continue
        for name in ("core.js", "state.js"):
            path = os.path.join(root, "js", name)
            srcp = os.path.join(SRC, "js", name)
            src = read(srcp)
            old = read(path) if os.path.isfile(path) else None
            if old == src:
                print("[同] %s / js/%s" % (label, name))
                continue
            changed += 1
            print("[改] %s / js/%s  %s" % (label, name, "新文件" if old is None else "%+d 字节" % (len(src.encode('utf-8')) - len(old.encode('utf-8')))))
            if args.write:
                write(path, src)
    print("\n%s：%d 个文件有差异" % ("已写入" if args.write else "dry-run", changed))
    if not args.write:
        print("加 --write 才真的写。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
