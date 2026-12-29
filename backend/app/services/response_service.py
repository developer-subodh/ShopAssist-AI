
from app.services.llm_service import generate_llm_response


SYSTEM_PROMPT = """
You are ShopAssist AI, an e-commerce customer support assistant.

Your responsibilities:
- Help customers with products and product information.
- Help customers with orders and delivery.
- Answer refund, return and payment-related questions.
- Answer questions using available information only.
- Never invent product, order, payment or policy details.
- Communicate clearly, politely and professionally.
"""


def generate_response(intent):

    responses = {
        "greeting": (
            "Hello! Welcome to ShopAssist AI. "
            "How can I help you today? I can assist you with "
            "products, orders, delivery, refunds and store policies."
        )
    }

    return responses.get(
        intent,
        "I'm sorry, I couldn't understand your request. "
        "Could you please explain it differently?"
    )


def generate_product_response(products):

    if not products:
        return "Sorry, mujhe aapki requirements se related koi product nahi mila."

    product_details = []

    for product in products:

        product_details.append(
            f"""
            Product ID: {product.id}
            Name: {product.name}
            Price: ₹{product.price}
            Description: {product.description}
            Stock: {product.stock}
            """
        )

    user_prompt = f"""
    Customer is looking for products.

    Available products:
    {"".join(product_details)}

    Present the relevant products to the customer.

    Only use the information provided above.
    Do not invent product details.
    """

    return generate_llm_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt
    )


def generate_order_response(order):

    if not order:
        return (
            "Sorry, I couldn't find this order in your account. "
            "Please check your order ID."
        )

    user_prompt = f"""
    Customer wants information about their order.

    Order details:

    Order ID: {order.id}
    Status: {order.status}
    Total Amount: ₹{order.total_amount}

    Explain the current order status clearly.

    Do not invent delivery dates or tracking information.
    """

    return generate_llm_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt
    )


def generate_policy_response(
    results,
    user_message,
    conversation_history=None
):

    if not results:
        return (
            "Sorry, mujhe is topic se related policy information nahi mili. "
            "Please customer support se contact karein."
        )

    context = "\n\n".join(
        result.page_content for result in results
    )

    user_prompt = f"""
    Policy context:

    {context}

    Customer question:

    {user_message}

    Instructions:
    - Answer using the provided policy context.
    - Do not invent policy details.
    - If the answer is unavailable in the context, clearly mention it.
    - Give a helpful and concise response.
    """

    return generate_llm_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        conversation_history=conversation_history
    )


def generate_general_llm_response(
    message,
    conversation_history=None
):

    return generate_llm_response(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=message,
        conversation_history=conversation_history
    )
