#!/bin/sh
# MANA read-only device checks. No configuration data or credentials are printed.
set -eu
test -r /tmp/sysinfo/board_name
board=$(cat /tmp/sysinfo/board_name)
printf 'Board: %s\n' "$board"
case "$board" in glinet,gl-mt3000) ;; *) echo "Wrong board"; exit 1;; esac
grep -q "^DISTRIB_RELEASE='24.10.7'" /etc/openwrt_release
echo "OpenWrt 24.10.7"
for t in opkg uci sha256sum; do command -v "$t"; done
df -k /tmp /overlay
test -x /opt/zapret-manager-luci/backend.sh
grep -qF 'shuvarinov-stack/MANA/' /opt/zapret-manager-luci/backend.sh
grep -qF 'MANA для LuCI' /www/luci-static/resources/view/zapret-manager/*.js
grep -qF '<title>MANA</title>' /www/zm-webui.html
for f in /opt/zapret-manager-luci/backend.sh /opt/zapret-manager-luci/mod/*.sh; do sh -n "$f"; done
pidof rpcd >/dev/null
pidof uhttpd >/dev/null
wget -T 6 -qO- http://127.0.0.1:7788/ | grep -qF '<title>MANA</title>'
echo "PASS: files, services, HTTP on 7788. Check login and updates separately."
