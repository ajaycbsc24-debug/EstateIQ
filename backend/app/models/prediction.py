
from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class PropertyPrediction(Base):
    __tablename__ = "property_predictions"

    # Unique prediction record ID
    id = Column(Integer, primary_key=True, index=True)

    # Numerical input features
    bedrooms = Column(Integer, nullable=True)
    built_up_area_sqm = Column(Float, nullable=True)
    balcony_area_sqm = Column(Float, nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    transaction_year = Column(Integer, nullable=False)
    transaction_month = Column(Integer, nullable=False)

    # Categorical input features
    property_type = Column(String(100), nullable=False)
    property_category = Column(String(100), nullable=False)
    completion_status = Column(String(100), nullable=False)
    sale_market = Column(String(100), nullable=False)
    district_name_en = Column(String(150), nullable=False)

    # Prediction result
    predicted_price_aed = Column(Float, nullable=False)

    # Model information
    model_status = Column(String(50), default="Experimental")

    # Automatically records when the prediction was created
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
