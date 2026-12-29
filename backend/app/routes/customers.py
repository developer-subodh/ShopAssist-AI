
from fastapi import APIRouter, Depends

from app.database.models import Customer
from app.dependencies import get_current_customer
from app.schemas import CustomerResponse


router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/me", response_model=CustomerResponse)
def get_profile(
    customer: Customer = Depends(get_current_customer)
):
    return customer
