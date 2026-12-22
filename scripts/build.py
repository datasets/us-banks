"""Build data/annual.csv and data/by-state.csv from archive/.
    python3 scripts/build.py        (standard library only)

Stops if columns change, a year is missing, a key repeats, the states don't add up to the national
number of banks, or a list looks cut short. What the FDIC does not report stays blank, never 0.
"""
import collections, csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
NATION = "All States and Territories"
# totals, and "Pacific Islands", which repeats Guam and its neighbours
AGGREGATES = {NATION, "U.S. States and DC", "U.S. Territories", "Pacific Islands"}
NAMES = {"District Of Columbia": "District of Columbia", "Virgin Islands Of The U.S.": "US Virgin Islands"}
NEED = {"YEAR", "STNAME", "CB_SI", "BANKS", "COUNT", "UNIT", "BRANCHIN", "BRANCHES", "New_Char", "newcount",
        "UNASSIST", "combos", "tomerg", "ASSET"}
COMMERCIAL, SAVINGS = {"N", "NM", "SM"}, {"SB", "SA", "SL", "SI"}
FIRST, FIRST_SAVINGS = 1934, 1984  # savings institutions, new charters and mergers start in 1984


def check(ok, msg):
    if not ok:
        raise SystemExit(f"build: {msg}")


def load(name):
    d = json.loads((ROOT / "archive" / name).read_text())
    rows = [r["data"] for r in d["data"]]
    if "limit" in d["meta"]["parameters"] and d["meta"]["parameters"]["limit"] != "0":
        check(d["meta"]["total"] == len(rows), f"{name}: {len(rows)} rows of {d['meta']['total']}")
    check(rows, f"{name}: empty")
    return rows


def num(row, col):
    return int(row[col]) if row[col] not in ("", None) else 0


def millions(row):
    v = num(row, "ASSET")  # thousands of dollars
    return round(v / 1000) if v else ""


with open(ROOT / "archive" / "summary.csv", newline="") as f:
    rows = list(csv.DictReader(f))
check(rows and NEED <= set(rows[0]), f"summary.csv columns changed: {sorted(NEED - set(rows[0] if rows else []))}")
check(8000 < len(rows) < 10000, f"summary.csv has {len(rows)} rows")
S = {}
for r in rows:
    key = (int(r["YEAR"]), r["CB_SI"], r["STNAME"])
    check(key not in S, f"repeated {key}")
    S[key] = r
years = sorted({k[0] for k in S})
check(years == list(range(FIRST, years[-1] + 1)) and years[-1] >= 2025, f"years {years[0]}-{years[-1]} have gaps")

failures = {}
for r in load("failures-by-year.json"):
    failures[int(r["FAILYR"])] = int(r.get("count_RESTYPE_FAILURE", 0))
check(sum(v for y, v in failures.items() if y <= 2025) >= 3500, "too few failures")

bridges = collections.Counter()
for r in load("bridge-banks.json"):
    kind = "CB" if r["BKCLASS"] in COMMERCIAL else "SI" if r["BKCLASS"] in SAVINGS else None
    check(kind, f"bridge bank class {r['BKCLASS']}")
    year = int(r["ESTYMD"][-4:])
    bridges[year, kind, NATION] += 1
    bridges[year, kind, r["STNAME"]] += 1

affiliates = collections.Counter()
for r in load("affiliate-mergers.json"):
    if r["OUT_CLASS"] in COMMERCIAL | SAVINGS:  # leaves out uninsured trust companies
        affiliates[int(r["EFFDATE"][:4])] += 1


def charters(year, kind, place):
    if year < FIRST_SAVINGS:
        return ""
    raw = num(S[year, kind, place], "New_Char" if kind == "CB" else "newcount")
    return max(0, raw - bridges[year, kind, place])


annual, states = [], []
for y in years:
    cb = S.get((y, "CB", NATION))
    si = S.get((y, "SI", NATION))
    check(cb, f"no commercial banks in {y}")
    check((si is not None) == (y >= FIRST_SAVINGS), f"savings institutions in {y}")
    banks = num(cb, "BANKS")
    check(1000 < banks < 20000 and num(cb, "ASSET") > 0, f"commercial banks {y}")
    has_branches = num(cb, "BRANCHES") > 0  # none given for 1934
    if has_branches:
        check(num(cb, "UNIT") + num(cb, "BRANCHIN") == banks, f"{y}: banks with and without branches don't add up")
    thrifts = num(si, "COUNT") if si else ""
    check(not si or thrifts > 0, f"savings institutions {y}")
    annual.append({
        "year": y, "commercial_banks": banks, "savings_institutions": thrifts,
        "all_institutions": banks + thrifts if si else "",
        "commercial_bank_branches": num(cb, "BRANCHES") if has_branches else "",
        "new_commercial_banks": charters(y, "CB", NATION), "new_savings_institutions": charters(y, "SI", NATION),
        "mergers": num(cb, "UNASSIST") + num(si, "combos") + num(si, "tomerg") + affiliates[y] if si else "",
        "failures": failures.get(y, 0),
        "commercial_bank_assets_usd_millions": millions(cb),
        "savings_institution_assets_usd_millions": millions(si) if si else ""})

    places = sorted({k[2] for k in S if k[0] == y} - AGGREGATES)
    tot = collections.Counter()
    for p in places:
        c, s = S.get((y, "CB", p)), S.get((y, "SI", p))
        nc = num(c, "BANKS") if c else 0
        ns = num(s, "COUNT") if s else 0
        tot["CB"] += nc
        tot["SI"] += ns
        if nc + ns == 0:  # territories with no bank of their own that year
            continue
        states.append({
            "year": y, "state": NAMES.get(p, p), "commercial_banks": nc,
            "savings_institutions": ns if si else "",
            "new_commercial_banks": charters(y, "CB", p) if c else "",
            "commercial_bank_assets_usd_millions": millions(c) if c else "",
            "savings_institution_assets_usd_millions": millions(s) if s else ""})
    check(tot["CB"] == banks, f"{y}: states have {tot['CB']} commercial banks, nation {banks}")
    check(not si or tot["SI"] == thrifts, f"{y}: states have {tot['SI']} savings institutions, nation {thrifts}")

for name, data in (("annual", annual), ("by-state", states)):
    keys = [(r["year"], r.get("state")) for r in data]
    check(len(keys) == len(set(keys)), f"{name}: repeated key")
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"data/{name}.csv: {len(data)} rows, {years[0]}-{years[-1]}")
