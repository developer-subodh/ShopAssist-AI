
from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import (
    Customer,
    Order,
    Conversation,
    Message,
    Category
)

from app.dependencies import get_current_customer

from app.schemas import (
    NewChatRequest,
    NewChatResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    ConversationSummaryResponse,
    ConversationDetailResponse,
    MessageHistoryResponse,
    CategoryResponse,
    DeleteConversationResponse
)

from app.services.chat_service import process_message
from app.services.llm_service import get_usage_stats

from app.services.intent_service import extract_order_id


from app.services.conversation_service import (
    get_or_create_conversation,
    get_customer_conversation,
    get_customer_history,
    detect_conversation_categories,
    attach_categories
)

router = APIRouter(prefix="/chat", tags=["Chat"])

# 1. CREATE OR REOPEN CONVERSATION
@router.post("/new", response_model=NewChatResponse)
def new_chat(
    data: NewChatRequest | None = None,
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    data = data or NewChatRequest()

    if data.context_type in ["order", "product"] and data.context_id is None:

        raise HTTPException(
            status_code=400,
            detail="Context ID is required"
        )

    try:

        conversation, reused = get_or_create_conversation(
            db=db,
            customer_id=customer.id,
            context_type=data.context_type,
            context_id=data.context_id,
            category_slug=data.category_slug,
            title=data.title
        )

        db.commit()
        db.refresh(conversation)

        context_id = (
            conversation.order_id
            if conversation.context_type == "order"
            else conversation.product_id
            if conversation.context_type == "product"
            else None
        )

        return {
            "conversation_id": conversation.id,
            "context_type": conversation.context_type,
            "context_id": context_id,
            "reused": reused
        }

    except ValueError as error:

        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

# 2. SEND MESSAGE AND SAVE HISTORY
@router.post("/message", response_model=ChatMessageResponse)
def send_message(
    data: ChatMessageRequest,
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    conversation = get_customer_conversation(
        db=db,
        conversation_id=data.conversation_id,
        customer_id=customer.id
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    # Automatically associate messages mentioning an owned order
    order_id = extract_order_id(data.message)

    if order_id is not None:

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.customer_id == customer.id
        ).first()

        if order:

            conversation, _ = get_or_create_conversation(
                db=db,
                customer_id=customer.id,
                context_type="order",
                context_id=order.id,
                category_slug=None
            )

    # Detect and attach relevant categories
    category_slugs = detect_conversation_categories(
        message=data.message,
        context_type=conversation.context_type
    )

    attach_categories(
        db=db,
        conversation=conversation,
        category_slugs=category_slugs
    )

    # Retrieve previous conversation context
    previous_messages = db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).order_by(
        Message.created_at.desc(),
        Message.id.desc()
    ).limit(10).all()

    conversation_history = [
        {
            "role": item.role,
            "content": item.content
        }
        for item in reversed(previous_messages)
    ]

    # Save current user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=data.message
    )

    db.add(user_message)

    conversation.updated_at = datetime.now(timezone.utc)

    # Save user message before LLM processing
    db.commit()

    # Generate chatbot response
    response = process_message(
        message=data.message,
        db=db,
        customer_id=customer.id,
        conversation_history=conversation_history
    )

    # Save assistant response
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=response
    )

    db.add(assistant_message)

    conversation.updated_at = datetime.now(timezone.utc)

    db.commit()

    return {
        "conversation_id": conversation.id,
        "response": response,
        "categories": [
            category.slug
            for category in conversation.categories
        ]
    }

# 3. GET ALL CATEGORIES
@router.get("/categories", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    categories = db.query(Category).order_by(
        Category.id
    ).all()

    result = []

    for category in categories:

        count = sum(
            1
            for conversation in category.conversations
            if conversation.customer_id == customer.id
        )

        result.append({
            "id": category.id,
            "slug": category.slug,
            "name": category.name,
            "icon": category.icon,
            "conversation_count": count
        })

    return result

# 4. GET CATEGORY-WISE CONVERSATION HISTORY
@router.get(
    "/history",
    response_model=list[ConversationSummaryResponse]
)
def get_conversation_history(
    category: str | None = None,
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    if category:

        category_exists = db.query(Category).filter(
            Category.slug == category
        ).first()

        if not category_exists:

            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    conversations = get_customer_history(
        db=db,
        customer_id=customer.id,
        category_slug=category
    )

    result = []

    for conversation in conversations:

        last_message = None

        if conversation.messages:
            last_message = conversation.messages[-1].content

        context_id = (
            conversation.order_id
            if conversation.context_type == "order"
            else conversation.product_id
            if conversation.context_type == "product"
            else None
        )

        result.append({
            "conversation_id": conversation.id,
            "context_type": conversation.context_type,
            "context_id": context_id,
            "title": conversation.title,
            "categories": [
                item.slug for item in conversation.categories
            ],
            "message_count": len(conversation.messages),
            "last_message": last_message,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at
        })

    return result

# 5. GET COMPLETE CONVERSATION
@router.get(
    "/conversation/{conversation_id}",
    response_model=ConversationDetailResponse
)
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    conversation = get_customer_conversation(
        db=db,
        conversation_id=conversation_id,
        customer_id=customer.id
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    context_id = (
        conversation.order_id
        if conversation.context_type == "order"
        else conversation.product_id
        if conversation.context_type == "product"
        else None
    )

    return {
        "conversation_id": conversation.id,
        "context_type": conversation.context_type,
        "context_id": context_id,
        "title": conversation.title,
        "categories": [
            item.slug for item in conversation.categories
        ],
        "message_count": len(conversation.messages),
        "last_message": (
            conversation.messages[-1].content
            if conversation.messages else None
        ),
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "messages": conversation.messages
    }

# 6. DELETE CONVERSATION
@router.delete(
    "/conversation/{conversation_id}",
    response_model=DeleteConversationResponse
)
def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    customer: Customer = Depends(get_current_customer)
):

    conversation = get_customer_conversation(
        db=db,
        conversation_id=conversation_id,
        customer_id=customer.id
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    db.delete(conversation)
    db.commit()

    return {
        "message": "Conversation permanently deleted",
        "conversation_id": conversation_id
    }

# 7. EXISTING LLM USAGE ENDPOINT
@router.get("/usage")
def get_llm_usage():

    return get_usage_stats()