
from app.database.connection import engine, Base

from app.database.models import (
    Customer,
    Product,
    Order,
    OrderItem,
    Conversation,
    Message,
    Category
)

from app.services.conversation_service import (
    ensure_default_categories
)

from app.database.connection import SessionLocal

# Create database tables
Base.metadata.create_all(bind=engine)

# Insert default conversation categories
db = SessionLocal()

try:

    ensure_default_categories(db)

    db.commit()

finally:

    db.close()

print("All database tables created successfully!")
print("Conversation History tables initialized.")
print("Default categories inserted.")