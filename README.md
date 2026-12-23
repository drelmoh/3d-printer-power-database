# 3D Printer Power Database

The average power each 3D printer uses while printing, organized by company, with sources for every printer.

- **[Browse by company](COMPANIES.md)**
- [printers.csv](printers.csv) opens in Excel or Google Sheets
- [printers.json](printers.json) is the main data file, for apps and websites
- [printer-power.json](printer-power.json) is a small version of the data that loads fast in web pages
- [How the numbers were made](METHOD.md)

## What the types mean

| Type | Meaning |
|---|---|
| Official | Published by the company that makes the printer |
| Measured | Measured by a reviewer or owner, and read on their own page |
| Second-hand | A reading reported by another site, or read from a search excerpt |
| Estimate | Not measured. Usually worked out from bed size, and often off by 30 W or more. Shown with a ~ |
| Unknown | No reading found, and an estimate would not be fair |

Most printers have never had their average power published, so most rows are estimates. Check the type before you rely on a number.

Averages are for PLA where the source says so. Hotter materials like ABS use more.

## Add a reading

1. Plug the printer into a power meter and print for at least an hour.
2. Divide the kWh used by the hours, then multiply by 1000. That gives the average watts.
3. Add it to that printer's `readings` in `printers.json` with a link, and update `average_watts` and `confidence`.
4. Run `python3 build.py` to rebuild the CSV, the small data file and the company pages.
