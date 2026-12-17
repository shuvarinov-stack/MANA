#!/usr/bin/env python3
"""Read-only, approximate URL inventory; no network requests or script execution."""
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[1]
url_re = re.compile(r'https?://[^\s"<>\\\x27\x60)]+')
upstream_re = re.compile(r'StressOzz/(?:Zapret-Manager|Test)', re.I)
scripts = sorted(root.glob('*.sh')) + sorted((root / 'files').rglob('*.sh'))
result = {}
upstream_hits = []
for path in scripts:
    name = str(path.relative_to(root))
    lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    urls = {}
    assignments = []
    for number, line in enumerate(lines, 1):
        if upstream_re.search(line):
            upstream_hits.append({'file': name, 'line': number})
        for url in url_re.findall(line):
            urls.setdefault(url, []).append(number)
        if re.match(r'\s*(?:local\s+)?[A-Z0-9_]*(?:REPO|URL|MIRROR|BASE)[A-Z0-9_]*=', line):
            assignments.append(number)
    result[name] = {
        'urls': [{'url': u, 'lines': n, 'mutable_hint': bool(re.search(r'/latest(?:/|$)|/(?:main|master)(?:/|$)|@latest', u))}
                 for u, n in sorted(urls.items())],
        'dynamic_assignment_lines': assignments,
    }
print(json.dumps({'scope': 'static shell files; review dynamic references manually',
                  'direct_original_references': upstream_hits, 'files': result},
                 ensure_ascii=False, indent=2))
raise SystemExit(bool(upstream_hits))
