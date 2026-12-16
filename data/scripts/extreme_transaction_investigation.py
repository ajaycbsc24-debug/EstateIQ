
from pathlib import Path

import pandas as pd
import numpy as np


# ============================================================
# ESTATEIQ - EXTREME TRANSACTION INVESTIGATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

SOURCE_FILE = (
    ROOT / "data" / "processed" /
    "dubai_property_sales_feature_engineered.csv"
)

REPORT_DIR = ROOT / "reports" / "analysis" / "extreme_transactions"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "amount_aed"

print("=" * 70)
print("ESTATEIQ - EXTREME TRANSACTION INVESTIGATION")
print("=" * 70)


# ============================================================
# 1. LOAD DATA
# ============================================================

df = pd.read_csv(SOURCE_FILE)

print("\nDATASET OVERVIEW")
print("-" * 50)
print("Total records:", len(df))
print("Total columns:", len(df.columns))


# ============================================================
# 2. IDENTIFY HIGH-VALUE TRANSACTIONS
# ============================================================

thresholds = [10_000_000, 50_000_000, 100_000_000]

print("\nHIGH-VALUE TRANSACTION COUNTS")
print("-" * 50)

threshold_summary = []

for threshold in thresholds:

    subset = df[df[TARGET] > threshold]

    threshold_summary.append({
        "Price_Threshold_AED": threshold,
        "Transaction_Count": len(subset),
        "Average_Price_AED": subset[TARGET].mean(),
        "Maximum_Price_AED": subset[TARGET].max()
    })

    print(
        f"Above AED {threshold:,.0f}: "
        f"{len(subset)} transactions"
    )

pd.DataFrame(threshold_summary).to_csv(
    REPORT_DIR / "high_value_transaction_counts.csv",
    index=False
)


# ============================================================
# 3. INVESTIGATE TOP 20 MOST EXPENSIVE TRANSACTIONS
# ============================================================

print("\nTOP 20 MOST EXPENSIVE TRANSACTIONS")
print("-" * 50)

columns_to_display = [
    "amount_aed",
    "property_type",
    "property_category",
    "district_name_en",
    "bedrooms",
    "built_up_area_sqm",
    "plot_area_sqm",
    "completion_status",
    "sale_market",
    "transaction_year"
]

available_columns = [
    column for column in columns_to_display
    if column in df.columns
]

top_transactions = df.nlargest(
    20,
    TARGET
)[available_columns].copy()

print(top_transactions.to_string(index=False))

top_transactions.to_csv(
    REPORT_DIR / "top_20_expensive_transactions.csv",
    index=False
)


# ============================================================
# 4. INVESTIGATE THE AED 508 MILLION TRANSACTION
# ============================================================

print("\nAED 508 MILLION TRANSACTION INVESTIGATION")
print("-" * 50)

extreme_transaction = df.loc[
    df[TARGET].idxmax()
]

print(extreme_transaction[available_columns].to_string())

extreme_details = pd.DataFrame([{
    column: extreme_transaction[column]
    for column in available_columns
}])

extreme_details.to_csv(
    REPORT_DIR / "maximum_value_transaction.csv",
    index=False
)


# ============================================================
# 5. COMPARE EXTREME TRANSACTIONS WITH THE REST
# ============================================================

print("\nEXTREME VS OTHER TRANSACTIONS")
print("-" * 50)

df["Price_Group"] = np.where(
    df[TARGET] > 10_000_000,
    "Above 10M",
    "10M or Below"
)

numeric_columns = [
    "amount_aed",
    "bedrooms",
    "built_up_area_sqm",
    "plot_area_sqm",
    "balcony_area_sqm"
]

numeric_columns = [
    column for column in numeric_columns
    if column in df.columns
]

comparison = df.groupby("Price_Group")[numeric_columns].agg(
    ["count", "median", "mean", "min", "max"]
)

print(comparison.to_string())

comparison.to_csv(
    REPORT_DIR / "extreme_vs_normal_comparison.csv"
)


# ============================================================
# 6. PROPERTY TYPE DISTRIBUTION OF HIGH-VALUE RECORDS
# ============================================================

print("\nHIGH-VALUE TRANSACTIONS BY PROPERTY TYPE")
print("-" * 50)

high_value = df[df[TARGET] > 10_000_000].copy()

if not high_value.empty:

    type_analysis = high_value.groupby(
        "property_type",
        dropna=False
    ).agg(
        Transactions=(TARGET, "count"),
        Mean_Price=(TARGET, "mean"),
        Median_Price=(TARGET, "median"),
        Maximum_Price=(TARGET, "max")
    ).reset_index()

    print(type_analysis.to_string(index=False))

    type_analysis.to_csv(
        REPORT_DIR / "high_value_by_property_type.csv",
        index=False
    )


# ============================================================
# 7. DISTRICT DISTRIBUTION OF HIGH-VALUE RECORDS
# ============================================================

print("\nHIGH-VALUE TRANSACTIONS BY DISTRICT")
print("-" * 50)

if not high_value.empty:

    district_analysis = high_value.groupby(
        "district_name_en",
        dropna=False
    ).agg(
        Transactions=(TARGET, "count"),
        Mean_Price=(TARGET, "mean"),
        Median_Price=(TARGET, "median"),
        Maximum_Price=(TARGET, "max")
    ).reset_index()

    district_analysis = district_analysis.sort_values(
        "Maximum_Price",
        ascending=False
    )

    print(district_analysis.to_string(index=False))

    district_analysis.to_csv(
        REPORT_DIR / "high_value_by_district.csv",
        index=False
    )


# ============================================================
# 8. CHECK DATA QUALITY OF EXTREME TRANSACTIONS
# ============================================================

print("\nEXTREME TRANSACTION DATA QUALITY")
print("-" * 50)

quality_columns = [
    "transaction_id",
    "amount_aed",
    "property_type",
    "district_name_en",
    "built_up_area_sqm",
    "plot_area_sqm",
    "latitude",
    "longitude",
    "transaction_date"
]

quality_columns = [
    column for column in quality_columns
    if column in df.columns
]

quality_report = high_value[quality_columns].copy()

quality_report["Missing_Field_Count"] = (
    quality_report.isna().sum(axis=1)
)

if "transaction_id" in quality_report.columns:

    quality_report["Duplicate_Transaction_ID"] = (
        quality_report["transaction_id"].duplicated(keep=False)
    )

print(quality_report.to_string(index=False))

quality_report.to_csv(
    REPORT_DIR / "high_value_data_quality.csv",
    index=False
)


# ============================================================
# 9. PRICE PER SQUARE METRE INVESTIGATION
# ============================================================

print("\nHIGH-VALUE PRICE PER SQUARE METRE")
print("-" * 50)

price_per_sqm_columns = [
    column for column in [
        "amount_per_sqm_aed",
        "calculated_built_price_sqm",
        "calculated_plot_price_sqm"
    ]
    if column in df.columns
]

if price_per_sqm_columns:

    sqm_analysis = high_value[
        available_columns + price_per_sqm_columns
    ].copy()

    print(sqm_analysis.to_string(index=False))

    sqm_analysis.to_csv(
        REPORT_DIR / "high_value_price_per_sqm.csv",
        index=False
    )


# ============================================================
# 10. INVESTIGATION SUMMARY
# ============================================================

print("\nINVESTIGATION SUMMARY")
print("-" * 50)

print("Total transactions:", len(df))
print("Transactions above AED 10M:", len(high_value))
print(
    "Maximum transaction price: AED "
    f"{df[TARGET].max():,.2f}"
)

print(
    "Median transaction price: AED "
    f"{df[TARGET].median():,.2f}"
)

print(
    "High-value records with missing fields:",
    int(quality_report["Missing_Field_Count"].gt(0).sum())
)

print("\nREPORTS SAVED TO:")
print(REPORT_DIR)

print("\nPHASE 5.17 INVESTIGATION COMPLETED!")
print("=" * 70)
