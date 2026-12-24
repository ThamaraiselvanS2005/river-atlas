# A ten-minute station comparison lab

**Question.** Does station 1 have a higher mean reading than station 2? [Six invented samples](field.csv) let you check the answer by hand. These are teaching data. There is no safety threshold or water quality recommendation.

## Without code

Open the [dashboard](https://river-atlas-thamaraiselvan.cifera-3832.chatgpt.site) or open index.html locally. Use **Import CSV** and choose field.csv. Compare stations 1 and 2 with O2 selected in 2025. Keep station 1 first. Look at the January readings before switching to same dates only.

## From a terminal

In a fresh Python 3.11+ environment, from the repository root, run:

```sh
python -m pip install .
python -m river_atlas examples/field.csv 1 2 O2 --field
```

The --field option reads a single indicator. The report includes both shared_months and same_dates (null when no dates match). The command runs locally and writes one JSON object to standard output. For another file, specify its path, two positive integer station IDs and an indicator. Optional `--start 2024 --end 2025` bounds the years inclusively. The default is the full input period. Invalid input or no overlap returns exit status 2.

## Check your reasoning

| Method | January difference | February difference | Equal-month mean |
| --- | ---: | ---: | ---: |
| All valid readings | (6 + 12) / 2 − 8 = 1 | 8 − 7 = 1 | +1 |
| Shared dates only | 6 − 8 = −2 | 8 − 7 = 1 | −0.5 |

The January 20 reading at station 2 is missing. It is not zero. Removing that date from both stations reverses the sign even though the same two months remain. The data alone cannot tell us which method best answers a particular research question. Try swapping the stations, then replace the blank with 12 and predict what happens.

## Reuse with your own CSV

Supply UTF-8 with comma or semicolon separators, columns id, date and one selected indicator (O2, NO3, NO2, SO4, PO4 or CL). Use YYYY-MM-DD or DD.MM.YYYY in 1900–2099. Enter nonnegative numbers in consistent units, one row per station and date. Limits are 2 MB, 250 stations and 10,000 rows. Other indicators are ignored. The six-indicator modelling pipeline still uses read_data.

```python
from river_atlas import read_samples, compare_months
frame = read_samples("examples/field.csv", "O2")
print(compare_months(frame, 1, 2, "O2", 2025, 2025)["mean_difference"])
```

[Report a confusing step](https://github.com/ThamaraiselvanS2005/river-atlas/issues/new?template=feedback.md) using the example rows and your expected result. Please keep private datasets and location details out of GitHub issues.
