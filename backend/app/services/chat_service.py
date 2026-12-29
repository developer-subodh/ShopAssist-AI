
from decimal import Decimal
from sqlalchemy.orm import Session

from app.services.intent_service import (
    detect_intent,
    extract_product_filters,
    extract_order_id,
    get_policy_types
)

from app.services.product_service import search_products
from app.services.order_service import get_customer_order

from app.services.response_service import (
    generate_response,
    generate_product_response,
    generate_order_response,
    generate_policy_response,
    generate_general_llm_response
)

from app.services.vector_store import (
    create_vector_store,
    search_knowledge_base
)

from app.services.guardrail_service import (
    validate_user_message,
    is_supported_domain_query
)


_vector_index = None
_policy_chunks = None


def get_policy_vector_store():

    global _vector_index, _policy_chunks

    if _vector_index is None:
        _vector_index, _policy_chunks = create_vector_store()

    return _vector_index, _policy_chunks


def process_message(
    message: str,
    db: Session,
    customer_id: int,
    conversation_history: list[dict] | None = None
) -> str:

    conversation_history = conversation_history or []

    # Step 1: Validate input
    is_valid, error_message = validate_user_message(message)

    if not is_valid:
        return error_message

    # Step 2: Detect intent
    intent = detect_intent(message)

    # Domain restriction
    if intent != "greeting" and not is_supported_domain_query(message):

        return (
            "I'm ShopAssist AI, an e-commerce customer "
            "support assistant. I can help with products, "
            "orders, delivery, returns, refunds and "
            "store policies. I cannot help with unrelated topics."
        )

    # Step 3: Greeting
    if intent == "greeting":
        return generate_response(intent)

    # Step 4: Product queries
    if intent == "product_query":

        filters = extract_product_filters(message)

        products = search_products(
            db=db,
            query=filters["query"],
            category=filters["category"],
            min_price=(
                Decimal(str(filters["min_price"]))
                if filters["min_price"] is not None
                else None
            ),
            max_price=(
                Decimal(str(filters["max_price"]))
                if filters["max_price"] is not None
                else None
            ),
            in_stock=filters["in_stock"]
        )

        return generate_product_response(products)

    # Step 5: Order queries
    if intent == "order_query":

        order_id = extract_order_id(message)

        if order_id is None:

            return (
                "Sure! I can help you track your order. "
                "Please provide your order ID."
            )

        order = get_customer_order(
            db=db,
            order_id=order_id,
            customer_id=customer_id
        )

        return generate_order_response(order)

    # Step 6: Policy questions
    if intent == "policy_query":

        index, chunks = get_policy_vector_store()

        allowed_policy_types = get_policy_types(message)

        results = search_knowledge_base(
            question=message,
            index=index,
            chunks=chunks,
            allowed_policy_types=allowed_policy_types,
            top_k=2
        )

        return generate_policy_response(
            results=results,
            user_message=message,
            conversation_history=conversation_history
        )

    # Step 7: General questions
    if intent == "general_query":

        return generate_general_llm_response(
            message=message,
            conversation_history=conversation_history
        )

    # Step 8: Fallback
    return generate_response(intent)
