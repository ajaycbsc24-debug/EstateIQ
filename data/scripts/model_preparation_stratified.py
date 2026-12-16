
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import sklearn

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "dubai_property_sales_feature_engineered.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ml_data_stratified"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("=" * 60)
print("ESTATEIQ - STRATIFIED ML DATA PREPARATION")
print("=" * 60)

print(f"Scikit-learn version: {sklearn.__version__}")

data = pd.read_csv(INPUT_FILE)

print("\nOriginal dataset shape:", data.shape)


# --------------------------------------------------
# 3. DEFINE FEATURES AND TARGET
# --------------------------------------------------

numerical_features = [
    "bedrooms",
    "built_up_area_sqm",
    "balcony_area_sqm",
    "latitude",
    "longitude",
    "transaction_year",
    "transaction_month",
]

categorical_features = [
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "district_name_en",
]

all_features = numerical_features + categorical_features
target = "amount_aed"

required_columns = all_features + [target]

missing_columns = [
    column for column in required_columns
    if column not in data.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

X = data[all_features].copy()
y = data[target].copy()

if y.isna().any() or (y <= 0).any():
    raise ValueError(
        "Target contains missing or non-positive values."
    )


# --------------------------------------------------
# 4. CREATE PRICE BANDS FOR STRATIFICATION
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

price_groups = pd.cut(
    y,
    bins=price_bins,
    labels=price_labels,
    include_lowest=True,
)

if price_groups.isna().any():
    raise ValueError(
        "Some transactions could not be assigned to a price band."
    )

print("\nPRICE BAND DISTRIBUTION")
print("-" * 40)

group_counts = price_groups.value_counts().reindex(
    price_labels,
    fill_value=0
)

print(group_counts.to_string())

if (group_counts < 2).any():
    raise ValueError(
        "Every price band must contain at least two records "
        "for stratified splitting."
    )


# --------------------------------------------------
# 5. STRATIFIED TRAIN/TEST SPLIT
# --------------------------------------------------

X_train, X_test, y_train, y_test, bands_train, bands_test = (
    train_test_split(
        X,
        y,
        price_groups,
        test_size=0.20,
        random_state=42,
        stratify=price_groups,
    )
)

print("\nDATASET SPLIT")
print("-" * 40)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Total records:", len(X_train) + len(X_test))


# --------------------------------------------------
# 6. BUILD PREPROCESSING PIPELINES
# --------------------------------------------------

numerical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ]
)

try:
    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False,
    )
except TypeError:
    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse=False,
    )

categorical_pipeline = Pipeline(
    steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", encoder),
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ("numerical", numerical_pipeline, numerical_features),
        ("categorical", categorical_pipeline, categorical_features),
    ]
)


# --------------------------------------------------
# 7. FIT ON TRAINING DATA ONLY
# --------------------------------------------------

X_train_processed = preprocessor.fit_transform(X_train)

X_test_processed = preprocessor.transform(X_test)

feature_names = preprocessor.get_feature_names_out()

X_train_processed = pd.DataFrame(
    X_train_processed,
    columns=feature_names,
    index=X_train.index,
)

X_test_processed = pd.DataFrame(
    X_test_processed,
    columns=feature_names,
    index=X_test.index,
)


# --------------------------------------------------
# 8. SAVE PROCESSED DATA
# --------------------------------------------------

X_train_processed.to_csv(
    OUTPUT_DIR / "X_train.csv",
    index=False,
)

X_test_processed.to_csv(
    OUTPUT_DIR / "X_test.csv",
    index=False,
)

y_train.to_frame(name=target).to_csv(
    OUTPUT_DIR / "y_train.csv",
    index=False,
)

y_test.to_frame(name=target).to_csv(
    OUTPUT_DIR / "y_test.csv",
    index=False,
)

joblib.dump(
    preprocessor,
    OUTPUT_DIR / "preprocessor.pkl",
)

pd.DataFrame({
    "encoded_feature": feature_names
}).to_csv(
    OUTPUT_DIR / "encoded_feature_names.csv",
    index=False,
)


# --------------------------------------------------
# 9. SAVE STRATIFICATION AUDIT
# --------------------------------------------------

train_counts = (
    bands_train.value_counts()
    .reindex(price_labels, fill_value=0)
)

test_counts = (
    bands_test.value_counts()
    .reindex(price_labels, fill_value=0)
)

stratification_summary = pd.DataFrame({
    "price_band": price_labels,
    "total_records": group_counts.values,
    "training_records": train_counts.values,
    "testing_records": test_counts.values,
})

stratification_summary.to_csv(
    OUTPUT_DIR / "stratification_summary.csv",
    index=False,
)

# Save original row indices to make the split auditable.
pd.DataFrame({
    "original_row_index": X_train.index
}).to_csv(
    OUTPUT_DIR / "train_indices.csv",
    index=False,
)

pd.DataFrame({
    "original_row_index": X_test.index
}).to_csv(
    OUTPUT_DIR / "test_indices.csv",
    index=False,
)


# --------------------------------------------------
# 10. VALIDATION
# --------------------------------------------------

print("\nSTRATIFICATION SUMMARY")
print("-" * 60)
print(stratification_summary.to_string(index=False))

print("\nPROCESSED FEATURE SHAPES")
print("-" * 40)

print("Training features:", X_train_processed.shape)
print("Testing features:", X_test_processed.shape)
print("Encoded feature count:", len(feature_names))

print("\nTARGET PRICE DISTRIBUTION")
print("-" * 40)

print(
    "Training median:",
    f"AED {y_train.median():,.2f}"
)

print(
    "Testing median:",
    f"AED {y_test.median():,.2f}"
)

print(
    "Training maximum:",
    f"AED {y_train.max():,.2f}"
)

print(
    "Testing maximum:",
    f"AED {y_test.max():,.2f}"
)

print("\nVALIDATION")
print("-" * 40)

print(
    "All records preserved:",
    len(X_train) + len(X_test) == len(data)
)

print(
    "No overlapping train/test indices:",
    len(set(X_train.index) & set(X_test.index)) == 0
)

print(
    "No missing values in training features:",
    not X_train_processed.isna().any().any()
)

print(
    "No missing values in testing features:",
    not X_test_processed.isna().any().any()
)

print(
    "No missing values in training target:",
    not y_train.isna().any()
)

print(
    "No missing values in testing target:",
    not y_test.isna().any()
)

print("\nSaved files to:")
print(OUTPUT_DIR)

print("\nSTRATIFIED ML DATA PREPARATION COMPLETED!")
print("=" * 60)
