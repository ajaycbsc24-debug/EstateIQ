
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.database import crud
from backend.app.schemas.property import (
    PropertyCreate,
    PropertyResponse,
    PropertyUpdate
)

# Create the properties router
router = APIRouter(
    prefix="/properties",
    tags=["Properties"]
)


# CREATE: Add a new property
@router.post(
    "/",
    response_model=PropertyResponse,
    status_code=status.HTTP_201_CREATED
)
def create_property(
    property_data: PropertyCreate,
    db: Session = Depends(get_db)
):
    return crud.create_property(
        db,
        property_data.model_dump()
    )


# READ: Get all properties
@router.get("/", response_model=list[PropertyResponse])
def get_all_properties(db: Session = Depends(get_db)):
    return crud.get_properties(db)


# READ: Get one property by ID
@router.get("/{property_id}", response_model=PropertyResponse)
def get_property(
    property_id: int,
    db: Session = Depends(get_db)
):
    property_record = crud.get_property_by_id(db, property_id)

    if property_record is None:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    return property_record


# UPDATE: Update a property
@router.put("/{property_id}", response_model=PropertyResponse)
def update_property(
    property_id: int,
    property_data: PropertyUpdate,
    db: Session = Depends(get_db)
):
    updated_data = property_data.model_dump(exclude_unset=True)

    property_record = crud.update_property(
        db,
        property_id,
        updated_data
    )

    if property_record is None:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    return property_record


# DELETE: Delete a property
@router.delete("/{property_id}")
def delete_property(
    property_id: int,
    db: Session = Depends(get_db)
):
    deleted = crud.delete_property(db, property_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Property not found"
        )

    return {
        "message": "Property deleted successfully"
    }
