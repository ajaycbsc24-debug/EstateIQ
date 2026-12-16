
import os
import pandas as pd

# --------------------------------------------------
# 1. PATHS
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

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "reports",
    "analysis"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nESTATEIQ - ML FEATURE SELECTION")
print("=" * 60)

df = pd.read_csv(INPUT_FILE)

print("Dataset shape:", df.shape)
print("Records:", len(df))


# --------------------------------------------------
# 3. DEFINE TARGET
# --------------------------------------------------

TARGET = "amount_aed"

print("\nTARGET VARIABLE:", TARGET)

print(
    "Target missing values:",
    df[TARGET].isna().sum()
)

print(
    "Target minimum:",
    df[TARGET].min()
)

print(
    "Target maximum:",
    df[TARGET].max()
)


# --------------------------------------------------
# 4. IDENTIFY CANDIDATE FEATURES
# --------------------------------------------------

candidate_features = [
    "property_type",
    "property_category",
    "bedrooms",
    "built_up_area_sqm",
    "plot_area_sqm",
    "balcony_area_sqm",
    "completion_status",
    "sale_market",
    "district_name_en",
    "latitude",
    "longitude",
    "transaction_year",
    "transaction_month"
]

# Keep only columns that actually exist.
candidate_features = [
    col for col in candidate_features
    if col in df.columns
]

print("\nCANDIDATE FEATURES")

for feature in candidate_features:
    print("-", feature)


# --------------------------------------------------
# 5. IDENTIFY POTENTIAL DATA LEAKAGE
# --------------------------------------------------

leakage_features = [
    "amount_per_sqm_aed",
    "calculated_built_price_sqm",
    "calculated_plot_price_sqm",
    "built_price_difference_pct",
    "plot_price_difference_pct",
    "best_price_difference_pct",
    "price_validation_status",
    "mismatch_severity",
    "invalid_price_flag",
    "invalid_price_per_sqm_flag",
    "transaction_hash_id"
]

leakage_features = [
    col for col in leakage_features
    if col in df.columns
]

print("\nPOTENTIAL LEAKAGE / EXCLUSION FEATURES")

for feature in leakage_features:
    print("-", feature)


# --------------------------------------------------
# 6. MISSING VALUE ANALYSIS
# --------------------------------------------------

print("\nFEATURE MISSING VALUE ANALYSIS")

missing_summary = pd.DataFrame({
    "missing_count": df[candidate_features].isna().sum(),
    "missing_percentage": (
        df[candidate_features].isna().mean() * 100
    ).round(2)
})

print(missing_summary.sort_values(
    "missing_percentage",
    ascending=False
))


# --------------------------------------------------
# 7. CATEGORICAL FEATURE ANALYSIS
# --------------------------------------------------

categorical_features = df[
    candidate_features
].select_dtypes(include=["object"]).columns.tolist()

print("\nCATEGORICAL FEATURES")

for feature in categorical_features:
    print(
        feature,
        "->",
        df[feature].nunique(),
        "unique values"
    )


# --------------------------------------------------
# 8. NUMERICAL FEATURE ANALYSIS
# --------------------------------------------------

numerical_features = df[
    candidate_features
].select_dtypes(include=["number"]).columns.tolist()

print("\nNUMERICAL FEATURES")

for feature in numerical_features:
    print(
        feature,
        "->",
        "Minimum:", df[feature].min(),
        "| Maximum:", df[feature].max()
    )


# --------------------------------------------------
# 9. CREATE FEATURE AUDIT
# --------------------------------------------------

audit_rows = []

for feature in candidate_features:

    audit_rows.append({
        "feature": feature,
        "role": "Candidate predictor",
        "data_type": str(df[feature].dtype),
        "missing_count": int(df[feature].isna().sum()),
        "missing_percentage": round(
            df[feature].isna().mean() * 100, 2
        ),
        "unique_values": int(df[feature].nunique())
    })

for feature in leakage_features:

    audit_rows.append({
        "feature": feature,
        "role": "Potential leakage / excluded",
        "data_type": str(df[feature].dtype),
        "missing_count": int(df[feature].isna().sum()),
        "missing_percentage": round(
            df[feature].isna().mean() * 100, 2
        ),
        "unique_values": int(df[feature].nunique())
    })

audit = pd.DataFrame(audit_rows)

OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "feature_selection_audit.csv"
)

audit.to_csv(OUTPUT_FILE, index=False)


# --------------------------------------------------
# 10. FINAL VALIDATION
# --------------------------------------------------

print("\nFINAL VALIDATION")
print("=" * 60)

print("Target:", TARGET)

print("Candidate predictors:", len(candidate_features))

print("Potential leakage/exclusion columns:", len(leakage_features))

print("Original records:", len(df))

print("Audit file saved:", OUTPUT_FILE)

print("\nFEATURE SELECTION AUDIT COMPLETED!")
