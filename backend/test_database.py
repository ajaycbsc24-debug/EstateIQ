
from backend.app.database.connection import SessionLocal
from backend.app.database import crud

# Open a database session
db = SessionLocal()

try:
    # 1. CREATE
    print("\n1. CREATE PROPERTY")

    property_data = {
        "title": "EstateIQ Test Apartment",
        "location": "Dubai Marina",
        "property_type": "Apartment",
        "bedrooms": 2,
        "bathrooms": 2,
        "area_sqft": 1200.0,
        "price_aed": 1800000.0,
        "price_per_sqft": 1500.0
    }

    new_property = crud.create_property(db, property_data)
    property_id = new_property.id

    print("Created property ID:", property_id)
    print("Title:", new_property.title)

    # 2. READ
    print("\n2. READ PROPERTY")

    property_record = crud.get_property_by_id(db, property_id)

    print("Found:", property_record.title)
    print("Location:", property_record.location)

    # 3. UPDATE
    print("\n3. UPDATE PROPERTY")

    updated_property = crud.update_property(
        db,
        property_id,
        {"price_aed": 1900000.0}
    )

    print("Updated price:", updated_property.price_aed)

    # 4. DELETE
    print("\n4. DELETE PROPERTY")

    deleted = crud.delete_property(db, property_id)

    print("Property deleted:", deleted)

    print("\nCRUD TEST COMPLETED SUCCESSFULLY!")

except Exception as error:
    db.rollback()
    print("An error occurred:", error)

finally:
    db.close()
