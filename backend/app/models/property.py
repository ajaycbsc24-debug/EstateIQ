from sqlalchemy import Column, Integer, String, Float, Date

from backend.app.database.connection import Base


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    location = Column(String(150), nullable=False)
    property_type = Column(String(100), nullable=False)

    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Integer, nullable=True)

    area_sqft = Column(Float, nullable=False)
    price_aed = Column(Float, nullable=False)
    price_per_sqft = Column(Float, nullable=True)

    listing_date = Column(Date, nullable=True)