
from sqlalchemy.orm import Session

from app.database.models import Order


def get_customer_order(
    db: Session,
    order_id: int,
    customer_id: int
) -> dict | None:

    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.customer_id == customer_id
        )
        .first()
    )

    if not order:
        return None

    items = []

    for item in order.items:
        items.append({
            "product_name": item.product.name,
            "quantity": item.quantity,
            "unit_price": float(item.unit_price)
        })

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": float(order.total_amount),
        "created_at": order.created_at.isoformat()
            if order.created_at else None,
        "items": items
    }
