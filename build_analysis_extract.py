"""
Builds the listing-level analysis extract for the budget-traveller map and
price-vs-value quadrant dashboards.

Design: keep all 7,332 rows and FLAG them. Do not pre-filter and do not
pre-aggregate -- Tableau needs listing-level grain so that filters recompute
neighborhood medians dynamically. Pre-aggregated summary tables cannot respond
to a budget slider.
"""
import numpy as np
import pandas as pd

VINTAGE = "2026-06-14"
SRC = f"listings_{VINTAGE}.csv"
OUT = f"listings_analysis_{VINTAGE}.csv"

df = pd.read_csv(SRC, low_memory=False)

# --- price: strip $ and , ---------------------------------------------------
df["price_num"] = pd.to_numeric(
    df["price"].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce"
)

# --- flags, not filters -----------------------------------------------------
df["has_price"] = df.price_num.notna()
df["has_reviews"] = df.review_scores_rating.notna()
df["review_confidence"] = pd.cut(
    df.number_of_reviews,
    bins=[-1, 0, 4, 19, np.inf],
    labels=["No reviews", "1-4 reviews", "5-19 reviews", "20+ reviews"],
)

# price outliers: winsorize at the 99th percentile within room type
df["price_capped"] = df.price_num
df["is_price_outlier"] = False
for rt, idx in df.groupby("room_type").groups.items():
    s = df.loc[idx, "price_num"]
    if s.notna().sum() < 20:
        continue
    hi = s.quantile(0.99)
    df.loc[idx, "price_capped"] = s.clip(upper=hi)
    df.loc[idx, "is_price_outlier"] = s > hi

# --- normalized price -------------------------------------------------------
df["price_per_person"] = df.price_capped / df.accommodates.replace(0, np.nan)

# --- stay type (match the geospatial notebook's definition) -----------------
df["stay_type"] = np.where(df.minimum_nights >= 30, "Long stay", "Short term")

# --- host segmentation ------------------------------------------------------
df["host_size_bucket"] = pd.cut(
    df.calculated_host_listings_count,
    bins=[0, 1, 4, 20, np.inf],
    labels=["Single listing", "2-4 listings", "5-20 listings", "21+ listings"],
)
df["is_superhost"] = df.host_is_superhost.map({"t": "Superhost", "f": "Standard"})

# --- license / compliance ---------------------------------------------------
def license_class(v):
    if pd.isna(v):
        return "Not stated"
    v = str(v).strip()
    if v.lower().startswith("exempt"):
        return "Exempt"
    if "not needed" in v.lower():
        return "Not required"
    if "pending" in v.lower():
        return "Pending"
    return "Registered"

df["license_class"] = df.license.map(license_class)

COLS = [
    "id", "name", "listing_url",
    "neighbourhood_cleansed", "latitude", "longitude",
    "room_type", "property_type", "accommodates", "bedrooms", "bathrooms", "beds",
    "price_num", "price_capped", "price_per_person", "is_price_outlier", "has_price",
    "review_scores_rating", "review_scores_value", "review_scores_cleanliness",
    "review_scores_location", "review_scores_accuracy", "review_scores_communication",
    "number_of_reviews", "number_of_reviews_ltm", "reviews_per_month",
    "has_reviews", "review_confidence",
    "is_superhost", "hosts_time_as_host_years", "calculated_host_listings_count",
    "host_size_bucket",
    "minimum_nights", "stay_type", "availability_365", "availability_30",
    "estimated_occupancy_l365d", "license_class",
]

out = df[COLS].rename(columns={
    "neighbourhood_cleansed": "neighborhood",
    "price_num": "price",
})
out.to_csv(OUT, index=False)

print(f"wrote {OUT}: {len(out):,} rows x {len(out.columns)} cols\n")
print("retention flags (all rows kept):")
print(f"  has_price      {out.has_price.sum():,}")
print(f"  has_reviews    {out.has_reviews.sum():,}")
print(f"  price outliers {out.is_price_outlier.sum():,} (capped, not dropped)")
print(f"\nprice_per_person by room type (median):")
print(out.groupby("room_type").price_per_person.median().round(0).to_string())
