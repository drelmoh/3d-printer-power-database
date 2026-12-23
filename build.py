import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
LABELS = {
    "official": "Official",
    "measured": "Measured",
    "secondhand": "Second-hand",
    "estimate": "Estimate",
    "unknown": "Unknown",
}
RANK = {"official": 0, "measured": 1, "secondhand": 2}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def cell(text):
    return str(text).replace("|", "\\|")


def link(source):
    return f"[{cell(source['title'])}]({source['url']})"


def size(printer):
    if not printer["bed_mm"]:
        return ""
    x, y = printer["bed_mm"]
    return f"{x} mm round" if printer["round_bed"] else f"{x} x {y} mm"


def other_materials(printer):
    parts = []
    for r in printer["readings"]:
        if r["material"] not in ("PLA", "not stated"):
            parts.append(f"{r['material']} {r['watts']:g} W")
    return ", ".join(dict.fromkeys(parts))


def power_sources(printer):
    grouped = {}
    for r in printer["readings"]:
        material = "" if r["material"] == "not stated" else f"{r['material']} "
        note = f" ({r['note']})" if r["note"] else ""
        grouped.setdefault((link(r), note), []).append(f"{material}{r['watts']:g} W")
    out = [f"{url}: {', '.join(values)}{note}" for (url, note), values in grouped.items()]
    if printer["confidence"] == "estimate":
        out.append(f"[{printer['basis']}](../METHOD.md#estimates)")
        out += [link(s) for s in printer.get("estimated_from", [])]
    if printer["confidence"] == "unknown" and printer["basis"]:
        out.append(printer["basis"])
    return "<br>".join(out)


def watts(printer):
    w = printer["average_watts"]
    if w is None:
        return "Unknown"
    return f"~{w} W" if printer["confidence"] == "estimate" else f"{w} W"


def main():
    data = json.loads((ROOT / "printers.json").read_text(encoding="utf-8"))
    printers = data["printers"]
    companies = {}
    for p in printers:
        companies.setdefault(p["company"], []).append(p)

    folder = ROOT / "companies"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.md"):
        old.unlink()

    for name, items in companies.items():
        lines = [
            f"# {name}",
            "",
            "[All companies](../COMPANIES.md)",
            "",
            "| Printer | Average power (PLA) | Type | Other materials | Bed | Power sources | Listed in |",
            "|---|---|---|---|---|---|---|",
        ]
        for p in items:
            lines.append(
                "| "
                + " | ".join(
                    [
                        cell(p["model"]),
                        watts(p),
                        LABELS[p["confidence"]],
                        other_materials(p),
                        size(p),
                        power_sources(p),
                        "<br>".join(link(s) for s in p["listed_in"]),
                    ]
                )
                + " |"
            )
        (folder / f"{slug(name)}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    totals = Counter(p["confidence"] for p in printers)
    lines = [
        "# Companies",
        "",
        f"{len(printers)} printers from {len(companies)} companies.",
        "",
        "| Type | Printers |",
        "|---|---|",
    ]
    lines += [f"| {LABELS[k]} | {totals[k]} |" for k in LABELS]
    lines += ["", "| Company | Printers | With a real reading |", "|---|---|---|"]
    for name, items in companies.items():
        real = sum(p["confidence"] in ("official", "measured", "secondhand") for p in items)
        lines.append(f"| [{cell(name)}](companies/{slug(name)}.md) | {len(items)} | {real or ''} |")
    (ROOT / "COMPANIES.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with open(ROOT / "printers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company", "model", "average_watts", "type", "other_materials", "bed_x_mm", "bed_y_mm", "height_mm", "round_bed", "basis", "power_sources", "listed_in"])
        for p in printers:
            x, y = p["bed_mm"] or ("", "")
            urls = [r["url"] for r in p["readings"]] + [s["url"] for s in p.get("estimated_from", [])]
            w.writerow([
                p["company"], p["model"], p["average_watts"] if p["average_watts"] is not None else "",
                p["confidence"], other_materials(p), x, y, p["height_mm"] or "", p["round_bed"], p["basis"],
                " ; ".join(dict.fromkeys(urls)), " ; ".join(s["url"] for s in p["listed_in"]),
            ])

    write_compact(printers)


def write_compact(printers):
    sources, rows = [], []
    for p in printers:
        if p["average_watts"] is None:
            continue
        main_reading = next(
            (r for r in p["readings"] if r["type"] == p["confidence"] and r["material"] in ("PLA", "not stated")), None
        )
        url = main_reading["url"] if main_reading else ""
        if url and url not in sources:
            sources.append(url)
        others = {}
        for r in p["readings"]:
            if r["material"] in ("PLA", "not stated"):
                continue
            if r["url"] not in sources:
                sources.append(r["url"])
            best = others.get(r["material"])
            if best is None or RANK[r["type"]] < RANK[best[1]]:
                others[r["material"]] = [round(r["watts"]), r["type"], sources.index(r["url"])]
        material = "" if main_reading and main_reading["material"] == "not stated" else "PLA"
        rows.append([
            p["company"], p["model"], p["average_watts"], p["confidence"], material,
            sources.index(url) if url else -1,
            0 if p["confidence"] != "estimate" or p["basis"] == "Estimated from bed size" else 1,
            others,
        ])
    compact = {"version": 1, "sources": sources, "printers": rows}
    (ROOT / "printer-power.json").write_text(
        json.dumps(compact, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
