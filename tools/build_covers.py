#!/usr/bin/env python3
"""
Launcher5-covers - remplit la base de jaquettes utilisee par Launcher5.

  python3 tools/build_covers.py            (met a jour : seuls les jeux manquants sont telecharges)
  python3 tools/build_covers.py --limit 50 (essai sur 50 jeux)

Liste des jeux PS5 : https://github.com/andshrew/PlayStation-Titles (licence MIT).
Jaquettes : catalogue public PlayStation (image « PORTRAIT_BANNER » de chaque jeu),
reduites a 300x450. Besoin de Python 3 et Pillow.
"""
import argparse
import csv
import io
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
COVERS = ROOT / "c"
MISSING = ROOT / "tools" / "sans_jaquette.txt"
INDEX = ROOT / "index.txt"
TITLES_URL = "https://raw.githubusercontent.com/andshrew/PlayStation-Titles/main/PS5_Titles.tsv"
CATALOG = "https://m.np.playstation.com/api/catalog/v2/concepts/{}?country={}&language={}&age=99"
REGIONS = (("US", "en"), ("GB", "en"), ("FR", "fr"), ("JP", "ja"))
W, H = 300, 450
AGENT = {"User-Agent": "Mozilla/5.0"}


def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(2 + 3 * i)
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(2 + 3 * i)
    raise ConnectionError(url)


def portrait_url(concept):
    for country, lang in REGIONS:
        raw = get(CATALOG.format(concept, country, lang))
        if not raw:
            continue
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        for img in (d.get("media") or {}).get("images") or []:
            u = img.get("url", "")
            if img.get("type") == "PORTRAIT_BANNER" and u.startswith("https://image.api.playstation.com/"):
                return u
    return None


def make_cover(concept):
    u = portrait_url(concept)
    if not u:
        return False
    raw = get(u + "?w=600&thumb=false")
    if not raw:
        return False
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    # recadrage centre au format 2:3 puis reduction
    w, h = im.size
    if w * H > h * W:
        nw = h * W // H
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = w * H // W
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((W, H), Image.LANCZOS)
    tmp = COVERS / f"{concept}.tmp"
    im.save(tmp, "JPEG", quality=82, optimize=True)
    tmp.replace(COVERS / f"{concept}.jpg")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="nombre maximum de jeux a traiter (essai)")
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--retry-missing", action="store_true", help="redemander les jeux notes sans jaquette")
    args = ap.parse_args()

    COVERS.mkdir(exist_ok=True)
    rows = list(csv.DictReader(io.StringIO(get(TITLES_URL).decode("utf-8")), delimiter="\t"))
    titles = {}
    for r in rows:
        tid, cid = r.get("titleId", "")[:9], r.get("conceptId", "")
        if len(tid) == 9 and tid[:4].isalpha() and tid[4:].isdigit() and cid.isdigit():
            titles.setdefault(tid, cid)
    concepts = sorted(set(titles.values()), key=int)
    missing = set() if args.retry_missing or not MISSING.exists() else set(MISSING.read_text().split())
    todo = [c for c in concepts if not (COVERS / f"{c}.jpg").exists() and c not in missing]
    if args.limit:
        todo = todo[:args.limit]
    print(f"{len(titles)} identifiants, {len(concepts)} jeux, {len(todo)} a telecharger", flush=True)

    lock, done, found = threading.Lock(), [0], [0]

    def work(c):
        try:
            ok = make_cover(c)
        except Exception as e:  # noqa: BLE001  (reseau, image illisible : on reessaiera)
            print(f"  {c} : {e}", file=sys.stderr, flush=True)
            return
        with lock:
            done[0] += 1
            if ok:
                found[0] += 1
            else:
                missing.add(c)
            if done[0] % 100 == 0:
                print(f"  {done[0]}/{len(todo)} ({found[0]} jaquettes)", flush=True)
                MISSING.write_text("\n".join(sorted(missing, key=int)) + "\n")

    with ThreadPoolExecutor(args.threads) as ex:
        list(ex.map(work, todo))
    MISSING.write_text("\n".join(sorted(missing, key=int)) + "\n")

    have = {p.stem for p in COVERS.glob("*.jpg")}
    lines = sorted(f"{t} {c}" for t, c in titles.items() if c in have)
    INDEX.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    print(f"termine : {found[0]} nouvelles jaquettes, {len(have)} jeux en tout, {len(lines)} identifiants dans index.txt")


if __name__ == "__main__":
    main()
