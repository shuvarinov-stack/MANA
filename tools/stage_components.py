#!/usr/bin/env python3
"""Stage pinned assets locally. Never execute, unpack or publish downloads."""
import argparse
import hashlib
import json
import pathlib
import re
import tempfile
import urllib.request
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOCK = ROOT / "components" / "manifest.lock.json"
TOKEN = re.compile(r"[A-Za-z0-9_.-]+")
def valid(s):
    return isinstance(s, str) and bool(TOKEN.fullmatch(s)) and s not in (".", "..")

class HTTPSOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urlsplit(newurl)
        if p.scheme != "https" or p.hostname not in {
            "github.com", "release-assets.githubusercontent.com",
            "objects.githubusercontent.com", "github-releases.githubusercontent.com"
        }:
            raise ValueError("Unexpected redirect host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def check_file(path, asset):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    if path.stat().st_size != asset["size"] or h.hexdigest() != asset["sha256"]:
        raise ValueError(f"Invalid size or SHA-256: {path.name}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cache", required=True, type=pathlib.Path)
    p.add_argument("--verify-only", action="store_true")
    args = p.parse_args()
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    if lock["schema"] != 1 or not lock["assets"]:
        raise ValueError("Invalid lock manifest")
    opener = urllib.request.build_opener(HTTPSOnly())
    seen = set()
    for a in lock["assets"]:
        repo = a["repository"].split("/")
        parts = [a["id"], a["tag"], a["filename"]]
        if len(repo) != 2 or not all(valid(x) for x in repo + parts):
            raise ValueError("Unsafe path")
        if not re.fullmatch(r"[0-9a-f]{64}", a["sha256"]) or not isinstance(a["size"], int) or not 0 < a["size"] <= 250000000:
            raise ValueError("Invalid digest or size")
        expected = "https://github.com/" + a["repository"] + "/releases/download/" + a["tag"] + "/" + a["filename"]
        if a["url"] != expected:
            raise ValueError("Unpinned URL")
        dest = args.cache.joinpath(*parts)
        if dest in seen:
            raise ValueError("Duplicate asset")
        seen.add(dest)
        if not dest.exists() and not args.verify_only:
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = None
            try:
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
                    tmp = pathlib.Path(f.name)
                    with opener.open(expected, timeout=90) as r:
                        count = 0
                        while chunk := r.read(1048576):
                            count += len(chunk)
                            if count > a["size"]:
                                raise ValueError("Download larger than manifest")
                            f.write(chunk)
                check_file(tmp, a)
                tmp.replace(dest)
            finally:
                if tmp is not None:
                    tmp.unlink(missing_ok=True)
        check_file(dest, a)
        print(f'{a["sha256"]}  {dest.relative_to(args.cache)}', flush=True)
    print("Verified local cache. No compatibility or redistribution approval implied.")
if __name__ == "__main__":
    main()
