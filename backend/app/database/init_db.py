
from backend.app.database.connection import Base, engine

# Import all models so SQLAlchemy registers their tables
from backend.app.models import (
    Property,
    PropertyTransaction,
    PropertyPrediction
)


def init_db():
    Base.metadata.create_all(bind=engine)

    print("EstateIQ database initialized successfully!")
    print("Properties table registered successfully!")
    print("Property transactions table registered successfully!")


if __name__ == "__main__":
    init_db()
