#!/usr/bin/env bash
# Tests the released Android app file, downloads/Kundli-Report-Maker.apk, on a running emulator, the way a user gets it:
#  1. installs the earlier released versions one after the other (1.5.0, 2.0.0, 2.1.0, 2.1.1, 2.1.2, 2.1.3, 2.2.0, 3.0.0, taken from this repository's history,
#     see the workflow), starts the first one and leaves a marker file in the app's own storage;
#  2. installs the new file over them. Android accepts an update only when it is signed with the same key, and an update keeps
#     the app's storage (where the saved kundlis are): the first-install time, the marker and the page storage must survive;
#  3. starts the new version and checks its version, that the page comes up with all its screens and texts, that it has no
#     script errors and did not crash, and that the page sits below the status bar.
# Leaves the log, the screenshot and the UI tree in ci/android-release/. Usage: release_test.sh api35
set -euo pipefail
cd "$(dirname "$0")/../.."
PKG=io.github.sumant27.kundli
NEW=downloads/Kundli-Report-Maker.apk
OUT=ci/android-release; mkdir -p "$OUT"; O="$OUT/${1:-run}"
VERSION_NAME="$(python3 -c 'import json;print(json.load(open("version.json"))["version"])')"
VERSION_CODE="$(python3 -c 'import json;print(json.load(open("version.json"))["build"])')"
say() { echo "$*" | tee -a "$O-steps.txt"; }
: > "$O-steps.txt"
adb wait-for-device
for i in $(seq 1 60); do [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break; sleep 3; done
adb shell settings put global window_animation_scale 0 || true
ROOT=0
if adb root >/dev/null 2>&1; then sleep 3; adb wait-for-device; [ "$(adb shell id -u | tr -d '\r')" = 0 ] && ROOT=1; fi
say "Android $(adb shell getprop ro.build.version.release | tr -d '\r') (API $(adb shell getprop ro.build.version.sdk | tr -d '\r')), root for the storage check: $ROOT"
pkginfo() { adb shell dumpsys package "$PKG" | tr -d '\r' | grep -E "versionName|versionCode|firstInstallTime|lastUpdateTime" | sed 's/^ *//' ; }
first_time() { adb shell dumpsys package "$PKG" | tr -d '\r' | grep -m1 firstInstallTime | sed 's/^ *//'; }

# 1. the earlier releases, oldest first
FIRST=""; MARK=""
for OLD in old/1.5.0.apk old/2.0.0.apk old/2.1.0.apk old/2.1.1.apk old/2.1.2.apk old/2.1.3.apk old/2.2.0.apk old/3.0.0.apk; do
  adb install -r "$OLD" > /dev/null || { say "FAIL: could not install $OLD"; exit 1; }
  say "installed $(basename "$OLD"): $(pkginfo | grep -m1 versionName)"
  if [ -z "$FIRST" ]; then
    adb shell am start -W -n "$PKG/.MainActivity" > /dev/null; sleep 12
    adb shell pidof "$PKG" > /dev/null || { say "FAIL: $OLD did not start"; exit 1; }
    FIRST="$(first_time)"
    if [ "$ROOT" = 1 ]; then
      OWNER="$(adb shell stat -c %u:%g /data/data/$PKG | tr -d '\r')"
      MARK="kundli-upgrade-marker-$(date +%s)"
      adb shell "mkdir -p /data/data/$PKG/files && echo $MARK > /data/data/$PKG/files/upgrade-marker && chown -R $OWNER /data/data/$PKG/files"
      adb shell "ls -d /data/data/$PKG/app_webview" > /dev/null || { say "FAIL: the old app made no page storage"; exit 1; }
      say "marker written into the app's storage; page storage present"
    fi
    adb shell am force-stop "$PKG"
  fi
done

# 2. the new release over them
adb install -r "$NEW" > /dev/null || { say "FAIL: Android refused the new file as an update (different signing key?)"; exit 1; }
pkginfo | tee "$O-pkg.txt"
grep -q "versionName=$VERSION_NAME" "$O-pkg.txt" || { say "FAIL: versionName is not $VERSION_NAME"; exit 1; }
grep -q "versionCode=$VERSION_CODE" "$O-pkg.txt" || { say "FAIL: versionCode is not $VERSION_CODE"; exit 1; }
[ "$(first_time)" = "$FIRST" ] || { say "FAIL: first-install time changed: the app was reinstalled, not updated"; exit 1; }
say "updated in place from 1.5.0 to $VERSION_NAME: $FIRST kept"
if [ "$ROOT" = 1 ]; then
  [ "$(adb shell cat /data/data/$PKG/files/upgrade-marker | tr -d '\r')" = "$MARK" ] || { say "FAIL: the app's storage was lost on update"; exit 1; }
  adb shell "ls -d /data/data/$PKG/app_webview" > /dev/null || { say "FAIL: the page storage was lost on update"; exit 1; }
  say "the app's storage and page storage survived the update"
fi

# 3. the new version runs
adb logcat -c
adb shell am start -W -n "$PKG/.MainActivity" > /dev/null
ok=0
for i in $(seq 1 40); do if adb logcat -d -s KundliApp:I | grep -q "page ready, screens="; then ok=1; break; fi; sleep 3; done
adb logcat -d > "$O-logcat.txt"
adb exec-out screencap -p > "$O.png"
adb shell uiautomator dump /sdcard/ui.xml > /dev/null && adb pull /sdcard/ui.xml "$O-ui.xml" > /dev/null || true
[ "$ok" = 1 ] || { say "FAIL: the page did not report ready"; tail -80 "$O-logcat.txt"; exit 1; }
N="$(grep -o 'page ready, screens=[0-9]*' "$O-logcat.txt" | tail -1 | grep -o '[0-9]*$')"
F="$(grep -o 'page ready, screens=[0-9]* filled=[0-9]*' "$O-logcat.txt" | tail -1 | grep -o 'filled=[0-9]*' | cut -d= -f2)"
say "screens in the page: $N, texts filled in by the app: ${F:-0}"
APP_PID="$(awk '/KundliApp: page ready/ {print $3; exit}' "$O-logcat.txt")"
awk -v p="$APP_PID" '/KundliApp.*page error/ || (p != "" && $3 == p && /Uncaught/)' "$O-logcat.txt" > "$O-errors.txt"
if [ -s "$O-errors.txt" ]; then cat "$O-errors.txt"; say "FAIL: the page has script errors"; exit 1; fi
[ "$N" -ge 30 ] && [ "${F:-0}" -ge 150 ] || { say "FAIL: too few screens or texts"; exit 1; }
adb shell pidof "$PKG" > /dev/null || { say "FAIL: the app is not running"; exit 1; }
# a crash or a freeze of this app only: the emulator's own services (Google Play services) sometimes run out of memory and
# crash on their own, which says nothing about this app
if grep -A1 "FATAL EXCEPTION" "$O-logcat.txt" | grep -q "Process: $PKG,"; then say "FAIL: the app crashed"; exit 1; fi
if grep -q "ANR in $PKG" "$O-logcat.txt"; then say "FAIL: the app stopped responding"; exit 1; fi
if grep -A1 "FATAL EXCEPTION" "$O-logcat.txt" | grep -q "Process: "; then say "note: another process crashed on the emulator: $(grep -A1 'FATAL EXCEPTION' "$O-logcat.txt" | grep -o 'Process: [^,]*' | sort -u | tr '\n' ' ')"; fi
if [ -f "$O-ui.xml" ]; then
  TOP="$(grep -o 'class="android.webkit.WebView"[^>]*bounds="\[[0-9]*,[0-9]*\]' "$O-ui.xml" | head -1 | sed 's/.*bounds="\[[0-9]*,\([0-9]*\)\]/\1/')"
  say "WebView top: ${TOP:-?} px"
  if [ -n "${TOP:-}" ]; then [ "$TOP" -gt 0 ] || { say "FAIL: the page is under the status bar"; exit 1; }; fi
fi
say "Android release test passed ($1)"
