# MANA components: private staging mirror

The nine exact assets in manifest.lock.json passed the download size and SHA-256 check in [CI 50058930043](https://github.com/shuvarinov-stack/MANA/actions/runs/50058930043). This confirms bytes match release metadata, not authenticity, safety, license clearance or compatibility.

## License evidence

- [Mihomo v1.19.35 README](https://github.com/MetaCubeX/mihomo/blob/v1.19.35/README.md) and [LICENSE](https://github.com/MetaCubeX/mihomo/blob/v1.19.35/LICENSE) both say GPL-3.0; the repository-level MIT metadata is inconsistent. Use the tagged GPL text and review corresponding source/build materials, dependency notices and the README naming notice before redistribution.
- [ByeDPI v0.17.3 upstream MIT license](https://github.com/hufrea/byedpi/blob/v0.17.3/LICENSE) and [packaging Makefile](https://github.com/DPITrickster/ByeDPI-OpenWrt/blob/v0.17.3-generic/byedpi/Makefile) agree on MIT for upstream. The packaging tag has no standalone license, and its build uses PKG_HASH=skip; review patches and provenance before distribution.
- [Zapret2 upstream MIT](https://github.com/bol-van/zapret2/blob/v1.0.9/docs/LICENSE.txt), plus tag-specific packaging MIT texts linked in the lock.
- GPL packages MagiTrickle and NetShift still need verified corresponding source and build materials; MetaCubeXD and MIT packages still need bundled notices and packaging review. No redistribution_approved flag changed.

## Local mirror (not public)

On a trusted development machine, check out this test branch and run:
```
python3 tools/stage_components.py --cache /path/to/private-mana-mirror
python3 tools/stage_components.py --cache /path/to/private-mana-mirror --verify-only
python3 tools/inspect_components.py --cache /path/to/private-mana-mirror --report metadata.json
```
The versioned directory stores files at component/tag/filename. Existing valid files are reused without network access. Keep private; do not serve publicly. CI uses a temporary cache and deletes it; no durable binary mirror has been populated by CI.

New native ARM64 CI inspects IPK architecture, control metadata, dependencies, embedded ELF headers and notice filenames, as well as Mihomo and web archive format. It never installs or executes packages. An ARM64 runner is not GL-MT3000; dependencies, exact kernel ABI, package installation, services and routing must be tested separately in a dedicated OpenWrt 24.10.7 environment. Zapret2 ZIP is labeled 24.10.5 and remains unapproved. OpenWrt package closure and remaining optional dependencies are not covered.

Main is not changed; current RC2 auto-update behavior is preserved.
