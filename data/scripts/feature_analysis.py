
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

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
    "dubai_property_sales_feature_engineered.csv"
)

FIGURE_DIR = os.path.join(
    BASE_DIR,
    "reports",
    "figures"
)

os.makedirs(FIGURE_DIR, exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nESTATEIQ - FEATURE RELATIONSHIP ANALYSIS")
print("=" * 60)

df = pd.read_csv(INPUT_FILE)

print("\nDataset shape:", df.shape)


def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        os.path.join(FIGURE_DIR, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()
    print("Saved:", filename)


# --------------------------------------------------
# 3. AREA VS PROPERTY PRICE
# --------------------------------------------------

print("\n1. BUILT-UP AREA VS PROPERTY PRICE")

area_data = df[
    ["built_up_area_sqm", "amount_aed"]
].dropna()

print(
    "Correlation:",
    area_data["built_up_area_sqm"].corr(
        area_data["amount_aed"]
    )
)

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=area_data,
    x="built_up_area_sqm",
    y="amount_aed",
    alpha=0.65
)

plt.yscale("log")
plt.title("Built-up Area vs Property Price")
plt.xlabel("Built-up Area (sqm)")
plt.ylabel("Property Price (AED, log scale)")

save_chart("area_vs_property_price.png")


# --------------------------------------------------
# 4. BEDROOMS VS PROPERTY PRICE
# --------------------------------------------------

print("\n2. BEDROOMS VS PROPERTY PRICE")

bedroom_data = df[
    ["bedrooms", "amount_aed"]
].dropna()

bedroom_summary = (
    bedroom_data.groupby("bedrooms")["amount_aed"]
    .agg(["count", "mean", "median"])
    .sort_index()
)

print(bedroom_summary)

plt.figure(figsize=(10, 6))

sns.boxplot(
    data=bedroom_data,
    x="bedrooms",
    y="amount_aed"
)

plt.yscale("log")
plt.title("Property Price by Number of Bedrooms")
plt.xlabel("Bedrooms")
plt.ylabel("Property Price (AED, log scale)")

save_chart("bedrooms_vs_property_price.png")


# --------------------------------------------------
# 5. PROPERTY PRICE BY AREA CATEGORY
# --------------------------------------------------

print("\n3. PROPERTY PRICE BY AREA CATEGORY")

area_summary = (
    df.groupby("area_category", observed=False)["amount_aed"]
    .agg(["count", "mean", "median"])
    .sort_values("median", ascending=False)
)

print(area_summary)

plt.figure(figsize=(10, 6))

sns.boxplot(
    data=df,
    x="area_category",
    y="amount_aed",
    order=["Small", "Medium", "Large", "Very Large", "Unknown"]
)

plt.yscale("log")
plt.title("Property Price by Built-up Area Category")
plt.xlabel("Area Category")
plt.ylabel("Property Price (AED, log scale)")
plt.xticks(rotation=15)

save_chart("price_by_area_category.png")


# --------------------------------------------------
# 6. PROPERTY PRICE BY DISTRICT
# --------------------------------------------------

print("\n4. PROPERTY PRICE BY DISTRICT")

district_summary = (
    df.groupby("district_name_en")["amount_aed"]
    .agg(["count", "mean", "median"])
)

district_summary = (
    district_summary[district_summary["count"] >= 3]
    .sort_values("median", ascending=False)
)

print("\nTop 10 districts by median property price:")
print(district_summary.head(10))

district_plot = district_summary.head(10).reset_index()

plt.figure(figsize=(12, 7))

sns.barplot(
    data=district_plot,
    x="median",
    y="district_name_en"
)

plt.title("Top Districts by Median Property Price")
plt.xlabel("Median Property Price (AED)")
plt.ylabel("District")

save_chart("district_median_price_analysis.png")


# --------------------------------------------------
# 7. NUMERICAL CORRELATION ANALYSIS
# --------------------------------------------------

print("\n5. NUMERICAL FEATURE CORRELATION")

numeric_columns = [
    "amount_aed",
    "amount_per_sqm_aed",
    "bedrooms",
    "built_up_area_sqm",
    "plot_area_sqm",
    "balcony_area_sqm",
    "transaction_year",
    "transaction_month",
    "transaction_quarter"
]

numeric_data = df[numeric_columns]

correlation_matrix = numeric_data.corr(
    method="spearman"
)

print("\nSpearman correlation with property price:")

print(
    correlation_matrix["amount_aed"]
    .sort_values(ascending=False)
)

plt.figure(figsize=(12, 9))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    center=0
)

plt.title("Numerical Feature Correlation (Spearman)")

save_chart("feature_correlation_heatmap.png")


# --------------------------------------------------
# 8. PROPERTY TYPE VS PRICE
# --------------------------------------------------

print("\n6. PROPERTY TYPE VS PRICE")

type_summary = (
    df.groupby("property_type")["amount_aed"]
    .agg(["count", "mean", "median"])
    .sort_values("median", ascending=False)
)

print(type_summary)

type_plot = (
    type_summary[type_summary["count"] >= 3]
    .reset_index()
)

plt.figure(figsize=(12, 7))

sns.barplot(
    data=type_plot,
    x="median",
    y="property_type"
)

plt.title("Median Property Price by Property Type")
plt.xlabel("Median Property Price (AED)")
plt.ylabel("Property Type")

save_chart("property_type_price_relationship.png")


# --------------------------------------------------
# 9. COMPLETION STATUS VS PRICE
# --------------------------------------------------

print("\n7. COMPLETION STATUS VS PRICE")

completion_summary = (
    df.groupby("completion_category")["amount_aed"]
    .agg(["count", "mean", "median"])
)

print(completion_summary)

plt.figure(figsize=(9, 6))

sns.boxplot(
    data=df,
    x="completion_category",
    y="amount_aed"
)

plt.yscale("log")
plt.title("Property Price by Completion Status")
plt.xlabel("Completion Status")
plt.ylabel("Property Price (AED, log scale)")

save_chart("completion_status_price_relationship.png")


# --------------------------------------------------
# 10. EXPORT ANALYSIS TABLES
# --------------------------------------------------

ANALYSIS_DIR = os.path.join(
    BASE_DIR,
    "reports",
    "analysis"
)

os.makedirs(ANALYSIS_DIR, exist_ok=True)

district_summary.to_csv(
    os.path.join(ANALYSIS_DIR, "district_price_analysis.csv")
)

bedroom_summary.to_csv(
    os.path.join(ANALYSIS_DIR, "bedroom_price_analysis.csv")
)

area_summary.to_csv(
    os.path.join(ANALYSIS_DIR, "area_category_price_analysis.csv")
)

type_summary.to_csv(
    os.path.join(ANALYSIS_DIR, "property_type_price_analysis.csv")
)

correlation_matrix.to_csv(
    os.path.join(ANALYSIS_DIR, "feature_correlation_matrix.csv")
)


# --------------------------------------------------
# 11. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 60)
print("FEATURE RELATIONSHIP ANALYSIS SUMMARY")
print("=" * 60)

print("Records analysed:", len(df))
print("Columns analysed:", len(numeric_columns))
print("Charts saved:", 7)

print("\nChart folder:", FIGURE_DIR)
print("Analysis tables:", ANALYSIS_DIR)

print("\nFEATURE RELATIONSHIP ANALYSIS COMPLETED!")
