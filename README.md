# River Shadow
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25125212.svg)](https://doi.org/10.5281/zenodo.25125212) · [Data and code](https://github.com/rpinho/river-shadow) · [Blind replay](BLIND.md) · [Referee checks](REFEREE.md)

## Can stream thermometers pick out an eclipse day?


**Yes, in two 31-day tests with the local time supplied.** The strongest interruption in daytime warming fell on August 21, 2017 and April 8, 2024. Each date beat the other 30 dates around it, even when any single included basin was removed. Two separate AI referees checked the result, one without access to the reported outcomes or analysis code. Both accepted with edits. This work has no human peer review.

![Daily scores](river-shadow.png)

## What the gauges measured

| Local peak window | Complete gauges | Median change before | During | After | Interruption score | Next highest day |
|---|---:|---:|---:|---:|---:|---:|
| August 21, 2017 | 29 of 45 | +0.50°C | −0.10°C | +0.30°C | +0.50°C | +0.10°C |
| April 8, 2024 | 35 of 45 | +0.60°C | 0.00°C | +0.30°C | +0.40°C | +0.05°C |

Each interval targets 75 minutes. Across the 2024 gauges the median temperature change was +0.6°C before the eclipse window, zero during it and +0.3°C afterward. The score measures the interruption. Calling it a 0.4°C drop in water temperature would be wrong. Each column is summarized separately. Six sites appear in both complete panels, giving 58 distinct stations. On the eclipse dates, 26 of 29 and 31 of 35 sites scored above their own 31-day median.

## How the test works

The source is [USGS continuous observations](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous), temperature parameter 00010, statistic 00011. A Maryland probe showed the sampling interval was usable. That gauge was excluded. The protocol and station manifest were hashed locally before fetching the study temperatures. This is an internal freeze without external preregistration. The dates were known throughout.

The snapshot covers 95°W to 67°W and 30°N to 48°N. From 2,989 metadata rows, selection required a single series per location in the snapshot, an identifier at most 14 characters long, records spanning both events, USGS stream classification and reported drainage area up to 500 square miles. PyEphem computed the apparent solar and lunar disks at ground level with atmospheric refraction disabled. The peak minute maximizes the overlap along the line between disk centers divided by the solar diameter. This magnitude is not an area fraction. For each event we retained the highest magnitude in each eight-digit hydrologic unit and took the top 45 above 0.90. See sites.csv for coordinates and UTC minute after midnight. Some sites saw a partial eclipse.

For each site, use that same UTC clock on every date. Take the nearest approved reading within ten minutes of −105, −30, +45 and +120 minutes relative to the peak. If the four temperatures are A, B, C, D, compute ((B−A)+(D−C))/2 − (C−B). Subtract that gauge's 31-day median score and take the median across gauges. This rewards a pause followed by recovery. A steady warming trend gives zero with equal spacing. Require complete coverage, a single time series and no duplicate timestamps. Each panel needs at least 12 gauges. The test required a positive, unique first place in both panels.

## Where the inference can fail

* **Time control.** Six hours earlier, 2017 ranked 6th of 31 at +0.025°C (26 sites). In 2024 April 8 **tied March 24 for highest** at +0.05°C (32 sites). Worst-rank tie handling assigns rank 2. Treat this as a specificity warning despite the small size, one eighth of the midday score. The main outcomes still pass.
* **Year control.** After seeing the morning tie, a second freeze specified the same dates and clocks one year later. On 23 paired gauges the 2017 score was +0.60°C, while August 21, 2018 scored 0.00°C and ranked 27th. On 25 paired gauges the 2024 score was +0.40°C, while April 8, 2025 scored −0.05°C and ranked 31st. The strongest days anywhere in the comparison windows scored +0.10°C and +0.05°C. This is an exploratory check.
* **Dependence and selection.** Nearby watersheds share weather. Missing records, sampling intervals and sensor rounding affect inclusion and ties. Rain, cloud, discharge and flow regulation were not modeled. These rankings do not give a causal effect, an independent probability of 1/961, or a general detector for unknown events. The next useful check is a weather-matched comparison with measured sunlight and flow at gauges outside this panel.
* **Prior work.** [A seven-stream study in New Mexico](https://www.journals.uchicago.edu/doi/full/10.1086/732799) examined an annular eclipse in 2023. The contribution here is the cross-event date-ranking design and paired controls. Priority remains unverified.

## Checks requested by the referees

Three sites had no rows in the 2017 archive (USGS-02407514, USGS-03307000, USGS-03318010). The reason is unknown. The 2017 panel had 98 of 2,697 intervals of 60 or 90 minutes, and 2024 had 2 of 3,255. A separate referee restricted the analysis to gauges with exact 75-minute spacing throughout. Both dates still ranked first, scoring +0.55°C across 25 gauges and +0.40°C across 34. The next highest score in each year was +0.05°C. This sensitivity check followed the primary test.

## Contribution and license

Ricardo Pinho directed the research and release. AI agents designed and implemented the analysis, wrote the text, prepared visualizations and carried out the checks. The independent reviews used the archived measurements. Neither verified the historical freeze timestamp. USGS supplied the observations and station metadata. Original text and figures are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code is released under the MIT license. USGS retains source attribution. No agency endorsement is implied.

## Reproduce offline after installing dependencies

Use Python 3.12 from the repository root. The archived inputs are USGS records, with raw measurement properties stored as gzip JSON. No API key is needed to reproduce the results.

    python -m pip install -r requirements.txt
    shasum -a 256 -c SHA256SUMS
    python analyze.py
    python verify.py
    python blind.py
    python refcheck.py .
    python figure.py

The second implementation computes the same scores using scalar arithmetic, binary search and the standard library. It checks 124 daily scores, panel membership and paired-year controls. Both implementations were written by the same assistant. The separate referee implementations are blind.py and refcheck.py.

For provenance, select_sites.py rebuilds sites.csv from cached metadata and locations. Run in a copy. For a fresh data pull in that copy rename raw, run fetch.py, analyze.py, control_fetch.py and verify.py in that order. Live USGS revisions can change results. FREEZE.md and CONTROL.md document timing. coverage.csv records exclusions, values.csv contains temperature quadruplets and leave-one-out ranks, daily.csv and paired.csv give all dates, and summary.csv contains the main and morning results. Tiny residuals around zero reflect floating point arithmetic.

For stations outside the selected panels, the location cache uses station IDs in place of display names. The eligibility fields are unchanged.
