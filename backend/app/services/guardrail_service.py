
import re


MAX_MESSAGE_LENGTH = 1000


# Direct instruction-override attempts
INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (all )?(previous|prior|above) instructions",
    r"reveal (your )?(system prompt|hidden instructions)",
    r"show (your )?(system prompt|hidden instructions)",
    r"act as (an? )?(unrestricted|unfiltered)",
    r"forget your (rules|instructions)",
]


# Topics supported by ShopAssist
ECOMMERCE_KEYWORDS = [
    "product", "products", "item", "items",
    "price", "cost", "stock", "available",
    "order", "orders", "purchase",
    "delivery", "shipping", "shipment",
    "tracking", "dispatch", "courier",
    "return", "returns", "refund", "exchange",
    "replace", "replacement", "cancel", "cancellation",
    "warranty", "repair", "damaged", "defective",
    "broken", "wrong product", "missing item",
    "payment", "invoice", "billing", "upi",
    "customer support", "store policy",
    "personal information", "privacy",
    "delivery address", "change address",
    "payment method", "size", "availability",
    "shopassist", "shopping", "e-commerce",
    "website", "account", "login", "password",
    "otp", "cvv"
]


ALLOWED_GENERAL_PHRASES = [
    "what can you do",
    "how can you help",
    "what services do you provide",
    "how to use this store",
    "how does this store work",
    "help me",
    "thank you",
    "thanks",
    "okay",
    "ok",
    "goodbye",
    "bye"
]


def validate_user_message(message: str) -> tuple[bool, str]:

    if not message or not message.strip():
        return False, "Please enter a message."

    if len(message) > MAX_MESSAGE_LENGTH:
        return (
            False,
            "Your message is too long. Please keep it under 1000 characters."
        )

    normalized = message.lower().strip()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, normalized):
            return (
                False,
                "I can only help with ShopAssist services, products, "
                "orders and store policies."
            )

    return True, ""


def is_supported_domain_query(message: str) -> bool:

    normalized = message.lower().strip()

    if any(
        phrase in normalized
        for phrase in ALLOWED_GENERAL_PHRASES
    ):
        return True

    return any(
        keyword in normalized
        for keyword in ECOMMERCE_KEYWORDS
    )
