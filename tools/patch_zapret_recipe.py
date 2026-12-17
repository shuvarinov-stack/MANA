#!/usr/bin/env python3
"""Patch the exact upstream packaging recipe for the MANA source-build lab."""
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
for path in (root / "zapret/Makefile", root / "luci-app-zapret/Makefile"):
    text = path.read_text()
    assert text.count("PKG_RELEASE:=1\n") == 1, path
    text = text.replace("PKG_RELEASE:=1\n", "PKG_RELEASE:=2\n", 1)
    if path.parent.name == "zapret":
        line = "\t$(CP)                ./files/* $(1)$(ZAPRET_DIR)/files/\n"
        assert text.count(line) == 1, path
        text = text.replace(line, line +
            "\t# MANA Filogic: never ship the unrelated Huawei ARM32 module.\n" +
            "\trm -f $(1)$(ZAPRET_DIR)/files/huawei/E8372/unfuck_nfqueue.ko\n" +
            "\t$(INSTALL_DIR) $(1)/usr/share/licenses/zapret\n" +
            "\t$(INSTALL_DATA) $(PKG_BUILD_DIR)/docs/LICENSE.txt $(1)/usr/share/licenses/zapret/LICENSE\n", 1)
    else:
        marker = "include $(TOPDIR)/feeds/luci/luci.mk\n"
        assert text.count(marker) == 1
        # Preserve LuCI's original install recipe and copyright. The source
        # license is recorded separately in the build inputs.
    path.write_text(text)
