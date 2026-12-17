#!/usr/bin/env python3
"""Create a LAB-ONLY derivative of a verified upstream Zapret IPK.
Do not distribute it, install it on hardware or replace the upstream lock.
"""
import argparse
import gzip
import hashlib
import io
import json
import pathlib
import tarfile
import zipfile
from inspect_components import members, ipk, limited
from stage_components import LOCK, check_file

BAD = "opt/zapret/files/huawei/E8372/unfuck_nfqueue.ko"

def norm(name):
    return name.removeprefix("./").lstrip("/")

def rebuild_tar(blob, transform):
    buf = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as src:
        with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as dst:
                for m in src:
                    if m.name.startswith("/") or ".." in pathlib.PurePosixPath(m.name).parts:
                        raise ValueError("Unexpected unsafe archive path")
                    payload = limited(src.extractfile(m)) if m.isfile() else None
                    m, payload = transform(m, payload)
                    if m is None:
                        continue
                    if payload is not None:
                        m.size = len(payload)
                    dst.addfile(m, io.BytesIO(payload) if payload is not None else None)
    return buf.getvalue()

def repack(blob):
    outer = dict(members(blob))
    if set(outer) != {"debian-binary", "control.tar.gz", "data.tar.gz"}:
        raise ValueError("Unexpected IPK outer members")
    before = ipk(blob)
    unexpected = [e for e in before["elf_files"] if not e["compatible"]]
    if len(unexpected) != 1 or norm(unexpected[0]["path"]) != BAD or unexpected[0]["machine"] != 40:
        raise ValueError("Quarantine: unexpected incompatible payload")
    removed = []
    def data_transform(m, data):
        if norm(m.name) == BAD:
            if not m.isfile():
                raise ValueError("Unexpected member type")
            removed.append(hashlib.sha256(data).hexdigest())
            return None, None
        if (m.issym() or m.islnk()) and "unfuck_nfqueue.ko" in m.linkname:
            raise ValueError("Link references removed module")
        return m, data
    data = rebuild_tar(outer["data.tar.gz"], data_transform)
    if len(removed) != 1:
        raise ValueError("Expected exactly one removed module")
    def control_transform(m, payload):
        if norm(m.name) == "md5sums":
            payload = b"".join(line for line in payload.splitlines(keepends=True)
                               if b"unfuck_nfqueue.ko" not in line)
        elif norm(m.name) == "conffiles" and payload and b"unfuck_nfqueue.ko" in payload:
            raise ValueError("Removed module is a conffile")
        return m, payload
    ctr = rebuild_tar(outer["control.tar.gz"], control_transform)
    # opkg supports the usual gzip-compressed tar IPK container.
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w") as t:
            for name, b in [("debian-binary", outer["debian-binary"]),
                            ("control.tar.gz", ctr), ("data.tar.gz", data)]:
                m = tarfile.TarInfo(name)
                m.size = len(b)
                m.mode = 0o644
                t.addfile(m, io.BytesIO(b))
    result = buf.getvalue()
    after = ipk(result)
    if not after["compatible"] or after["package"] != before["package"] or after["version"] != before["version"]:
        raise ValueError("Derived package validation failed")
    print("Removed non-target module:", BAD, "sha256:", removed[0])
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cache", required=True, type=pathlib.Path)
    p.add_argument("--groups", required=True, type=pathlib.Path)
    args = p.parse_args()
    asset, = [x for x in json.loads(LOCK.read_text())["assets"] if x["id"] == "zapret-openwrt"]
    archive = args.cache / asset["id"] / asset["tag"] / asset["filename"]
    check_file(archive, asset)
    group = args.groups / "zapret-arm64-lab"
    group.mkdir(exist_ok=False)
    found = set()
    with zipfile.ZipFile(archive) as z:
        for m in z.infolist():
            if not m.filename.endswith(".ipk"):
                continue
            with z.open(m) as f:
                blob = limited(f)
            meta = ipk(blob)
            name = meta["package"]
            if name not in ("zapret", "luci-app-zapret") or name in found:
                raise ValueError("Unexpected package")
            found.add(name)
            if name == "zapret":
                blob = repack(blob)
            elif not meta["compatible"]:
                raise ValueError("Incompatible UI package")
            output = group / (name + "-lab.ipk")
            output.write_bytes(blob)
            print("LAB ONLY", hashlib.sha256(blob).hexdigest(), output.name)
    if found != {"zapret", "luci-app-zapret"}:
        raise ValueError("Incomplete package group")

if __name__ == "__main__":
    main()
