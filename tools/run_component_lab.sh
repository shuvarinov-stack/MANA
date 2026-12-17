#!/bin/bash
set -euo pipefail
groups=$1
image=$2
failed=0
for group in "$groups"/*; do
  [ -d "$group" ] || continue
  printf '\n=== %s ===\n' "$(basename "$group")"
  if ! timeout 150 docker run --rm --network none --cap-drop ALL \
    --security-opt=no-new-privileges --pids-limit 120 --memory 480m \
    -v "$group:/packages:ro" "$image" /bin/sh -ec '
      cat /etc/openwrt_release
      uname -m | grep -x aarch64
      grep -F "24.10.7" /etc/openwrt_release
      # Generic ARM rootfs, allow A53 user-space IPKs for this lab only.
      printf "arch aarch64_cortex-a53 200\n" >/etc/opkg/mana-lab.conf
      opkg print-architecture
      opkg list-installed
      set -- /packages/*.ipk
      test -f "$1"
      echo "=== Dependency preflight (no force flags) ==="
      opkg --noaction install "$@"
      echo "=== Actual isolated install ==="
      opkg install "$@"
      opkg list-installed
      echo "INSTALL_OK"
    '; then
    echo "INSTALL_BLOCKED_OR_FAILED: $(basename "$group")"
    failed=1
  fi
done
exit "$failed"
