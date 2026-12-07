#!/usr/bin/env python3
"""Status of every official tariff feed, for the change pages and the app: data/status.json (not committed).

For each market: the official source, the number of tariff lines, when the data last changed (fetched), and from
the GitHub Actions API the time of the last run, its result and the last successful check. A market is "stale"
when its last successful check is older than twice its schedule. Run in the site build with GITHUB_TOKEN.
"""
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETS = [  # key, name, workflow file, expected days between checks
    ("tr", "Türkiye", "tr-tariff.yml", 7), ("eu", "European Union", "eu-tariff.yml", 7), ("uk", "United Kingdom", "uk-tariff.yml", 7),
    ("ca", "Canada", "ca-tariff.yml", 7), ("jp", "Japan", "jp-tariff.yml", 7), ("kr", "South Korea", "kr-tariff.yml", 31),
    ("cn", "China", "cn-tariff.yml", 31), ("vn", "Vietnam", "vn-tariff.yml", 7), ("mx", "Mexico", "mx-tariff.yml", 31),
    ("br", "Brazil", "br-tariff.yml", 7), ("gcc", "Gulf Cooperation Council", "gcc-tariff.yml", 31),
    ("za", "Southern African Customs Union", "za-tariff.yml", 7), ("nz", "New Zealand", "nz-tariff.yml", 7),
    ("no", "Norway", "no-tariff.yml", 7),
]


def runs(repo, wf, token):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/workflows/{wf}/runs?per_page=20",
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read()).get("workflow_runs", [])


def summarise(key, name, wf, days, doc, rs, now):
    done = [r for r in rs if r.get("status") == "completed"]
    ok = [r for r in done if r.get("conclusion") == "success"]
    last_ok = ok[0]["updated_at"] if ok else None
    age = (now - datetime.fromisoformat(last_ok.replace("Z", "+00:00"))).days if last_ok else None
    lines = sum(len(v["lines"]) for v in (doc or {}).get("headings", {}).values())
    return {"key": key, "name": name, "source": (doc or {}).get("source", ""), "lines": lines,
            "headings": len((doc or {}).get("headings", {})), "data_changed": (doc or {}).get("fetched"),
            "last_run": done[0]["updated_at"] if done else None, "last_result": done[0]["conclusion"] if done else None,
            "last_ok": last_ok, "every_days": days, "stale": age is None or age > 2 * days}


def main():
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "sahirgursg-beep/gumruk-ajani")
    now = datetime.now(timezone.utc)
    out = []
    for key, name, wf, days in MARKETS:
        f = ROOT / "data" / f"{key}-tariff" / "headings.json"
        doc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
        try:
            rs = runs(repo, wf, token) if token else []
        except Exception as ex:  # noqa: BLE001 - status is best effort
            print(f"{key}: {ex}")
            rs = []
        out.append(summarise(key, name, wf, days, doc, rs, now))
    status = {"generated": now.isoformat(timespec="minutes"), "markets": out}
    (ROOT / "data" / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
    print(", ".join(f"{m['key']}:{'STALE' if m['stale'] else 'ok'}" for m in out))


if __name__ == "__main__":
    main()
