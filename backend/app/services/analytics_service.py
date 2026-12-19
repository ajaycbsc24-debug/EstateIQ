
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# DATASET CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "dubai_property_sales_feature_engineered.csv"
)


# --------------------------------------------------
# LOAD AND VALIDATE DATASET
# --------------------------------------------------

def load_transaction_data() -> pd.DataFrame:
    """
    Load the feature-engineered Dubai property dataset.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"EstateIQ dataset not found: {DATASET_PATH}"
        )

    df = pd.read_csv(DATASET_PATH)

    required_columns = [
        "transaction_date",
        "amount_aed",
        "amount_per_sqm_aed",
        "property_type",
        "district_name_en",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Dataset is missing columns: {missing_columns}"
        )

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df["amount_aed"] = pd.to_numeric(
        df["amount_aed"],
        errors="coerce"
    )

    df["amount_per_sqm_aed"] = pd.to_numeric(
        df["amount_per_sqm_aed"],
        errors="coerce"
    )

    return df


# --------------------------------------------------
# FILTER VALID TRANSACTIONS
# --------------------------------------------------

def get_valid_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Exclude transactions with invalid prices, dates,
    or duplicate transaction flags.
    """

    valid = (
        df["transaction_date"].notna()
        & df["amount_aed"].notna()
        & (df["amount_aed"] > 0)
    )

    quality_flags = [
        "invalid_price_flag",
        "invalid_date_flag",
        "duplicate_transaction_flag",
    ]

    for flag in quality_flags:
        if flag in df.columns:
            flagged = df[flag].fillna(False).astype(bool)
            valid &= ~flagged

    return df.loc[valid].copy()


# --------------------------------------------------
# MARKET OVERVIEW
# --------------------------------------------------

def get_market_overview() -> dict:
    """
    Generate genuine market statistics from the dataset.
    """

    df = load_transaction_data()
    valid_df = get_valid_transactions(df)

    if valid_df.empty:
        raise ValueError(
            "No valid property transactions available."
        )

    total_transactions = len(valid_df)

    total_value = valid_df["amount_aed"].sum()

    average_price = valid_df["amount_aed"].mean()

    median_price = valid_df["amount_aed"].median()

    median_price_per_sqm = (
        valid_df["amount_per_sqm_aed"].median()
    )

    return {
        "dataset_name": "Dubai Property Sales Transactions",
        "currency": "AED",
        "total_dataset_records": int(len(df)),
        "valid_transactions": int(total_transactions),
        "excluded_transactions": int(len(df) - total_transactions),
        "total_transaction_value_aed": round(float(total_value), 2),
        "average_price_aed": round(float(average_price), 2),
        "median_price_aed": round(float(median_price), 2),
        "median_price_per_sqm_aed": (
            round(float(median_price_per_sqm), 2)
            if pd.notna(median_price_per_sqm)
            else None
        ),
        "date_range": {
            "start": valid_df["transaction_date"].min().strftime("%Y-%m-%d"),
            "end": valid_df["transaction_date"].max().strftime("%Y-%m-%d"),
        },
        "dataset_scope": (
            "Insights are calculated from the available "
            "500-record dataset and do not represent "
            "the entire Dubai property market."
        ),
    }


# --------------------------------------------------
# PROPERTY TYPE DISTRIBUTION
# --------------------------------------------------

def get_property_distribution() -> list:
    """
    Calculate the distribution of property types.
    """

    df = get_valid_transactions(load_transaction_data())

    distribution = (
        df["property_type"]
        .dropna()
        .value_counts()
    )

    total = int(distribution.sum())

    return [
        {
            "property_type": str(property_type),
            "transactions": int(count),
            "share_percent": round(
                (int(count) / total) * 100, 2
            ),
        }
        for property_type, count in distribution.items()
    ]


# --------------------------------------------------
# TOP DISTRICTS
# --------------------------------------------------

def get_top_districts(limit: int = 10) -> list:
    """
    Return districts ranked by transaction count.
    """

    if not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50.")

    df = get_valid_transactions(load_transaction_data())

    districts = (
        df["district_name_en"]
        .dropna()
        .value_counts()
        .head(limit)
    )

    return [
        {
            "district": str(district),
            "transactions": int(count),
        }
        for district, count in districts.items()
    ]


# --------------------------------------------------
# MONTHLY TRANSACTION TRENDS
# --------------------------------------------------

def get_monthly_trends() -> list:
    """
    Calculate monthly transaction count and value.
    """

    df = get_valid_transactions(load_transaction_data())

    monthly = (
        df.set_index("transaction_date")
        .resample("MS")
        .agg(
            transactions=("amount_aed", "count"),
            transaction_value_aed=("amount_aed", "sum"),
        )
        .reset_index()
    )

    monthly["month"] = (
        monthly["transaction_date"].dt.strftime("%Y-%m")
    )

    return [
        {
            "month": row["month"],
            "transactions": int(row["transactions"]),
            "transaction_value_aed": round(
                float(row["transaction_value_aed"]), 2
            ),
        }
        for _, row in monthly.iterrows()
    ]


# --------------------------------------------------
# DATA QUALITY REPORT
# --------------------------------------------------

def get_data_quality() -> dict:
    """
    Count data validation flags in the source dataset.
    """

    df = load_transaction_data()

    quality_columns = [
        "invalid_price_flag",
        "invalid_price_per_sqm_flag",
        "invalid_built_area_flag",
        "invalid_plot_area_flag",
        "invalid_date_flag",
        "duplicate_transaction_flag",
    ]

    issues = {}

    for column in quality_columns:
        if column in df.columns:
            issues[column] = int(
                df[column].fillna(False).astype(bool).sum()
            )

    total_issues = sum(issues.values())

    return {
        "total_records": int(len(df)),
        "validation_checks": issues,
        "total_flagged_checks": total_issues,
        "status": (
            "All checks passed"
            if total_issues == 0
            else "Issues detected"
        ),
    }

# --------------------------------------------------
# HISTORICAL PROPERTY TRANSACTIONS FOR EXPLORER
# --------------------------------------------------

def get_property_transactions(limit: int = 500, offset: int = 0) -> dict:
    """
    Return validated historical Dubai property transactions
    for the Property Explorer frontend.
    """

    df = get_valid_transactions(load_transaction_data())

    available_columns = [
        "transaction_hash_id",
        "transaction_date",
        "property_type",
        "property_category",
        "amount_aed",
        "amount_per_sqm_aed",
        "bedrooms",
        "floor",
        "built_up_area_sqm",
        "plot_area_sqm",
        "completion_status",
        "sale_market",
        "occupancy_status",
        "district_name_en",
        "community_name_en",
        "location_name_en",
        "latitude",
        "longitude",
    ]

    columns = [
        column for column in available_columns
        if column in df.columns
    ]

    df = df.sort_values(
        "transaction_date",
        ascending=False
    )

    total = len(df)

    selected = df.iloc[offset:offset + limit][columns]

    transactions = []

    for row in selected.to_dict(orient="records"):
        clean_record = {}

        for key, value in row.items():
            if pd.isna(value):
                clean_record[key] = None
            elif isinstance(value, pd.Timestamp):
                clean_record[key] = value.strftime("%Y-%m-%d")
            elif hasattr(value, "item"):
                clean_record[key] = value.item()
            else:
                clean_record[key] = value

        transactions.append(clean_record)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "transactions": transactions,
        "data_type": "historical_property_transactions",
    }
