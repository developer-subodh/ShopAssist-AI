# ShopAssist AI – E-Commerce Customer Support Chatbot

An AI-powered e-commerce customer support chatbot built using **FastAPI, Streamlit, PostgreSQL, Retrieval-Augmented Generation (RAG), and Groq LLM**.

ShopAssist AI helps customers get assistance with orders, products, delivery, payments, returns, refunds, and other shopping-related queries through a conversational interface.

## Features

### 1. AI-Powered Customer Support
- Natural language conversations using Groq LLM.
- Intent detection for identifying customer queries.
- Context-aware responses based on customer requests.
- Guardrails for handling unsupported or irrelevant queries.

### 2. Retrieval-Augmented Generation (RAG)
- Policy-based knowledge retrieval.
- Sentence Transformers for generating text embeddings.
- FAISS for efficient vector similarity search.
- Retrieves relevant policy information before generating responses.

### 3. E-Commerce Integration
- Product information retrieval.
- Order-related query handling.
- Customer-specific support.
- Dedicated API routes for products, orders, and customers.

### 4. Authentication and Security
- User authentication using JWT.
- Password hashing using Argon2.
- Protected API endpoints.

### 5. Conversation History
- Persistent conversation storage.
- Conversation history retrieval.
- Category-based conversation organization.
- Loading previous conversations.
- Conversation deletion.
- LLM token and usage tracking.

### 6. Streamlit Interface
- User login interface.
- Interactive chatbot.
- Conversation history sidebar.
- Category-based navigation.
- New conversation functionality.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Programming Language | Python |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| LLM | Groq API |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| Authentication | JWT |
| Password Hashing | Argon2 |
| API Testing | FastAPI Swagger UI |
| Version Control | Git & GitHub |

## System Architecture

```text
             Customer
                |
                v
       Streamlit Frontend
                |
                v
          FastAPI Backend
                |
       +--------+---------+
       |        |         |
       v        v         v
   Intent    Database    RAG
 Detection  (PostgreSQL)   |
                          v
                  Sentence Transformers
                          |
                          v
                        FAISS
                          |
                          v
                  Relevant Documents
                          |
                          v
                      Groq LLM
                          |
                          v
                  Generated Response
                          |
                          v
                  Streamlit Frontend
```

## Project Structure

```text
ShopAssist-AI/
│
├── backend/
│   ├── app/
│   │   ├── database/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── ShopAssist_Policy_Knowledge_Base/
│   ├── create_tables.py
│   ├── seed_data.py
│   ├── requirements.txt
│   └── test files
│
├── frontend/
│   ├── .streamlit/
│   │   └── config.toml
│   ├── api.py
│   ├── app.py
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10+
- PostgreSQL
- Git
- Groq API Key

### 1. Clone the Repository

```bash
git clone https://github.com/developer-subodh/ShopAssist-AI.git
cd ShopAssist-AI
```

### 2. Backend Setup

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend/` directory.

Configure the required values:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/shopassist_db

GROQ_API_KEY=your_groq_api_key

SECRET_KEY=your_secret_key
```

Replace the example values with your actual PostgreSQL credentials, Groq API key, and a securely generated secret key.

Never upload your `.env` file or API keys to GitHub.

### 4. Database Setup

Create a PostgreSQL database named:

```text
shopassist_db
```

Then run:

```powershell
python create_tables.py
python seed_data.py
```

### 5. Run the Backend

From the `backend/` directory:

```powershell
uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Swagger API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Frontend Setup

Open a new terminal:

```powershell
cd frontend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 7. Run the Frontend

```powershell
streamlit run app.py
```

The Streamlit application will open in your browser.

## API Endpoints

The backend exposes REST APIs for authentication, customer management, products, orders, and chat.

### Authentication
- User registration and login.

### Chat and Conversation Management

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat/new` | Create a new conversation |
| POST | `/chat/message` | Send a chat message |
| GET | `/chat/categories` | Retrieve conversation categories |
| GET | `/chat/history` | Retrieve conversation history |
| GET | `/chat/conversation/{id}` | Retrieve a conversation |
| DELETE | `/chat/conversation/{id}` | Delete a conversation |
| GET | `/chat/usage` | Retrieve LLM usage information |

Protected endpoints require JWT authentication.

For complete API details, run the backend and visit `/docs`.

## RAG Knowledge Base

The project uses a collection of policy documents to provide relevant customer support information.

Current knowledge base topics:

1. Returns and Refunds
2. Damaged, Defective or Wrong Products
3. Shipping and Delivery
4. Order Cancellation
5. Warranty and Repair
6. Payment and Billing
7. Customer Support and Privacy

The documents are processed into embeddings and stored in a FAISS vector index for similarity-based retrieval.

## Learning Outcomes

Through this project, I explored and implemented:

- Building REST APIs using FastAPI.
- Integrating LLMs into an application.
- Implementing Retrieval-Augmented Generation.
- Semantic search using embeddings and FAISS.
- PostgreSQL database integration using SQLAlchemy.
- JWT-based authentication.
- Persistent conversation history.
- Building an interactive frontend using Streamlit.
- Git and GitHub project management.

## Future Improvements

- Deploy the application to a cloud platform.
- Improve retrieval accuracy and response quality.
- Add automated testing and monitoring.
- Enhance the user interface.
- Add more advanced conversational capabilities.

## Author

**Subodh Goswami**

- GitHub: [developer-subodh](https://github.com/developer-subodh)

---

*ShopAssist AI is a portfolio project developed for learning and demonstrating AI-powered e-commerce customer support capabilities.*
