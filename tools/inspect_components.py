#!/usr/bin/env python3
"""Read archive metadata only. No archive extraction to disk, no execution."""
import argparse
import gzip
import io
import json
import pathlib
import re
import struct
import tarfile
import zipfile

from stage_components import LOCK, check_file

MAX = 160 * 1024 * 1024
def limited(f, n=MAX):
    b = f.read(n + 1)
    if len(b) > n:
        raise ValueError("Archive member exceeds limit")
    return b

def members(b):
    if b.startswith(b"!<arch>\n"):
        pos = 8
        while pos < len(b):
            h = b[pos:pos+60]
            if len(h) != 60 or h[58:60] != b"\x60\n":
                raise ValueError("Malformed ar")
            size = int(h[48:58])
            start = pos + 60
            if size < 0 or start + size > len(b):
                raise ValueError("Invalid ar length")
            yield h[:16].decode("ascii").strip().rstrip("/"), b[start:start+size]
            pos = start + size + size % 2
    else:
        with tarfile.open(fileobj=io.BytesIO(b), mode="r:*") as t:
            for m in t:
                if m.isfile():
                    yield m.name.removeprefix("./"), limited(t.extractfile(m))

def control(b):
    fields = {}
    key = None
    for line in b.decode("utf-8").splitlines():
        if line.startswith((" ", "\t")) and key:
            fields[key] += "\n" + line
        elif ":" in line:
            key, value = line.split(":", 1)
            fields[key] = value.strip()
    return fields

def elf(b):
    if b[:4] != b"\x7fELF":
        return None
    if len(b) < 20 or b[4] not in (1, 2) or b[5] not in (1, 2):
        raise ValueError("Malformed ELF")
    machine = struct.unpack(("<" if b[5] == 1 else ">") + "H", b[18:20])[0]
    if (b[4], b[5], machine) != (2, 1, 183):
        return {"class": 32 if b[4] == 1 else 64, "machine": machine, "compatible": False}
    return {"class": 64, "machine": "AArch64", "endianness": "little", "compatible": True}

def ipk(b):
    outer = dict(members(b))
    if outer.get("debian-binary", b"").strip() != b"2.0":
        raise ValueError("Unknown IPK format")
    ctr = [v for k, v in outer.items() if k.startswith("control.tar")]
    dat = [v for k, v in outer.items() if k.startswith("data.tar")]
    if len(ctr) != 1 or len(dat) != 1:
        raise ValueError("Missing control/data archive")
    cm = dict(members(ctr[0]))
    c = control(cm["control"])
    if c["Architecture"] not in ("all", "aarch64_cortex-a53", "aarch64_generic"):
        raise ValueError("Wrong package architecture: " + c["Architecture"])
    binaries = []
    notices = []
    with tarfile.open(fileobj=io.BytesIO(dat[0]), mode="r:*") as t:
        for m in t:
            if m.isfile():
                f = t.extractfile(m)
                h = f.read(64)
                e = elf(h)
                if e:
                    binaries.append({"path": m.name, **e})
                if re.search(r"(license|copying|notice|copyright)", m.name, re.I):
                    notices.append(m.name)
    return {"package": c["Package"], "version": c["Version"],
            "architecture": c["Architecture"], "compatible": all(e["compatible"] for e in binaries), "depends": c.get("Depends", ""),
            "provides": c.get("Provides", ""), "elf_files": binaries,
            "notices": notices,
            "maintainer_scripts": sorted(k for k in cm if k in ("preinst", "postinst", "prerm", "postrm"))}

def inspect(p, a):
    check_file(p, a)
    if p.suffix == ".ipk":
        return {"packages": [ipk(p.read_bytes())]}
    if p.suffix == ".zip":
        with zipfile.ZipFile(p) as z:
            found = []
            for m in z.infolist():
                if m.filename.endswith(".ipk"):
                    with z.open(m) as f:
                        found.append(ipk(limited(f)))
            if not found:
                raise ValueError("No IPKs in release ZIP")
            return {"packages": found}
    if p.suffix == ".gz":
        with gzip.open(p, "rb") as f:
            e = elf(f.read(64))
        if not e or not e["compatible"]:
            raise ValueError("Expected ARM64 ELF")
        return {"elf": e}
    if p.suffix == ".tgz":
        with tarfile.open(p, "r:gz") as t:
            files = [m.name for m in t if m.isfile()]
        if not any(x.endswith("index.html") for x in files):
            raise ValueError("Missing web index")
        return {"web_index_present": True, "notices": [x for x in files if re.search(r"(license|copying|notice|copyright)", x, re.I)]}
    raise ValueError("Unknown asset type")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", required=True, type=pathlib.Path)
    parser.add_argument("--report", required=True, type=pathlib.Path)
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text())
    report = []
    for a in lock["assets"]:
        p = args.cache / a["id"] / a["tag"] / a["filename"]
        try:
            info = inspect(p, a)
            compatible = all(q["compatible"] for q in info.get("packages", []))
            report.append({"asset": a["filename"], "compatible": compatible, **info})
        except (ValueError, KeyError, OSError, tarfile.TarError, zipfile.BadZipFile) as e:
            report.append({"asset": a["filename"], "compatible": False, "error": str(e)})
    result = {"target": lock["target"], "scope": "static format, architecture and metadata only; no dependency resolution, ABI or runtime claim", "assets": report}
    args.report.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if all(x["compatible"] for x in report) else 1

if __name__ == "__main__":
    raise SystemExit(main())
