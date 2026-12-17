#!/usr/bin/env python3
"""Inspect source-built IPK metadata and ELF payloads without installation."""
import hashlib
import json
import pathlib
import re
import sys
from inspect_components import ipk

paths = [pathlib.Path(x.decode()) for x in pathlib.Path(sys.argv[1]).read_bytes().split(b"\0") if x]
seen = {}
for path in paths:
    data = path.read_bytes()
    meta = ipk(data)
    name = meta["package"]
    assert name in ("zapret", "luci-app-zapret") and name not in seen, name
    assert re.fullmatch(r"72\.20260307-r?2", meta["version"]), meta
    assert meta["compatible"], meta
    if name == "zapret":
        assert meta["architecture"] == "aarch64_cortex-a53", meta
        files = {x["path"].removeprefix("./") for x in meta["elf_files"]}
        assert {"opt/zapret/nfq/nfqws", "opt/zapret/ip2net/ip2net", "opt/zapret/mdig/mdig"} <= files
        assert not any("unfuck_nfqueue.ko" in x for x in files)
        assert any("usr/share/licenses/zapret/LICENSE" in x for x in meta["notices"]), meta
    else:
        assert meta["architecture"] == "all", meta
    seen[name] = {"filename": path.name, "sha256": hashlib.sha256(data).hexdigest(), **meta}
assert set(seen) == {"zapret", "luci-app-zapret"}, seen
print(json.dumps(seen, indent=2))
print("SOURCE_BUILD_STATIC_OK")
