# Fact sheet (excluded from DataHub sync)
Commercial banks 14,496 (1984, the highest since 1934), 3,806 (2025): down 73.7%. Range 1934-1984: 13,114 (1959) to 14,496. Falls every year from 1985 to 2025. Savings institutions 3,418 (1984), 521 (2025). All: 17,914 (1984), 18,043 (1985, peak), 4,327 (2025), down 76%.
1984-2025: 15,406 mergers, 2,859 failures. New commercial banks 391 (1984), 4 (2025); average 169.5 a year 1984-2007; 88 in 2010-2025 (95 with savings institutions); 0 of either kind in 2014 and 2016.
Commercial bank branches 41,625 (1984), 82,965 (2012, peak), 69,167 (2025); 2.9 a bank in 1984, 18.2 in 2025. Texas commercial banks 1,854 (1984), 327 (2025), the most of any state in 2025 (Illinois 298).

Outside checks, 22 December 2026. FDIC Quarterly Banking Profile, fourth quarter 2025: 4,336 institutions (4,327 here), 136 absorbed by mergers in 2025 (136 here), 2 failures (2 here), 4 new reporters (4 here). Its year-end counts for 2019-2024 are 5,177, 5,002, 4,839, 4,706, 4,587, 4,487 against 5,185, 5,006, 4,845, 4,715, 4,595, 4,473 here.
Choices: savings institutions use the FDIC's COUNT column (filed a year-end report); its other columns differ by up to 9 since 2022. The table's savings branches change basis between 2018 and 2019, so they are left out. The table's own failure columns count supervised mergers and disagree with the list of failed banks, so failures come from the list. Mergers = table (UNASSIST + combos + tomerg) + history code 224 (sister banks, first used March 2020: 12, 34, 28, 36, 30, 29 in 2020-2025); the table matches codes 221-223 exactly for 2020-2024 and by one in 2025, so 224 is not in it. New charters leave out the banks with CHANGEC1 216, as the FDIC's own page does: 20 in 1992 (First City, Texas), 1 each in 1989, 1994 and 2009, 2 in 2023 (Silicon Valley and Signature bridge banks).
Hawaii's branches: 184 in 1983, 0 in the source for 1984-2018, 179 in 2019.
Not from the data: savings and loans had a separate federal insurer (FSLIC) until 1989; takeover charters in 1989-1992 (Resolution Trust Corporation), general knowledge.

```
python3 -c "
import csv
a={int(r['year']):{k:int(v) if v else None for k,v in r.items()} for r in csv.DictReader(open('data/annual.csv'))}
for y in (1934,1984,1985,2012,2014,2016,2025): print(a[y])
c={y:r['commercial_banks'] for y,r in a.items()}
print('1934-84 range',min(c[y] for y in range(1934,1985)),max(c[y] for y in range(1934,1985)),'falls every year since 1984',all(c[y]<c[y-1] for y in range(1985,max(c)+1)))
S=lambda k,p,q: sum(a[y][k] for y in range(p,q+1))
print('mergers',S('mergers',1984,2025),'failures',S('failures',1984,2025),'new 1984-2007 a year',S('new_commercial_banks',1984,2007)/24,'new 2010-25',S('new_commercial_banks',2010,2025),S('new_savings_institutions',2010,2025))
print('peak branches',max((r['commercial_bank_branches'] or 0,y) for y,r in a.items()),'branches a bank',[a[y]['commercial_bank_branches']/c[y] for y in (1984,2025)])
s=list(csv.DictReader(open('data/by-state.csv')))
print([(r['year'],r['commercial_banks']) for r in s if r['state']=='Texas' and r['year'] in ('1984','2025')],sorted(((int(r['commercial_banks']),r['state']) for r in s if r['year']=='2025'),reverse=True)[:3])
"
```
