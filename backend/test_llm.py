
from app.services.llm_service import generate_llm_response


system_prompt = """
You are ShopAssist AI, an e-commerce customer support assistant.
Give clear, polite and concise answers.
"""


user_prompt = "Introduce yourself in 2-3 sentences."


try:
    response = generate_llm_response(
        system_prompt=system_prompt,
        user_prompt=user_prompt
    )

    print("\nGroq API Connection Successful!")
    print("\nLLM Response:")
    print(response)

except Exception as e:
    print("\nGroq API Test Failed:")
    print(type(e).__name__, str(e))
