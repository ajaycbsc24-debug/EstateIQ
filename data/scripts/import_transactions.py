
import pandas as pd
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session

from backend.app.database.connection import SessionLocal
from backend.app.models import PropertyTransaction


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "dubai_property_sales_cleaned.csv"
)


def convert_value(value):
    """Convert pandas missing values into Python None."""

    if pd.isna(value):
        return None

    return value


def convert_date(value):
    """Convert date strings into Python date objects."""

    value = convert_value(value)

    if value is None:
        return None

    return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()


def convert_integer(value):
    """Convert nullable numeric values into integers."""

    value = convert_value(value)

    if value is None:
        return None

    return int(value)


def import_transactions():

    print("ESTATEIQ TRANSACTION IMPORT")
    print("-" * 45)

    # Check dataset
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {CSV_FILE}")

    df = pd.read_csv(CSV_FILE)

    print(f"Dataset records found: {len(df)}")

    session: Session = SessionLocal()

    imported = 0
    skipped = 0

    try:

        for _, row in df.iterrows():

            transaction_id = str(row["transaction_hash_id"])

            # Prevent duplicate transaction imports
            existing = (
                session.query(PropertyTransaction)
                .filter_by(transaction_hash_id=transaction_id)
                .first()
            )

            if existing:
                skipped += 1
                continue

            transaction = PropertyTransaction(

                transaction_hash_id=transaction_id,
                transaction_date=convert_date(row["transaction_date"]),

                property_type=convert_value(row["property_type"]),
                property_category=convert_value(row["property_category"]),

                amount_aed=convert_value(row["amount_aed"]),
                amount_per_sqm_aed=convert_value(row["amount_per_sqm_aed"]),

                bedrooms=convert_integer(row["bedrooms"]),
                floor=convert_value(row["floor"]),

                built_up_area_sqm=convert_value(row["built_up_area_sqm"]),
                plot_area_sqm=convert_value(row["plot_area_sqm"]),
                balcony_area_sqm=convert_value(row["balcony_area_sqm"]),

                completion_status=convert_value(row["completion_status"]),
                sale_market=convert_value(row["sale_market"]),
                occupancy_status=convert_value(row["occupancy_status"]),

                previous_sale_date=convert_date(row["previous_sale_date"]),

                district_id=convert_integer(row["district_id"]),
                district_name_en=convert_value(row["district_name_en"]),
                district_name_ar=convert_value(row["district_name_ar"]),

                community_id=convert_integer(row["community_id"]),
                community_name_en=convert_value(row["community_name_en"]),
                community_name_ar=convert_value(row["community_name_ar"]),

                location_id=convert_integer(row["location_id"]),
                location_name_en=convert_value(row["location_name_en"]),
                location_name_ar=convert_value(row["location_name_ar"]),

                latitude=convert_value(row["latitude"]),
                longitude=convert_value(row["longitude"]),

                invalid_price_flag=bool(row["invalid_price_flag"]),
                invalid_price_per_sqm_flag=bool(row["invalid_price_per_sqm_flag"]),
                invalid_built_area_flag=bool(row["invalid_built_area_flag"]),
                invalid_plot_area_flag=bool(row["invalid_plot_area_flag"]),
                invalid_date_flag=bool(row["invalid_date_flag"]),
                duplicate_transaction_flag=bool(row["duplicate_transaction_flag"]),

                calculated_built_price_sqm=convert_value(row["calculated_built_price_sqm"]),
                calculated_plot_price_sqm=convert_value(row["calculated_plot_price_sqm"]),

                built_price_difference_pct=convert_value(row["built_price_difference_pct"]),
                plot_price_difference_pct=convert_value(row["plot_price_difference_pct"]),
                best_price_difference_pct=convert_value(row["best_price_difference_pct"]),

                price_validation_status=convert_value(row["price_validation_status"]),
                mismatch_severity=convert_value(row["mismatch_severity"]),
            )

            session.add(transaction)
            imported += 1

        # Save all new transactions
        session.commit()

        print("\nIMPORT COMPLETED")
        print("-" * 45)
        print(f"New transactions imported: {imported}")
        print(f"Existing transactions skipped: {skipped}")
        print(f"Total dataset records: {len(df)}")

        total_in_database = (
            session.query(PropertyTransaction).count()
        )

        print(f"Total transactions in database: {total_in_database}")

    except Exception:

        session.rollback()
        raise

    finally:

        session.close()


if __name__ == "__main__":
    import_transactions()
