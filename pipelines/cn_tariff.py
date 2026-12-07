#!/usr/bin/env python3
"""Customs Tariff of the People's Republic of China (中华人民共和国进出口税则), import part, by heading.

Source: the annual tariff published by the Customs Tariff Commission of the State Council
(国务院关税税则委员会) on the Ministry of Finance site, as a PDF. 2026 edition: 税委会公告2025年第12号,
8,972 eight-digit tariff lines. The PDF is converted with `pdftotext -layout` (poppler-utils).
Writes data/cn-tariff/headings.json:

  {"source", "edition", "fetched", "headings": {"9403": {"desc", "lines": [
      {"code": "9403.10.00", "desc": "办公室用金属家具", "path": [...], "mfn": "0", "provisional": "",
       "duty": "0", "general": "100"}]}}}

mfn is the most-favoured-nation rate in %; provisional is the MFN provisional rate (暂定税率, printed with
a leading △ in the MFN column) where one applies; duty is the rate applied to MFN origins such as the
U.S. before any additional tariffs. general is the 普通税率 for countries without MFN treatment.
Additional tariffs on U.S.-origin goods are not included.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

EDITIONS = {
    "2026": "https://gss.mof.gov.cn/gzdt/zhengcefabu/202512/P020251231607833453633.pdf",
}
NOTICE = "https://gss.mof.gov.cn/gzdt/zhengcefabu/202512/t20251231_3981044.htm"
OUT = Path(os.environ.get("CN_TARIFF_DIR", Path(__file__).resolve().parent.parent / "data" / "cn-tariff"))
UA = "Mozilla/5.0 (compatible; LoadAndDuty data pipeline; https://loadandduty.com/)"

CODE = re.compile(r"^\s*(\d+)\s+(\d{4}\.\d{4})\s+(.*)$")
HEAD = re.compile(r"^\s{2,}(\d{2}\.\d{2})\s+(\S.*?)\s*$")
GROUP = re.compile(r"^\s{6,}(-+)(\S.*?)\s*$")
CJK = re.compile(r"[\u4e00-\u9fff]")
RATE = re.compile(r"^(?:\d+(?:\.\d+)?|/|从量.*|.*元.*)$")


def _cont(raw):
    """A wrapped piece of a description: CJK text in the description column, no codes or country tags."""
    t = raw.strip()
    if not t or not CJK.search(t) or re.search(r"[A-Za-z0-9]", t) or t.startswith("-"):
        return None
    indent = len(raw) - len(raw.lstrip())
    if indent > 40:
        return None
    return t.split("  ")[0]


def parse(text):
    out, head, groups, last, last_kind = {}, None, [], None, None
    for raw in text.splitlines():
        m = CODE.match(raw)
        if m:
            _, code, rest = m.groups()
            d = code.replace(".", "")
            h = d[:4]
            if head != h:
                head = h
                out.setdefault(h, {"desc": "", "lines": []})
                groups = []
            parts = re.split(r"\s{2,}", rest.strip())
            desc = parts[0]
            lvl = len(re.match(r"^-*", desc).group(0))
            groups = [g for g in groups if g[0] < lvl]
            line = {"code": f"{d[:4]}.{d[4:6]}.{d[6:]}", "desc": desc.lstrip("-"), "path": [g[1] for g in groups],
                    "mfn": "", "duty": "", "general": ""}
            if len(parts) > 1:
                _rates(line, parts[1:])
            out[h]["lines"].append(line)
            last, last_kind = line, "line"
            continue
        if raw.strip().startswith("序号"):
            continue
        m = HEAD.match(raw)
        if m and not CODE.match(raw):
            h = m.group(1).replace(".", "")
            head = h
            out.setdefault(h, {"desc": "", "lines": []})
            out[h]["desc"] = m.group(2).rstrip("：:")
            groups, last, last_kind = [], out[h], "head"
            continue
        m = GROUP.match(raw)
        if m and head and CJK.search(m.group(2)):
            lvl = len(m.group(1))
            groups = [g for g in groups if g[0] < lvl] + [[lvl, m.group(2).split("  ")[0].rstrip("：:")]]
            last, last_kind = groups[-1], "group"
            continue
        # a pending line whose rates sit on a following row, behind the rest of its description
        if last_kind == "line" and not last["mfn"]:
            parts = re.split(r"\s{2,}", raw.strip())
            if len(parts) > 1 and RATE.match(parts[1].split()[0] if parts[1] else ""):
                if CJK.search(parts[0]) and not re.search(r"[A-Za-z]", parts[0]):
                    last["desc"] += parts[0]
                _rates(last, parts[1:])
                continue
        piece = _cont(raw)
        if piece and last is not None:
            if last_kind == "line":
                last["desc"] += piece
            elif last_kind == "head":
                last["desc"] += piece
            elif last_kind == "group":
                last[1] += piece
    for v in out.values():
        v["desc"] = v["desc"].rstrip("：:")
        for ln in v["lines"]:
            ln["desc"] = ln["desc"].rstrip("：:")
            ln["path"] = [p.rstrip("：:") for p in ln["path"]]
    return {h: v for h, v in out.items() if v["lines"]}


def _rates(line, parts):
    toks = " ".join(parts).replace("△", "∆").split()
    if toks:
        first = toks[0]
        if "∆" in first:
            mfn, prov = first.split("∆", 1)
            line["mfn"], line["provisional"] = mfn or "", prov
        else:
            line["mfn"] = first
        line["duty"] = line.get("provisional") or line["mfn"]
    nums = [t for t in toks if re.fullmatch(r"\d+(?:\.\d+)?", t)]
    line["general"] = nums[-1] if len(nums) > 1 else ""


def main():
    ed = max(EDITIONS)
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "cn.pdf"
        req = urllib.request.Request(EDITIONS[ed], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=600) as r:
            pdf.write_bytes(r.read())
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    heads = parse(txt)
    lines = sum(len(v["lines"]) for v in heads.values())
    print(f"edition {ed}: {len(heads)} headings, {lines} lines")
    if len(heads) < 1000 or lines < 8000:
        sys.exit("Too little data; not writing.")
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "headings.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    fetched = old.get("fetched") if old.get("headings") == heads else date.today().isoformat()
    doc = {"source": NOTICE, "file": EDITIONS[ed], "edition": ed, "fetched": fetched,
           "note": "MFN, provisional and general rates from the annual tariff. Tariff quotas and additional "
                   "tariffs on U.S.-origin goods are not included; VAT (13%/9%) not included.",
           "headings": dict(sorted(heads.items()))}
    path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
