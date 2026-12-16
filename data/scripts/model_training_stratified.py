
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
)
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

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD STRATIFIED DATA
# --------------------------------------------------

print("=" * 65)
print("ESTATEIQ - STRATIFIED MODEL TRAINING")
print("=" * 65)

X_train = pd.read_csv(DATA_DIR / "X_train.csv")
X_test = pd.read_csv(DATA_DIR / "X_test.csv")

y_train = pd.read_csv(DATA_DIR / "y_train.csv")["amount_aed"]
y_test = pd.read_csv(DATA_DIR / "y_test.csv")["amount_aed"]

feature_names = X_train.columns.tolist()

print("\nDATASET INFORMATION")
print("-" * 45)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Training features:", X_train.shape[1])
print("Testing features:", X_test.shape[1])


# --------------------------------------------------
# 3. DEFINE MODELS
# --------------------------------------------------

models = {
    "Dummy Regressor": DummyRegressor(
        strategy="mean"
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        random_state=42,
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
    ),
}


# --------------------------------------------------
# 4. TRAIN AND EVALUATE MODELS
# --------------------------------------------------

results = []
predictions = {}

print("\nMODEL TRAINING")
print("-" * 65)

for name, model in models.items():

    print(f"\nTraining: {name}")

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)

    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    r2 = r2_score(y_test, y_pred)

    results.append({
        "Model": name,
        "MAE_AED": mae,
        "RMSE_AED": rmse,
        "R2_Score": r2,
    })

    predictions[name] = y_pred

    safe_name = name.lower().replace(" ", "_")

    joblib.dump(
        model,
        MODEL_DIR / f"{safe_name}.pkl"
    )

    print(f"MAE:  AED {mae:,.2f}")
    print(f"RMSE: AED {rmse:,.2f}")
    print(f"R2:   {r2:.4f}")


# --------------------------------------------------
# 5. MODEL COMPARISON
# --------------------------------------------------

comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    by="MAE_AED",
    ascending=True,
)

comparison.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False,
)

best_model_name = comparison.iloc[0]["Model"]

best_model = models[best_model_name]

best_predictions = predictions[best_model_name]

joblib.dump(
    best_model,
    MODEL_DIR / "best_model.pkl",
)

print("\nMODEL COMPARISON")
print("=" * 80)

print(comparison.to_string(index=False))

print("\nBEST MODEL:", best_model_name)


# --------------------------------------------------
# 6. SAVE BEST MODEL PREDICTIONS
# --------------------------------------------------

prediction_report = pd.DataFrame({
    "Actual_Price_AED": y_test.values,
    "Predicted_Price_AED": best_predictions,
})

prediction_report["Absolute_Error_AED"] = (
    prediction_report["Actual_Price_AED"]
    - prediction_report["Predicted_Price_AED"]
).abs()

prediction_report["Percentage_Error"] = (
    prediction_report["Absolute_Error_AED"]
    / prediction_report["Actual_Price_AED"]
) * 100

prediction_report.to_csv(
    REPORT_DIR / "best_model_predictions.csv",
    index=False,
)


# --------------------------------------------------
# 7. FEATURE IMPORTANCE
# --------------------------------------------------

if hasattr(best_model, "feature_importances_"):

    importance = pd.DataFrame({
        "Feature": feature_names,
        "Importance": best_model.feature_importances_,
    })

    importance = importance.sort_values(
        by="Importance",
        ascending=False,
    )

    importance.to_csv(
        REPORT_DIR / "feature_importance.csv",
        index=False,
    )

    print("\nTOP 15 IMPORTANT FEATURES")
    print("-" * 55)

    print(importance.head(15).to_string(index=False))


# --------------------------------------------------
# 8. FINAL SUMMARY
# --------------------------------------------------

print("\nSAVED OUTPUTS")
print("-" * 55)

print("Models:", MODEL_DIR)
print("Reports:", REPORT_DIR)

print("\nSTRATIFIED MODEL TRAINING COMPLETED!")
print("=" * 65)

