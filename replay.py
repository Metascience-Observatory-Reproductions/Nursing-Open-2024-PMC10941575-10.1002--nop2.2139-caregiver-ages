"""Regenerate the 'Age (years)' column of Table 2 in Gao et al. (2024), Nursing Open 11:e2139,
from NumPy's legacy generator seeded with 0, and compare every row with the published value.

One program, seeded once, drawing in order:
    np.random.seed(0)
    np.random.randint(0, 2**16)        # one 32-bit word
    np.random.random_sample()          # one double (two words)
    np.random.standard_normal(170)     # 170 normals (436 words)
    age = np.random.normal(39, 10, 23).astype(int)   # floor for positive values

The three calls before the ages only fix the stream position (439 words); what the original
program drew there is not known. Writes compare.csv (published, exact generated value, diff)
and exits non-zero if any reproduced row fails. P6 is reported, not claimed: its generated
value is 10.22 and the table prints 21.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NOT_CLAIMED = {'P6'}   # see README, "Not explained"

rows = list(csv.DictReader(open(HERE / 'table2-demographics.csv', encoding='utf-8')))
assert len(rows) == 23

np.random.seed(0)
np.random.randint(0, 2**16)
np.random.random_sample()
np.random.standard_normal(170)
gen = np.random.normal(39, 10, 23)     # = 39 + 10 * z, same floating-point operations

out, ok, n, miss = [], 0, 0, []
for i, (r, g) in enumerate(zip(rows, gen)):
    pid, pub = r['Participants'], int(r['Age (years)'])
    d = pub - float(g)
    out.append({'participant': pid, 'table_row': i + 1,
                'age_published': pub, 'age_generated': repr(float(g)),
                'age_diff': '0' if d == 0 else f'{d:.2e}'})
    if pid in NOT_CLAIMED:
        miss.append(f'{pid}: published {pub}, generated {float(g):.2f}')
        continue
    n += 1
    if int(np.floor(g)) == pub:
        ok += 1
    else:
        print(f'MISMATCH {pid}: published {pub}, floor(generated) {int(np.floor(g))}')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Table 2, Age (years): published = floor(39 + 10 * z), NumPy seed 0, normals 170-192')
print('Not reproduced: ' + '; '.join(miss))
print(f'{ok} of {n} claimed ages reproduced exactly (23 rows; 1 not claimed).')
sys.exit(0 if ok == n else 1)
