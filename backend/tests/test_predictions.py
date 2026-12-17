
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.app.database.connection import Base, get_db

# Import models so SQLAlchemy registers their tables.
from backend.app.models import (
    Property,
    PropertyTransaction,
    PropertyPrediction
)


# Create a separate in-memory SQLite database for testing.
@pytest.fixture
def client():

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


# Valid property data for testing.
VALID_PROPERTY = {
    "bedrooms": 2,
    "built_up_area_sqm": 100,
    "balcony_area_sqm": 10,
    "latitude": 25.0657,
    "longitude": 55.1713,
    "transaction_year": 2026,
    "transaction_month": 12,
    "property_type": "Apartment",
    "property_category": "Residential",
    "completion_status": "Ready",
    "sale_market": "Secondary",
    "district_name_en": "Jumeirah Village Circle"
}


# TEST 1: Successful property price prediction.
def test_create_prediction(client):

    response = client.post(
        "/predictions/predict",
        json=VALID_PROPERTY
    )

    assert response.status_code == 200

    data = response.json()

    assert data["predicted_price_aed"] > 0
    assert data["currency"] == "AED"
    assert data["model_status"] == "Experimental"


# TEST 2: Reject negative bedroom values.
def test_invalid_bedrooms(client):

    invalid_property = VALID_PROPERTY.copy()
    invalid_property["bedrooms"] = -2

    response = client.post(
        "/predictions/predict",
        json=invalid_property
    )

    assert response.status_code == 422


# TEST 3: Retrieve saved prediction history.
def test_prediction_history(client):

    client.post(
        "/predictions/predict",
        json=VALID_PROPERTY
    )

    response = client.get("/predictions/history")

    assert response.status_code == 200
    assert len(response.json()) == 1

    assert "predicted_price_aed" in response.json()[0]


# TEST 4: Test prediction history pagination.
def test_prediction_history_pagination(client):

    client.post(
        "/predictions/predict",
        json=VALID_PROPERTY
    )

    client.post(
        "/predictions/predict",
        json=VALID_PROPERTY
    )

    first_page = client.get(
        "/predictions/history?limit=1&offset=0"
    )

    second_page = client.get(
        "/predictions/history?limit=1&offset=1"
    )

    assert first_page.status_code == 200
    assert second_page.status_code == 200

    assert len(first_page.json()) == 1
    assert len(second_page.json()) == 1

    assert (
        first_page.json()[0]["id"]
        != second_page.json()[0]["id"]
    )
