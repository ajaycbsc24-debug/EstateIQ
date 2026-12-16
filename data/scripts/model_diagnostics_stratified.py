
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "ml_data_stratified"

MODEL_DIR = PROJECT_ROOT / "models" / "stratified"

REPORT_DIR = PROJECT_ROOT / "reports" / "analysis" / "stratified"

FIGURE_DIR = PROJECT_ROOT / "reports" / "figures" / "stratified"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")


# --------------------------------------------------
# 2. LOAD MODEL AND TEST DATA
# --------------------------------------------------

print("=" * 65)
print("ESTATEIQ - STRATIFIED MODEL DIAGNOSTICS")
print("=" * 65)

model = joblib.load(MODEL_DIR / "best_model.pkl")

X_test = pd.read_csv(DATA_DIR / "X_test.csv")

y_test = pd.read_csv(DATA_DIR / "y_test.csv")["amount_aed"]

print("\nModel loaded: Random Forest")
print("Test records:", len(X_test))


# --------------------------------------------------
# 3. GENERATE PREDICTIONS
# --------------------------------------------------

predictions = model.predict(X_test)

diagnostics = pd.DataFrame({
    "Actual_Price_AED": y_test.values,
    "Predicted_Price_AED": predictions,
})

diagnostics["Error_AED"] = (
    diagnostics["Actual_Price_AED"]
    - diagnostics["Predicted_Price_AED"]
)

diagnostics["Absolute_Error_AED"] = (
    diagnostics["Error_AED"].abs()
)

diagnostics["Percentage_Error"] = (
    diagnostics["Absolute_Error_AED"]
    / diagnostics["Actual_Price_AED"]
) * 100

diagnostics["Actual_Price_Million"] = (
    diagnostics["Actual_Price_AED"] / 1_000_000
)

diagnostics["Predicted_Price_Million"] = (
    diagnostics["Predicted_Price_AED"] / 1_000_000
)


# --------------------------------------------------
# 4. OVERALL PERFORMANCE
# --------------------------------------------------

mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

print("\nOVERALL PERFORMANCE")
print("-" * 50)

print(f"MAE:  AED {mae:,.2f}")
print(f"RMSE: AED {rmse:,.2f}")
print(f"R2:   {r2:.4f}")

print(
    "Mean percentage error:",
    f"{diagnostics['Percentage_Error'].mean():.2f}%"
)

print(
    "Median percentage error:",
    f"{diagnostics['Percentage_Error'].median():.2f}%"
)


# --------------------------------------------------
# 5. ACTUAL VS PREDICTED PRICE
# --------------------------------------------------

plt.figure(figsize=(10, 7))

sns.scatterplot(
    data=diagnostics,
    x="Actual_Price_Million",
    y="Predicted_Price_Million",
    alpha=0.75,
)

max_price = max(
    diagnostics["Actual_Price_Million"].max(),
    diagnostics["Predicted_Price_Million"].max(),
)

plt.plot(
    [0, max_price],
    [0, max_price],
    linestyle="--",
    label="Perfect prediction",
)

plt.xlabel("Actual Price (AED Millions)")
plt.ylabel("Predicted Price (AED Millions)")
plt.title("Stratified Random Forest: Actual vs Predicted Prices")
plt.legend()
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "stratified_actual_vs_predicted.png",
    dpi=300,
)

plt.close()


# --------------------------------------------------
# 6. PREDICTION ERROR DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(10, 6))

sns.histplot(
    diagnostics["Error_AED"] / 1_000_000,
    bins=25,
    kde=True,
)

plt.axvline(0, linestyle="--")

plt.xlabel("Prediction Error (AED Millions)")
plt.ylabel("Number of Transactions")
plt.title("Stratified Random Forest: Prediction Error Distribution")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "stratified_error_distribution.png",
    dpi=300,
)

plt.close()


# --------------------------------------------------
# 7. ABSOLUTE ERROR DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(10, 6))

sns.boxplot(
    y=diagnostics["Absolute_Error_AED"] / 1_000_000
)

plt.ylabel("Absolute Error (AED Millions)")
plt.title("Stratified Random Forest: Absolute Prediction Errors")
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "stratified_absolute_errors.png",
    dpi=300,
)

plt.close()


# --------------------------------------------------
# 8. PRICE RANGE ERROR ANALYSIS
# --------------------------------------------------

price_bins = [
    0,
    1_000_000,
    3_000_000,
    10_000_000,
    50_000_000,
    np.inf,
]

price_labels = [
    "Budget",
    "Mid-range",
    "Premium",
    "Luxury",
    "Ultra-luxury",
]

diagnostics["Price_Band"] = pd.cut(
    diagnostics["Actual_Price_AED"],
    bins=price_bins,
    labels=price_labels,
    include_lowest=True,
)

band_analysis = (
    diagnostics.groupby(
        "Price_Band",
        observed=False,
    )
    .agg(
        Transactions=("Actual_Price_AED", "count"),
        Mean_Actual_Price=("Actual_Price_AED", "mean"),
        Mean_Predicted_Price=("Predicted_Price_AED", "mean"),
        MAE=("Absolute_Error_AED", "mean"),
        Median_Absolute_Error=("Absolute_Error_AED", "median"),
        Mean_Percentage_Error=("Percentage_Error", "mean"),
    )
    .reset_index()
)

band_analysis.to_csv(
    REPORT_DIR / "stratified_error_by_price_band.csv",
    index=False,
)

print("\nERROR BY PRICE BAND")
print("-" * 85)

print(band_analysis.to_string(index=False))


# --------------------------------------------------
# 9. HIGHEST-VALUE TRANSACTIONS
# --------------------------------------------------

highest_transactions = diagnostics.sort_values(
    by="Actual_Price_AED",
    ascending=False,
)

highest_transactions.to_csv(
    REPORT_DIR / "stratified_highest_value_predictions.csv",
    index=False,
)

print("\nTOP 10 HIGHEST-VALUE TRANSACTIONS")
print("-" * 85)

print(
    highest_transactions[
        [
            "Actual_Price_AED",
            "Predicted_Price_AED",
            "Absolute_Error_AED",
            "Percentage_Error",
        ]
    ].head(10).to_string(index=False)
)


# --------------------------------------------------
# 10. WORST PREDICTIONS
# --------------------------------------------------

worst_predictions = diagnostics.sort_values(
    by="Absolute_Error_AED",
    ascending=False,
)

worst_predictions.head(20).to_csv(
    REPORT_DIR / "stratified_worst_predictions.csv",
    index=False,
)

print("\nTOP 10 LARGEST PREDICTION ERRORS")
print("-" * 85)

print(
    worst_predictions[
        [
            "Actual_Price_AED",
            "Predicted_Price_AED",
            "Absolute_Error_AED",
            "Percentage_Error",
        ]
    ].head(10).to_string(index=False)
)


# --------------------------------------------------
# 11. ERROR BY PRICE BAND CHART
# --------------------------------------------------

plt.figure(figsize=(11, 6))

sns.barplot(
    data=band_analysis,
    x="Price_Band",
    y="MAE",
)

plt.xlabel("Property Price Band")
plt.ylabel("Mean Absolute Error (AED)")
plt.title("Random Forest Prediction Error by Price Band")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "stratified_error_by_price_band.png",
    dpi=300,
)

plt.close()


# --------------------------------------------------
# 12. SAVE COMPLETE DIAGNOSTIC REPORT
# --------------------------------------------------

diagnostics.to_csv(
    REPORT_DIR / "stratified_model_diagnostic_predictions.csv",
    index=False,
)

summary = pd.DataFrame([{
    "Model": "Random Forest",
    "Test_Records": len(y_test),
    "MAE_AED": mae,
    "RMSE_AED": rmse,
    "R2_Score": r2,
    "Mean_Percentage_Error": diagnostics["Percentage_Error"].mean(),
    "Median_Percentage_Error": diagnostics["Percentage_Error"].median(),
}])

summary.to_csv(
    REPORT_DIR / "stratified_model_diagnostic_summary.csv",
    index=False,
)


# --------------------------------------------------
# 13. FINAL SUMMARY
# --------------------------------------------------

print("\nGENERATED CHARTS")
print("-" * 50)

for file in sorted(FIGURE_DIR.glob("*.png")):
    print(file.name)

print("\nGENERATED REPORTS")
print("-" * 50)

for file in sorted(REPORT_DIR.glob("stratified_*.csv")):
    print(file.name)

print("\nDIAGNOSTIC ANALYSIS COMPLETED!")
print("=" * 65)
