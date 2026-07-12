import json

def write_json_report(page_data, filename="report.json"):
    sites = sorted(page_data.values(), key=lambda p: p["url"])
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(sites, f, indent=2)
