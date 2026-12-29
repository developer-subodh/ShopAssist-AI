
from decimal import Decimal

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.database.models import Customer, Product, Order, OrderItem
from app.security import hash_password


def seed_data():
    db: Session = SessionLocal()

    try:
        # Prevent duplicate insertion if script is run again
        existing = db.query(Customer).filter(
            Customer.email == "customer01@shopassist.demo"
        ).first()

        if existing:
            print("Demo data already exists. Skipping insertion.")
            return

        # 1. Create 15 products
        product_data = [
            ("Wireless Mouse", "Ergonomic wireless mouse", "Electronics", "599.00", 50),
            ("Mechanical Keyboard", "RGB mechanical keyboard", "Electronics", "2499.00", 25),
            ("USB-C Hub", "7-in-1 USB-C connectivity hub", "Electronics", "1799.00", 30),
            ("Bluetooth Headphones", "Wireless over-ear headphones", "Electronics", "1999.00", 40),
            ("Smart Watch", "Fitness tracking smart watch", "Electronics", "2999.00", 20),
            ("Cotton T-Shirt", "Comfortable cotton casual t-shirt", "Clothing", "499.00", 100),
            ("Denim Jeans", "Regular fit denim jeans", "Clothing", "1299.00", 60),
            ("Running Shoes", "Lightweight running shoes", "Footwear", "1899.00", 35),
            ("Casual Sneakers", "Everyday casual sneakers", "Footwear", "1599.00", 30),
            ("Travel Backpack", "Water-resistant 30L backpack", "Accessories", "1499.00", 45),
            ("Water Bottle", "Stainless steel water bottle", "Accessories", "399.00", 80),
            ("Desk Lamp", "LED adjustable desk lamp", "Home", "899.00", 25),
            ("Coffee Mug", "Ceramic coffee mug", "Home", "249.00", 100),
            ("Notebook Set", "Pack of 3 ruled notebooks", "Stationery", "199.00", 150),
            ("Wireless Speaker", "Portable Bluetooth speaker", "Electronics", "2199.00", 20),
        ]

        products = [
            Product(
                name=name,
                description=description,
                category=category,
                price=Decimal(price),
                stock_quantity=stock,
            )
            for name, description, category, price, stock in product_data
        ]

        db.add_all(products)
        db.flush()

        # 2. Create 10 demo customers
        customer_data = [
            ("Aarav Sharma", "customer01@shopassist.demo", "9000000001"),
            ("Priya Verma", "customer02@shopassist.demo", "9000000002"),
            ("Rahul Patel", "customer03@shopassist.demo", "9000000003"),
            ("Sneha Gupta", "customer04@shopassist.demo", "9000000004"),
            ("Arjun Singh", "customer05@shopassist.demo", "9000000005"),
            ("Neha Joshi", "customer06@shopassist.demo", "9000000006"),
            ("Rohan Mehta", "customer07@shopassist.demo", "9000000007"),
            ("Ananya Jain", "customer08@shopassist.demo", "9000000008"),
            ("Vikram Yadav", "customer09@shopassist.demo", "9000000009"),
            ("Kavya Shah", "customer10@shopassist.demo", "9000000010"),
        ]

        demo_password_hash = hash_password("Demo@12345")

        customers = [
            Customer(
                name=name,
                email=email,
                phone=phone,
                password_hash=demo_password_hash,
            )
            for name, email, phone in customer_data
        ]

        db.add_all(customers)
        db.flush()

        # 3. Create 10 sample orders
        order_statuses = [
            "delivered",
            "shipped",
            "processing",
            "pending",
            "delivered",
            "cancelled",
            "cancelled",
            "cancelled",
            "cancelled",
            "cancelled",
        ]

        orders = []

        for i, customer in enumerate(customers):
            order = Order(
                customer_id=customer.id,
                total_amount=Decimal("0.00"),
                status=order_statuses[i],
            )
            orders.append(order)

        db.add_all(orders)
        db.flush()

        # 4. Create exactly 5 order items
        item_data = [
            (0, 0, 2),  # Order 1: 2 Wireless Mouse
            (1, 1, 1),  # Order 2: 1 Mechanical Keyboard
            (2, 3, 1),  # Order 3: 1 Bluetooth Headphones
            (3, 5, 2),  # Order 4: 2 Cotton T-Shirts
            (4, 7, 1),  # Order 5: 1 Running Shoes
        ]

        order_items = []

        for order_index, product_index, quantity in item_data:
            product = products[product_index]

            item = OrderItem(
                order_id=orders[order_index].id,
                product_id=product.id,
                quantity=quantity,
                unit_price=product.price,
            )

            orders[order_index].total_amount = (
                orders[order_index].total_amount
                + product.price * quantity
            )

            order_items.append(item)

        db.add_all(order_items)

        # Save everything
        db.commit()

        print("Demo e-commerce data created successfully!")
        print("15 Products")
        print("10 Customers")
        print("10 Orders")
        print("5 Order Items")

        print("\nDemo customer login:")
        print("Email: customer01@shopassist.demo")
        print("Password: Demo@12345")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
