#!/usr/bin/env bash
# 本地体检：一条命令跑完前端/数据测试 + 数据校验 (+ 题目自动核验)
# 用法： ./dev/check.sh        全部
#        ./dev/check.sh quick  只跑测试与结构校验
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0
mkdir -p out/testlogs

echo "== 1/3 前端与数据测试 =="
NODE_TESTS="
test_engine.js
test_blindspots.js
test_children.js
test_wrongbook.js
test_wrongbook_review.js
test_finals.js
test_chapter_consistency.js
test_home.js
test_question_ids.js
test_stem_compat.js
test_report_link.js
test_jmor_frontend.js
test_questions_split.js
test_activity.js
test_english_data.js
test_english_logic.js
test_english_slowread.js
test_edition_view.js
test_hujiao_mapping.js
test_data_patch_batch.js
test_senior_batch.js
test_zh_hs.js
test_pol_hs.js
"
PY_TESTS="
test_verify_exact.py
test_jmor_safety.py
test_zhj_keep_hs.py
"
for t in $NODE_TESTS; do
  log="out/testlogs/$t.log"
  if node "tests/$t" >"$log" 2>&1; then
    printf '  [OK] %s: %s\n' "$t" "$(tail -1 "$log")"
  else
    echo "  [FAIL] $t（日志 $log）"
    tail -8 "$log"
    fail=1
  fi
done
for t in $PY_TESTS; do
  log="out/testlogs/$t.log"
  if python "tests/$t" >"$log" 2>&1; then
    printf '  [OK] %s: %s\n' "$t" "$(tail -1 "$log")"
  else
    echo "  [FAIL] $t（日志 $log）"
    tail -8 "$log"
    fail=1
  fi
done
# 浏览器测试自己起静态服务和隔离 Chrome；Windows 下给出本机 Chrome 默认路径。
if [ -z "${CHROME:-}" ] && [ -x "C:/Program Files/Google/Chrome/Application/chrome.exe" ]; then
  CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
fi
log="out/testlogs/test_english_browser.js.log"
if CHROME="${CHROME:-}" node tests/test_english_browser.js >"$log" 2>&1; then
  printf '  [OK] test_english_browser.js: %s\n' "$(tail -1 "$log")"
else
  echo "  [FAIL] test_english_browser.js（日志 $log）"
  tail -8 "$log"
  fail=1
fi

echo
echo "== 2/3 结构与数据校验 =="
if python scripts/validate.py >/tmp/bmp_val.log 2>&1; then grep -E "题库：共|VALIDATION" /tmp/bmp_val.log | tail -3
else echo "数据校验失败："; grep -E "^错误|VALIDATION FAILED" /tmp/bmp_val.log | head -20; fail=1; fi
if [ "${1:-all}" != "quick" ]; then
  echo
  echo "== 3/3 题目 verify 自动核验（较慢）=="
  mkdir -p out
  if python scripts/verify_questions.py --report out/verify-report.json >/tmp/bmp_verify.log 2>&1; then tail -5 /tmp/bmp_verify.log
  else echo "核验返回非 0（不等于题目有错，先看报告）"; tail -8 /tmp/bmp_verify.log; fail=1; fi
fi
echo
if [ $fail -eq 0 ]; then echo "体检通过"; else echo "体检有问题，先修再入库"; fi
exit $fail
