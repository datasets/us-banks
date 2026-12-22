"""Download the FDIC's annual banking summary, and three small lists that complete it, into archive/.
    python3 scripts/fetch.py        (standard library only)

Writes, as returned by the FDIC BankFind Suite API (https://api.fdic.gov/banks/docs/):
  summary.csv             Historical Statistics on Banking: year x state x commercial bank / savings institution
  failures-by-year.json   number of failures a year, from the list of failed banks
  bridge-banks.json       temporary banks the FDIC set up itself; its own page takes them out of "new charters"
  affiliate-mergers.json  mergers between sister banks, which the summary table leaves out (separate code since 2020)
and archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, json, pathlib, time, urllib.parse, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
API = "https://api.fdic.gov/banks/"
FIELDS = "YEAR,STNAME,CB_SI,BANKS,COUNT,UNIT,BRANCHIN,BRANCHES,New_Char,newcount,UNASSIST,combos,tomerg,ASSET"
FILES = {
    "summary.csv": ("summary", {"fields": FIELDS, "sort_by": "YEAR", "sort_order": "ASC", "limit": 10000, "format": "csv"}),
    "failures-by-year.json": ("failures", {"agg_by": "FAILYR", "agg_term_fields": "RESTYPE", "agg_limit": 300, "limit": 0}),
    "bridge-banks.json": ("institutions", {"filters": "CHANGEC1:216", "fields": "CERT,NAME,ESTYMD,STNAME,BKCLASS", "limit": 1000}),
    "affiliate-mergers.json": ("history", {"filters": "CHANGECODE:224", "fields": "OUT_CERT,OUT_INSTNAME,ACQ_INSTNAME,EFFDATE,OUT_CLASS", "limit": 10000}),
}

ARCHIVE.mkdir(exist_ok=True)
files = []
for name, (endpoint, params) in FILES.items():
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)
    (ARCHIVE / name).write_bytes(body)
    print(f"{name}: {len(body)} bytes")
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    time.sleep(1)
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
