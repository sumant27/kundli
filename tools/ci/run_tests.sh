#!/bin/bash
# Runs one group of tests. A test that fails is tried once more (a slow machine is not a fault), and one failure does not hide the
# others. The result of the group is written into <log folder>/<group>.txt, the full log of each test beside it.
#   tools/ci/run_tests.sh <group> [log folder]     PY = a python with playwright and pypdf; BROWSER = chromium, firefox or webkit
set -u
G=$1; OUT=${2:-ci-logs}; PY=${PY:-python3}; B=${BROWSER:-}; mkdir -p "$OUT"; SUM="$OUT/$G.txt"; : > "$SUM"; bad=0
t() {   # name, command ...
  local n="$1"; shift; local log="$OUT/$G-$n.log" s try; s=$(date +%s)
  for try in 1 2; do
    if "$@" > "$log" 2>&1; then echo "ok    $n ($(( $(date +%s) - s )) s$([ $try = 2 ] && echo ', second try'))" | tee -a "$SUM"; tail -2 "$log"; return; fi
    echo "::group::$n did not pass (try $try)"; tail -80 "$log"; echo "::endgroup::"
  done
  echo "FAIL  $n" | tee -a "$SUM"; grep -E "FAIL|FAULT|not ok|Error" "$log" | cut -c1-600 | tail -12 >> "$SUM"; bad=1
}
p() { local f=$1; shift; t "$(basename "$f" .py | sed 's/_browser_test//')${1:+-$(echo "$*" | tr -c 'A-Za-z0-9\n' '-')}" "$PY" "$f" "$@"; }
case $G in
  engine)   # against saved Swiss Ephemeris, PyJHora and panchang values, and the desktop files
    t node node --test tests/*.cjs; t swiss-1000 node tools/audit/se_compare.cjs ;;
  app)
    for x in ppf app upay_kp privacy_polar consistency ai regress_212 regress_213 chart_geometry typed_311 gati_311 jhora_second jhora_third jump_311 views_311 look_311; do p tests/${x}_browser_test.py; done ;;
  screens)
    for x in switch sw_upgrade features_220 lock_220 print_220 desk_220 report_220 urdu_220 sense_300 palm_300 detail_310; do p tests/${x}_browser_test.py; done
    VIEW=saral t switch-saral "$PY" tests/switch_browser_test.py ;;
  phone)    # every screen in 9 languages on a phone, and words that stay inside their boxes
    p tests/mobile_220_browser_test.py; VIEW=saral t mobile-saral "$PY" tests/mobile_220_browser_test.py; p tests/fit_300_browser_test.py ;;
  random)   # random kundlis: the numbers against a second program, the words against each other, every screen in every language
    p tools/audit/many/many.py numbers 0 500; p tools/audit/many/many.py words 0 120 hn 2
    for l in en hi ur sa ta te kn ml; do p tools/audit/many/many.py words 200 12 $l 2; done; p tools/audit/sample_audit.py 60 ;;
  firefox|webkit)
    export BROWSER=$G
    for x in app typed_311 gati_311 jhora_second jhora_third jump_311 regress_212 regress_213 chart_geometry features_220 lock_220 desk_220 urdu_220 mobile_220 detail_310; do p tests/${x}_browser_test.py; done
    PARTS=4,5,8,9,10,12,13,18,20,21 t views_311 "$PY" tests/views_311_browser_test.py   # the parts that look at a drawn page; the others are the same in every browser
    N=30 t sense_300 "$PY" tests/sense_300_browser_test.py; N=30 t palm_300 "$PY" tests/palm_300_browser_test.py
    VIEW=saral t mobile-saral "$PY" tests/mobile_220_browser_test.py; LANGS=hn,te,ur WIDTHS=360,1024 t fit_300 "$PY" tests/fit_300_browser_test.py
    LANGS=hn,ta,ur WIDTHS=360,1280 N=3 t look_311 "$PY" tests/look_311_browser_test.py
    p tools/audit/sample_audit.py 48 ;;
  *) echo "unknown group $G"; exit 2 ;;
esac
echo "---"; cat "$SUM"; exit $bad
