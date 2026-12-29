
import asyncio

from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.routes import auth, chat, products, orders, customers

from app.database.connection import SessionLocal

from app.services.conversation_service import (
    ensure_default_categories,
    cleanup_expired_conversations
)

def initialize_conversation_categories():

    db = SessionLocal()

    try:
        ensure_default_categories(db)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

async def cleanup_loop():

    while True:

        await asyncio.sleep(3600)

        await asyncio.to_thread(
            cleanup_expired_conversations
        )

@asynccontextmanager
async def lifespan(app: FastAPI):

    await asyncio.to_thread(
        initialize_conversation_categories
    )

    await asyncio.to_thread(
        cleanup_expired_conversations
    )

    cleanup_task = asyncio.create_task(
        cleanup_loop()
    )

    yield

    cleanup_task.cancel()

    with suppress(asyncio.CancelledError):
        await cleanup_task

app = FastAPI(
    title="ShopAssist AI API",
    description="E-commerce Customer Support Chatbot Backend",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(customers.router)

@app.get("/health", tags=["System"])
def health_check():

    return {
        "status": "healthy",
        "message": "ShopAssist AI backend is running"
    }