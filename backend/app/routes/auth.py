
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer
from app.schemas import RegisterRequest, LoginRequest, TokenResponse, CustomerResponse
from app.security import hash_password, verify_password, create_access_token


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=CustomerResponse)
def register(data: RegisterRequest, db: Session = Depends(get_db)):

    existing = db.query(Customer).filter(
        Customer.email == data.email
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    customer = Customer(
        name=data.name,
        email=data.email,
        phone=data.phone,
        password_hash=hash_password(data.password)
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):

    customer = db.query(Customer).filter(
        Customer.email == data.email
    ).first()

    if not customer or not verify_password(
        data.password, customer.password_hash
    ):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(customer.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }
