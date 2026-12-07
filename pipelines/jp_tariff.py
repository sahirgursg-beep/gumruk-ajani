#!/usr/bin/env python3
"""Japan's Tariff Schedule (Statistical Code for Import), English edition, by heading.

Source: Japan Customs, https://www.customs.go.jp/english/tariff/ (one HTML page per chapter, a new
dated folder after each amendment). Codes are 9 digits: 6-digit HS + 3-digit statistical code.
Writes data/jp-tariff/headings.json:

  {"source", "edition", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.000", "desc", "path", "unit", "duty", "general", "temporary", "wto",
       "eu", "uk", "cptpp", "jp_us", "china_rcep", "korea_rcep"}]}}}

"duty" is the rate a WTO member such as the U.S. normally pays: the WTO rate when it is printed
without parentheses (parentheses mean it is not applied), otherwise the temporary rate if any,
otherwise the general rate. Rates on an HS row apply to its statistical lines unless they have
their own. Japan Customs notes the English edition is for reference; the Japanese text governs.
"""
import html
import json
import os
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://www.customs.go.jp/english/tariff/"
OUT = Path(os.environ.get("JP_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "jp-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"
KEEP = {"General": "general", "Temporary": "temporary", "WTO": "wto", "EU": "eu", "UK": "uk", "CPTPP": "cptpp",
        "JP-US": "jp_us", "China (RCEP)": "china_rcep", "Korea (RCEP)": "korea_rcep"}


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def cells(row):
    return [(m.group(1) or "", text(m.group(2))) for m in re.finditer(r"<t[dh]([^>]*)>(.*?)</t[dh]>", row, re.S)]


def header_names(page):
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cs = [c for _, c in cells(row)]
        if cs and cs[0] == "H.S.code":
            return cs[2:]
    return []


def applied(r):
    wto = r.get("wto", "")
    if wto and not wto.startswith("("):
        return wto
    return r.get("temporary") or r.get("general") or ""


def clean_desc(s):
    return re.sub(r"^(?:\d+\s+|[-–]\s*)+", "", s).strip().rstrip(":").strip()


def parse_chapter(page):
    names = header_names(page)
    out, head, hs_row, hs_rates, groups = {}, None, None, {}, []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cs = cells(row)
        attrs = [a for a, _ in cs]
        vals = [v for _, v in cs]
        ci = next((i for i, a in enumerate(attrs) if "CSTNO" in a), None)
        if ci is None or ci + 2 >= len(vals):
            continue
        hs, stat, desc = vals[ci], vals[ci + 1], vals[ci + 2]
        rest = vals[ci + 3:]
        rates = {KEEP[n]: rest[i] for i, n in enumerate(names) if n in KEEP and i < len(rest) and rest[i]}
        unit = rest[len(names)] if len(rest) > len(names) else ""
        d = re.sub(r"\D", "", hs)
        if len(d) == 4:                       # heading row "94.03"
            head = d
            out.setdefault(head, {"desc": clean_desc(desc), "lines": []})
            groups, hs_row, hs_rates = [], None, {}
            continue
        if len(d) == 6:                       # HS subheading row
            hs_row, hs_rates = d, rates
            # group text applies to the run of subheadings sharing its first 5 digits
            groups = [[g[0], g[1], g[2] or d[:5]] for g in groups if g[0] == "g"]
            groups = [g for g in groups if g[2] == d[:5]]
            if not stat:
                groups.append(["hs", clean_desc(desc), d[:5]])
                continue
        elif not d and not stat:              # group text without a code
            if desc:
                groups = []
                groups.append(["g", clean_desc(desc), None])
            continue
        if not stat or hs_row is None:
            continue
        code6 = d if len(d) == 6 else hs_row
        h = code6[:4]
        out.setdefault(h, {"desc": "", "lines": []})
        merged = {**hs_rates, **rates}
        line = {"code": f"{code6[:4]}.{code6[4:]}.{stat}", "desc": clean_desc(desc),
                "path": [g[1] for g in groups], "unit": unit or None}
        line.update(merged)
        line["duty"] = applied(merged)
        out[h]["lines"].append(line)
        if len(d) == 6:                       # a one-line subheading closes its own group
            hs_row = d
    return {h: v for h, v in out.items() if v["lines"]}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as ex:  # noqa: BLE001
            if i == tries - 1:
                raise
            print(f"retry {url}: {ex}", file=sys.stderr)
            time.sleep(5 * (i + 1))


def main():
    folders = sorted(set(re.findall(r"(\d{4}_\d{2}_\d{2})/index", get(BASE))))
    if not folders:
        sys.exit("no edition folders found")
    ed = folders[-1]
    heads = {}
    for ch in range(1, 98):
        if ch == 77:
            continue
        try:
            heads.update(parse_chapter(get(f"{BASE}{ed}/data/e_{ch:02d}.htm")))
        except Exception as ex:  # noqa: BLE001
            print(f"chapter {ch}: {ex}", file=sys.stderr)
        time.sleep(0.5)
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"edition {ed}: {len(heads)} headings, {lines} lines")
    if len(heads) < 1000 or lines < 7000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": BASE, "edition": ed, "fetched": fetched,
           "note": "English edition for reference; the Japanese text governs. Consumption tax (10%) not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
