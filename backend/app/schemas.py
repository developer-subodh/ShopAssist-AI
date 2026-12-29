
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional, Literal
from decimal import Decimal
from uuid import UUID
from datetime import datetime


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    category: str
    price: Decimal
    stock_quantity: int

    model_config = ConfigDict(from_attributes=True)


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: int
    total_amount: Decimal
    status: str
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


# CONVERSATION SCHEMAS

class NewChatRequest(BaseModel):
    context_type: Literal["general", "order", "product"] = "general"
    context_id: Optional[int] = None
    category_slug: Optional[str] = None
    title: Optional[str] = None


class NewChatResponse(BaseModel):
    conversation_id: UUID
    context_type: str
    context_id: Optional[int] = None
    reused: bool = False


class ChatMessageRequest(BaseModel):
    conversation_id: UUID
    message: str


class ChatMessageResponse(BaseModel):
    conversation_id: UUID
    response: str
    categories: list[str] = []


class MessageHistoryResponse(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime


class ConversationSummaryResponse(BaseModel):
    conversation_id: UUID
    context_type: str
    context_id: Optional[int] = None
    title: str
    categories: list[str]
    message_count: int
    last_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ConversationDetailResponse(ConversationSummaryResponse):
    messages: list[MessageHistoryResponse]


class CategoryResponse(BaseModel):
    id: int
    slug: str
    name: str
    icon: str
    conversation_count: int


class DeleteConversationResponse(BaseModel):
    message: str
    conversation_id: UUID
