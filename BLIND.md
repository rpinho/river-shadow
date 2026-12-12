# Independent review of the river shadow date test

**ACCEPT_WITH_EDITS.** Both years pass the frozen rule. I found no fatal flaw in this descriptive date ranking. The report should explicitly disclose the 2024 early tie and the three absent 2017 series.

I read the supplied protocol before examining measurements and wrote an independent checker without seeing the authors’ results or implementation. I used only the two specified years. Run `python3 blind.py` with the manifest and raw directory beside it. The checker uses decimal arithmetic and assigns the worst rank within 0.00000001 °C.

| Date | Clock | Complete sites | Median changes in sequence (°C) | Median raw score (°C) | Centered score (°C) | Rank of 31 |
|---|---|---:|---|---:|---:|---:|
| 2017-08-21 | Target | 29 | +0.50, −0.10, +0.30 | +0.50 | +0.500 | 1 |
| 2017-08-21 | Six hours earlier | 26 | −0.20, 0.00, +0.15 | +0.05 | +0.025 | 6 |
| 2024-04-08 | Target | 35 | +0.60, 0.00, +0.30 | +0.40 | +0.400 | 1 |
| 2024-04-08 | Six hours earlier | 32 | −0.05, 0.00, +0.30 | +0.05 | +0.050 | 2 |

Each score combines changes within a site before aggregation. Separate column medians need not reconstruct it. The next highest target scores were +0.100 and +0.050 °C respectively. Dropping each HUC8 in turn preserved first place throughout, with scores of +0.475 to +0.525 and +0.400 to +0.425 °C. Restricting the target calculation to the sites complete at both clocks also preserved first place (+0.475 and +0.400 °C).

Neither early series triggers the specified rank-one flag. **The 2024 early score shared the maximum with day −15.** The tie rule alone puts it second. This limits the evidence for timing specificity. The 2024 median middle change was zero, so the result supports a pause in warming without requiring a temperature drop.

The manifest lists 45 distinct basins per year. USGS-02407514, USGS-03307000 and USGS-03318010 had no temperature records in the supplied 2017 files. Their absence cannot be attributed to instrument outages from this evidence. Six retained sites recur across years. The supplied files do not independently establish freeze timing, upstream candidate selection, retrieval completeness or eclipse geometry. Shared weather, spatial dependence and complete-case selection limit inference. The result concerns these dates, clocks and retained sites only.
