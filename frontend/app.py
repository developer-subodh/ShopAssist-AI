import streamlit as st

from api import (
    login_user,
    create_new_chat,
    send_chat_message,
    get_categories,
    get_chat_history,
    get_conversation,
    delete_conversation
)


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="ShopAssist AI",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: #F8F7FF !important;
    color: #24213D !important;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #EAE6F8;
}

[data-testid="stSidebar"] * {
    color: #302B4D;
}

.brand {
    font-size: 26px;
    font-weight: 800;
    color: #7655E8 !important;
    padding: 10px 0 25px;
}

.brand span {
    color: #292541 !important;
}

[data-testid="stSidebar"] .stButton button {
    background: #F7F5FF !important;
    color: #5542A0 !important;
    border: 1px solid #EAE4FF !important;
    border-radius: 11px !important;
    font-weight: 600;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #EEE9FF !important;
    border-color: #9278EE !important;
}

[data-testid="stSidebar"] button[kind="primary"] {
    background: linear-gradient(100deg, #7655E8, #9169EF) !important;
    color: white !important;
    border: none !important;
}

.hero {
    text-align: center;
    padding: 55px 20px 35px;
}

.hero-icon {
    font-size: 58px;
    margin-bottom: 15px;
}

.hero h1 {
    font-size: 38px;
    font-weight: 800;
    color: #292541 !important;
}

.hero p {
    color: #77728F !important;
    font-size: 16px;
}

.feature-card {
    background: #FFFFFF !important;
    border: 1px solid #E8E2FA;
    border-radius: 17px;
    padding: 25px;
    min-height: 140px;
    box-shadow: 0 5px 20px rgba(75, 50, 140, 0.06);
    transition: all 0.2s ease;
}

.feature-card:hover {
    border-color: #9678ED;
    box-shadow: 0 8px 25px rgba(100, 70, 215, 0.13);
    transform: translateY(-3px);
}

.feature-icon {
    font-size: 29px;
}

.feature-title {
    color: #302A4A !important;
    font-size: 17px;
    font-weight: 700;
}

.feature-desc {
    color: #77728F !important;
    font-size: 13px;
    margin-top: 7px;
}

.stButton button {
    border-radius: 11px !important;
    font-weight: 600 !important;
}

[data-testid="stChatInput"] {
    background: #F0EBFF !important;
    border: 2px solid #B9A5F5 !important;
    border-radius: 18px !important;
    box-shadow: 0 5px 18px rgba(118, 85, 232, 0.10);
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #292541 !important;
    caret-color: #7655E8 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #8276A9 !important;
}

[data-testid="stChatInput"] button {
    background: #7655E8 !important;
    color: white !important;
    border-radius: 10px !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #7655E8 !important;
    box-shadow: 0 0 0 3px rgba(118, 85, 232, 0.12);
}

[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #EAE6F5;
    border-radius: 16px;
    padding: 14px;
    margin-bottom: 14px;
}

#MainMenu, footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

defaults = {
    "access_token": None,
    "conversation_id": None,
    "messages": [],
    "selected_category": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ---------------- AUTHENTICATION ----------------

if not st.session_state.access_token:

    st.markdown("""
    <div class="hero">
        <div class="hero-icon">🛍️</div>
        <h1>Welcome to ShopAssist AI</h1>
        <p>Your intelligent shopping assistant is just one login away.</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.3, 1])

    with center:

        st.markdown("### 🔐 Sign In")

        with st.form("login_form"):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            submitted = st.form_submit_button(
                "Login →",
                type="primary",
                use_container_width=True
            )

            if submitted:

                if not email or not password:
                    st.warning("Please enter email and password.")

                else:

                    with st.spinner("Signing you in..."):
                        result = login_user(email, password)

                    if "access_token" in result:

                        st.session_state.access_token = result["access_token"]

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error(result.get("error", "Login failed"))

        st.markdown(
            "<p style='text-align:center;color:#888;'>"
            "Secure authentication powered by JWT"
            "</p>",
            unsafe_allow_html=True
        )

    st.stop()


# ---------------- FETCH CATEGORIES AND HISTORY ----------------

token = st.session_state.access_token
selected_category = st.session_state.selected_category

categories_data = get_categories(token)

history_data = get_chat_history(
    token,
    category=selected_category
)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown(
        '<div class="brand">🛍️ ShopAssist<span> AI</span></div>',
        unsafe_allow_html=True
    )

    # New Chat

    if st.button(
        "＋  New Chat",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Creating new conversation..."):

            result = create_new_chat(token)

        if "conversation_id" in result:

            st.session_state.conversation_id = result["conversation_id"]
            st.session_state.messages = []
            st.session_state.selected_category = None

            st.rerun()

        else:
            st.error(result.get("error", "Could not create chat"))

    st.markdown("---")

    # Categories

    st.markdown("### 📂 Categories")

    if isinstance(categories_data, list):

        if st.button(
            "📋 All Conversations",
            key="category_all",
            use_container_width=True
        ):

            st.session_state.selected_category = None
            st.rerun()

        for category in categories_data:

            slug = category["slug"]
            name = category["name"]
            icon = category.get("icon", "📁")
            count = category.get("conversation_count", 0)

            label = f"{icon} {name} ({count})"

            if st.button(
                label,
                key=f"category_{slug}",
                use_container_width=True
            ):

                st.session_state.selected_category = slug
                st.rerun()

    else:
        st.error(
            categories_data.get(
                "error",
                "Could not load categories"
            )
        )

    st.markdown("---")

    # Conversation History

    st.markdown("### 💬 Conversations")

    if isinstance(history_data, list):

        if not history_data:

            st.caption("No conversations found.")

        for conversation in history_data:

            conversation_id = str(conversation["conversation_id"])

            title = (
                conversation.get("title")
                or conversation.get("last_message")
                or "New Conversation"
            )

            title = str(title).replace("\n", " ").strip()

            if len(title) > 32:
                title = title[:32] + "..."

            col1, col2 = st.columns([5, 1])

            with col1:

                if st.button(
                    f"💬 {title}",
                    key=f"open_{conversation_id}",
                    use_container_width=True
                ):

                    with st.spinner("Loading conversation..."):

                        detail = get_conversation(
                            token,
                            conversation_id
                        )

                    if "messages" in detail:

                        st.session_state.conversation_id = conversation_id

                        st.session_state.messages = [
                            {
                                "role": message["role"],
                                "content": message["content"]
                            }
                            for message in detail["messages"]
                        ]

                        st.rerun()

                    else:
                        st.error(
                            detail.get(
                                "error",
                                "Could not load conversation"
                            )
                        )

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_{conversation_id}",
                    help="Delete conversation"
                ):

                    result = delete_conversation(
                        token,
                        conversation_id
                    )

                    if "error" not in result:

                        if st.session_state.conversation_id == conversation_id:

                            st.session_state.conversation_id = None
                            st.session_state.messages = []

                        st.rerun()

                    else:
                        st.error(result["error"])

    else:

        st.error(
            history_data.get(
                "error",
                "Could not load conversation history"
            )
        )

    st.markdown("---")

    st.markdown("### ⚙️ Settings")
    st.caption("ShopAssist AI • Demo Version")


# ---------------- MAIN HEADER ----------------

if not st.session_state.messages:

    st.markdown("""
    <div class="hero">
        <div class="hero-icon">🤖</div>
        <h1>How can I help you today?</h1>
        <p>Your personal shopping assistant is here to make shopping easier.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### ✨ What can I help you with?")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📦</div>
            <div class="feature-title">Track My Order</div>
            <div class="feature-desc">
                Check your order status and delivery updates.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">💳</div>
            <div class="feature-title">Payment Issues</div>
            <div class="feature-desc">
                Get help with payments and transactions.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">↩️</div>
            <div class="feature-title">Refund & Returns</div>
            <div class="feature-desc">
                Learn about refunds and return policies.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🛍️</div>
            <div class="feature-title">Product Assistance</div>
            <div class="feature-desc">
                Find information about products and orders.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ---------------- DISPLAY CHAT MESSAGES ----------------

else:

    st.markdown("## 💬 ShopAssist AI")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])


# ---------------- CHAT INPUT ----------------

user_message = st.chat_input("Message ShopAssist AI...")

if user_message:

    # Create a conversation if one does not exist

    if not st.session_state.conversation_id:

        with st.spinner("Starting conversation..."):

            result = create_new_chat(token)

        if "conversation_id" not in result:

            st.error(
                result.get(
                    "error",
                    "Could not create chat"
                )
            )

            st.stop()

        st.session_state.conversation_id = result["conversation_id"]

    # Save and display user message

    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.write(user_message)

    # Get chatbot response

    with st.chat_message("assistant"):

        with st.spinner("ShopAssist AI is thinking..."):

            result = send_chat_message(
                token=token,
                conversation_id=st.session_state.conversation_id,
                message=user_message
            )

        if "response" in result:

            assistant_response = result["response"]

            # Update ID in case backend associates the message
            # with an existing order/product conversation.

            st.session_state.conversation_id = str(
                result.get(
                    "conversation_id",
                    st.session_state.conversation_id
                )
            )

            st.write(assistant_response)

            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_response
            })

            # Refresh sidebar history and categories.

            st.rerun()

        else:

            st.error(
                result.get(
                    "error",
                    "Something went wrong"
                )
            )