#!/bin/bash
# Build only on a disposable CI runner. Does not install packages or publish assets.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m "${1:?absolute output directory required}")
[ ! -e "$out" ]
mkdir -p "$out"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
sdkfile=openwrt-sdk-24.10.7-mediatek-filogic_gcc-13.3.0_musl.Linux-x86_64.tar.zst
sdksha=8d8fd6dd96458f6f397b069e3212c6dc365c306b0be32c95c9497b52d80b13df
recipe=f09c8f7f9e9379691aa2461b831c986b810241dd
source=ef637c482c7e64f3063f35dc2b10201e98d18e6d
cd "$work"
curl --fail --silent --show-error --location --retry 3 \
  "https://downloads.openwrt.org/releases/24.10.7/targets/mediatek/filogic/$sdkfile" -o "$sdkfile"
printf '%s  %s\n' "$sdksha" "$sdkfile" | sha256sum -c -
mkdir sdk
tar --zstd -xf "$sdkfile" -C sdk --strip-components=1
git init -q recipes
git -C recipes remote add origin https://github.com/remittor/zapret-openwrt.git
git -C recipes fetch --depth=1 origin "$recipe"
git -C recipes checkout --detach FETCH_HEAD
test "$(git -C recipes rev-parse HEAD)" = "$recipe"
grep -Fx "PKG_SOURCE_VERSION:=$source" recipes/zapret/Makefile
# Keep original upstream source intact; change only our build recipe.
python3 "$root/tools/patch_zapret_recipe.py" "$work/recipes"
git -C recipes diff --check
git -C recipes diff
cd sdk
cp "$root/components/openwrt-24.10.7-filogic-feeds.conf" feeds.conf
printf 'src-link mana %s\n' "$work/recipes" >> feeds.conf
./scripts/feeds update -a
test "$(git -C feeds/base rev-parse HEAD)" = b40dfac0a31695596f7c1f5f1519302ca8237f6e
./scripts/feeds install -p base libnfnetlink libmnl zlib libcap
./scripts/feeds install -f -p mana zapret luci-app-zapret
test -f package/feeds/base/libnfnetlink/Makefile
printf '%s\n' 'CONFIG_PACKAGE_zapret=m' 'CONFIG_PACKAGE_luci-app-zapret=m' > .config
make defconfig
grep -Fx 'CONFIG_PACKAGE_zapret=m' .config
grep -Fx 'CONFIG_PACKAGE_luci-app-zapret=m' .config
# Fail early if the required target development library is absent.
make -j1 package/feeds/base/libnfnetlink/compile V=s
find staging_dir/target-aarch64_cortex-a53_musl/usr/lib/pkgconfig -name libnfnetlink.pc | grep -q libnfnetlink.pc
make -j2 package/feeds/mana/zapret/compile V=s
make -j2 package/feeds/mana/luci-app-zapret/compile V=s
find bin -type f \( -name 'zapret_72.20260307-*_aarch64_cortex-a53.ipk' -o -name 'luci-app-zapret_72.20260307-*_all.ipk' \) -print0 > "$work/outputs"
python3 "$root/tools/verify_zapret_source_build.py" "$work/outputs"

# Keep only inspected packages in the same CI job, outside the temporary SDK.
while IFS= read -r -d '' package; do
  cp -- "$package" "$out/"
done < "$work/outputs"
(cd "$out"; sha256sum -- *.ipk > SHA256SUMS; sha256sum -c SHA256SUMS)
