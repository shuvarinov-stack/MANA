# MANA 5.118.1 — source build and release gates

The isolated test [50060791126](https://github.com/shuvarinov-stack/MANA/actions/runs/50060791126) recorded INSTALL_OK for all five groups: ByeDPI, MagiTrickle, NetShift, lab-only Zapret derivative and Zapret2. Overall CI remained failed intentionally because the upstream Zapret ZIP still contains the quarantined Huawei ARM32 module. This is container installation evidence only; service and traffic functionality, exact hardware kernel ABI, full dependency mirror and redistribution clearance remain unproven.

New source build targets OpenWrt 24.10.7 mediatek/filogic, not the generic armsr container. SDK archive and hash from the [official index](https://downloads.openwrt.org/releases/24.10.7/targets/mediatek/filogic/); package feeds pinned to [feeds.buildinfo](https://downloads.openwrt.org/releases/24.10.7/targets/mediatek/filogic/feeds.buildinfo). Packaging recipe remittor/zapret-openwrt commit f09c8f7f9e9379691aa2461b831c986b810241dd; core bol-van/zapret commit ef637c482c7e64f3063f35dc2b10201e98d18e6d. Original copyright notices retained. Revision 2 changes the install recipe to omit the unrelated Huawei module, include upstream license in the core package, and recheck the produced IPKs. The CI only builds and inspects; it does not publish binary artifacts or change main. SDK digest is fixed, but downloads are not a complete offline reproducible source mirror.

Release gates (do not mark stable until all pass):
- [x] Original 9 asset checksums matched.
- [x] Previous panel upgrade tests ARM64 and x86-64 passed.
- [x] Five eligible package groups installed in disposable offline containers (including repacked lab Zapret).
- [ ] Filogic source build passes and output digests recorded.
- [ ] Source-built packages pass offline installation and runtime tests; verify actual target kernel ABI separately.
- [ ] Replace quarantined archive with validated source-built packages in test manifest, preserve original provenance.
- [ ] Complete dependency/source and license review; create persistent lawful mirror.
- [ ] Full installation, login, reboot, rollback and service tests on separate target hardware.
- [ ] Prepare immutable release assets and checksums, then release only when authorized gates pass. Do not modify main or the production router.
