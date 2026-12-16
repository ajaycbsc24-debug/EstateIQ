
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ============================================================
# ESTATEIQ - MODEL ERROR INVESTIGATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data" / "processed" / "ml_data_stratified"
SOURCE_FILE = ROOT / "data" / "processed" / "dubai_property_sales_feature_engineered.csv"

MODEL_DIR = ROOT / "models" / "stratified"
REPORT_DIR = ROOT / "reports" / "analysis" / "stratified"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("ESTATEIQ - MODEL ERROR INVESTIGATION")
print("=" * 65)

# ============================================================
# 1. LOAD DATA AND MODEL
# ============================================================

X_train = pd.read_csv(DATA_DIR / "X_train.csv")
X_test = pd.read_csv(DATA_DIR / "X_test.csv")

y_train = pd.read_csv(DATA_DIR / "y_train.csv")["amount_aed"]
y_test = pd.read_csv(DATA_DIR / "y_test.csv")["amount_aed"]

source = pd.read_csv(SOURCE_FILE)

model = joblib.load(MODEL_DIR / "best_model.pkl")

predictions = model.predict(X_test)

results = pd.DataFrame({
    "Actual_Price_AED": y_test.to_numpy(),
    "Predicted_Price_AED": predictions
})

results["Absolute_Error_AED"] = (
    results["Actual_Price_AED"] -
    results["Predicted_Price_AED"]
).abs()

results["Percentage_Error"] = (
    results["Absolute_Error_AED"] /
    results["Actual_Price_AED"]
) * 100

print("\nDATASET VALIDATION")
print("-" * 50)
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Source records:", len(source))
print("Test predictions:", len(results))

# ============================================================
# 2. OVERALL PERFORMANCE
# ============================================================

print("\nOVERALL MODEL PERFORMANCE")
print("-" * 50)

print(
    f"MAE: AED "
    f"{mean_absolute_error(y_test, predictions):,.2f}"
)

print(
    f"RMSE: AED "
    f"{mean_squared_error(y_test, predictions) ** 0.5:,.2f}"
)

print(f"R2 Score: {r2_score(y_test, predictions):.4f}")

# ============================================================
# 3. RARE CATEGORY INVESTIGATION
# ============================================================

print("\nRARE CATEGORY INVESTIGATION")
print("-" * 50)

categorical_columns = [
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "district_name_en"
]

rare_category_rows = []

for column in categorical_columns:

    if column not in source.columns:
        continue

    counts = source[column].fillna("Unknown").value_counts()

    for category, count in counts.items():

        rare_category_rows.append({
            "Feature": column,
            "Category": category,
            "Total_Records": count,
            "Rare_Category": count < 10
        })

rare_categories = pd.DataFrame(rare_category_rows)

rare_categories = rare_categories.sort_values(
    ["Feature", "Total_Records"],
    ascending=[True, True]
)

rare_categories.to_csv(
    REPORT_DIR / "rare_category_analysis.csv",
    index=False
)

print("Categories with fewer than 10 records:")

print(
    rare_categories[rare_categories["Rare_Category"]]
    .to_string(index=False)
)

# ============================================================
# 4. TRAINING PRICE DISTRIBUTION
# ============================================================

print("\nTRAINING PRICE DISTRIBUTION")
print("-" * 50)

training_distribution = y_train.describe(
    percentiles=[0.5, 0.75, 0.90, 0.95, 0.99]
)

print(training_distribution.to_string())

price_thresholds = [1_000_000, 3_000_000, 10_000_000,
                    50_000_000, 100_000_000]

threshold_results = []

for threshold in price_thresholds:

    training_count = int((y_train > threshold).sum())
    testing_count = int((y_test > threshold).sum())

    threshold_results.append({
        "Price_Threshold_AED": threshold,
        "Training_Count": training_count,
        "Testing_Count": testing_count
    })

threshold_report = pd.DataFrame(threshold_results)

threshold_report.to_csv(
    REPORT_DIR / "price_threshold_distribution.csv",
    index=False
)

print("\nPRICE THRESHOLD COUNTS")
print(threshold_report.to_string(index=False))

# ============================================================
# 5. LARGEST PREDICTION ERRORS
# ============================================================

print("\nTOP 15 LARGEST PREDICTION ERRORS")
print("-" * 50)

worst_predictions = results.sort_values(
    "Absolute_Error_AED",
    ascending=False
).head(15)

print(worst_predictions.to_string(index=False))

worst_predictions.to_csv(
    REPORT_DIR / "reliability_worst_predictions.csv",
    index=False
)

# ============================================================
# 6. ERROR BY PRICE CATEGORY
# ============================================================

print("\nERROR BY PRICE CATEGORY")
print("-" * 50)

price_bins = [
    0,
    1_000_000,
    3_000_000,
    10_000_000,
    50_000_000,
    float("inf")
]

price_labels = [
    "Budget",
    "Mid-range",
    "Premium",
    "Luxury",
    "Ultra-luxury"
]

results["Price_Band"] = pd.cut(
    results["Actual_Price_AED"],
    bins=price_bins,
    labels=price_labels,
    include_lowest=True
)

band_analysis = results.groupby(
    "Price_Band",
    observed=False
).agg(
    Transactions=("Actual_Price_AED", "count"),
    Mean_Actual_Price=("Actual_Price_AED", "mean"),
    MAE=("Absolute_Error_AED", "mean"),
    Median_Absolute_Error=("Absolute_Error_AED", "median"),
    Mean_Percentage_Error=("Percentage_Error", "mean")
).reset_index()

print(band_analysis.to_string(index=False))

band_analysis.to_csv(
    REPORT_DIR / "reliability_error_by_price_band.csv",
    index=False
)

# ============================================================
# 7. FEATURE IMPORTANCE INVESTIGATION
# ============================================================

print("\nTOP 20 MODEL FEATURES")
print("-" * 50)

if hasattr(model, "feature_importances_"):

    feature_importance = pd.DataFrame({
        "Feature": X_train.columns,
        "Importance": model.feature_importances_
    })

    feature_importance = feature_importance.sort_values(
        "Importance",
        ascending=False
    )

    print(feature_importance.head(20).to_string(index=False))

    feature_importance.to_csv(
        REPORT_DIR / "reliability_feature_importance.csv",
        index=False
    )

# ============================================================
# 8. EXTREME TRANSACTION INVESTIGATION
# ============================================================

print("\nEXTREME PRICE TRANSACTION INVESTIGATION")
print("-" * 50)

for threshold in [10_000_000, 50_000_000, 100_000_000]:

    train_count = int((y_train > threshold).sum())
    test_count = int((y_test > threshold).sum())

    print(f"\nAbove AED {threshold:,.0f}")
    print("Training transactions:", train_count)
    print("Testing transactions:", test_count)

# ============================================================
# 9. SAVE COMPLETE INVESTIGATION REPORT
# ============================================================

results.to_csv(
    REPORT_DIR / "complete_model_error_investigation.csv",
    index=False
)

print("\nSAVED REPORTS")
print("-" * 50)

print("1. rare_category_analysis.csv")
print("2. price_threshold_distribution.csv")
print("3. reliability_worst_predictions.csv")
print("4. reliability_error_by_price_band.csv")
print("5. reliability_feature_importance.csv")
print("6. complete_model_error_investigation.csv")

print("\nMODEL ERROR INVESTIGATION COMPLETED!")
print("=" * 65)
