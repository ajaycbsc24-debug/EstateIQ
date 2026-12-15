
from datetime import date
from pydantic import BaseModel, ConfigDict, Field


# Schema for creating a property
class PropertyCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    location: str = Field(..., min_length=2, max_length=150)
    property_type: str = Field(..., max_length=100)

    bedrooms: int | None = Field(default=None, ge=0)
    bathrooms: int | None = Field(default=None, ge=0)

    area_sqft: float = Field(..., gt=0)
    price_aed: float = Field(..., gt=0)
    price_per_sqft: float | None = Field(default=None, gt=0)

    listing_date: date | None = None


# Schema for returning property information
class PropertyResponse(PropertyCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


# Schema for updating a property
class PropertyUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    location: str | None = Field(default=None, min_length=2, max_length=150)
    property_type: str | None = Field(default=None, max_length=100)

    bedrooms: int | None = Field(default=None, ge=0)
    bathrooms: int | None = Field(default=None, ge=0)

    area_sqft: float | None = Field(default=None, gt=0)
    price_aed: float | None = Field(default=None, gt=0)
    price_per_sqft: float | None = Field(default=None, gt=0)

    listing_date: date | None = None
