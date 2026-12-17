
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class PropertyPredictionRequest(BaseModel):
    """
    Input data required by the EstateIQ price prediction model.
    """

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    # Numerical features
    bedrooms: int | None = Field(
        default=None,
        ge=0,
        le=20,
        description="Number of bedrooms"
    )

    built_up_area_sqm: float | None = Field(
        default=None,
        gt=0,
        le=100000,
        description="Built-up area in square metres"
    )

    balcony_area_sqm: float = Field(
        ge=0,
        le=10000,
        description="Balcony area in square metres"
    )

    latitude: float = Field(
        ge=24.0,
        le=26.0,
        description="Property latitude"
    )

    longitude: float = Field(
        ge=54.0,
        le=56.0,
        description="Property longitude"
    )

    transaction_year: int = Field(
        ge=2021,
        le=2030,
        description="Transaction year"
    )

    transaction_month: int = Field(
        ge=1,
        le=12,
        description="Transaction month"
    )

    # Categorical features
    property_type: str = Field(
        min_length=2,
        max_length=100
    )

    property_category: str = Field(
        min_length=2,
        max_length=100
    )

    completion_status: str = Field(
        min_length=2,
        max_length=100
    )

    sale_market: str = Field(
        min_length=2,
        max_length=100
    )

    district_name_en: str = Field(
        min_length=2,
        max_length=150
    )


class PropertyPredictionResponse(BaseModel):
    """
    Output returned by the EstateIQ prediction API.
    """

    predicted_price_aed: float
    currency: str = "AED"
    model_status: str = "Experimental"
    message: str


class PredictionHistoryResponse(BaseModel):
    """
    Represents one saved prediction history record.
    """

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int

    bedrooms: int | None
    built_up_area_sqm: float | None
    balcony_area_sqm: float

    latitude: float
    longitude: float

    transaction_year: int
    transaction_month: int

    property_type: str
    property_category: str
    completion_status: str
    sale_market: str
    district_name_en: str

    predicted_price_aed: float
    model_status: str
    created_at: datetime
