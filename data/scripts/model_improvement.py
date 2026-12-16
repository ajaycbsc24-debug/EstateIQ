
from pathlib import Path
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import KFold, cross_validate, RandomizedSearchCV
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data" / "processed" / "ml_data_stratified"
MODEL_DIR = ROOT / "models" / "stratified"
REPORT_DIR = ROOT / "reports" / "analysis" / "stratified"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("ESTATEIQ - MODEL IMPROVEMENT AND VALIDATION")
print("=" * 65)

# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

X_train = pd.read_csv(DATA_DIR / "X_train.csv")
X_test = pd.read_csv(DATA_DIR / "X_test.csv")

y_train = pd.read_csv(DATA_DIR / "y_train.csv")["amount_aed"]
y_test = pd.read_csv(DATA_DIR / "y_test.csv")["amount_aed"]

print("\nDATASET INFORMATION")
print("-" * 45)
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Features:", X_train.shape[1])

# --------------------------------------------------
# 3. LOAD BASELINE MODEL
# --------------------------------------------------

baseline_model = joblib.load(MODEL_DIR / "best_model.pkl")

baseline_predictions = baseline_model.predict(X_test)

baseline_metrics = {
    "Model": "Baseline Random Forest",
    "MAE_AED": mean_absolute_error(y_test, baseline_predictions),
    "RMSE_AED": mean_squared_error(
        y_test, baseline_predictions
    ) ** 0.5,
    "R2_Score": r2_score(y_test, baseline_predictions)
}

print("\nBASELINE MODEL PERFORMANCE")
print("-" * 45)

for key, value in baseline_metrics.items():
    if key != "Model":
        print(f"{key}: {value:,.4f}")

# --------------------------------------------------
# 4. FIVE-FOLD CROSS-VALIDATION
# --------------------------------------------------

print("\n5-FOLD CROSS-VALIDATION")
print("-" * 45)

cv = KFold(n_splits=5, shuffle=True, random_state=42)

cv_results = cross_validate(
    baseline_model,
    X_train,
    y_train,
    cv=cv,
    scoring={
        "mae": "neg_mean_absolute_error",
        "r2": "r2"
    },
    n_jobs=-1
)

cv_mae = -cv_results["test_mae"]
cv_r2 = cv_results["test_r2"]

print("Fold MAE:", [round(x, 2) for x in cv_mae])
print(f"Mean CV MAE: AED {cv_mae.mean():,.2f}")
print(f"MAE Standard Deviation: AED {cv_mae.std():,.2f}")
print(f"Mean CV R2: {cv_r2.mean():.4f}")

# --------------------------------------------------
# 5. HYPERPARAMETER TUNING
# --------------------------------------------------

print("\nRANDOM FOREST HYPERPARAMETER TUNING")
print("-" * 45)

parameter_grid = {
    "n_estimators": [200, 300, 400, 500],
    "max_depth": [None, 10, 15, 20, 25],
    "min_samples_split": [2, 5, 10],
    "min_samples_leaf": [1, 2, 4],
    "max_features": [0.5, 0.75, 1.0],
    "bootstrap": [True, False]
}

random_search = RandomizedSearchCV(
    estimator=RandomForestRegressor(
        random_state=42,
        n_jobs=1
    ),
    param_distributions=parameter_grid,
    n_iter=20,
    scoring="neg_mean_absolute_error",
    cv=cv,
    random_state=42,
    n_jobs=-1,
    verbose=1
)

random_search.fit(X_train, y_train)

tuned_model = random_search.best_estimator_

print("\nBEST PARAMETERS")
print("-" * 45)

for parameter, value in random_search.best_params_.items():
    print(f"{parameter}: {value}")

print(
    f"\nBest Cross-Validation MAE: "
    f"AED {-random_search.best_score_:,.2f}"
)

# --------------------------------------------------
# 6. TEST SET EVALUATION
# --------------------------------------------------

print("\nFINAL TEST SET COMPARISON")
print("=" * 65)

tuned_predictions = tuned_model.predict(X_test)

tuned_metrics = {
    "Model": "Tuned Random Forest",
    "MAE_AED": mean_absolute_error(y_test, tuned_predictions),
    "RMSE_AED": mean_squared_error(
        y_test, tuned_predictions
    ) ** 0.5,
    "R2_Score": r2_score(y_test, tuned_predictions)
}

comparison = pd.DataFrame([
    baseline_metrics,
    tuned_metrics
])

print(comparison.to_string(index=False))

# --------------------------------------------------
# 7. SELECT MODEL
# --------------------------------------------------

if tuned_metrics["MAE_AED"] < baseline_metrics["MAE_AED"]:
    selected_model = tuned_model
    selected_name = "Tuned Random Forest"
    print("\nTuned model has lower test MAE.")
else:
    selected_model = baseline_model
    selected_name = "Baseline Random Forest"
    print("\nBaseline model retained.")

# --------------------------------------------------
# 8. SAVE OUTPUTS
# --------------------------------------------------

comparison.to_csv(
    REPORT_DIR / "model_improvement_comparison.csv",
    index=False
)

pd.DataFrame([{
    "Selected_Model": selected_name,
    "Cross_Validation_MAE": -random_search.best_score_,
    "CV_MAE_Standard_Deviation": cv_mae.std(),
    "Best_Parameters": str(random_search.best_params_)
}]).to_csv(
    REPORT_DIR / "model_improvement_summary.csv",
    index=False
)

joblib.dump(
    tuned_model,
    MODEL_DIR / "tuned_random_forest.pkl"
)

print("\nSAVED OUTPUTS")
print("-" * 45)
print("Tuned model: models/stratified/tuned_random_forest.pkl")
print("Comparison: model_improvement_comparison.csv")
print("Summary: model_improvement_summary.csv")

print("\nMODEL IMPROVEMENT COMPLETED!")
print("=" * 65)
