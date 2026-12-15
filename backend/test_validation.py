
from backend.app.schemas.property import PropertyCreate
from pydantic import ValidationError

try:
    property_data = PropertyCreate(
        title="Test Apartment",
        location="Dubai Marina",
        property_type="Apartment",
        area_sqft=0,
        price_aed=-1000
    )

    print("ERROR: Invalid data was accepted!")

except ValidationError:
    print("VALIDATION SUCCESSFUL!")
    print("Invalid property data was rejected.")
