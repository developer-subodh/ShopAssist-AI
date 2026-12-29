
from decimal import Decimal

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.models import Product


def search_products(
    db: Session,
    query: str | None = None,
    category: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool = False,
    limit: int = 10
) -> list[dict]:

    products_query = db.query(Product)

    # 1. Search by product name or description
    if query and query.strip():
        search_term = f"%{query.strip()}%"

        products_query = products_query.filter(
            or_(
                Product.name.ilike(search_term),
                Product.description.ilike(search_term)
            )
        )

    # 2. Filter by category
    if category and category.strip():
        products_query = products_query.filter(
            Product.category.ilike(f"%{category.strip()}%")
        )

    # 3. Minimum price filter
    if min_price is not None:
        products_query = products_query.filter(
            Product.price >= min_price
        )

    # 4. Maximum price filter
    if max_price is not None:
        products_query = products_query.filter(
            Product.price <= max_price
        )

    # 5. In-stock filter
    if in_stock:
        products_query = products_query.filter(
            Product.stock_quantity > 0
        )

    products = (
        products_query
        .order_by(Product.id)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "price": float(product.price),
            "stock_quantity": product.stock_quantity,
            "description": product.description
        }
        for product in products
    ]
