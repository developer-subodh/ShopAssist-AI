import requests

BASE_URL = "http://127.0.0.1:8000"


def get_headers(token):
    return {
        "Authorization": f"Bearer {token}"
    }


def get_error(response):
    try:
        data = response.json()
        detail = data.get("detail", "Request failed")

        if isinstance(detail, list):
            return "; ".join(
                str(item.get("msg", item)) for item in detail
            )

        return str(detail)

    except (ValueError, AttributeError):
        return "Unexpected backend response"


# ---------------- AUTHENTICATION ----------------

def login_user(email, password):
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- CREATE NEW CHAT ----------------

def create_new_chat(token):
    try:
        response = requests.post(
            f"{BASE_URL}/chat/new",
            headers=get_headers(token),
            json={},
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- SEND MESSAGE ----------------

def send_chat_message(token, conversation_id, message):
    try:
        response = requests.post(
            f"{BASE_URL}/chat/message",
            headers=get_headers(token),
            json={
                "conversation_id": conversation_id,
                "message": message
            },
            timeout=120
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.Timeout:
        return {
            "error": "Chatbot response timed out. Please try again."
        }

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- GET CATEGORIES ----------------

def get_categories(token):
    try:
        response = requests.get(
            f"{BASE_URL}/chat/categories",
            headers=get_headers(token),
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- GET CONVERSATION HISTORY ----------------

def get_chat_history(token, category=None):
    try:
        params = {}

        if category:
            params["category"] = category

        response = requests.get(
            f"{BASE_URL}/chat/history",
            headers=get_headers(token),
            params=params,
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- GET COMPLETE CONVERSATION ----------------

def get_conversation(token, conversation_id):
    try:
        response = requests.get(
            f"{BASE_URL}/chat/conversation/{conversation_id}",
            headers=get_headers(token),
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}


# ---------------- DELETE CONVERSATION ----------------

def delete_conversation(token, conversation_id):
    try:
        response = requests.delete(
            f"{BASE_URL}/chat/conversation/{conversation_id}",
            headers=get_headers(token),
            timeout=30
        )

        if response.status_code == 200:
            return response.json()

        return {"error": get_error(response)}

    except requests.exceptions.RequestException as error:
        return {"error": f"Backend connection failed: {error}"}