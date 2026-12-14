#!/usr/bin/env python3
"""Update the Google Scholar numbers in _variables.yml from the public profile.

Scholar has no API and may block automated requests (CAPTCHA, error banner). If the
page cannot be read or looks wrong, nothing is changed and the script exits 0, so a
blocked run never overwrites the numbers with garbage.
"""
import re, sys, urllib.request, datetime

USER = "ebOBIL4AAAAJ"
VARS = "_variables.yml"
URL = f"https://scholar.google.com/citations?user={USER}&hl=en"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (kierczak-website)"})
try:
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
except Exception as e:
    print(f"Scholar not reachable ({e}); leaving {VARS} unchanged."); sys.exit(0)

# Table order: citations, since-2021 citations, h, since-2021 h, i10, since-2021 i10. "All" = every other cell.
cells = re.findall(r'gsc_rsb_std">(\d+)<', html)
if len(cells) != 6:
    print("Metrics table not found (likely blocked); leaving file unchanged."); sys.exit(0)
cit, h, i10 = int(cells[0]), int(cells[2]), int(cells[4])

txt = open(VARS, encoding="utf-8").read()
old = {k: re.search(rf'{k}: "([^"]*)"', txt).group(1) for k in ("citations", "h_index", "i10_index")}
new = {"citations": f"{cit:,}", "h_index": str(h), "i10_index": str(i10)}
# Sanity: citations only grow, and a sudden fall or jump means a misparse.
prev = int(old["citations"].replace(",", ""))
if not (prev <= cit <= prev * 1.5 + 50):
    print(f"Implausible citation count {cit} (was {prev}); leaving file unchanged."); sys.exit(0)
if new == old:
    print("Scholar numbers unchanged."); sys.exit(0)

asof = datetime.date.today().strftime("%B %Y")
for k, v in new.items():
    txt = re.sub(rf'({k}: )"[^"]*"', rf'\g<1>"{v}"', txt)
txt = re.sub(r'(asof: )"[^"]*"', rf'\g<1>"{asof}"', txt)
open(VARS, "w", encoding="utf-8").write(txt)
print(f"Updated: {old} -> {new}, as of {asof}")
