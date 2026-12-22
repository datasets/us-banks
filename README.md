The United States had about 3,800 commercial banks insured by the Federal Deposit Insurance Corporation (FDIC) at the end of 2025. In 1984 it had 14,500. This dataset counts the country's insured banks every year since 1934, with their branches, assets, new charters, mergers and failures.

Updated annually, after the FDIC adds a new year (see Upkeep).

## What stands out

- **Fifty steady years, then a collapse.** From 1934 to 1984 there were always between 13,000 and 14,500 commercial banks. The number has fallen every year since, by almost three-quarters in all.
- **Mergers did most of it, not failures.** Since 1984 about 15,400 banks and savings institutions have merged into another, against about 2,900 that failed.
- **New banks have nearly dried up.** Almost 400 commercial banks were chartered in 1984, and about 170 a year on average up to 2007. The 16 years from 2010 to 2025 brought fewer than 90 between them. In 2014 and 2016 there were none.
- **The branches stayed.** Commercial banks had about 42,000 branches in 1984 and 69,000 in 2025, after a peak of 83,000 in 2012. The average bank went from 3 branches to 18.
- **Texas went from about 1,850 commercial banks to 330** between 1984 and 2025, and still has more than any other state.

## Data

### data/annual.csv

One row per year since 1934. Counts and assets are at 31 December.

- `commercial_banks`, `savings_institutions`, `all_institutions`: insured institutions. Savings institutions are savings banks and savings and loan associations.
- `commercial_bank_branches`: branches, not counting head offices.
- `new_commercial_banks`, `new_savings_institutions`: institutions chartered that year.
- `mergers`: institutions merged into another without government help.
- `failures`: institutions that failed, not counting those kept open with government help. For the name, date and cost of each one, see [US bank failures](https://datahub.io/core/us-bank-failures).
- `commercial_bank_assets_usd_millions`, `savings_institution_assets_usd_millions`: total assets, not adjusted for inflation.

### data/by-state.csv

Banks, new commercial banks and assets by state and territory of the head office.

## Caveats

- **Savings institutions, new charters and mergers start in 1984.** Earlier years are blank, because the FDIC's table doesn't have them. Compare totals only from 1984 on.
- **Insured banks only.** Credit unions, which have their own insurer, and uninsured banks are not counted. Many savings and loans had a different federal insurer until 1989; the FDIC's table includes them from 1984.
- **New savings institutions in 1989 to 1992 are not a boom.** Many were created to take over failed savings and loans.
- **The changes don't add up exactly.** Institutions also convert from one type to the other, close voluntarily or leave FDIC insurance.
- **Two adjustments.** New charters leave out short-lived banks the FDIC set up itself, as its own page does, but still include some set up to take over a failing one. Mergers between sister banks, which the FDIC has recorded under a separate code since 2020 and its table leaves out, are added back.
- **Hawaii's branches** are missing from the FDIC's figures for 1984 to 2018, roughly 200 a year.
- **Assets change basis in the 1970s.** Between 1974 and 1977 the states add up to 13% to 15% less than the national total, though they match in every other year: the national figure jumps in 1974 and the state figures in 1978, most of all New York's. Don't read those jumps as growth.

## Source and licence

Source: Federal Deposit Insurance Corporation, [Historical Bank Data](https://banks.data.fdic.gov/bankfind-suite/historical), from the [BankFind Suite API](https://api.fdic.gov/banks/docs/), retrieved 22 December 2026. The files as downloaded are in [`archive/`](https://github.com/datasets/us-banks/tree/main/archive).

Licence: US public domain. The FDIC is a federal agency, and US law says "Copyright protection under this title is not available for any work of the United States Government" ([17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105)). The FDIC's [website policies](https://www.fdic.gov/about/website-policies) set no conditions on reusing its data, but give no warranty that it is accurate. Please credit the FDIC. Reshaped by DataHub; the FDIC does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-banks/blob/main/.github/workflows/update.yml) downloads the figures in March, April, June and October. The FDIC also corrects past years. The build stops if the columns change, a year is missing or the states don't add up to the national number of banks. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
