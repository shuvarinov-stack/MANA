# MANA Components (staging)

Pinned candidate catalog for ARM64 Cortex-A53 / OpenWrt 24.10.7. Not a published binary mirror. The GitHub repository is public. No third-party binary is redistributed by this workflow.

- manifest.lock.json contains nine fixed assets, upstream SHA-256 and size from the GitHub release API, tag-specific license evidence where found, and explicit unapproved flags.
- tools/stage_components.py stages locally, fails closed on size/hash mismatches, and never executes or extracts downloaded files.
- CI downloads to temporary storage, verifies bytes twice, then discards them. It never publishes binaries or modifies the router or main.
- To keep a private development cache on a trusted workstation: `python3 tools/stage_components.py --cache /path/to/private-cache`. Recheck offline with the same command plus `--verify-only`. Do not use an untrusted or publicly served cache directory.

## License and compatibility gates

Mihomo: tag LICENSE contains GPLv3 although repository metadata reported MIT; reconcile before distribution. MagiTrickle GPLv3 and NetShift GPLv2: preserve exact corresponding source/build materials, notices and license obligations. MetaCubeXD and the two Zapret packaging projects: MIT license text exists at selected tags, but bundled upstream notices and dependencies need review. ByeDPI packaging license is not confirmed; do not redistribute. Every asset remains redistribution_approved=false and compatibility_verified=false. SHA-256 comparison checks integrity against release metadata, not signatures or safety. Zapret2 package targets 24.10.5, so 24.10.7 ABI compatibility is not established.

Still missing: OpenWrt package dependency closure, sing-box, AWG, Tailscale, Steer, Telegram proxy, rule data, Ace and other optional components; no claim of complete offline operation. Next step: validate package metadata/ABI and corresponding source, obtain redistribution approval, then publish a versioned mirror with notices and configure the installer on the test branch to use only verified local assets. Main and production router remain untouched.
