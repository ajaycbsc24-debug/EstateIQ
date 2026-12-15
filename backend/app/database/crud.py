from sqlalchemy.orm import Session
from backend.app.models.property import Property


# CREATE: Add a new property
def create_property(db: Session, property_data: dict):
    new_property = Property(**property_data)
    db.add(new_property)
    db.commit()
    db.refresh(new_property)
    return new_property


# READ: Get all properties
def get_properties(db: Session):
    return db.query(Property).all()


# READ: Get one property by ID
def get_property_by_id(db: Session, property_id: int):
    return db.query(Property).filter(
        Property.id == property_id
    ).first()


# UPDATE: Update an existing property
def update_property(db: Session, property_id: int, property_data: dict):
    property_record = get_property_by_id(db, property_id)

    if property_record is None:
        return None

    for key, value in property_data.items():
        if hasattr(property_record, key):
            setattr(property_record, key, value)

    db.commit()
    db.refresh(property_record)
    return property_record


# DELETE: Delete a property
def delete_property(db: Session, property_id: int):
    property_record = get_property_by_id(db, property_id)

    if property_record is None:
        return False

    db.delete(property_record)
    db.commit()
    return True