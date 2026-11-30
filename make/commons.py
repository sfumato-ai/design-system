#!/usr/bin/env python3
"""Wikimedia Commons helper for the landing's paintings. Slow on purpose: Commons answers 429 to bursts.

  commons.py search "query" [n]          -> File: titles
  commons.py fetch works.json            -> site/assets/src/<slug>.jpg (≤1600 px) + make/meta/<slug>.json, skips what exists
"""
import html
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site/assets/src"
META = ROOT / "make/meta"
UA = "SfumatoMockup/1.0 (design mockup)"
GAP = 4.0
_last = [0.0]


def get(url, tries=4):
    # [Agent] curl, not urllib: upload.wikimedia.org answered urllib's HTTP/1.1 requests with 429 (Retry-After 120) while the
    # same URL and User-Agent over curl's HTTP/2 came back 200. One request every GAP seconds; on 429 back off 15/30/45 s.
    for k in range(tries):
        wait = _last[0] + GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = subprocess.run(["curl", "-s", "-L", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
        body, code = r.stdout.rsplit(b"\n", 1)
        code = int(code or 0)
        if code == 200:
            return body
        if code == 404:
            return None
        print("  ", code, url.rsplit("/", 1)[-1][:60], flush=True)
        time.sleep(15 * (k + 1))
    return None


def search(q, n=10):
    url = "https://api.wikimedia.org/core/v1/commons/search/page?" + urllib.parse.urlencode({"q": q + " filetype:bitmap", "limit": n})
    return [p["key"] for p in json.loads(get(url))["pages"] if p["key"].startswith("File:")]


def cell(page, tpl):
    m = re.search(rf'id="{tpl}"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    if not m:
        return ""
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", m.group(1), flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def page_meta(title):
    url = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
    raw = get(url)
    if raw is None:
        return None
    # [Agent] Commons escapes underscores in ids/classes as &#95;, so normalise before matching.
    page = raw.decode().replace("&#95;", "_")
    licences = sorted({html.unescape(re.sub(r"<[^>]+>", "", s)).strip() for s in re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', page, re.S)})
    orig = re.search(r'class="fullMedia".*?href="(?:https:)?(//upload\.wikimedia\.org/wikipedia/commons/[^"?]+)', page, re.S)
    return {"title": title, "page": url, "licences": licences,
            "public_domain": any("public domain" in l.lower() or l.upper().startswith("CC0") for l in licences),
            "artist": cell(page, "fileinfotpl_aut")[:200], "work": cell(page, "fileinfotpl_art_title")[:200],
            "date": cell(page, "fileinfotpl_date")[:120], "collection": cell(page, "fileinfotpl_art_gallery")[:200],
            "original": "https:" + html.unescape(orig.group(1)) if orig else None}


def thumb(original, width):
    # [Agent] Commons thumbs live at /thumb/<hash path>/<name>/<W>px-<name>; standard widths (1280, 1920) are cached, odd ones are not.
    head, name = original.rsplit("/", 1)
    t = head.replace("/wikipedia/commons/", "/wikipedia/commons/thumb/") + f"/{name}/{width}px-{name}"
    return t + (".jpg" if name.lower().endswith((".tif", ".tiff")) else "")


def fetch(works):
    SRC.mkdir(parents=True, exist_ok=True)
    META.mkdir(parents=True, exist_ok=True)
    for w in works:
        out, mfile = SRC / f"{w['slug']}.jpg", META / f"{w['slug']}.json"
        if out.exists() and mfile.exists():
            continue
        m = page_meta(w["file"])
        if not m:
            print("MISSING", w["slug"], w["file"], flush=True)
            continue
        mfile.write_text(json.dumps(m, indent=1, ensure_ascii=False))
        if not m["public_domain"] or not m["original"]:
            print("NOT PD / NO URL", w["slug"], m["licences"], flush=True)
            continue
        data = None
        for width in (1920, 1280, 960):
            data = get(thumb(m["original"], width))
            if data:
                break
        if not data:
            print("NO THUMB", w["slug"], flush=True)
            continue
        im = Image.open(BytesIO(data)).convert("RGB")
        im.thumbnail((1600, 1600), Image.LANCZOS)
        im.save(out, quality=92)
        print("ok", w["slug"], im.size, m["licences"], flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "search":
        print("\n".join(search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10)))
    else:
        fetch(json.loads(Path(sys.argv[2]).read_text()))
