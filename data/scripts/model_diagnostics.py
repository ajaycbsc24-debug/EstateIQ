
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# --------------------------------------------------
# 1. PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATA_DIR = os.path.join(
    BASE_DIR, "data", "processed", "ml_data"
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

REPORT_DIR = os.path.join(
    BASE_DIR, "reports", "analysis"
)

FIGURE_DIR = os.path.join(
    BASE_DIR, "reports", "figures"
)

os.makedirs(REPORT_DIR, exist_ok=True)
os.makedirs(FIGURE_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")

print("\nESTATEIQ - MODEL DIAGNOSTICS")
print("=" * 65)


# --------------------------------------------------
# 2. LOAD TEST DATA AND BEST MODEL
# --------------------------------------------------

X_test = pd.read_csv(
    os.path.join(DATA_DIR, "X_test.csv")
)

y_test = pd.read_csv(
    os.path.join(DATA_DIR, "y_test.csv")
)["amount_aed"]

model_path = os.path.join(
    MODEL_DIR, "best_model.pkl"
)

if not os.path.exists(model_path):
    raise FileNotFoundError(
        "Best model not found. Run model_training.py first."
    )

model = joblib.load(model_path)

predictions = model.predict(X_test)

diagnostics = pd.DataFrame({
    "actual_price_aed": y_test.values,
    "predicted_price_aed": predictions
})

diagnostics["error_aed"] = (
    diagnostics["actual_price_aed"]
    - diagnostics["predicted_price_aed"]
)

diagnostics["absolute_error_aed"] = (
    diagnostics["error_aed"].abs()
)

diagnostics["percentage_error"] = (
    diagnostics["absolute_error_aed"]
    / diagnostics["actual_price_aed"]
) * 100

print("\nMODEL INFORMATION")
print("-" * 45)

print("Model:", type(model).__name__)
print("Test records:", len(diagnostics))


# --------------------------------------------------
# 3. OVERALL PERFORMANCE
# --------------------------------------------------

mae = mean_absolute_error(
    y_test, predictions
)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(
    y_test, predictions
)

print("\nMODEL PERFORMANCE")
print("-" * 45)

print(f"MAE: AED {mae:,.2f}")
print(f"RMSE: AED {rmse:,.2f}")
print(f"R2 Score: {r2:.4f}")

diagnostics.to_csv(
    os.path.join(
        REPORT_DIR,
        "model_diagnostic_predictions.csv"
    ),
    index=False
)


# --------------------------------------------------
# 4. ACTUAL VS PREDICTED PRICE
# --------------------------------------------------

plt.figure(figsize=(10, 7))

sns.scatterplot(
    data=diagnostics,
    x="actual_price_aed",
    y="predicted_price_aed",
    alpha=0.7
)

minimum = min(
    diagnostics["actual_price_aed"].min(),
    diagnostics["predicted_price_aed"].min()
)

maximum = max(
    diagnostics["actual_price_aed"].max(),
    diagnostics["predicted_price_aed"].max()
)

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--",
    label="Perfect prediction"
)

plt.title("Actual vs Predicted Property Prices")
plt.xlabel("Actual Price (AED)")
plt.ylabel("Predicted Price (AED)")
plt.legend()
plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_DIR,
        "actual_vs_predicted_prices.png"
    ),
    dpi=300
)

plt.close()


# --------------------------------------------------
# 5. PREDICTION ERROR DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(10, 6))

sns.histplot(
    diagnostics["error_aed"],
    bins=25,
    kde=True
)

plt.axvline(
    0,
    linestyle="--",
    label="Zero error"
)

plt.title("Prediction Error Distribution")
plt.xlabel("Prediction Error (AED)")
plt.ylabel("Number of Transactions")
plt.legend()
plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_DIR,
        "prediction_error_distribution.png"
    ),
    dpi=300
)

plt.close()


# --------------------------------------------------
# 6. ABSOLUTE ERROR DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(10, 6))

sns.boxplot(
    x=diagnostics["absolute_error_aed"]
)

plt.title("Distribution of Absolute Prediction Errors")
plt.xlabel("Absolute Error (AED)")
plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_DIR,
        "absolute_prediction_errors.png"
    ),
    dpi=300
)

plt.close()


# --------------------------------------------------
# 7. IDENTIFY EXTREME TEST TRANSACTIONS
# --------------------------------------------------

extreme_transactions = diagnostics.nlargest(
    10,
    "actual_price_aed"
)

extreme_transactions.to_csv(
    os.path.join(
        REPORT_DIR,
        "highest_test_transactions.csv"
    ),
    index=False
)

print("\nHIGHEST 10 TEST TRANSACTIONS")
print("-" * 45)

print(
    extreme_transactions[
        [
            "actual_price_aed",
            "predicted_price_aed",
            "absolute_error_aed"
        ]
    ].to_string(index=False)
)


# --------------------------------------------------
# 8. ERROR BY ACTUAL PRICE RANGE
# --------------------------------------------------

diagnostics["price_range"] = pd.cut(
    diagnostics["actual_price_aed"],
    bins=[
        0,
        1_000_000,
        3_000_000,
        10_000_000,
        np.inf
    ],
    labels=[
        "Below 1M",
        "1M to 3M",
        "3M to 10M",
        "Above 10M"
    ]
)

price_range_analysis = (
    diagnostics.groupby(
        "price_range",
        observed=False
    )
    .agg(
        transaction_count=("actual_price_aed", "count"),
        median_actual_price=("actual_price_aed", "median"),
        mean_absolute_error=("absolute_error_aed", "mean"),
        median_absolute_error=("absolute_error_aed", "median")
    )
    .reset_index()
)

price_range_analysis.to_csv(
    os.path.join(
        REPORT_DIR,
        "prediction_error_by_price_range.csv"
    ),
    index=False
)

print("\nERROR BY PRICE RANGE")
print("-" * 45)

print(price_range_analysis.to_string(index=False))


# --------------------------------------------------
# 9. CHECK TARGET DISTRIBUTION
# --------------------------------------------------

full_data = pd.read_csv(
    os.path.join(
        BASE_DIR,
        "data",
        "processed",
        "dubai_property_sales_feature_engineered.csv"
    )
)

plt.figure(figsize=(10, 6))

sns.histplot(
    full_data["amount_aed"],
    bins=40,
    kde=True
)

plt.title("Distribution of Property Transaction Prices")
plt.xlabel("Property Price (AED)")
plt.ylabel("Number of Transactions")
plt.tight_layout()

plt.savefig(
    os.path.join(
        FIGURE_DIR,
        "ml_target_price_distribution.png"
    ),
    dpi=300
)

plt.close()


# --------------------------------------------------
# 10. LOG-TRANSFORMED TARGET EXPERIMENT
# --------------------------------------------------

from sklearn.ensemble import ExtraTreesRegressor

print("\nLOG-TRANSFORMED TARGET EXPERIMENT")
print("-" * 45)

# Train using log-transformed target values.
# Convert predictions back to AED for evaluation.

y_train = pd.read_csv(
    os.path.join(DATA_DIR, "y_train.csv")
)["amount_aed"]

log_model = ExtraTreesRegressor(
    n_estimators=200,
    min_samples_leaf=1,
    random_state=42,
    n_jobs=-1
)

log_model.fit(
    pd.read_csv(
        os.path.join(DATA_DIR, "X_train.csv")
    ),
    np.log1p(y_train)
)

log_predictions = np.expm1(
    log_model.predict(X_test)
)

log_mae = mean_absolute_error(
    y_test, log_predictions
)

log_rmse = np.sqrt(
    mean_squared_error(
        y_test, log_predictions
    )
)

log_r2 = r2_score(
    y_test, log_predictions
)

print(f"Log Model MAE: AED {log_mae:,.2f}")
print(f"Log Model RMSE: AED {log_rmse:,.2f}")
print(f"Log Model R2: {log_r2:.4f}")

joblib.dump(
    log_model,
    os.path.join(
        MODEL_DIR,
        "extra_trees_log_target.pkl"
    )
)

log_comparison = pd.DataFrame([
    {
        "model": "Extra Trees - Original Target",
        "MAE_AED": mae,
        "RMSE_AED": rmse,
        "R2_Score": r2
    },
    {
        "model": "Extra Trees - Log Target",
        "MAE_AED": log_mae,
        "RMSE_AED": log_rmse,
        "R2_Score": log_r2
    }
])

log_comparison.to_csv(
    os.path.join(
        REPORT_DIR,
        "log_target_model_comparison.csv"
    ),
    index=False
)


# --------------------------------------------------
# 11. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("MODEL DIAGNOSTICS COMPLETED")
print("=" * 65)

print("Best original model: Extra Trees")
print(f"Original MAE: AED {mae:,.2f}")
print(f"Log target MAE: AED {log_mae:,.2f}")

print("\nGenerated diagnostic charts:")
print("1. actual_vs_predicted_prices.png")
print("2. prediction_error_distribution.png")
print("3. absolute_prediction_errors.png")
print("4. ml_target_price_distribution.png")

print("\nGenerated reports:")
print("1. model_diagnostic_predictions.csv")
print("2. highest_test_transactions.csv")
print("3. prediction_error_by_price_range.csv")
print("4. log_target_model_comparison.csv")

print("\nESTATEIQ DIAGNOSTICS FINISHED!")
