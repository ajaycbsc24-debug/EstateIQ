
import os
import pandas as pd

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

INPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "dubai_property_sales_cleaned.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "dubai_property_sales_feature_engineered.csv"
)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

print("\nESTATEIQ - FEATURE ENGINEERING")
print("=" * 55)

df = pd.read_csv(INPUT_FILE)

original_rows = len(df)

print("\nOriginal dataset shape:", df.shape)


# --------------------------------------------------
# 3. CONVERT TRANSACTION DATE
# --------------------------------------------------

df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    errors="coerce"
)

# Extract date-based features
df["transaction_year"] = df["transaction_date"].dt.year

df["transaction_month"] = df["transaction_date"].dt.month

df["transaction_quarter"] = (
    df["transaction_date"].dt.quarter
)

df["transaction_day"] = df["transaction_date"].dt.day

print("\nDate features created.")


# --------------------------------------------------
# 4. PROPERTY SIZE CATEGORY
# --------------------------------------------------

# Categories based on built-up area in square metres.
# Missing values remain classified as Unknown.

df["area_category"] = pd.cut(
    df["built_up_area_sqm"],
    bins=[-float("inf"), 50, 100, 200, float("inf")],
    labels=[
        "Small",
        "Medium",
        "Large",
        "Very Large"
    ]
)

df["area_category"] = (
    df["area_category"]
    .astype("object")
    .fillna("Unknown")
)

print("Property area categories created.")


# --------------------------------------------------
# 5. BEDROOM CATEGORY
# --------------------------------------------------

def classify_bedrooms(value):

    if pd.isna(value):
        return "Unknown"

    if value == 0:
        return "Studio"

    if value == 1:
        return "1 Bedroom"

    if value == 2:
        return "2 Bedrooms"

    if value == 3:
        return "3 Bedrooms"

    return "4+ Bedrooms"


df["bedroom_category"] = (
    df["bedrooms"].apply(classify_bedrooms)
)

print("Bedroom categories created.")


# --------------------------------------------------
# 6. PROPERTY MARKET CATEGORY
# --------------------------------------------------

# Use the existing property_category column.
# Do not infer a new category from property names.

df["market_segment"] = (
    df["property_category"]
    .fillna("Unknown")
    .str.strip()
    .str.title()
)

print("Market segment created.")


# --------------------------------------------------
# 7. COMPLETION CATEGORY
# --------------------------------------------------

df["completion_category"] = (
    df["completion_status"]
    .fillna("Unknown")
    .str.strip()
    .str.replace("_", " ")
    .str.title()
)

print("Completion category created.")


# --------------------------------------------------
# 8. VERIFY DATASET
# --------------------------------------------------

print("\nFEATURE ENGINEERING VALIDATION")
print("=" * 55)

print("Original records:", original_rows)
print("Final records:", len(df))

print(
    "Record count preserved:",
    original_rows == len(df)
)

print(
    "Duplicate transaction IDs:",
    df["transaction_hash_id"].duplicated().sum()
)

new_features = [
    "transaction_year",
    "transaction_month",
    "transaction_quarter",
    "transaction_day",
    "area_category",
    "bedroom_category",
    "market_segment",
    "completion_category"
]

print("\nNew features created:")

for feature in new_features:
    print(
        feature,
        "->",
        df[feature].nunique(),
        "unique categories/values"
    )


# --------------------------------------------------
# 9. FEATURE SUMMARY
# --------------------------------------------------

print("\nAREA CATEGORY DISTRIBUTION")
print(df["area_category"].value_counts(dropna=False))

print("\nBEDROOM CATEGORY DISTRIBUTION")
print(df["bedroom_category"].value_counts(dropna=False))

print("\nMARKET SEGMENT DISTRIBUTION")
print(df["market_segment"].value_counts(dropna=False))

print("\nCOMPLETION CATEGORY DISTRIBUTION")
print(df["completion_category"].value_counts(dropna=False))


# --------------------------------------------------
# 10. SAVE FEATURE-ENGINEERED DATASET
# --------------------------------------------------

df.to_csv(OUTPUT_FILE, index=False)

print("\nFINAL DATASET SHAPE:", df.shape)

print("\nSaved feature-engineered dataset:")
print(OUTPUT_FILE)

print("\nFEATURE ENGINEERING COMPLETED SUCCESSFULLY!")
