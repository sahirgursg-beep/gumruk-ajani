"""Save raw UK Trade Tariff API responses for a heading and a chapter, to design the parser."""
import json, urllib.request, pathlib
out = pathlib.Path("probe"); out.mkdir(exist_ok=True)
for name, url in [("heading_9503", "https://www.trade-tariff.service.gov.uk/api/v2/headings/9503"),
                  ("heading_8471", "https://www.trade-tariff.service.gov.uk/api/v2/headings/8471"),
                  ("chapter_95", "https://www.trade-tariff.service.gov.uk/api/v2/chapters/95"),
                  ("commodity_9503007000", "https://www.trade-tariff.service.gov.uk/api/v2/commodities/9503007000"),
                  ("heading_0101", "https://www.trade-tariff.service.gov.uk/api/v2/headings/0101")]:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "LoadAndDuty data pipeline (loadandduty.com)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        (out / f"{name}.json").write_bytes(r.read())
    print("saved", name)
