from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    Boolean
)

from backend.app.database.connection import Base


class PropertyTransaction(Base):
    __tablename__ = "property_transactions"

    id = Column(Integer, primary_key=True, index=True)

    transaction_hash_id = Column(String(100), unique=True, index=True, nullable=False)
    transaction_date = Column(Date, nullable=False)

    property_type = Column(String(100), nullable=False)
    property_category = Column(String(100), nullable=True)
    amount_aed = Column(Float, nullable=False)
    amount_per_sqm_aed = Column(Float, nullable=True)

    bedrooms = Column(Integer, nullable=True)
    floor = Column(String(100), nullable=True)

    built_up_area_sqm = Column(Float, nullable=True)
    plot_area_sqm = Column(Float, nullable=True)
    balcony_area_sqm = Column(Float, nullable=True)

    completion_status = Column(String(100), nullable=True)
    sale_market = Column(String(100), nullable=True)
    occupancy_status = Column(String(100), nullable=True)
    previous_sale_date = Column(Date, nullable=True)

    district_id = Column(Integer, nullable=True)
    district_name_en = Column(String(200), nullable=True)
    district_name_ar = Column(String(200), nullable=True)

    community_id = Column(Integer, nullable=True)
    community_name_en = Column(String(200), nullable=True)
    community_name_ar = Column(String(200), nullable=True)

    location_id = Column(Integer, nullable=True)
    location_name_en = Column(String(200), nullable=True)
    location_name_ar = Column(String(200), nullable=True)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    invalid_price_flag = Column(Boolean, nullable=True)
    invalid_price_per_sqm_flag = Column(Boolean, nullable=True)
    invalid_built_area_flag = Column(Boolean, nullable=True)
    invalid_plot_area_flag = Column(Boolean, nullable=True)
    invalid_date_flag = Column(Boolean, nullable=True)
    duplicate_transaction_flag = Column(Boolean, nullable=True)

    calculated_built_price_sqm = Column(Float, nullable=True)
    calculated_plot_price_sqm = Column(Float, nullable=True)

    built_price_difference_pct = Column(Float, nullable=True)
    plot_price_difference_pct = Column(Float, nullable=True)
    best_price_difference_pct = Column(Float, nullable=True)

    price_validation_status = Column(String(100), nullable=True)
    mismatch_severity = Column(String(100), nullable=True)
