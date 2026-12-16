
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ============================================================
# ESTATEIQ - COMPLETE EXPLORATORY DATA ANALYSIS
# PHASE 5.2
# ============================================================

DATA_PATH = "data/processed/dubai_property_sales_cleaned.csv"
FIGURE_DIR = "reports/figures"

os.makedirs(FIGURE_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")

# ------------------------------------------------------------
# 1. LOAD DATASET
# ------------------------------------------------------------

df = pd.read_csv(DATA_PATH)

print("\n" + "=" * 65)
print("       ESTATEIQ - COMPLETE EXPLORATORY DATA ANALYSIS")
print("=" * 65)

print("\n1. DATASET OVERVIEW")
print("-" * 65)
print("Dataset shape:", df.shape)
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nDataset information:")
df.info()

print("\nFirst five records:")
print(df.head().to_string())

# ------------------------------------------------------------
# 2. MISSING VALUE ANALYSIS
# ------------------------------------------------------------

print("\n2. MISSING VALUE ANALYSIS")
print("-" * 65)

missing = pd.DataFrame({
    "Missing_Count": df.isnull().sum(),
    "Missing_Percentage": (df.isnull().sum() / len(df)) * 100
})

missing = missing[missing["Missing_Count"] > 0]
missing = missing.sort_values(
    by="Missing_Percentage",
    ascending=False
)

if missing.empty:
    print("No missing values found.")
else:
    print(missing.to_string())

print("Total missing cells:", df.isnull().sum().sum())

# ------------------------------------------------------------
# 3. DUPLICATE ANALYSIS
# ------------------------------------------------------------

print("\n3. DUPLICATE ANALYSIS")
print("-" * 65)

print("Total records:", len(df))
print(
    "Duplicate transaction IDs:",
    df["transaction_hash_id"].duplicated().sum()
)

if "duplicate_transaction_flag" in df.columns:
    print("\nDuplicate flag distribution:")
    print(df["duplicate_transaction_flag"].value_counts())

# ------------------------------------------------------------
# 4. NUMERICAL DESCRIPTIVE STATISTICS
# ------------------------------------------------------------

print("\n4. NUMERICAL DESCRIPTIVE STATISTICS")
print("-" * 65)

numerical_columns = [
    "amount_aed",
    "amount_per_sqm_aed",
    "bedrooms",
    "built_up_area_sqm",
    "plot_area_sqm",
    "balcony_area_sqm"
]

print(df[numerical_columns].describe().to_string())

print("\nOverall property price statistics:")
print("Average price:", round(df["amount_aed"].mean(), 2))
print("Median price:", round(df["amount_aed"].median(), 2))
print("Minimum price:", round(df["amount_aed"].min(), 2))
print("Maximum price:", round(df["amount_aed"].max(), 2))
print(
    "Average price per sqm:",
    round(df["amount_per_sqm_aed"].mean(), 2)
)

# ------------------------------------------------------------
# 5. CATEGORICAL ANALYSIS
# ------------------------------------------------------------

print("\n5. CATEGORICAL ANALYSIS")
print("-" * 65)

categorical_columns = [
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "price_validation_status",
    "mismatch_severity"
]

for column in categorical_columns:
    print(f"\n{column.upper()} DISTRIBUTION")
    print(df[column].value_counts(dropna=False).to_string())

# ------------------------------------------------------------
# 6. GEOGRAPHICAL ANALYSIS
# ------------------------------------------------------------

print("\n6. TOP 10 DISTRICTS BY TRANSACTION COUNT")
print("-" * 65)

district_counts = df["district_name_en"].value_counts().head(10)
print(district_counts.to_string())

print("\nTOP 10 COMMUNITIES BY TRANSACTION COUNT")
print("-" * 65)

community_counts = df["community_name_en"].value_counts().head(10)
print(community_counts.to_string())

# ------------------------------------------------------------
# 7. TRANSACTION DATE ANALYSIS
# ------------------------------------------------------------

print("\n7. TRANSACTION DATE ANALYSIS")
print("-" * 65)

dates = pd.to_datetime(df["transaction_date"], errors="coerce")

print("Invalid dates:", dates.isna().sum())
print("Earliest date:", dates.min())
print("Latest date:", dates.max())

date_data = pd.DataFrame({"transaction_date": dates})
date_data = date_data.dropna()

date_data["year"] = date_data["transaction_date"].dt.year
date_data["year_month"] = (
    date_data["transaction_date"].dt.to_period("M")
)

yearly_counts = date_data["year"].value_counts().sort_index()

monthly_counts = (
    date_data["year_month"].value_counts().sort_index()
)

print("\nTransactions by year:")
print(yearly_counts.to_string())

print("\nTransactions by month:")
print(monthly_counts.to_string())

# ------------------------------------------------------------
# 8. PROPERTY PRICE BY DISTRICT
# ------------------------------------------------------------

print("\n8. AVERAGE PROPERTY PRICE BY DISTRICT")
print("-" * 65)

district_prices = (
    df.groupby("district_name_en")["amount_aed"]
    .agg(["mean", "count"])
    .query("count >= 3")
    .sort_values("mean", ascending=False)
    .head(10)
    .reset_index()
)

print(district_prices.to_string(index=False))

# ------------------------------------------------------------
# 9. MEDIAN PROPERTY PRICE BY DISTRICT
# ------------------------------------------------------------

print("\n9. MEDIAN PROPERTY PRICE BY DISTRICT")
print("-" * 65)

district_median = (
    df.groupby("district_name_en")["amount_aed"]
    .agg(["median", "count"])
    .query("count >= 3")
    .sort_values("median", ascending=False)
    .head(10)
    .reset_index()
)

print(district_median.to_string(index=False))

# ------------------------------------------------------------
# 10. AVERAGE PRICE PER SQM BY DISTRICT
# ------------------------------------------------------------

print("\n10. AVERAGE PRICE PER SQM BY DISTRICT")
print("-" * 65)

district_price_sqm = (
    df.groupby("district_name_en")["amount_per_sqm_aed"]
    .agg(["mean", "count"])
    .query("count >= 3")
    .sort_values("mean", ascending=False)
    .head(10)
    .reset_index()
)

print(district_price_sqm.to_string(index=False))

# ------------------------------------------------------------
# 11. PRICE BY COMPLETION STATUS
# ------------------------------------------------------------

print("\n11. PROPERTY PRICE BY COMPLETION STATUS")
print("-" * 65)

completion_analysis = (
    df.groupby("completion_status")["amount_aed"]
    .agg(["count", "mean", "median"])
    .reset_index()
)

print(completion_analysis.to_string(index=False))

# ------------------------------------------------------------
# 12. PRICE BY SALE MARKET
# ------------------------------------------------------------

print("\n12. PROPERTY PRICE BY SALE MARKET")
print("-" * 65)

sale_analysis = (
    df.groupby("sale_market")["amount_aed"]
    .agg(["count", "mean", "median"])
    .reset_index()
)

print(sale_analysis.to_string(index=False))

# ------------------------------------------------------------
# 13. PRICE BY PROPERTY TYPE
# ------------------------------------------------------------

print("\n13. PROPERTY PRICE BY PROPERTY TYPE")
print("-" * 65)

type_analysis = (
    df.groupby("property_type")["amount_aed"]
    .agg(["count", "mean", "median"])
    .sort_values("mean", ascending=False)
    .reset_index()
)

print(type_analysis.to_string(index=False))

# ------------------------------------------------------------
# 14. PRICE VALIDATION ANALYSIS
# ------------------------------------------------------------

print("\n14. PRICE VALIDATION ANALYSIS")
print("-" * 65)

print("\nValidation status:")
print(df["price_validation_status"].value_counts().to_string())

print("\nMismatch severity:")
print(df["mismatch_severity"].value_counts().to_string())

# ------------------------------------------------------------
# 15. VISUALIZATION HELPER
# ------------------------------------------------------------

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        os.path.join(FIGURE_DIR, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()
    print("Saved:", filename)


print("\n" + "=" * 65)
print("15. GENERATING ALL VISUALIZATIONS")
print("=" * 65)

# Chart 1: Property price distribution

plt.figure(figsize=(10, 6))
sns.histplot(
    data=df,
    x="amount_aed",
    bins=40,
    kde=True
)
plt.xscale("log")
plt.title("Dubai Property Price Distribution")
plt.xlabel("Property Price (AED - Log Scale)")
plt.ylabel("Number of Transactions")
save_chart("property_price_distribution.png")

# Chart 2: Property price by property type

plt.figure(figsize=(12, 7))
sns.boxplot(
    data=df,
    x="property_type",
    y="amount_aed"
)
plt.yscale("log")
plt.title("Property Price by Property Type")
plt.xlabel("Property Type")
plt.ylabel("Property Price (AED - Log Scale)")
plt.xticks(rotation=45, ha="right")
save_chart("property_price_by_type.png")

# Chart 3: Transactions by property type

plt.figure(figsize=(12, 7))
sns.countplot(
    data=df,
    x="property_type",
    order=df["property_type"].value_counts().index
)
plt.title("Transactions by Property Type")
plt.xlabel("Property Type")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=45, ha="right")
save_chart("transactions_by_property_type.png")

# Chart 4: Transactions by completion status

plt.figure(figsize=(9, 6))
sns.countplot(
    data=df,
    x="completion_status",
    order=df["completion_status"].value_counts().index
)
plt.title("Transactions by Completion Status")
plt.xlabel("Completion Status")
plt.ylabel("Number of Transactions")
save_chart("transactions_by_completion_status.png")

# Chart 5: Transactions by sale market

plt.figure(figsize=(9, 6))
sns.countplot(
    data=df,
    x="sale_market",
    order=df["sale_market"].value_counts().index
)
plt.title("Transactions by Sale Market")
plt.xlabel("Sale Market")
plt.ylabel("Number of Transactions")
save_chart("transactions_by_sale_market.png")

# Chart 6: Average property price by district

plt.figure(figsize=(12, 7))
sns.barplot(
    data=district_prices,
    x="mean",
    y="district_name_en"
)
plt.title("Top Districts by Average Property Price")
plt.xlabel("Average Property Price (AED)")
plt.ylabel("District")
save_chart("average_property_price_by_district.png")

# Chart 7: Average price per sqm by district

plt.figure(figsize=(12, 7))
sns.barplot(
    data=district_price_sqm,
    x="mean",
    y="district_name_en"
)
plt.title("Top Districts by Average Price per Square Metre")
plt.xlabel("Average Price per SQM (AED)")
plt.ylabel("District")
save_chart("average_price_per_sqm_by_district.png")

# Chart 8: Monthly transaction trend

monthly_chart = (
    date_data.set_index("transaction_date")
    .resample("ME")
    .size()
    .reset_index(name="transaction_count")
)

plt.figure(figsize=(14, 6))
sns.lineplot(
    data=monthly_chart,
    x="transaction_date",
    y="transaction_count",
    marker="o"
)
plt.title("Monthly Property Transaction Distribution")
plt.xlabel("Transaction Month")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=45)
save_chart("monthly_transaction_trend.png")

# Chart 9: Median property price by district

plt.figure(figsize=(12, 7))
sns.barplot(
    data=district_median,
    x="median",
    y="district_name_en"
)
plt.title("Top Districts by Median Property Price")
plt.xlabel("Median Property Price (AED)")
plt.ylabel("District")
save_chart("median_property_price_by_district.png")

# Chart 10: Transactions by property category

category_counts = (
    df["property_category"]
    .value_counts()
    .rename_axis("property_category")
    .reset_index(name="transaction_count")
)

plt.figure(figsize=(9, 6))
sns.barplot(
    data=category_counts,
    x="property_category",
    y="transaction_count"
)
plt.title("Residential vs Commercial Transactions")
plt.xlabel("Property Category")
plt.ylabel("Number of Transactions")
save_chart("transactions_by_property_category.png")

# Chart 11: Property price by completion status

plt.figure(figsize=(10, 6))
sns.boxplot(
    data=df,
    x="completion_status",
    y="amount_aed"
)
plt.yscale("log")
plt.title("Property Price by Completion Status")
plt.xlabel("Completion Status")
plt.ylabel("Property Price (AED - Log Scale)")
save_chart("property_price_by_completion_status.png")

# Chart 12: Property price by sale market

plt.figure(figsize=(10, 6))
sns.boxplot(
    data=df,
    x="sale_market",
    y="amount_aed"
)
plt.yscale("log")
plt.title("Property Price by Sale Market")
plt.xlabel("Sale Market")
plt.ylabel("Property Price (AED - Log Scale)")
save_chart("property_price_by_sale_market.png")

# Chart 13: Average property price by property type

plt.figure(figsize=(12, 7))
sns.barplot(
    data=type_analysis,
    x="mean",
    y="property_type"
)
plt.title("Average Property Price by Property Type")
plt.xlabel("Average Property Price (AED)")
plt.ylabel("Property Type")
save_chart("average_property_price_by_type.png")

# Chart 14: Yearly transaction distribution

yearly_chart = (
    yearly_counts
    .rename_axis("year")
    .reset_index(name="transaction_count")
)

plt.figure(figsize=(10, 6))
sns.barplot(
    data=yearly_chart,
    x="year",
    y="transaction_count"
)
plt.title("Transactions by Year")
plt.xlabel("Year")
plt.ylabel("Number of Transactions")
save_chart("transactions_by_year.png")

# Chart 15: Price validation status

plt.figure(figsize=(9, 6))
sns.countplot(
    data=df,
    x="price_validation_status",
    order=df["price_validation_status"].value_counts().index
)
plt.title("Property Price Validation Status")
plt.xlabel("Validation Status")
plt.ylabel("Number of Transactions")
save_chart("price_validation_status.png")

# Chart 16: Mismatch severity

severity_data = df[
    df["mismatch_severity"] != "Not applicable"
]

plt.figure(figsize=(10, 6))
sns.countplot(
    data=severity_data,
    x="mismatch_severity",
    order=severity_data["mismatch_severity"].value_counts().index
)
plt.title("Price Mismatch Severity")
plt.xlabel("Mismatch Severity")
plt.ylabel("Number of Transactions")
save_chart("price_mismatch_severity.png")

# ------------------------------------------------------------
# 16. FINAL REPORT
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("          ESTATEIQ - EDA EXECUTION SUMMARY")
print("=" * 65)

print("Total dataset records:", len(df))
print("Total dataset columns:", len(df.columns))
print("Total missing cells:", df.isnull().sum().sum())
print("Total duplicate transaction IDs:",
      df["transaction_hash_id"].duplicated().sum())

print("Total visualizations generated: 16")
print("Visualization folder:", FIGURE_DIR)

print("\nEDA ANALYSIS COMPLETED SUCCESSFULLY!")
print("=" * 65)
