
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from app.database.connection import SessionLocal
from app.database.models import (
    Customer,
    Order,
    Product,
    Conversation,
    Category
)


CATEGORY_DATA = [
    {
        "slug": "refunds",
        "name": "Refunds",
        "icon": "refresh-ccw"
    },
    {
        "slug": "delivery_tracking",
        "name": "Delivery & Tracking",
        "icon": "truck"
    },
    {
        "slug": "payments",
        "name": "Payments",
        "icon": "credit-card"
    },
    {
        "slug": "products",
        "name": "Products",
        "icon": "shopping-bag"
    },
    {
        "slug": "general",
        "name": "General Queries",
        "icon": "message-circle"
    }
]


def ensure_default_categories(db: Session):

    for item in CATEGORY_DATA:

        category = db.query(Category).filter(
            Category.slug == item["slug"]
        ).first()

        if not category:
            db.add(Category(**item))

    db.flush()


def attach_categories(
    db: Session,
    conversation: Conversation,
    category_slugs: list[str]
):

    ensure_default_categories(db)

    for slug in set(category_slugs):

        category = db.query(Category).filter(
            Category.slug == slug
        ).first()

        if category and category not in conversation.categories:
            conversation.categories.append(category)


def get_or_create_conversation(
    db: Session,
    customer_id: int,
    context_type: str = "general",
    context_id: int | None = None,
    category_slug: str | None = None,
    title: str | None = None
):

    if context_type not in ["general", "order", "product"]:
        raise ValueError("Invalid conversation context type")

    if context_type in ["order", "product"] and context_id is None:
        raise ValueError("Context ID is required")

    conversation = None

    if context_type == "order":

        order = db.query(Order).filter(
            Order.id == context_id,
            Order.customer_id == customer_id
        ).first()

        if not order:
            raise ValueError("Order not found")

        conversation = db.query(Conversation).filter(
            Conversation.customer_id == customer_id,
            Conversation.order_id == context_id
        ).first()

    elif context_type == "product":

        product = db.query(Product).filter(
            Product.id == context_id
        ).first()

        if not product:
            raise ValueError("Product not found")

        conversation = db.query(Conversation).filter(
            Conversation.customer_id == customer_id,
            Conversation.product_id == context_id
        ).first()

    if conversation:
        if category_slug:
            attach_categories(db, conversation, [category_slug])

        return conversation, True

    conversation = Conversation(
        customer_id=customer_id,
        context_type=context_type,
        order_id=context_id if context_type == "order" else None,
        product_id=context_id if context_type == "product" else None,
        title=title or (
            f"Order #{context_id}"
            if context_type == "order"
            else f"Product #{context_id}"
            if context_type == "product"
            else "General Conversation"
        )
    )

    db.add(conversation)
    db.flush()

    if context_type == "product":
        attach_categories(db, conversation, ["products"])

    elif category_slug:
        attach_categories(db, conversation, [category_slug])

    else:
        attach_categories(db, conversation, ["general"])

    return conversation, False


def detect_conversation_categories(
    message: str,
    context_type: str
) -> list[str]:

    message = message.lower()

    categories = []

    refund_words = [
        "refund", "return", "exchange",
        "replacement", "damaged", "defective",
        "wrong product", "money back"
    ]

    delivery_words = [
        "delivery", "shipping", "track",
        "tracking", "dispatch", "shipment",
        "courier", "delayed"
    ]

    payment_words = [
        "payment", "billing", "invoice",
        "upi", "charged", "transaction",
        "payment failed"
    ]

    product_words = [
        "product", "price", "features",
        "warranty", "specification",
        "available", "stock", "cost"
    ]

    if any(word in message for word in refund_words):
        categories.append("refunds")

    if any(word in message for word in delivery_words):
        categories.append("delivery_tracking")

    if any(word in message for word in payment_words):
        categories.append("payments")

    if context_type == "product" or any(
        word in message for word in product_words
    ):
        categories.append("products")

    if not categories:
        categories.append("general")

    return list(set(categories))


def get_customer_conversation(
    db: Session,
    conversation_id,
    customer_id: int
):

    return db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.customer_id == customer_id
    ).first()


def get_customer_history(
    db: Session,
    customer_id: int,
    category_slug: str | None = None
):

    query = db.query(Conversation).filter(
        Conversation.customer_id == customer_id
    )

    if category_slug:

        query = query.join(
            Conversation.categories
        ).filter(
            Category.slug == category_slug
        )

    return query.order_by(
        Conversation.updated_at.desc()
    ).all()


def cleanup_expired_conversations() -> int:
    """
    Permanently delete conversations inactive for six months.
    PostgreSQL performs the six-month date calculation.
    """

    db = SessionLocal()

    try:

        expired = db.query(Conversation).filter(
            Conversation.updated_at <
            func.now() - text("INTERVAL '6 months'")
        ).all()

        count = len(expired)

        for conversation in expired:
            db.delete(conversation)

        db.commit()

        return count

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()
