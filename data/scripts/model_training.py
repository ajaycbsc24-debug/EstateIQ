
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.dummy import DummyRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATA_DIR = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "ml_data"
)

MODEL_DIR = os.path.join(
    BASE_DIR,
    "models"
)

REPORT_DIR = os.path.join(
    BASE_DIR,
    "reports",
    "analysis"
)

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

print("\nESTATEIQ - MACHINE LEARNING MODEL TRAINING")
print("=" * 65)


# --------------------------------------------------
# 2. LOAD TRAINING AND TESTING DATA
# --------------------------------------------------

X_train = pd.read_csv(
    os.path.join(DATA_DIR, "X_train.csv")
)

X_test = pd.read_csv(
    os.path.join(DATA_DIR, "X_test.csv")
)

y_train = pd.read_csv(
    os.path.join(DATA_DIR, "y_train.csv")
)["amount_aed"]

y_test = pd.read_csv(
    os.path.join(DATA_DIR, "y_test.csv")
)["amount_aed"]

print("\nDATASET INFORMATION")
print("-" * 45)

print("Training features:", X_train.shape)
print("Testing features:", X_test.shape)
print("Training targets:", len(y_train))
print("Testing targets:", len(y_test))

if X_train.shape[1] != X_test.shape[1]:
    raise ValueError("Training and testing feature counts differ.")

if list(X_train.columns) != list(X_test.columns):
    raise ValueError("Training and testing feature columns differ.")

if X_train.isna().any().any() or X_test.isna().any().any():
    raise ValueError("Missing values found in processed features.")

if y_train.isna().any() or y_test.isna().any():
    raise ValueError("Missing values found in target data.")


# --------------------------------------------------
# 3. DEFINE MACHINE LEARNING MODELS
# --------------------------------------------------

models = {
    "Dummy Regressor": DummyRegressor(
        strategy="mean"
    ),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=150,
        learning_rate=0.05,
        max_depth=2,
        random_state=42
    )
}


# --------------------------------------------------
# 4. TRAIN AND EVALUATE MODELS
# --------------------------------------------------

results = []
predictions = {}
trained_models = {}

print("\nMODEL TRAINING")
print("=" * 65)

for name, model in models.items():

    print(f"\nTraining: {name}")

    model.fit(X_train, y_train)

    predicted_prices = model.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        predicted_prices
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test,
            predicted_prices
        )
    )

    r2 = r2_score(
        y_test,
        predicted_prices
    )

    results.append({
        "model": name,
        "MAE_AED": mae,
        "RMSE_AED": rmse,
        "R2_Score": r2
    })

    predictions[name] = predicted_prices
    trained_models[name] = model

    print("MAE:", f"{mae:,.2f} AED")
    print("RMSE:", f"{rmse:,.2f} AED")
    print("R2 Score:", round(r2, 4))

    # Save each trained model
    safe_name = name.lower().replace(" ", "_")

    joblib.dump(
        model,
        os.path.join(
            MODEL_DIR,
            f"{safe_name}.pkl"
        )
    )


# --------------------------------------------------
# 5. COMPARE MODEL PERFORMANCE
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="MAE_AED",
    ascending=True
).reset_index(drop=True)

print("\nMODEL COMPARISON")
print("=" * 65)

print(
    results_df.to_string(
        index=False,
        formatters={
            "MAE_AED": lambda x: f"{x:,.2f}",
            "RMSE_AED": lambda x: f"{x:,.2f}",
            "R2_Score": lambda x: f"{x:.4f}"
        }
    )
)

results_df.to_csv(
    os.path.join(
        REPORT_DIR,
        "model_comparison.csv"
    ),
    index=False
)


# --------------------------------------------------
# 6. SELECT PROVISIONAL BEST MODEL
# --------------------------------------------------

best_model_name = results_df.iloc[0]["model"]

best_model = trained_models[best_model_name]

print("\nPROVISIONAL BEST MODEL")
print("-" * 45)

print("Model:", best_model_name)
print(
    "MAE:",
    f"{results_df.iloc[0]['MAE_AED']:,.2f} AED"
)

print(
    "RMSE:",
    f"{results_df.iloc[0]['RMSE_AED']:,.2f} AED"
)

print(
    "R2:",
    round(results_df.iloc[0]["R2_Score"], 4)
)

joblib.dump(
    best_model,
    os.path.join(
        MODEL_DIR,
        "best_model.pkl"
    )
)


# --------------------------------------------------
# 7. SAVE BEST MODEL PREDICTIONS
# --------------------------------------------------

best_predictions = predictions[best_model_name]

prediction_df = pd.DataFrame({
    "actual_price_aed": y_test.values,
    "predicted_price_aed": best_predictions,
    "absolute_error_aed": np.abs(
        y_test.values - best_predictions
    )
})

prediction_df.to_csv(
    os.path.join(
        REPORT_DIR,
        "best_model_predictions.csv"
    ),
    index=False
)


# --------------------------------------------------
# 8. FEATURE IMPORTANCE
# --------------------------------------------------

if hasattr(best_model, "feature_importances_"):

    importance_df = pd.DataFrame({
        "feature": X_train.columns,
        "importance": best_model.feature_importances_
    })

    importance_df = importance_df.sort_values(
        by="importance",
        ascending=False
    )

    importance_df.to_csv(
        os.path.join(
            REPORT_DIR,
            "feature_importance.csv"
        ),
        index=False
    )

    print("\nTOP 15 IMPORTANT FEATURES")
    print("-" * 45)

    print(
        importance_df.head(15).to_string(
            index=False
        )
    )

else:
    print(
        "\nSelected model does not provide "
        "tree-based feature importance."
    )


# --------------------------------------------------
# 9. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 65)
print("ESTATEIQ MODEL TRAINING SUMMARY")
print("=" * 65)

print("Models trained:", len(models))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Input features:", X_train.shape[1])

print("\nSaved models:", MODEL_DIR)
print("Saved reports:", REPORT_DIR)

print("\nMODEL TRAINING COMPLETED SUCCESSFULLY!")
