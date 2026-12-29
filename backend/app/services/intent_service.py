
import re


CATEGORIES = [
    "electronics",
    "clothing",
    "footwear",
    "accessories",
    "home",
    "stationery"
]


def detect_intent(message: str) -> str:

    message = message.lower().strip()

    # Greeting
    greetings = [
        "hi", "hello", "hey",
        "good morning", "good afternoon",
        "good evening"
    ]

    if message in greetings or any(
        message.startswith(greeting + " ")
        for greeting in greetings
    ):
        return "greeting"

    # Order tracking
    order_keywords = [
        "track", "tracking",
        "where is my",
        "order status",
        "order id",
        "order number"
    ]

    if any(word in message for word in order_keywords):
        return "order_query"

    # Store policies
    policy_keywords = [
        "return", "refund", "exchange", "replace",
        "shipping", "delivery", "dispatch",
        "cancel", "cancellation",
        "warranty", "repair",
        "payment", "billing", "invoice",
        "privacy", "personal data",
        "customer support", "contact support",
        "personal information",
        "information protected",
        "data privacy",
        "protect my information",
        "damaged", "damage", "defective",
        "wrong product", "broken product",
        "faulty product", "missing item"
    ]

    if any(word in message for word in policy_keywords):
        return "policy_query"

    # Product search
    product_keywords = [
        "product", "products", "price", "cost",
        "available", "search", "show", "find",
        "looking for", "do you have", "in stock",
        "under", "below", "above", "over",
        "between", "electronics", "clothing",
        "footwear", "accessories", "home",
        "stationery"
    ]

    if any(word in message for word in product_keywords):
        return "product_query"

    return "general_query"


def extract_product_filters(message: str) -> dict:

    message = message.lower().strip()

    filters = {
        "query": None,
        "category": None,
        "min_price": None,
        "max_price": None,
        "in_stock": False
    }

    # Category extraction
    for category in CATEGORIES:
        if category in message:
            filters["category"] = category
            break

    # Price range
    range_match = re.search(
        r"between\s+₹?\s*(\d+(?:\.\d+)?)"
        r"\s+and\s+₹?\s*(\d+(?:\.\d+)?)",
        message
    )

    if range_match:
        filters["min_price"] = float(range_match.group(1))
        filters["max_price"] = float(range_match.group(2))

    else:
        max_match = re.search(
            r"(?:under|below|less than|upto|up to)"
            r"\s*₹?\s*(\d+(?:\.\d+)?)",
            message
        )

        min_match = re.search(
            r"(?:above|over|more than|greater than)"
            r"\s*₹?\s*(\d+(?:\.\d+)?)",
            message
        )

        if max_match:
            filters["max_price"] = float(max_match.group(1))

        if min_match:
            filters["min_price"] = float(min_match.group(1))

    # Stock availability
    stock_phrases = [
        "in stock", "available products",
        "available items", "only available"
    ]

    if any(phrase in message for phrase in stock_phrases):
        filters["in_stock"] = True

    # Remove price expressions
    query_text = re.sub(
        r"between\s+₹?\s*\d+(?:\.\d+)?"
        r"\s+and\s+₹?\s*\d+(?:\.\d+)?",
        " ",
        message
    )

    query_text = re.sub(
        r"(?:under|below|less than|upto|up to|above|over|"
        r"more than|greater than)\s*₹?\s*\d+(?:\.\d+)?",
        " ",
        query_text
    )

    query_text = re.sub(
        r"₹?\s*\d+(?:\.\d+)?",
        " ",
        query_text
    )

    # Remove category names
    for category in CATEGORIES:
        query_text = re.sub(
            rf"\b{re.escape(category)}\b",
            " ",
            query_text
        )

    # Remove common conversational words
    stop_words = [
        "show", "me", "find", "search", "for",
        "products", "product", "items", "item",
        "please", "the", "a", "an", "i",
        "want", "need", "looking", "do", "you",
        "have", "give", "list", "all", "of",
        "available", "in", "stock", "price",
        "cost", "between", "and"
    ]

    words = query_text.split()

    words = [
        word for word in words
        if word not in stop_words
    ]

    filters["query"] = " ".join(words) or None

    return filters


def extract_order_id(message: str) -> int | None:

    message = message.lower().strip()

    match = re.search(
        r"\border(?:\s+id)?\s*#?\s*(\d+)\b",
        message
    )

    if not match:
        match = re.search(r"#(\d+)\b", message)

    if match:
        return int(match.group(1))

    return None


def get_policy_types(message: str) -> list[str]:

    message = message.lower().strip()

    # Refund information exists only in returns document
    refund_keywords = [
        "refund", "money back",
        "refund process", "refund time"
    ]

    if any(word in message for word in refund_keywords):
        return ["returns"]

    return_keywords = [
        "return", "exchange",
        "replace", "return window",
        "return eligibility"
    ]

    if any(word in message for word in return_keywords):
        return ["returns"]

    damaged_keywords = [
        "damaged", "damage",
        "defective", "wrong product",
        "broken product", "faulty product",
        "missing item"
    ]

    if any(word in message for word in damaged_keywords):
        return ["damaged"]

    shipping_keywords = [
        "shipping", "delivery",
        "dispatch", "shipment",
        "delayed", "courier",
        "tracking number"
    ]

    if any(word in message for word in shipping_keywords):
        return ["shipping"]

    cancellation_keywords = [
        "cancel", "cancellation"
    ]

    if any(word in message for word in cancellation_keywords):
        return ["cancellation"]

    warranty_keywords = [
        "warranty", "repair",
        "manufacturer", "warranty claim"
    ]

    if any(word in message for word in warranty_keywords):
        return ["warranty"]

    payment_keywords = [
        "payment", "billing",
        "invoice", "upi", "charged",
        "transaction", "payment failed"
    ]

    if any(word in message for word in payment_keywords):
        return ["payment"]

    support_keywords = [
        "privacy", "personal data",
        "customer support", "contact support",
        "data protection", "password",
        "otp", "cvv",
        "personal information",
        "information protected",
        "data privacy",
        "protect my information"
    ]

    if any(word in message for word in support_keywords):
        return ["support"]

    return []
