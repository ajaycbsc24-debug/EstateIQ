
from pathlib import Path
import pandas as pd


# ==========================================
# 1. PROJECT FILE PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "dubai_property_sales_2021_2026.csv"
)

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = PROCESSED_DIR / "dubai_property_sales_cleaned.csv"


# ==========================================
# 2. LOAD DATASET
# ==========================================

def load_data():
    """Load the original Dubai property sales dataset."""

    print("\nLoading Dubai real estate dataset...")

    df = pd.read_csv(RAW_DATA_PATH)

    print("Dataset loaded successfully!")
    print(f"Total records: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    return df


# ==========================================
# 3. INSPECT DATA QUALITY
# ==========================================

def inspect_data(df):
    """Inspect missing values and duplicate records."""

    print("\n========== DATA QUALITY REPORT ==========")

    print("\nMissing values in each column:")
    print(df.isnull().sum().to_string())

    duplicate_rows = df.duplicated().sum()

    duplicate_ids = df["transaction_hash_id"].duplicated().sum()

    print(f"\nDuplicate rows: {duplicate_rows}")
    print(f"Duplicate transaction IDs: {duplicate_ids}")

    print("\n=========================================")


# ==========================================
# 4. VALIDATE PROPERTY DATA
# ==========================================

def validate_data(df):
    """Identify invalid property records."""

    print("\n========== DATA VALIDATION ==========")

    invalid_prices = (df["amount_aed"] <= 0).sum()

    invalid_price_per_sqm = (
        df["amount_per_sqm_aed"] <= 0
    ).sum()

    invalid_built_area = (
        df["built_up_area_sqm"].notna()
        & (df["built_up_area_sqm"] <= 0)
    ).sum()

    invalid_plot_area = (
        df["plot_area_sqm"].notna()
        & (df["plot_area_sqm"] <= 0)
    ).sum()

    invalid_dates = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    ).isna().sum()

    print(f"Invalid transaction prices: {invalid_prices}")
    print(f"Invalid price per sqm: {invalid_price_per_sqm}")
    print(f"Invalid built-up areas: {invalid_built_area}")
    print(f"Invalid plot areas: {invalid_plot_area}")
    print(f"Invalid transaction dates: {invalid_dates}")

    print("\n====================================")


# ==========================================
# 5. CREATE DATA QUALITY FLAGS
# ==========================================

def create_quality_flags(df):
    """Add validation flags without deleting records."""

    print("\nCreating data quality flags...")

    # Work with a copy, preserving the loaded DataFrame.
    df = df.copy()

    # Check whether transaction price is valid.
    df["invalid_price_flag"] = df["amount_aed"] <= 0

    # Check whether price per sqm is valid.
    df["invalid_price_per_sqm_flag"] = (
        df["amount_per_sqm_aed"] <= 0
    )

    # Check invalid area measurements.
    df["invalid_built_area_flag"] = (
        df["built_up_area_sqm"].notna()
        & (df["built_up_area_sqm"] <= 0)
    )

    df["invalid_plot_area_flag"] = (
        df["plot_area_sqm"].notna()
        & (df["plot_area_sqm"] <= 0)
    )

    # Check transaction dates.
    parsed_dates = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df["invalid_date_flag"] = parsed_dates.isna()

    # Check duplicate transaction IDs.
    df["duplicate_transaction_flag"] = (
        df["transaction_hash_id"].duplicated(keep=False)
    )

    print("Basic quality flags created successfully!")

    return df


# ==========================================
# 6. VALIDATE PRICE PER SQUARE METRE
# ==========================================

def validate_price_per_sqm(df):
    """Compare recorded prices with calculated prices."""

    print("\nValidating price per square metre...")

    df = df.copy()

    # Calculate price using built-up area.
    valid_built = (
        df["built_up_area_sqm"].notna()
        & (df["built_up_area_sqm"] > 0)
    )

    df["calculated_built_price_sqm"] = (
        df["amount_aed"] / df["built_up_area_sqm"]
    ).where(valid_built)

    # Calculate price using plot area.
    valid_plot = (
        df["plot_area_sqm"].notna()
        & (df["plot_area_sqm"] > 0)
    )

    df["calculated_plot_price_sqm"] = (
        df["amount_aed"] / df["plot_area_sqm"]
    ).where(valid_plot)

    # Calculate percentage differences.
    recorded_price = df["amount_per_sqm_aed"]

    valid_recorded_price = (
        recorded_price.notna()
        & (recorded_price > 0)
    )

    df["built_price_difference_pct"] = (
        (
            df["calculated_built_price_sqm"] - recorded_price
        ).abs()
        / recorded_price
        * 100
    ).where(valid_recorded_price).round(2)

    df["plot_price_difference_pct"] = (
        (
            df["calculated_plot_price_sqm"] - recorded_price
        ).abs()
        / recorded_price
        * 100
    ).where(valid_recorded_price).round(2)

    # Find the closest available calculation.
    differences = df[
        [
            "built_price_difference_pct",
            "plot_price_difference_pct"
        ]
    ]

    df["best_price_difference_pct"] = differences.min(axis=1)

    # A match means the difference is within 1%.
    df["price_validation_status"] = "Not calculable"

    calculable = df["best_price_difference_pct"].notna()

    df.loc[calculable, "price_validation_status"] = "Mismatch"

    matched = (
        calculable
        & (df["best_price_difference_pct"] <= 1)
    )

    df.loc[matched, "price_validation_status"] = "Matched"

    # Classify mismatches by severity.
    mismatch = (
        calculable
        & (df["best_price_difference_pct"] > 1)
    )

    df["mismatch_severity"] = "Not applicable"

    df.loc[mismatch, "mismatch_severity"] = (
        pd.cut(
            df.loc[mismatch, "best_price_difference_pct"],
            bins=[1, 5, 20, 50, float("inf")],
            labels=["Minor", "Moderate", "High", "Critical"],
            include_lowest=True
        ).astype(str)
    )

    print("Price validation completed!")

    return df


# ==========================================
# 7. GENERATE FINAL QUALITY REPORT
# ==========================================

def generate_quality_report(df):
    """Display the final data quality summary."""

    print("\n========== FINAL QUALITY REPORT ==========")

    print(f"\nTotal transactions: {len(df)}")

    print("\nPrice validation results:")
    print(
        df["price_validation_status"]
        .value_counts()
        .to_string()
    )

    print("\nMismatch severity:")
    print(
        df["mismatch_severity"]
        .value_counts()
        .reindex(
            ["Minor", "Moderate", "High", "Critical"],
            fill_value=0
        ).to_string()
    )

    print("\nInvalid price records:",
          df["invalid_price_flag"].sum())

    print("Invalid built-up areas:",
          df["invalid_built_area_flag"].sum())

    print("Invalid plot areas:",
          df["invalid_plot_area_flag"].sum())

    print("Invalid dates:",
          df["invalid_date_flag"].sum())

    print("\n==========================================")


# ==========================================
# 8. SAVE PROCESSED DATASET
# ==========================================

def save_data(df):
    """Save the processed dataset as a new CSV file."""

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nProcessed dataset saved successfully!")
    print(f"Output location: {OUTPUT_PATH}")


# ==========================================
# 9. MAIN PROGRAM
# ==========================================

def main():

    print("\n======================================")
    print(" ESTATEIQ DATA CLEANING PIPELINE")
    print("======================================")

    # Load original data.
    df = load_data()

    # Inspect original data quality.
    inspect_data(df)

    # Validate the dataset.
    validate_data(df)

    # Create quality flags.
    df = create_quality_flags(df)

    # Validate price per square metre.
    df = validate_price_per_sqm(df)

    # Generate final report.
    generate_quality_report(df)

    # Save processed dataset.
    save_data(df)

    print("\nEstateIQ data pipeline completed!")


# Run the program.
if __name__ == "__main__":
    main()
