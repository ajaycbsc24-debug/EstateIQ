
from pathlib import Path
from datetime import datetime

import pandas as pd


# ============================================================
# ESTATEIQ - FINAL MACHINE LEARNING EVALUATION
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    ROOT / "data" / "processed" /
    "dubai_property_sales_feature_engineered.csv"
)

REPORT_DIR = ROOT / "reports"
ANALYSIS_DIR = REPORT_DIR / "analysis"
FIGURES_DIR = REPORT_DIR / "figures"

STRATIFIED_DIR = ANALYSIS_DIR / "stratified"
RELIABLE_DIR = ANALYSIS_DIR / "reliable_validation"
EXTREME_DIR = ANALYSIS_DIR / "extreme_transactions"

MODEL_DIR = ROOT / "models"

FINAL_DIR = REPORT_DIR / "final_ml_evaluation"
FINAL_DIR.mkdir(parents=True, exist_ok=True)

FINAL_REPORT = FINAL_DIR / "ESTATEIQ_FINAL_ML_REPORT.md"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def load_csv(path):
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception as error:
            print(f"Could not read {path.name}: {error}")
    return None


def format_currency(value):
    if pd.isna(value):
        return "Not available"
    return f"AED {value:,.2f}"


def csv_to_markdown(df, max_rows=20):
    if df is None or df.empty:
        return "No data available."
    return df.head(max_rows).to_markdown(index=False)


# ============================================================
# 1. LOAD DATASET
# ============================================================

print("=" * 70)
print("ESTATEIQ - FINAL MACHINE LEARNING EVALUATION")
print("=" * 70)

if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

df = pd.read_csv(DATA_FILE)

# Correct transaction ID column
transaction_id_column = (
    "transaction_hash_id"
    if "transaction_hash_id" in df.columns
    else None
)

duplicate_count = (
    int(df[transaction_id_column].duplicated().sum())
    if transaction_id_column
    else None
)

if "amount_aed" not in df.columns:
    raise ValueError("Target column amount_aed is missing.")

dataset_summary = pd.DataFrame([{
    "Total_Records": len(df),
    "Total_Columns": len(df.columns),
    "Missing_Cells": int(df.isna().sum().sum()),
    "Transaction_ID_Column": transaction_id_column or "Unavailable",
    "Duplicate_Transaction_IDs": duplicate_count,
    "Mean_Price_AED": df["amount_aed"].mean(),
    "Median_Price_AED": df["amount_aed"].median(),
    "Minimum_Price_AED": df["amount_aed"].min(),
    "Maximum_Price_AED": df["amount_aed"].max()
}])

dataset_summary.to_csv(
    FINAL_DIR / "final_dataset_summary.csv",
    index=False
)

print("\nDATASET SUMMARY")
print("-" * 50)
print(dataset_summary.to_string(index=False))


# ============================================================
# 2. LOAD MODEL REPORTS
# ============================================================

original_models = load_csv(
    ANALYSIS_DIR / "model_comparison.csv"
)

stratified_models = load_csv(
    STRATIFIED_DIR / "model_comparison.csv"
)

improvement = load_csv(
    STRATIFIED_DIR / "model_improvement_comparison.csv"
)

reliable_models = load_csv(
    RELIABLE_DIR / "reliable_cv_model_comparison.csv"
)

reliable_summary = load_csv(
    RELIABLE_DIR / "reliable_validation_summary.csv"
)

print("\nMODEL REPORTS")
print("-" * 50)

for name, report in [
    ("Original model comparison", original_models),
    ("Stratified model comparison", stratified_models),
    ("Model improvement comparison", improvement),
    ("Reliable CV comparison", reliable_models),
    ("Reliable validation summary", reliable_summary)
]:
    print(
        f"{name}:",
        "Available" if report is not None else "Not found"
    )


# ============================================================
# 3. LOAD FEATURE AND DIAGNOSTIC REPORTS
# ============================================================

feature_importance = load_csv(
    STRATIFIED_DIR / "feature_importance.csv"
)

error_by_band = load_csv(
    STRATIFIED_DIR / "stratified_error_by_price_band.csv"
)

extreme_transactions = load_csv(
    EXTREME_DIR / "top_20_expensive_transactions.csv"
)

extreme_quality = load_csv(
    EXTREME_DIR / "high_value_data_quality.csv"
)


# ============================================================
# 4. MODEL INVENTORY
# ============================================================

model_files = (
    sorted(MODEL_DIR.rglob("*.pkl"))
    if MODEL_DIR.exists()
    else []
)

model_inventory = pd.DataFrame([
    {
        "Model_File": str(path.relative_to(ROOT)),
        "Size_MB": round(
            path.stat().st_size / (1024 * 1024), 3
        )
    }
    for path in model_files
])

model_inventory.to_csv(
    FINAL_DIR / "model_asset_inventory.csv",
    index=False
)


# ============================================================
# 5. PROJECT SCRIPT INVENTORY
# ============================================================

important_files = [
    "data/scripts/eda_analysis.py",
    "data/scripts/feature_engineering.py",
    "data/scripts/feature_analysis.py",
    "data/scripts/feature_selection.py",
    "data/scripts/model_preparation.py",
    "data/scripts/model_training.py",
    "data/scripts/model_diagnostics.py",
    "data/scripts/model_preparation_stratified.py",
    "data/scripts/model_training_stratified.py",
    "data/scripts/model_diagnostics_stratified.py",
    "data/scripts/model_improvement.py",
    "data/scripts/model_error_investigation.py",
    "data/scripts/reliable_model_validation.py",
    "data/scripts/extreme_transaction_investigation.py",
    "data/scripts/final_ml_evaluation.py"
]

file_inventory = pd.DataFrame([
    {
        "File": file,
        "Status": (
            "Available"
            if (ROOT / file).exists()
            else "Missing"
        )
    }
    for file in important_files
])

file_inventory.to_csv(
    FINAL_DIR / "stage_5_file_inventory.csv",
    index=False
)


# ============================================================
# 6. FIGURE INVENTORY
# ============================================================

figure_files = (
    sorted(FIGURES_DIR.rglob("*.png"))
    if FIGURES_DIR.exists()
    else []
)

figure_inventory = pd.DataFrame([
    {
        "Figure": str(path.relative_to(ROOT)),
        "Size_KB": round(path.stat().st_size / 1024, 2)
    }
    for path in figure_files
])

figure_inventory.to_csv(
    FINAL_DIR / "figure_inventory.csv",
    index=False
)


# ============================================================
# 7. FINAL MODEL METRICS
# ============================================================

metrics = {}

if reliable_summary is not None and not reliable_summary.empty:
    row = reliable_summary.iloc[0]
    metrics = row.to_dict()

final_metrics = pd.DataFrame([
    {"Metric": key, "Value": value}
    for key, value in metrics.items()
])

final_metrics.to_csv(
    FINAL_DIR / "final_model_metrics.csv",
    index=False
)


# ============================================================
# 8. GENERATE FINAL MARKDOWN REPORT
# ============================================================

dataset = dataset_summary.iloc[0]

report = f"""# EstateIQ — Final Machine Learning Report

**Project:** EstateIQ — Dubai Real Estate Intelligence Platform

**Report generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 1. Project Overview

EstateIQ is a data-driven real estate intelligence project
focused on analysing Dubai property transaction data and
developing machine learning models for property price prediction.

Stage 5 covered:

- Exploratory Data Analysis
- Data quality investigation
- Feature engineering
- Feature relationship analysis
- Feature selection
- ML preprocessing
- Regression model training
- Model diagnostics
- Model comparison
- Cross-validation
- Extreme transaction investigation
- Final model evaluation

## 2. Dataset Overview

| Metric | Result |
|---|---:|
| Records | {int(dataset['Total_Records'])} |
| Columns | {int(dataset['Total_Columns'])} |
| Missing cells | {int(dataset['Missing_Cells'])} |
| Transaction ID column | {dataset['Transaction_ID_Column']} |
| Duplicate transaction IDs | {dataset['Duplicate_Transaction_IDs']} |
| Mean property price | {format_currency(dataset['Mean_Price_AED'])} |
| Median property price | {format_currency(dataset['Median_Price_AED'])} |
| Minimum property price | {format_currency(dataset['Minimum_Price_AED'])} |
| Maximum property price | {format_currency(dataset['Maximum_Price_AED'])} |

All 500 transaction records were retained.

Missing values were handled using preprocessing pipelines
rather than deleting incomplete records.

## 3. Feature Engineering

Additional features created:

- Transaction year
- Transaction month
- Transaction quarter
- Transaction day
- Area category
- Bedroom category
- Market segment
- Completion category

The prediction target is `amount_aed`.

The baseline model uses 12 source predictors:
7 numerical and 5 categorical.

Price-derived fields were excluded to reduce target leakage.

## 4. Machine Learning Models

Models evaluated:

- Dummy Regressor
- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor

### Original model comparison

{csv_to_markdown(original_models)}

### Stratified model comparison

{csv_to_markdown(stratified_models)}

### Model improvement comparison

{csv_to_markdown(improvement)}

### Reliable cross-validation comparison

{csv_to_markdown(reliable_models)}

## 5. Final Reliable Validation

The reliable validation workflow uses a Scikit-learn Pipeline
that includes preprocessing and the estimator.

Preprocessing is fitted separately inside each cross-validation
training fold.

Five-fold stratified cross-validation was used on the
400-record training portion.

### Final validation summary

{csv_to_markdown(reliable_summary)}

The holdout evaluation uses 100 records.

This holdout is not a completely independent external test
because it has been examined during earlier experiments.

## 6. Feature Importance

The stratified Random Forest feature importance results
are shown below.

{csv_to_markdown(feature_importance, 20)}

Feature importance describes how the fitted model uses features.
It does not prove that a feature causes property prices to change.

Sparse district and property categories require caution.

## 7. Prediction Error Analysis

### Error by price band

{csv_to_markdown(error_by_band)}

Luxury and ultra-luxury groups contain very few test records.
Their metrics should be treated as exploratory.

## 8. Extreme Transaction Investigation

The dataset contains 20 transactions above AED 10 million.

The maximum transaction is AED 508 million, recorded as
a commercial plot in Palm Jumeirah.

A high transaction price alone is not evidence of incorrect data.

All records were retained.

### High-value transactions

{csv_to_markdown(extreme_transactions, 20)}

### High-value data quality

{csv_to_markdown(extreme_quality, 20)}

## 9. Limitations

1. The dataset contains only 500 transactions.
2. Many districts and property types have very few records.
3. Property prices have a strongly right-skewed distribution.
4. Luxury transactions are underrepresented.
5. Some records have missing property attributes.
6. Cross-validation results show substantial instability.
7. The holdout has already been examined in earlier experiments.
8. The dataset should not be assumed to represent the entire Dubai market.

## 10. Final Conclusion

EstateIQ successfully completed an exploratory analysis
and initial machine learning workflow.

Random Forest was selected based on mean cross-validation MAE
among the three models in the reliable validation experiment.

However, cross-validation results were unstable.

The model should be considered experimental rather than
production-ready.

More representative transaction data, especially for rare
districts and expensive property segments, is required before
making reliable real-world property valuation predictions.

## 11. Generated Assets

- `final_dataset_summary.csv`
- `final_model_metrics.csv`
- `model_asset_inventory.csv`
- `stage_5_file_inventory.csv`
- `figure_inventory.csv`

---

**EstateIQ — Stage 5 Final Evaluation**
"""

FINAL_REPORT.write_text(report, encoding="utf-8")


# ============================================================
# 9. FINAL SUMMARY
# ============================================================

print("\nFINAL DATASET SUMMARY")
print("-" * 50)
print(dataset_summary.to_string(index=False))

print("\nMODEL VALIDATION SUMMARY")
print("-" * 50)

if reliable_summary is not None:
    print(reliable_summary.to_string(index=False))
else:
    print("Reliable validation summary was not found.")

print("\nPROJECT ASSET SUMMARY")
print("-" * 50)

print("Saved model files:", len(model_files))
print("Generated PNG figures:", len(figure_files))

print(
    "Available project scripts:",
    int((file_inventory["Status"] == "Available").sum())
)

print(
    "Missing project scripts:",
    int((file_inventory["Status"] == "Missing").sum())
)

print("\nFINAL REPORT CREATED:")
print(FINAL_REPORT)

print("\nSUPPORTING REPORTS SAVED:")
for path in sorted(FINAL_DIR.glob("*.csv")):
    print("-", path.name)

print("\nPHASE 5.18 FINAL EVALUATION COMPLETED!")
print("=" * 70)
