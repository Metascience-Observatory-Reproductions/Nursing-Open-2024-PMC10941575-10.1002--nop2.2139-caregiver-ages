# Reproducing data in "Developing a conceptual model for understanding caregiving experience and their impacts on quality of life for Chinese breast cancer family caregivers: A qualitative study" with a random number generator

**Summary**

- 22 of the 23 caregiver ages in Table 2 ("Age (years)", participants P1–P23) equal NumPy's
  seed-0 normal draws with mean 39 and SD 10, truncated to whole years, in table order.
- The recipe is `np.random.seed(0)`, 439 32-bit words of earlier draws, then
  `np.random.normal(39, 10, 23).astype(int)`. The one row that differs, P6, has a generated value
  of 10.22 and is printed as 21, the column's minimum.
- The paper presents the ages as participants' data, "obtained from the participants' records",
  and does not say any values were simulated.
- The text gives "an average age of 39 years", the mean of the generating distribution. Its
  counts of husbands, offspring and education levels do not match Table 2.

## Paper

Chaoyue Gao, Min Li, Linfang Guo, Haoran Duan, Peili Zhang, Yongxia Ding. "Developing a
conceptual model for understanding caregiving experience and their impacts on quality of life
for Chinese breast cancer family caregivers: A qualitative study." *Nursing Open* 11(3), e2139
(2024). [doi:10.1002/nop2.2139](https://doi.org/10.1002/nop2.2139) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC10941575). Received 13 Jun 2023, accepted
23 Feb 2024.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table

Table 2, "Basic information on the participant demographics.", lists 23 interviewed family
caregivers (P1–P23) with age, gender, type of carer, education, race, marital status and
bereavement experience (`table2-demographics.csv`, transcribed from the article XML and checked
against the PDF). Age is the only numeric column.

What the paper says about these values:

- Section 2.2, Data collection procedure: "In addition to the interviews, the following data were
  obtained from the participants' records: age, relationship with the patient, occupation and
  education."
- Section 2.1: participants were "purposively sampled from breast Surgery and Oncology
  Outpatient Department of a tertiary hospital in Taiyuan, China", with the inclusion criterion
  "age ≥18 years", and "All data are original data collected by this study and have not been
  published or used in other studies."
- Section 3.1, Participant characteristic, on the 23 caregivers in Table 2: "10 were the
  patients' husbands and 13 were the patients' offspring, with an average age of 39 years."
- Data availability statement: "The data that support the findings of this study are available
  from the corresponding author upon reasonable request."

The words simulated, random, synthetic, seed and hypothetical do not occur in the article.

## Finding

The ages are reproduced by this Python (NumPy) program:

```python
import numpy as np

np.random.seed(0)
# Earlier draws: 439 32-bit words in all (what the original program drew here is unknown;
# these three calls only reach the same stream position; see Technical notes)
np.random.randint(0, 2**16)        # 1 word
np.random.random_sample()          # 2 words
np.random.standard_normal(170)     # 436 words (109 polar-method attempts of 4 words each)

# Table 2, "Age (years)", P1..P23 in table order: normal(mean 39, SD 10), truncated to whole years
age = np.random.normal(39, 10, 23).astype(int)
print(age)
```

- The ages are normal draws with mean 39 and SD 10. `.astype(int)` truncates toward zero, which
  for these positive values is floor(): every one of the 22 matching ages is the generated
  value with its fractional part dropped. Ordinary rounding would reproduce only 15 of them.
- All 23 ages come from one contiguous block, normals 170–192 of the stream (counted after the
  alignment draws described under Technical notes). There is no gap and no reordering: row Pk is
  draw k of the block.
- P6 is the exception. Its draw is 10.22, below the paper's inclusion age of 18, and the table
  prints 21 (see Not explained).
- The paper does not say that any value in Table 2 was simulated.
- The other six columns are categorical. None of them is reproduced from the same stream by
  `np.random.choice` (see observation 9).

`python replay.py` regenerates the column, writes `compare.csv` and prints:

```
22 of 22 claimed ages reproduced exactly (23 rows; 1 not claimed).
```

## Published vs generated values

All of Table 2's ages, from `compare.csv`. "Generated" is the generator's value truncated to whole
years, as printed; the last column is the unrounded value.

<table>
  <thead>
    <tr><th rowspan="2">Participants</th><th rowspan="2">Type of carer</th><th colspan="2">Age (years)</th><th rowspan="2">generated, unrounded</th></tr>
    <tr><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">P1</td><td>Daughter</td><td align="right">31</td><td align="right">31</td><td align="right">31.99</td></tr>
    <tr><td align="center">P2</td><td>Son</td><td align="right">21</td><td align="right">21</td><td align="right">21.32</td></tr>
    <tr><td align="center">P3</td><td>Husband</td><td align="right">42</td><td align="right">42</td><td align="right">42.40</td></tr>
    <tr><td align="center">P4</td><td>Daughter</td><td align="right">46</td><td align="right">46</td><td align="right">46.29</td></tr>
    <tr><td align="center">P5</td><td>Daughter</td><td align="right">28</td><td align="right">28</td><td align="right">28.12</td></tr>
    <tr><td align="center">P6</td><td>Son</td><td align="right">21</td><td align="right">10</td><td align="right">10.22</td></tr>
    <tr><td align="center">P7</td><td>Daughter</td><td align="right">32</td><td align="right">32</td><td align="right">32.39</td></tr>
    <tr><td align="center">P8</td><td>Daughter</td><td align="right">46</td><td align="right">46</td><td align="right">46.06</td></tr>
    <tr><td align="center">P9</td><td>Daughter</td><td align="right">35</td><td align="right">35</td><td align="right">35.41</td></tr>
    <tr><td align="center">P10</td><td>Husband</td><td align="right">46</td><td align="right">46</td><td align="right">46.32</td></tr>
    <tr><td align="center">P11</td><td>Husband</td><td align="right">38</td><td align="right">38</td><td align="right">38.64</td></tr>
    <tr><td align="center">P12</td><td>Son</td><td align="right">44</td><td align="right">44</td><td align="right">44.89</td></tr>
    <tr><td align="center">P13</td><td>Husband</td><td align="right">31</td><td align="right">31</td><td align="right">31.20</td></tr>
    <tr><td align="center">P14</td><td>Sister</td><td align="right">43</td><td align="right">43</td><td align="right">43.76</td></tr>
    <tr><td align="center">P15</td><td>Husband</td><td align="right">47</td><td align="right">47</td><td align="right">47.34</td></tr>
    <tr><td align="center">P16</td><td>Husband</td><td align="right">52</td><td align="right">52</td><td align="right">52.14</td></tr>
    <tr><td align="center">P17</td><td>Husband</td><td align="right">32</td><td align="right">32</td><td align="right">32.98</td></tr>
    <tr><td align="center">P18</td><td>Daughter</td><td align="right">33</td><td align="right">33</td><td align="right">33.53</td></tr>
    <tr><td align="center">P19</td><td>Husband</td><td align="right">45</td><td align="right">45</td><td align="right">45.10</td></tr>
    <tr><td align="center">P20</td><td>Husband</td><td align="right">46</td><td align="right">46</td><td align="right">46.59</td></tr>
    <tr><td align="center">P21</td><td>Husband</td><td align="right">27</td><td align="right">27</td><td align="right">27.14</td></tr>
    <tr><td align="center">P22</td><td>Husband</td><td align="right">48</td><td align="right">48</td><td align="right">48.29</td></tr>
    <tr><td align="center">P23</td><td>Husband</td><td align="right">44</td><td align="right">44</td><td align="right">44.47</td></tr>
  </tbody>
</table>

## Supporting observations (`python checks.py`)

1. **Rounding.** floor() of the generated value equals 22 of 22 claimed ages; round() equals 15
   of 22. The fractional parts dropped range from 0.059 to 0.993.
2. **Mean age.** The text's "average age of 39 years" is the mean of the generating
   distribution. The 23 published ages have mean 38.17 (SD 9.04, range 21–52); the 22 matching
   rows have mean 38.95.
3. **P6.** It is the only generated value below 21. The smallest of the other 22 is 21.32
   (P2, printed 21), so 21 is also the column's minimum. The next normal in the stream gives 30,
   so a redraw from the continuing stream does not explain the printed 21.
4. **Relationship counts.** Table 2 lists 12 husbands, 10 offspring (7 daughters, 3 sons) and
   1 sister. The text says "10 were the patients' husbands and 13 were the patients'
   offspring".
5. **Education counts.** Table 2 lists 13 "College or above", 5 "High school", 3 "Junior high
   school" and 2 "Primary school and below": 18 with high school or higher. The text says "Ten
   had a high school education or higher, including 2 with a bachelor's degree or higher".
6. **Gender** agrees with type of carer in all 23 rows (daughters and the sister female;
   husbands and sons male).
7. **Other columns.** Race is "Han nationality" in 21 rows; P3's "National Minority" and P10's
   "National minority" are capitalised differently. One participant (P6) is unmarried; 5 report
   no bereavement experience.
8. **Interview order.** Section 2.1 says "When the 21st participant finished her interview, no
   new information emerged"; P21 is listed as a male husband. This conflicts only if the
   participant numbers follow interview order, which the paper does not state.
9. **Categorical columns.** For every start position in the first 20,000 32-bit words of the
   seed-0 stream (the ages use words 439–490), no position reproduces Gender, Type of carer,
   Education or Bereavement experience, either as `np.random.choice` with probabilities (one
   double per row, any category order) or as plain `choice`/`randint` (one masked word per row).
   Race and Marital Status have too few minority entries (2 and 1) for such a test to mean
   anything; the counts of chance positions it finds for them match what chance predicts.
10. **Alignment.** Without the `randint` and `random_sample` calls before the normals, the same
    stream positions match only 1 of 22 ages (see Technical notes).

## Not explained

- **P6's age.** The generated value is 10.22; the table prints 21. Clipping the column at a lower
  bound between 21 and 22 (for example `np.clip(age, 21, None)`) would give 21, as would a hand
  edit of a value below the inclusion age. The paper states no such bound, and the repository
  cannot distinguish these.
- **The 439 earlier words.** What consumed them is unknown. They could be other variables drawn
  in the same session.
- **The categorical columns** (gender, type of carer, education, race, marital status,
  bereavement) are not reproduced by any recipe tried (observation 9).
- **The text's counts.** The husband, offspring and education counts in section 3.1 do not match
  Table 2 (observations 4 and 5).

## Open checks

- No earlier version (thesis, preprint or conference paper) of this study was found; a search
  of Chinese thesis databases for the first author was not done.
- Ask the authors for the participant records behind Table 2, including P6's age.
- Check the discussion's "one‐on‐one in‐depth interview among 21 patients" against the 23
  caregivers in Table 2 and the 21 interviews in section 3.1.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-08).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why
  the values entered the paper.

## Technical notes

- Stream bookkeeping: after `np.random.seed(0)`, 439 32-bit words are consumed before the first
  age. `replay.py` consumes them as one `randint(0, 2**16)` (1 word), one `random_sample()`
  (2 words) and `standard_normal(170)` (436 words: 109 polar-method attempts of 4 words each).
  Any earlier calls that consume exactly 439 words and leave no cached normal give the same
  ages. The 23 ages then use words 439–490.
- NumPy's legacy `normal(loc, scale)` computes `loc + scale * z` with the polar method; the
  23rd draw leaves one normal cached, which nothing in the table uses.
- The Generator details table below lists the kit's calls: one `randint(0, 2**16)`, one
  `random_sample()`, then the normals. Its stream positions 170–192 count normals after those two
  calls. `np.random.normal(39, 10, 193)` straight after seeding, without them, does not reproduce
  the ages (observation 10).

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | TABLE 2, column 'Age (years)' | `np.random.seed(0)`, then `np.random.randint(0, 2**16)`, then `np.random.random_sample()`, then `np.random.normal(39, 10, 193)` | — | 170–192 | 22 of 22 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `table2-demographics.csv` | Table 2 as published, all 23 rows and 8 columns |
| `replay.py` | regenerates the ages with NumPy and compares every row; writes `compare.csv` |
| `compare.csv` | participant, published age, exact generated value, difference |
| `checks.py` | rounding, summary and count checks against the text; categorical-column search |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (FUNDING INFORMATION). "The authors declare that no funds, grants or other support were received during the preparation of this manuscript."
