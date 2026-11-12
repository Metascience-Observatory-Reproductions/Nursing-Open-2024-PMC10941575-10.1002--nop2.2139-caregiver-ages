"""Consistency checks for Table 2 of Gao et al. (2024), Nursing Open 11:e2139.

Compares the table with the paper's own text, checks the rounding rule of the ages, and
searches the seed-0 NumPy stream for the categorical columns. Quotations are from the article
(section 3.1 'Participant characteristic' and section 2.1 'Research design, participants and
settings').
"""

import csv
import math
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table2-demographics.csv', encoding='utf-8')))
age = np.array([int(r['Age (years)']) for r in rows])
pid = [r['Participants'] for r in rows]

np.random.seed(0)
np.random.randint(0, 2**16)
np.random.random_sample()
np.random.standard_normal(170)
gen = np.random.normal(39, 10, 23)
claimed = np.array([p != 'P6' for p in pid])

k = 0


def say(s):
    global k
    k += 1
    print(f'{k}. {s}')


# 1. rounding rule
fl = int((np.floor(gen) == age)[claimed].sum())
rd = int((np.round(gen) == age)[claimed].sum())
say(f'Rounding rule: floor (int truncation) of the generated value equals {fl} of 22 claimed ages; '
    f'round() equals {rd} of 22. Fractional parts of the generated values: '
    f'min {np.min((gen - np.floor(gen))[claimed]):.3f}, max {np.max((gen - np.floor(gen))[claimed]):.3f}.')

# 2. mean age vs text
say(f'Mean of the 23 published ages = {age.mean():.2f} (SD {age.std(ddof=1):.2f}, range {age.min()}-{age.max()}); '
    f'the text says "with an average age of 39 years". The generator recipe uses mean 39, SD 10. '
    f'Mean of the 23 generated values = {gen.mean():.2f}; of the 22 claimed rows = {age[claimed].mean():.2f}.')

# 3. P6
others = gen[claimed]
say(f'P6: generated value {gen[5]:.2f}, printed 21. It is the only generated value below 21 '
    f'(smallest of the other 22: {others.min():.2f}, printed {int(np.floor(others.min()))}); 21 is also the '
    f'column minimum. The inclusion criterion is "age ≥18 years". The next normal in the stream '
    f'(position 193) gives {int(np.floor(39 + 10 * np.random.standard_normal()))}, so a redraw from the '
    f'continuing stream does not explain 21.')

# 4. relationship counts vs text
carer = Counter(r['Type of carer'] for r in rows)
offspring = carer['Daughter'] + carer['Son']
say(f'Type of carer in Table 2: {dict(sorted(carer.items()))} -> {carer["Husband"]} husbands, '
    f'{offspring} offspring (daughters + sons), {carer["Sister"]} sister. The text says '
    f'"10 were the patients\' husbands and 13 were the patients\' offspring".')

# 5. education counts vs text
edu = Counter(r['Education'] for r in rows)
hs_or_higher = edu['High school'] + edu['College or above']
say(f'Education in Table 2: {dict(sorted(edu.items()))} -> {hs_or_higher} with high school or higher, '
    f'{edu["College or above"]} "College or above". The text says "Ten had a high school education or '
    f'higher, including 2 with a bachelor\'s degree or higher".')

# 6. gender vs type of carer
female = {'Daughter', 'Sister'}
incons = [r['Participants'] for r in rows if (r['Type of carer'] in female) != (r['Gender'] == 'Female')]
say(f'Gender agrees with type of carer in {23 - len(incons)} of 23 rows'
    + (f' (not in {incons})' if incons else '') + '.')

# 7. other columns
say('Other columns: ' + '; '.join(f'{c}: {dict(Counter(r[c] for r in rows))}'
                                  for c in ['Race', 'Marital Status', 'Bereavement experience'])
    + '. "National Minority" (P3) and "National minority" (P10) are capitalised differently.')
say(f'P21 is listed as Male (Husband); section 2.1 says "When the 21st participant finished her '
    f'interview, no new information emerged". This applies only if participant numbers follow interview order.')

# 8. categorical columns vs the seed-0 stream
NW = 20000
W = np.random.RandomState(0)._bit_generator.random_raw(NW + 200).astype(np.uint64)
D = ((W[:-1] >> np.uint64(5)).astype(np.float64) * 67108864.0
     + (W[1:] >> np.uint64(6)).astype(np.float64)) / 9007199254740992.0
res = []
for c in ['Gender', 'Type of carer', 'Education', 'Race', 'Marital Status', 'Bereavement experience']:
    col = [r[c].lower() for r in rows]
    cats = sorted(set(col))
    lab = np.array([cats.index(x) for x in col])
    nc = len(cats)
    # (a) np.random.choice(..., p=...): one double per row, category = interval of the double
    win = np.lib.stride_tricks.sliding_window_view(D, 46)[:NW, ::2]          # (NW, 23)
    lo = np.stack([np.where(lab == j, win, 2).min(1) for j in range(nc)], 1)
    hi = np.stack([np.where(lab == j, win, -1).max(1) for j in range(nc)], 1)
    hit_p = np.zeros(NW, bool)
    for perm in permutations(range(nc)):
        ok = np.ones(NW, bool)
        for a, b in zip(perm[:-1], perm[1:]):
            ok &= hi[:, a] < lo[:, b]
        hit_p |= ok
    # (b) np.random.choice(list) / randint(0, nc): one masked word per row, rejection above nc-1
    mask = 1
    while mask < nc - 1:
        mask = mask * 2 + 1
    hit_w = 0
    Wm = (W & np.uint64(mask)).astype(int)
    for s in range(NW):
        vals, i = [], s
        while len(vals) < 23:
            if Wm[i] <= nc - 1:
                vals.append(Wm[i])
            i += 1
        m = {}
        if all(m.setdefault(l, v) == v for l, v in zip(lab, vals)) and len(set(m.values())) == len(m):
            hit_w += 1
    expect = NW * sum(1 for _ in permutations(range(nc))) / (
        math.factorial(23) / np.prod([math.factorial(int(x)) for x in np.bincount(lab)]))
    res.append(f'{c} ({nc} categories): choice-with-p start positions matching {int(hit_p.sum())} '
               f'(about {expect:.2g} expected by chance), plain choice/randint start positions matching {hit_w}')
say(f'Categorical columns against the seed-0 stream, every start position in the first {NW} 32-bit words '
    f'(the ages use words 439-490): ' + '; '.join(res) + '.')

# 10. the alignment draws are needed
np.random.seed(0)
plain = np.floor(np.random.normal(39, 10, 193)[170:193])
say(f'Without the alignment draws (np.random.normal(39, 10, 193) straight after seeding, positions 170-192), '
    f'{int((plain == age)[claimed].sum())} of 22 claimed ages match; with one randint(0, 2**16) and one '
    f'random_sample() first, {fl} of 22 match.')
