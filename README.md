# River Atlas · v0.6.0

[Public demo](https://river-atlas-thamaraiselvan.cifera-3832.chatgpt.site) · [Case study](CASE-STUDY.md) · [Download v0.6.0](https://github.com/ThamaraiselvanS2005/river-atlas/releases/tag/v0.6.0) · [Contribute](CONTRIBUTING.md)

**How much can sampling dates change the story a chart tells?**

Explore 2,861 historical samples across 22 stations on Ukraine’s Southern Bug River. Compare two sites, restrict the comparison to months when both reported a reading, then inspect individual observations. Runs offline, with no account or server required.

![River Atlas showing annual dissolved oxygen readings at Vinnytsia](preview.png)

## Try it by keyboard

Use **Skip to dashboard** to bypass the station list. In a comparison, focus the monthly chart and press **←** or **→** to inspect adjacent shared months. **Home** and **End** jump to the first and last. The month selector and data tables provide the same values.

[Try a five-minute usability test](USABILITY.md) or [share feedback](https://github.com/ThamaraiselvanS2005/river-atlas/issues/new?template=usability.yml). Use the built-in sample data. GitHub issues are public.

## Find a station with comparable records

Open **index.html** from this version to try the new controls offline. No Python installation is needed.

1. Start at Vinnytsia, station 14. Keep dissolved oxygen and the full 2000–2021 range.
2. Choose **Find matching stations**. Search for **13**. The strip shows when Sabariv outlet has readings in common with Vinnytsia. Dark marks mean at least one date matches. Light marks indicate different days in the same month.
3. Select the row to compare all 147 shared months. Select **Use same dates only** to retain 141 matched dates across 139 months. The mean difference changes from +0.0791 to +0.0964.
4. Choose **Print summary** to print the monthly result or use your browser’s Save as PDF option. The summary includes sample counts, station order, method and the effect of the largest gap.

![Station finder with monthly coverage and exact date counts](matches.png)

**What counts as a match?** A station needs a recorded value for the chosen indicator. Missing values are excluded. Zero is valid. Two samples on the same day may still have been taken at different times. The finder ranks overlap, not environmental similarity or data quality.

## Start with a comparison

1. Download the project, extract it and open **index.html** in a browser.
2. Select **Methods → Explore those 147 months**. This compares dissolved oxygen readings at Vinnytsia and the Sabariv outlet.
3. Switch off **Only months sampled at both stations**. Vinnytsia’s mean changes from 8.6088 to 8.9123. Check the calendar to see which months contribute.

The annual chart includes every valid reading in the selected months. Shared months can have different sample counts at the two stations. The comparison panel first averages within each station and month, then assigns equal weight to each shared month. Neither approach aligns exact sampling days.

## Investigate a large difference

From a fresh dashboard select **Try a station comparison**. The panel opens on December 2009, the largest absolute difference for this pair. Both stations were sampled on 8 December. Vinnytsia recorded 9.6 and station 13 recorded 63.0. The second reading needs source verification. The app keeps it and shows how much it influences the mean.

| Statistic | Vinnytsia minus station 13 |
|---|---:|
| Mean across all 147 shared months | +0.0791 |
| Median of the same 147 differences | +0.3000 |
| Mean excluding December 2009 for comparison only | +0.4454 |

![Same-date comparison with the December 2009 observation selected](comparison.png)

Use **Swap stations** to check the sign. Select another month to inspect dates and values. This is a descriptive comparison. It cannot establish the cause of a change or determine water safety.

[Read the project case study](CASE-STUDY.md) · [Review test coverage](VALIDATION.md)

The station list follows river kilometres from upstream to downstream. Its spacing is schematic.

## What the dashboard measures

The yearly chart includes a keyboard-operated year slider, individual readings and annual tables. Model tests evaluate predictions on later years. Under **Give equal weight to**, compare an average over readings with an average over station errors. The difference reveals how much influence frequently sampled stations have.

The reference download preserves the original measurements file. The prediction export contains model estimates. Imported files support a separate filtered export.

**Try an independent classroom exercise.** [Six fictional readings](examples/README.md) show how a single missing observation reverses a comparison. Reproduce the result in the dashboard or run `python -m river_atlas examples/field.csv 1 2 O2 --field` after installing the package from this checkout.

## Import your own data

Choose **Import CSV → Download example** to try the format. Choose a local file, select a station and indicator, and download the selection. Restore river data returns to the historical study. Files stay in browser memory and disappear on reload. Uploaded readings do not train the model or enter the API.

```csv
id,date,O2,NO3
1,2023-01-01,9.2,1.5
1,2024-01-01,8.4,
```

Use plain numeric fields separated by commas or semicolons, a positive integer station ID and one row per date and station. Supported dates span 1900–2099 in YYYY-MM-DD or DD.MM.YYYY format. Supply at least one indicator from the table below. Use blanks for missing readings. Limit files to 2 MB, 10,000 rows and 250 stations. Quoted delimiters and doubled quotes are supported in single-line fields. Multiline fields and decimal commas are unsupported.

## Compare sampling calendars from the terminal

From a checkout of main, install the Python requirements described below. Run this offline from the project folder. No server or notebook is needed.

```sh
python -m river_atlas PB_All_2000_2021.csv 14 13 O2 --start 2000 --end 2021
```

The JSON compares station 14 minus station 13. Average the readings within each month, then give each shared month one vote. The first result uses all readings in shared months (+0.0791 over 147 months). The second keeps only readings from shared dates (+0.0964 over 139 months). A null second result means there were no shared days. No shared months or invalid input exits 2. Units are unconfirmed. These historical differences cannot establish water safety or causality.

**Try a replication.** Reverse 14 and 13. Both differences should flip sign and monthly counts should stay unchanged. Change the range to 2010–2021 to exclude the December 2009 observation. If results differ unexpectedly, [report the station pair, date range and indicator](https://github.com/ThamaraiselvanS2005/river-atlas/issues/new). Keep private datasets and local paths out of issues.

## Python package and local API

The Python functions accept integer station IDs and years, including NumPy integers. Pass a Python boolean for `same_dates`. Convert configuration strings explicitly before calling. The HTTP API still accepts `same_dates=false`.

From the project directory, install the requirements below and run `python -m pip install .`. The package contains code only. Pass the path to a semicolon-delimited CSV in the original format (all six indicator columns and DD.MM.YYYY dates).

```python
from river_atlas import read_data, evaluate_year, compare_months, station_matches
frame = read_data("PB_All_2000_2021.csv")
predictions = evaluate_year(frame, "NO3", 2020)
print(predictions.head())
print(station_matches(frame, 14, "O2", rank="dates")[:3])
print(compare_months(frame, 14, 13, "O2", same_dates=True))
```

Start a read-only local API with `python -m uvicorn api:app --host 127.0.0.1`. Visit [interactive documentation](http://127.0.0.1:8000/docs), [station list](http://127.0.0.1:8000/stations) or [station 14 summary](http://127.0.0.1:8000/stations/14/summary?indicator=O2&start=2015&end=2018). Missing units are returned as null. The API reads the bundled reference data only. [Compare stations 14 and 13](http://127.0.0.1:8000/stations/14/compare/13?indicator=O2) returns paired summaries. A missing overlap returns HTTP 404. Identical station IDs or reversed years return HTTP 422.

See [data attribution](DATA.md) and [contribution guide](CONTRIBUTING.md).

### Reading a saved comparison

The Python and API examples below use the development code after v0.6.0. Compare station 14 minus station 13 for O2 over 2000–2021. The same stations give two different answers.

| Selection | `same_dates` | Shared days | Months used | Mean difference |
| --- | --- | ---: | ---: | ---: |
| All valid observations in shared months | false | 141 | 147 | 0.079082 |
| Only dates sampled at both sites | true | 141 | 139 | 0.096367 |

The response records the filter in `same_dates` and counts distinct days with valid readings at both stations in `shared_dates`. Several days can fall in one month. Both methods give each retained month one vote. A month with no shared day can contribute only to the first row.

To reproduce the table, use the frame from the example above.

```python
for exact in (False, True):
    result = compare_months(frame, 14, 13, "O2", same_dates=exact)
    print(result["same_dates"], result["shared_dates"],
          result["shared_months"], round(result["mean_difference"], 6))
```

### Calendar endpoints

- [Find candidates for station 14](http://127.0.0.1:8000/stations/14/matches?indicator=O2&rank=dates) returns counts for every other reference station, including zero overlaps. Rank by `months` (default) or `dates`. Ties use the other count and then ascending station ID.
- [Compare exact dates](http://127.0.0.1:8000/stations/14/compare/13?indicator=O2&same_dates=true) filters dates before averaging within months. Omit `same_dates` for the original behavior. Both endpoints accept inclusive `start` and `end` years.

## Try these questions

- How much do sampling periods vary? Compare stations 1 and 5. Their records cover different periods, so comparing their averages directly can mislead.
- Does a more complex model always help? Open Model tests and compare nitrite with chloride. Change the test year to see how the errors vary.
- Which values are missing? Select a station and date range. Inspect the monthly counts and individual readings. The Methods view lists missing readings across the original dataset.

## Model evaluation

Each year from 2016 through 2021 is evaluated independently. All training dates precede January 1 of the test year. A model receives the station ID, year and month of each sample. It cannot see that year's measurements. This evaluates estimates at known sampling dates, not the timing of future samples.

| Indicator | Test readings | Forest MAE | Station median MAE | Seasonal median MAE |
|---|---:|---:|---:|---:|
| Dissolved oxygen | 648 | **2.0473** | 2.1421 | 2.0783 |
| Nitrate | 648 | **2.2516** | 2.6277 | 2.3961 |
| Nitrite | 648 | 0.1947 | **0.1168** | 0.1453 |
| Sulfate | 600 | **16.8854** | 20.7779 | 20.6923 |
| Phosphate | 648 | **0.4853** | 0.5716 | 0.5338 |
| Chloride | 600 | **15.7457** | 34.9994 | 30.9787 |

Mean absolute error (MAE) is the average absolute difference between a prediction and the observed value. Compare methods within a row only. For the table above each eligible reading carries equal weight. To reproduce the alternative weighting, call `scores(backtest(frame), equal_stations=True)` after importing both functions from river_atlas. The same station can contribute many readings. These differences do not establish statistical significance.

Each indicator uses its own 64-tree random forest with a minimum of four samples per leaf and seed 42. Station IDs are one-hot encoded. Month is encoded as a sine and cosine pair. The simpler methods use the station median or station-month median from earlier data. When a station lacks history for a particular month, the seasonal method uses the station median. A station with no earlier data for that indicator is excluded from all three methods for that year.

## Data and limits

The input is [PB_All_2000_2021.csv](./PB_All_2000_2021.csv) from the original internship repository. Its Git blob ID is bd708c718fc5abdcda323e39d844e9ab299b0b45. The CSV uses semicolons and day.month.year dates. The dashboard uses six of the available measurement columns.

| Source column | Meaning | Missing |
|---|---|---:|
| O2 | Dissolved oxygen | 3 |
| NO3 | Nitrate | 1 |
| NO2 | Nitrite | 3 |
| SO4 | Sulfate | 49 |
| PO4 | Phosphate | 28 |
| CL | Chloride | 49 |

Only the missing indicator is skipped for each sample. Unusual values remain visible, including the chloride reading of 5615.28 at station 1 on 2 September 2015. Verify extreme readings with the data provider before interpreting them. The final year contains just 22 samples and ends on 7 April 2021. Annual averages are unweighted means of available observations.

The Southern Bug River measurements are credited to Vitalii Mokin under [CC BY-ND 4.0](DATA.md). Measurement units remain unverified. Do not use this educational analysis for drinking-water decisions or long-range forecasting. A forest cannot reliably extrapolate trends beyond its training range.

## Reproduce the dashboard

Use Python 3.12. Run these commands from this folder in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python build.py
```

Open the regenerated index.html locally. An optional Streamlit wrapper is available with `python -m streamlit run app.py`. For a static host, publish index.html with the notices listed under [License and reuse](#license-and-reuse). It embeds the visible measurements and estimates. Keep the embedded dataset and its attribution intact.

For end-to-end checks, run the following commands.

```sh
python -m pip install playwright
python -m playwright install chromium
python check_browser.py
python check_access.py
python check_calendar.py
```

## Project structure

- river_atlas/core.py validates the source, trains the estimators and computes test errors.
- dashboard.html is the source template. Edit this file instead of the generated page.
- build.py embeds the measurements and estimates into index.html.
- test_model.py tests missingness, invalid records, future-data isolation, unseen stations and baseline calculations.
- check_browser.py exercises controls, responsive widths and CSV exports.

The [original notebook](./FULL_WaterQualityPrediction.ipynb) documents the internship experiments. The dashboard uses a separate evaluation pipeline. It does not load external pickle files.

When reporting an issue, include the station, indicator, date range, expected result and the corresponding source row. Keep model changes reproducible and compare against both baselines.

## Typography

Manrope variable (Latin, weights 200–800) from @fontsource-variable/manrope 5.3.2 is embedded locally. See [SIL Open Font License](fonts/OFL.txt). No font service is required.

## Contribute

Try the [three-row import exercise](CONTRIBUTING.md#try-a-three-row-import) or [report a problem](https://github.com/ThamaraiselvanS2005/river-atlas/issues/new/choose). A station ID, indicator and date range often tell us more than a screenshot. Use fictional data for custom imports. For sensitive issues, follow the [security policy](SECURITY.md).

## License and reuse

| Material | Terms |
| --- | --- |
| Original River Atlas software, tests and documentation | [MIT](LICENSE). Keep the copyright and permission notice with copies. |
| Measurements and station metadata, including copies embedded in the dashboard | [CC BY-ND 4.0](DATA.md). Keep the original files intact and credit the source. |
| Manrope, including the embedded font | [SIL Open Font License 1.1](fonts/OFL.txt) |
| Historical internship notebooks and `Parameters_WQM_RMS.pdf` | Excluded from the MIT grant. Check the original rights before reuse. |

For a code-only installation, build the Python wheel. If you redistribute the offline dashboard, include the [license](LICENSE), [data credits](DATA.md) and [font notice](fonts/OFL.txt) alongside it.
