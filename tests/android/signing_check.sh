#!/usr/bin/env bash
# Every released Android file must be signed with the same key, or Android refuses it as an update and users would have to
# uninstall (losing their saved kundlis). Prints the signing certificate of the new file and of the earlier releases and
# compares them with the fingerprint kept in tests/android/signing-cert-sha256.txt. Needs apksigner (Android build tools).
set -euo pipefail
cd "$(dirname "$0")/../.."
SIGNER="$(ls -d "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -1)"
WANT="$(tr -d ' \n' < tests/android/signing-cert-sha256.txt)"
fail=0
for f in downloads/Kundli-Report-Maker.apk old/3.0.0.apk old/2.2.0.apk old/2.1.3.apk old/2.1.2.apk old/2.1.1.apk old/2.1.0.apk old/2.0.0.apk old/1.5.0.apk; do
  "$SIGNER" verify --verbose "$f" > /tmp/v.txt || { echo "FAIL: $f does not verify"; fail=1; continue; }
  schemes="$(grep -E 'Verified using v[0-9].*: true' /tmp/v.txt | sed 's/Verified using //; s/ scheme.*//' | tr '\n' ' ')"
  got="$("$SIGNER" verify --print-certs "$f" | grep -m1 'certificate SHA-256 digest' | sed 's/.*: //')"
  echo "$f: signature schemes ${schemes}, certificate SHA-256 $got"
  [ "$got" = "$WANT" ] || { echo "FAIL: $f is signed with another key"; fail=1; }
done
exit $fail
