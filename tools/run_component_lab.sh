#!/bin/bash
set -euo pipefail
groups=$1
image=$2
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
failed=0
for group in "$groups"/*; do
  [ -d "$group" ] || continue
  name=$(basename "$group")
  printf '\n=== %s ===\n' "$name"
  deps="$scratch/$name"
  mkdir -m 0777 "$deps"
  # Download-only resolver: no package installation or maintainer script execution.
  # Separate container, official HTTPS feeds only, no host credentials.
  if ! timeout 240 docker run --rm --network bridge --cap-drop ALL \
    --security-opt=no-new-privileges --pids-limit 120 --memory 480m \
    -v "$group:/packages:ro" -v "$deps:/cache:rw" "$image" /bin/sh -ec '
      mkdir -p /var/lock /var/opkg-lists /etc/opkg
      printf "arch all 1\narch noarch 1\narch aarch64_generic 100\narch aarch64_cortex-a53 200\n" >/etc/opkg/mana-lab.conf
      grep -Eq "^option check_signature([[:space:]]|$)" /etc/opkg.conf
      for f in /etc/opkg/distfeeds.conf /etc/opkg/customfeeds.conf; do
        [ -f "$f" ] || continue
        awk '"'"'$1 ~ /^src/ {if ($3 !~ /^https:\/\/downloads\.openwrt\.org\/releases\/24\.10\.7\//) exit 1}'"'"' "$f"
      done
      opkg update
      opkg print-architecture
      set -- /packages/*.ipk
      test -f "$1"
      opkg --cache /cache --download-only install "$@"
      find /cache -type f -name "*.ipk" -exec sha256sum {} \;
    '; then
    echo "DEPENDENCY_RESOLUTION_FAILED: $name"
    failed=1
    continue
  fi
  # Fresh offline container: dependency packages from the resolver and the
  # original verified group only. No forced dependencies or kernel checks.
  if ! timeout 180 docker run --rm --network none --cap-drop ALL \
    --security-opt=no-new-privileges --pids-limit 120 --memory 480m \
    -v "$group:/packages:ro" -v "$deps:/cache:ro" "$image" /bin/sh -ec '
      mkdir -p /var/lock /var/opkg-lists /etc/opkg
      cat /etc/openwrt_release
      uname -m | grep -x aarch64
      grep -F "24.10.7" /etc/openwrt_release
      printf "arch all 1\narch noarch 1\narch aarch64_generic 100\narch aarch64_cortex-a53 200\n" >/etc/opkg/mana-lab.conf
      opkg print-architecture
      set -- /packages/*.ipk
      test -f "$1"
      for f in /cache/*.ipk; do
        [ -f "$f" ] || continue
        set -- "$@" "$f"
      done
      echo "=== Dependency preflight ==="
      opkg --noaction install "$@"
      echo "=== Actual isolated install ==="
      opkg install "$@"
      opkg list-installed
      echo "INSTALL_OK"
    '; then
    echo "INSTALL_BLOCKED_OR_FAILED: $name"
    failed=1
  fi
done
exit "$failed"
