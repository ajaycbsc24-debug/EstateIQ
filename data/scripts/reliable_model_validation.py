
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    RandomForestRegressor
)
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ============================================================
# ESTATEIQ - RELIABLE MODEL VALIDATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

SOURCE_FILE = (
    ROOT / "data" / "processed" /
    "dubai_property_sales_feature_engineered.csv"
)

MODEL_DIR = ROOT / "models" / "reliable_validation"
REPORT_DIR = ROOT / "reports" / "analysis" / "reliable_validation"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
TARGET = "amount_aed"

NUMERICAL_FEATURES = [
    "bedrooms",
    "built_up_area_sqm",
    "balcony_area_sqm",
    "latitude",
    "longitude",
    "transaction_year",
    "transaction_month"
]

CATEGORICAL_FEATURES = [
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "district_name_en"
]

FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES


print("=" * 70)
print("ESTATEIQ - RELIABLE MODEL VALIDATION")
print("=" * 70)


# ============================================================
# 1. LOAD AND VALIDATE SOURCE DATA
# ============================================================

df = pd.read_csv(SOURCE_FILE)

required_columns = FEATURES + [TARGET]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

if df[TARGET].isna().any():
    raise ValueError("Target column contains missing values.")

if (df[TARGET] <= 0).any():
    raise ValueError("Target contains non-positive prices.")

X = df[FEATURES].copy()
y = df[TARGET].copy()

print("\nSOURCE DATA")
print("-" * 50)
print("Total records:", len(df))
print("Predictor columns:", len(FEATURES))
print("Numerical predictors:", len(NUMERICAL_FEATURES))
print("Categorical predictors:", len(CATEGORICAL_FEATURES))


# ============================================================
# 2. RECREATE THE EXISTING STRATIFIED HOLDOUT SPLIT
# ============================================================

# These five bands reproduce the earlier Phase 5.11 split.

holdout_bins = [
    0,
    1_000_000,
    3_000_000,
    10_000_000,
    50_000_000,
    float("inf")
]

holdout_labels = [
    "Budget",
    "Mid-range",
    "Premium",
    "Luxury",
    "Ultra-luxury"
]

holdout_groups = pd.cut(
    y,
    bins=holdout_bins,
    labels=holdout_labels,
    include_lowest=True
)

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=RANDOM_STATE,
    stratify=holdout_groups
)

print("\nHOLDOUT SPLIT")
print("-" * 50)
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining price distribution:")
print(
    pd.cut(
        y_train,
        bins=holdout_bins,
        labels=holdout_labels,
        include_lowest=True
    ).value_counts().sort_index().to_string()
)

print("\nTesting price distribution:")
print(
    pd.cut(
        y_test,
        bins=holdout_bins,
        labels=holdout_labels,
        include_lowest=True
    ).value_counts().sort_index().to_string()
)


# ============================================================
# 3. CREATE CROSS-VALIDATION PRICE GROUPS
# ============================================================

# Combine Luxury and Ultra-luxury for CV.
# There are too few ultra-luxury transactions for five
# separate cross-validation folds.

cv_bins = [
    0,
    1_000_000,
    3_000_000,
    10_000_000,
    float("inf")
]

cv_labels = [
    "Budget",
    "Mid-range",
    "Premium",
    "Luxury-plus"
]

cv_groups = pd.cut(
    y_train,
    bins=cv_bins,
    labels=cv_labels,
    include_lowest=True
)

print("\nCROSS-VALIDATION GROUP COUNTS")
print("-" * 50)
print(cv_groups.value_counts().sort_index().to_string())

minimum_group_size = cv_groups.value_counts().min()

if minimum_group_size < 5:
    raise ValueError(
        "At least one price group has fewer than five "
        "training records. Five-fold stratification is unsuitable."
    )


# ============================================================
# 4. BUILD PREPROCESSING PIPELINE
# ============================================================

numerical_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

try:
    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=True
    )
except TypeError:
    encoder = OneHotEncoder(
        handle_unknown="ignore"
    )

categorical_pipeline = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", encoder)
])

preprocessor = ColumnTransformer(transformers=[
    ("numerical", numerical_pipeline, NUMERICAL_FEATURES),
    ("categorical", categorical_pipeline, CATEGORICAL_FEATURES)
])


# ============================================================
# 5. DEFINE COMPLETE MODEL PIPELINES
# ============================================================

models = {
    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        random_state=RANDOM_STATE,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=200,
        random_state=RANDOM_STATE,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=2,
        random_state=RANDOM_STATE
    )
}


# ============================================================
# 6. STRATIFIED CROSS-VALIDATION
# ============================================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=RANDOM_STATE
)

scoring = {
    "mae": "neg_mean_absolute_error",
    "rmse": "neg_root_mean_squared_error",
    "r2": "r2"
}

cv_results = []
model_pipelines = {}

print("\nFIVE-FOLD STRATIFIED CROSS-VALIDATION")
print("-" * 50)

for model_name, estimator in models.items():

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("model", estimator)
    ])

    print(f"\nEvaluating: {model_name}")

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=list(cv.split(X_train, cv_groups)),
        scoring=scoring,
        n_jobs=1,
        return_train_score=False
    )

    mae_scores = -scores["test_mae"]
    rmse_scores = -scores["test_rmse"]
    r2_scores = scores["test_r2"]

    print("Fold MAE:", np.round(mae_scores, 2))
    print("Mean MAE:", round(mae_scores.mean(), 2))
    print("MAE standard deviation:", round(mae_scores.std(), 2))
    print("Mean RMSE:", round(rmse_scores.mean(), 2))
    print("Mean R2:", round(r2_scores.mean(), 4))

    cv_results.append({
        "Model": model_name,
        "Mean_CV_MAE": mae_scores.mean(),
        "MAE_Std": mae_scores.std(),
        "Mean_CV_RMSE": rmse_scores.mean(),
        "RMSE_Std": rmse_scores.std(),
        "Mean_CV_R2": r2_scores.mean(),
        "R2_Std": r2_scores.std()
    })

    model_pipelines[model_name] = pipeline


# ============================================================
# 7. COMPARE CROSS-VALIDATION RESULTS
# ============================================================

comparison = pd.DataFrame(cv_results).sort_values(
    "Mean_CV_MAE"
)

comparison.to_csv(
    REPORT_DIR / "reliable_cv_model_comparison.csv",
    index=False
)

print("\nCROSS-VALIDATION MODEL COMPARISON")
print("-" * 50)
print(comparison.to_string(index=False))

best_model_name = comparison.iloc[0]["Model"]

print("\nBest model based on mean CV MAE:", best_model_name)


# ============================================================
# 8. FIT SELECTED MODEL ON ALL TRAINING DATA
# ============================================================

best_pipeline = model_pipelines[best_model_name]

best_pipeline.fit(X_train, y_train)

joblib.dump(
    best_pipeline,
    MODEL_DIR / "best_reliable_pipeline.pkl"
)

print("\nSelected model fitted on all training records.")


# ============================================================
# 9. FINAL HOLDOUT EVALUATION
# ============================================================

# The holdout is evaluated after model selection.
# Do not use these results to repeatedly tune models.

test_predictions = best_pipeline.predict(X_test)

mae = mean_absolute_error(y_test, test_predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, test_predictions)
)

r2 = r2_score(y_test, test_predictions)

print("\nFINAL HOLDOUT PERFORMANCE")
print("-" * 50)
print("Selected model:", best_model_name)
print(f"MAE: AED {mae:,.2f}")
print(f"RMSE: AED {rmse:,.2f}")
print(f"R2 Score: {r2:.4f}")


# ============================================================
# 10. SAVE FINAL HOLDOUT PREDICTIONS
# ============================================================

holdout_predictions = pd.DataFrame({
    "Actual_Price_AED": y_test.to_numpy(),
    "Predicted_Price_AED": test_predictions
})

holdout_predictions["Absolute_Error_AED"] = (
    holdout_predictions["Actual_Price_AED"] -
    holdout_predictions["Predicted_Price_AED"]
).abs()

holdout_predictions["Percentage_Error"] = (
    holdout_predictions["Absolute_Error_AED"] /
    holdout_predictions["Actual_Price_AED"]
) * 100

holdout_predictions.to_csv(
    REPORT_DIR / "reliable_holdout_predictions.csv",
    index=False
)


# ============================================================
# 11. SAVE FINAL SUMMARY
# ============================================================

summary = pd.DataFrame([{
    "Selected_Model": best_model_name,
    "Training_Records": len(X_train),
    "Testing_Records": len(X_test),
    "CV_Mean_MAE": comparison.iloc[0]["Mean_CV_MAE"],
    "CV_MAE_Std": comparison.iloc[0]["MAE_Std"],
    "CV_Mean_RMSE": comparison.iloc[0]["Mean_CV_RMSE"],
    "CV_Mean_R2": comparison.iloc[0]["Mean_CV_R2"],
    "Holdout_MAE": mae,
    "Holdout_RMSE": rmse,
    "Holdout_R2": r2
}])

summary.to_csv(
    REPORT_DIR / "reliable_validation_summary.csv",
    index=False
)

print("\nSAVED OUTPUTS")
print("-" * 50)
print("1. reliable_cv_model_comparison.csv")
print("2. reliable_holdout_predictions.csv")
print("3. reliable_validation_summary.csv")
print("4. best_reliable_pipeline.pkl")

print("\nPHASE 5.16 VALIDATION COMPLETED!")
print("=" * 70)
