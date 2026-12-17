
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.models.prediction import PropertyPrediction

from backend.app.schemas.prediction import (
    PropertyPredictionRequest,
    PropertyPredictionResponse,
    PredictionHistoryResponse
)

from backend.app.services.prediction_service import (
    predict_property_price
)

router = APIRouter(
    prefix="/predictions",
    tags=["Price Predictions"]
)


# CREATE A NEW PROPERTY PRICE PREDICTION
@router.post(
    "/predict",
    response_model=PropertyPredictionResponse
)
def create_prediction(
    property_data: PropertyPredictionRequest,
    db: Session = Depends(get_db)
):
    """
    Predict a Dubai property's price and save the prediction history.
    """

    try:
        # Step 1: Generate the ML prediction.
        predicted_price = predict_property_price(property_data)

        # Step 2: Prepare the prediction history record.
        prediction_record = PropertyPrediction(
            **property_data.model_dump(),
            predicted_price_aed=predicted_price,
            model_status="Experimental"
        )

        # Step 3: Save the record in SQLite.
        db.add(prediction_record)
        db.commit()

        return PropertyPredictionResponse(
            predicted_price_aed=round(predicted_price, 2),
            currency="AED",
            model_status="Experimental",
            message=(
                "Experimental estimate generated successfully. "
                "This is not a guaranteed market valuation."
            )
        )

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Price prediction failed: {str(error)}"
        )


# RETRIEVE PREDICTION HISTORY
@router.get(
    "/history",
    response_model=list[PredictionHistoryResponse]
)
def get_prediction_history(
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    """
    Retrieve previously saved property price predictions.
    """

    predictions = (
        db.query(PropertyPrediction)
        .order_by(PropertyPrediction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return predictions
