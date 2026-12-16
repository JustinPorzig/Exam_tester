#!/usr/bin/env python3
"""Scraper für 42exam.net: lädt die Subject-Daten von den Rank-Subdomains
und schreibt sie als JSON nach tools/data/.

Aufruf:
    python3 tools/scrape_42exam.py            # Rank 05 + 06 (die neuen Suiten)
    python3 tools/scrape_42exam.py 5 6       # gleiche Wirkung

Die Seite https://rankNN.42exam.net/ lädt ihre Subject-Definitionen aus
js/data.js (var SUBJECTS = {...}). Dieses Skript heruntergeladen und
geparst sie dorthin, wo tools/gen_exams.py sie erwartet.
"""
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, 'data')
BASE = 'https://rank{rank:02d}.42exam.net/js/data.js'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Exam_tester-scraper'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode('utf-8')


def parse_subjects(src):
    """Extrahiert das JS-Objekt hinter 'var SUBJECTS =' und wandelt es in
    Python-Daten (via json) um: JS-Objektschlüssel in Quotes, trailing
    Kommas entfernen."""
    m = re.search(r'var SUBJECTS\s*=\s*', src)
    if not m:
        raise SystemExit('var SUBJECTS nicht gefunden – Seitenstruktur geändert?')
    body = src[m.end():].rstrip()
    assert body.endswith(';')
    body = body[:-1]
    body = re.sub(r'^(\s*)([A-Za-z_][A-Za-z0-9_]*):', r'\1"\2":', body, flags=re.M)
    body = re.sub(r',(\s*[}\]])', r'\1', body)
    return json.loads(body)


def main(ranks):
    os.makedirs(DATA_DIR, exist_ok=True)
    for rank in ranks:
        url = BASE.format(rank=rank)
        subs = parse_subjects(fetch(url))
        out = os.path.join(DATA_DIR, 'rank%02d.json' % rank)
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump(subs, fh, ensure_ascii=False, indent=1)
        print('rank %02d: %d subjects → %s' % (rank, len(subs), out))


if __name__ == '__main__':
    ranks = [int(a) for a in sys.argv[1:]] or [5, 6]
    main(ranks)
