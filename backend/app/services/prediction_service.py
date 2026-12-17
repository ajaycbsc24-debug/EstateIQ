
from pathlib import Path

import joblib
import pandas as pd

# Locate the project root independently of the terminal's working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "reliable_validation"
    / "best_reliable_pipeline.pkl"
)

# Keep the features in exactly the same order used during model training.
FEATURE_COLUMNS = [
    "bedrooms",
    "built_up_area_sqm",
    "balcony_area_sqm",
    "latitude",
    "longitude",
    "transaction_year",
    "transaction_month",
    "property_type",
    "property_category",
    "completion_status",
    "sale_market",
    "district_name_en",
]


def load_model():
    """Load the trained ML pipeline."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found at: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


# Load the model once when the service is imported.
model = load_model()


def predict_property_price(property_data):
    """Predict a property's estimated price in AED."""

    input_data = property_data.model_dump()

    # Arrange input values in the original training feature order.
    input_df = pd.DataFrame(
        [input_data],
        columns=FEATURE_COLUMNS
    )

    prediction = model.predict(input_df)

    return float(prediction[0])
