from backend.app.database.connection import Base, engine

# Import models so SQLAlchemy can register them
from backend.app.models.property import Property


def init_db():
    Base.metadata.create_all(bind=engine)
    print("EstateIQ database initialized successfully!")
    print("Properties table created successfully!")


if __name__ == "__main__":
    init_db()