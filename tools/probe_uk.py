import json, urllib.request
H = {"User-Agent": "LoadAndDuty data check", "Accept": "application/json"}
for u in ["https://www.trade-tariff.service.gov.uk/uk/api/subheadings/9503000000-80",
          "https://www.trade-tariff.service.gov.uk/uk/api/headings/9503",
          "https://www.trade-tariff.service.gov.uk/uk/api/commodities/9503007000",
          "https://www.trade-tariff.service.gov.uk/api/v2/headings/9503"]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40)
        d = json.loads(r.read())
        inc = d.get("included", [])
        coms = [(x["attributes"].get("goods_nomenclature_item_id"), x["attributes"].get("description","")[:60], x["attributes"].get("leaf")) for x in inc if x.get("type") == "commodity"][:8]
        print("OK", r.status, u, "keys", list(d.get("data", {}).get("attributes", {}).keys())[:12])
        print("  types", sorted({x.get("type") for x in inc}))
        for c in coms: print("  COM", c)
        ms = [x for x in inc if x.get("type") == "duty_expression"][:3]
        for m in ms: print("  DUTY", m["attributes"].get("base"), m["attributes"].get("formatted_base"))
    except Exception as ex:
        print("ERR", u, ex)
