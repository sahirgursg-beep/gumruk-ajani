"""Harmonized Tariff Schedule of the United States from the USITC REST API (public domain).

  python pipelines/usitc_hts.py <out_dir>
Writes <out_dir>/ch/NN.json (one file per chapter), <out_dir>/search.json and <out_dir>/meta.json.

Row format in chapter files: [code, level, description, general, special, column2, units, notes, inherited]
  level: indent in the schedule (0 = heading)
  inherited: 1 when the rates were taken from the 8-digit line above a 10-digit statistical line
"""
import json, re, sys, urllib.request
from pathlib import Path

API = "https://hts.usitc.gov/reststop"
UA = "Mozilla/5.0 (compatible; LoadAndDutyBot/1.0; +https://loadandduty.com/about/)"
MIN_ROWS = 30000


def get(url, timeout=180):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", s).strip()


def notes_of(fn):
    out = []
    for f in fn or []:
        v = clean(f.get("value"))
        if v and v not in out:
            out.append(v)
    return out


def build(rows):
    stack = []          # (indent, description) of ancestors, including unnumbered "superior" rows
    rated = {}          # 8-digit code -> (general, special, other)
    chapters, search = {}, []
    for r in rows:
        ind = int(r.get("indent") or 0)
        desc = clean(r.get("description"))
        while stack and stack[-1][0] >= ind:
            stack.pop()
        code = (r.get("htsno") or "").strip()
        path = [d for _, d in stack]
        stack.append((ind, desc))
        if not code:
            continue
        ch = code[:2]
        g, sp, o = clean(r.get("general")), clean(r.get("special")), clean(r.get("other"))
        inh = 0
        if len(code) == 13 and not (g or sp or o):  # 10-digit statistical line: rates live on the 8-digit line
            g, sp, o = rated.get(code[:10], ("", "", ""))
            inh = 1 if (g or sp or o) else 0
        if len(code) == 10 and (g or sp or o):
            rated[code] = (g, sp, o)
        units = ", ".join(u for u in (r.get("units") or []) if u)
        chapters.setdefault(ch, []).append([code, ind, desc, g, sp, o, units, notes_of(r.get("footnotes")), inh])
        if len(code) >= 10 and (g or inh):
            ctx = " › ".join(p.rstrip(":") for p in path[-2:])
            search.append([code, (ctx + " › " if ctx else "") + desc])
    return chapters, search


def main(out):
    out = Path(out)
    rel = [x for x in get(f"{API}/releaseList", 60) if x.get("status") == "current"]
    release = rel[0]["description"] if rel else "current"
    rows = get(f"{API}/exportList?from=0101&to=9999&format=JSON&styles=false")
    if len(rows) < MIN_ROWS:
        raise SystemExit(f"only {len(rows)} rows; not publishing")
    chapters, search = build(rows)
    if len(chapters) < 95 or len(search) < 15000:
        raise SystemExit(f"{len(chapters)} chapters, {len(search)} searchable lines; not publishing")
    (out / "ch").mkdir(parents=True, exist_ok=True)
    for ch, rs in chapters.items():
        (out / "ch" / f"{ch}.json").write_text(json.dumps(rs, ensure_ascii=False, separators=(",", ":")))
    (out / "search.json").write_text(json.dumps(search, ensure_ascii=False, separators=(",", ":")))
    meta = {"release": release, "rows": len(rows), "chapters": len(chapters), "lines": len(search)}
    (out / "meta.json").write_text(json.dumps(meta))
    print(meta)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hts")
