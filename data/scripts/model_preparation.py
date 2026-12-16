
import os
import joblib
import pandas as pd
import sklearn

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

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

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "data",
    "processed",
    "ml_data"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("\nESTATEIQ - MACHINE LEARNING DATA PREPARATION")
print("=" * 65)

print("Scikit-learn version:", sklearn.__version__)


# --------------------------------------------------
# 2. LOAD DATASET
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

print("\nOriginal dataset shape:", df.shape)

TARGET = "amount_aed"

# --------------------------------------------------
# 3. SELECT FEATURES
# --------------------------------------------------

numerical_features = [
    "bedrooms",
    "built_up_area_sqm",
    "balcony_area_sqm",
    "latitude",
    "longitude",
    "transaction_year",
    "transaction_month"
]

categorical_features = [
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "district_name_en"
]

selected_features = (
    numerical_features + categorical_features
)

X = df[selected_features].copy()
y = df[TARGET].copy()

print("\nSelected numerical features:", len(numerical_features))
print("Selected categorical features:", len(categorical_features))
print("Total predictors:", len(selected_features))

print("\nTarget variable:", TARGET)


# --------------------------------------------------
# 4. VALIDATE TARGET
# --------------------------------------------------

if y.isna().any():
    raise ValueError(
        "Target contains missing values. Investigate before training."
    )

if not (y > 0).all():
    raise ValueError(
        "Target contains zero or negative prices. Investigate before training."
    )

print("\nTarget validation successful.")


# --------------------------------------------------
# 5. TRAIN-TEST SPLIT
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTRAIN-TEST SPLIT")
print("-" * 45)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))


# --------------------------------------------------
# 6. NUMERICAL PREPROCESSING
# --------------------------------------------------

numerical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        )
    ]
)


# --------------------------------------------------
# 7. CATEGORICAL PREPROCESSING
# --------------------------------------------------

# Support both newer and older Scikit-learn versions.

try:
    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse_output=False
    )
except TypeError:
    encoder = OneHotEncoder(
        handle_unknown="ignore",
        sparse=False
    )

categorical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            encoder
        )
    ]
)


# --------------------------------------------------
# 8. COMBINE PREPROCESSING
# --------------------------------------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numerical",
            numerical_pipeline,
            numerical_features
        ),
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        )
    ],
    remainder="drop"
)


# --------------------------------------------------
# 9. FIT ONLY ON TRAINING DATA
# --------------------------------------------------

print("\nFitting preprocessing pipeline on training data...")

X_train_processed = preprocessor.fit_transform(X_train)

# Test data is transformed using training information only.
X_test_processed = preprocessor.transform(X_test)

print("Preprocessing completed.")


# --------------------------------------------------
# 10. GET FEATURE NAMES
# --------------------------------------------------

feature_names = preprocessor.get_feature_names_out()

X_train_final = pd.DataFrame(
    X_train_processed,
    columns=feature_names,
    index=X_train.index
)

X_test_final = pd.DataFrame(
    X_test_processed,
    columns=feature_names,
    index=X_test.index
)

print("\nPROCESSED DATA DIMENSIONS")
print("-" * 45)

print("Training features:", X_train_final.shape)
print("Testing features:", X_test_final.shape)

print("Encoded feature count:", len(feature_names))


# --------------------------------------------------
# 11. SAVE PROCESSED DATASETS
# --------------------------------------------------

X_train_final.to_csv(
    os.path.join(OUTPUT_DIR, "X_train.csv"),
    index=False
)

X_test_final.to_csv(
    os.path.join(OUTPUT_DIR, "X_test.csv"),
    index=False
)

y_train.to_csv(
    os.path.join(OUTPUT_DIR, "y_train.csv"),
    index=False,
    header=["amount_aed"]
)

y_test.to_csv(
    os.path.join(OUTPUT_DIR, "y_test.csv"),
    index=False,
    header=["amount_aed"]
)


# --------------------------------------------------
# 12. SAVE PREPROCESSOR
# --------------------------------------------------

joblib.dump(
    preprocessor,
    os.path.join(OUTPUT_DIR, "preprocessor.pkl")
)


# --------------------------------------------------
# 13. SAVE FEATURE NAMES
# --------------------------------------------------

pd.Series(
    feature_names,
    name="feature_name"
).to_csv(
    os.path.join(OUTPUT_DIR, "encoded_feature_names.csv"),
    index=False
)


# --------------------------------------------------
# 14. FINAL VALIDATION
# --------------------------------------------------

print("\nFINAL VALIDATION")
print("=" * 65)

print("Original records:", len(df))
print("Training records:", len(X_train_final))
print("Testing records:", len(X_test_final))

print(
    "Records preserved:",
    len(X_train_final) + len(X_test_final) == len(df)
)

print(
    "Missing values in training features:",
    X_train_final.isna().sum().sum()
)

print(
    "Missing values in testing features:",
    X_test_final.isna().sum().sum()
)

print(
    "Missing values in training target:",
    y_train.isna().sum()
)

print(
    "Missing values in testing target:",
    y_test.isna().sum()
)

print("\nFILES SAVED IN:")
print(OUTPUT_DIR)

print("\nMACHINE LEARNING DATA PREPARATION COMPLETED!")
