#!/usr/bin/env python3
"""Stage only verified, architecture-compatible IPKs for disposable lab containers."""
import argparse
import json
import pathlib
import re
import shutil
import zipfile
from stage_components import LOCK, check_file
from inspect_components import ipk, limited

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=pathlib.Path, required=True)
    p.add_argument("--report", type=pathlib.Path, required=True)
    p.add_argument("--out", type=pathlib.Path, required=True)
    a = p.parse_args()
    a.out.mkdir(exist_ok=False)
    lock = json.loads(LOCK.read_text())
    report = {x["asset"]: x for x in json.loads(a.report.read_text())["assets"]}
    for x in lock["assets"]:
        filename = x["filename"]
        source = a.cache / x["id"] / x["tag"] / filename
        check_file(source, x)
        if not report[filename]["compatible"] or not report[filename].get("packages"):
            print("EXCLUDED from IPK lab:", filename)
            continue
        group = a.out / x["id"]
        group.mkdir(exist_ok=True)
        def put(name, data):
            if not re.fullmatch(r"[A-Za-z0-9_.+-]+\.ipk", name):
                raise ValueError("Unsafe package filename")
            if not ipk(data)["compatible"]:
                raise ValueError("Non ARM64 ELF")
            with (group / name).open("xb") as f:
                f.write(data)
        if source.suffix == ".ipk":
            put(filename, source.read_bytes())
        elif source.suffix == ".zip":
            with zipfile.ZipFile(source) as z:
                for m in z.infolist():
                    if m.filename.endswith(".ipk"):
                        with z.open(m) as f:
                            put(pathlib.PurePosixPath(m.filename).name, limited(f))
        else:
            raise ValueError("Unexpected package container")
    if not any(a.out.iterdir()):
        raise ValueError("No eligible IPKs")
if __name__ == "__main__":
    main()
