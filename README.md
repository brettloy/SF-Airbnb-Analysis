# San Francisco Airbnb — Value Analysis

Finding which SF neighborhoods offer genuine value for budget travellers, using the June 2026 Inside Airbnb scrape. SQL and Python for cleaning and analysis, Tableau for the dashboards.

The headline result: **price does not predict how fairly guests feel they were treated.** Across 1,717 entire-home listings, price per person correlates with the guest value-for-money rating at r = 0.051 — effectively zero. Paying four times more buys a measurably better location, and almost nothing in perceived value.

---

## Dashboards

### Finding value neighborhoods

![Value map dashboard](images/value-map-dashboard.png)

A filled choropleth of all 36 SF neighborhoods with a listing-level point layer on top. Polygons carry median price per person; points carry the guest value score. Filters for price, review count, bedrooms, bathrooms and beds recompute the neighborhood medians live, which is why the underlying data is kept at listing grain rather than pre-aggregated.

### Does more money mean better value?

![Price vs value quadrant](images/price-vs-value-quadrant.png)

One mark per neighborhood, sized by listing count. Median price per person against average value score, with median reference lines cutting four quadrants. Price spans roughly 3.4× across neighborhoods; value ratings span under 5%.

---

## What the data actually looks like

The analysis decisions below came out of profiling rather than assumption, and most of the work went here.

### Missingness is large and not random

| Filter applied | Rows remaining | Share |
|---|---|---|
| All listings | 7,332 | 100% |
| + has a price | 5,932 | 81% |
| + has review scores | 4,767 | 65% |
| + has bedrooms | 3,354 | 46% |
| + 5 or more reviews | 2,607 | 36% |

A naive complete-case analysis keeps 36% of the market. The listings it drops are systematically more expensive — median price is **$230** among listings with reviews and **$358** among those without — so dropping them quietly understates prices, and does so unevenly across neighborhoods.

The response was to keep all 7,332 rows and flag them instead of filtering, so every filter decision is visible and reversible in the dashboard rather than baked into the extract.

### Five columns are entirely empty

`host_response_rate`, `host_acceptance_rate`, `host_response_time` and `instant_bookable` are null for all 7,332 rows in this vintage. Three of them are the obvious way to measure host quality, so host reliability was rebuilt from `hosts_time_as_host_years`, `calculated_host_listings_count`, `host_is_superhost` and `review_scores_communication`.

`neighbourhood` (the host-entered free-text field) is also 100% null, which makes it a silent join failure waiting to happen — `neighbourhood_cleansed` is the field that actually joins to the GeoJSON, matching all 7,332 rows against 36 polygons.

### Review scores barely discriminate

71% of listings score 4.8 or above on overall rating (sd 0.36). Ranking neighborhoods by average rating produces a flat chart where the gap between first and last is noise, so that chart was deliberately not built. `review_scores_value` is the least compressed of the seven score columns — 48% at 4.8+ — and became the quality axis.

### Price needs normalizing, except where it doesn't work

Raw price mixes unit size with unit cost: entire homes run $286 median against $147 for private rooms, which mostly measures how many people the unit sleeps. Price per person (`price / accommodates`) is the fairer comparison.

It breaks on shared rooms, though. For a hostel dorm, price is per bed while `accommodates` is the capacity of the room — an 8-bed dorm at $59 divides out to $7.38 per person, which is not a real number. The 33 shared-room listings are excluded from per-person comparisons.

### Median for price, mean for review scores

Price is right-skewed: neighborhood means exceed medians in 30 of 31 cases, and Chinatown's mean price per person is $188 against a $114 median. Median is right there.

Review scores are left-skewed and heavily tied — 14% of listings sit at exactly 5.00 — so the median collapses 31 neighborhoods onto 13 distinct values, seven of them stacked at exactly 4.82. The mean gives 31 distinct values and a readable axis. The choice is per-variable, not a house rule.

---

## Findings

### Price buys location, not a sense of value

Entire homes split into price quintiles, with median price per person rising from $60 to $241 — a 4× range:

| Dimension | Q1 → Q5 change |
|---|---|
| Location | **+0.150** |
| Overall rating | +0.093 |
| Cleanliness | +0.073 |
| **Value for money** | **+0.049** |

Expensive listings genuinely are better located and modestly better rated. But guests' sense of value for money barely moves, which suggests expectations scale with price: people paying $241 feel they got roughly the deal that people paying $60 got.

### Neighborhood-level correlations are not stable here

Aggregated to 31 neighborhood medians, the price-to-value correlation comes out **+0.43** for entire homes, **−0.20** for private rooms and **−0.05** pooled. Three slices of one dataset disagreeing on sign. With 31 points and a y-axis spanning 0.25, that is sampling noise, so the listing-level figure is the one reported.

Pooling cancels the signal because room-type mix moves with price: cheap neighborhoods like Visitacion Valley run around 60% entire homes, while Chinatown at $144 per person is 70% private rooms.

### Neighborhood ranking needs a minimum sample

Bootstrapping each neighborhood 2,000 times puts the 95% confidence interval on its average price at ±82% at 5–15 listings, ±50% at 15–30, then flattening near ±40%. A 15-listing minimum is applied to every ranking, derived rather than asserted.

---

## Repository layout

Source and inputs are committed; generated outputs are not, since the notebooks and
`build_analysis_extract.py` rebuild them in a couple of minutes.

| Path | What it is |
|---|---|
| `Airbnb Project.ipynb` | Main pipeline — loads the scrape, cleans it, builds the SQLite summary tables |
| `Airbnb Geospatial Analysis.ipynb` | DBSCAN clustering and Getis-Ord hot-spot analysis on 3,687 short-term listings |
| `build_analysis_extract.py` | Builds the Tableau-facing extract: flags rather than filters, adds price per person, stay type, host buckets |
| `listings_2026-06-14.csv` | Raw Inside Airbnb scrape, 7,332 listings x 90 columns |
| `listings_analysis_2026-06-14.csv` | Cleaned analysis extract, 7,332 x 38 — what the workbook connects to |
| `neighbourhoods.geojson` | SF neighborhood boundaries, 37 polygons |
| `sf_airbnb_analysis.twb` | Tableau workbook — the value map and the price-vs-value quadrant |
| `tableau_palettes.tps` | Colorblind-safe palettes used by the dashboards |
| `images/` | Dashboard screenshots |

Not committed, rebuilt on demand: `airbnb_clean.db`, the five neighborhood summary
CSVs, and the `Geospatial Analysis/` cluster outputs.

### Reproducing

```bash
python build_analysis_extract.py            # rebuilds listings_analysis_<vintage>.csv
jupyter notebook "Airbnb Project.ipynb"     # builds airbnb_clean.db and the summary CSVs
jupyter notebook "Airbnb Geospatial Analysis.ipynb"   # reads that database
```

Run the notebooks in that order — the geospatial one reads the database the first
one writes. Both are parameterized on a single `VINTAGE` constant, so pointing them
at a new Inside Airbnb scrape is a one-line change and the workbook picks up the new
numbers without rewiring.

---

## Design notes

Both dashboards use a blue–orange opposition rather than the more common red–green, which is unreadable for the ~8% of men with red-green color vision deficiency. The pairing was validated rather than eyeballed: blue `#257de0` against orange `#f47230` separates at ΔE 26.6 under protanopia and 31.8 under tritanopia, well clear of the ΔE 8 threshold.

Color ranges are set to the p5–p95 of the actual data rather than the theoretical 1–5 scale. With 91% of value scores above 4.3, a full-scale ramp renders every point the same shade.

---

## Data source

[Inside Airbnb — San Francisco](https://insideairbnb.com/get-the-data/), scrape dated 2026-06-14, published under a Creative Commons CC0 1.0 Universal licence.

The year-over-year figures above come from the 2025-06-17 scrape, which is not committed here to keep the repository small. It is available from Inside Airbnb's archive, and earlier commits in this repository still contain it.

`estimated_occupancy_l365d` and `estimated_revenue_l365d` are Inside Airbnb's modelled estimates derived from review pacing, not observed bookings, and are treated as such throughout.

## Limitations

- Prices are host asking prices, not transaction prices, and are not conditioned on availability.
- 19% of listings have no price at all.
- There is no booking data, so demand is inferred from review pacing and availability.
- Host responsiveness cannot be measured in this vintage.
- `availability_365 = 0` is ambiguous: it means fully booked or delisted, and the column cannot distinguish them.
