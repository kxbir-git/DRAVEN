from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_db
from app.db.models import Customer, Order, User
from app.schemas.commerce import CustomerDetailOut, CustomerOut, OrderOut

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=List[CustomerOut])
def list_customers(
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Customer).options(joinedload(Customer.orders))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Customer.name.ilike(term), Customer.email.ilike(term)))

    customers = query.order_by(Customer.created_at.desc()).all()
    return [
        CustomerOut(
            id=c.id,
            name=c.name,
            email=c.email,
            avatar=c.avatar,
            created_at=c.created_at,
            orders_count=len(c.orders),
            total_spent=round(sum(o.amount for o in c.orders), 2),
        )
        for c in customers
    ]


@router.get("/{customer_id}", response_model=CustomerDetailOut)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    customer = (
        db.query(Customer)
        .options(joinedload(Customer.orders))
        .filter(Customer.id == customer_id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")

    orders = sorted(customer.orders, key=lambda o: o.created_at, reverse=True)
    return CustomerDetailOut(
        id=customer.id,
        name=customer.name,
        email=customer.email,
        avatar=customer.avatar,
        created_at=customer.created_at,
        orders_count=len(orders),
        total_spent=round(sum(o.amount for o in orders), 2),
        orders=[
            OrderOut(
                id=o.id,
                order_number=o.order_number,
                customer_id=customer.id,
                customer_name=customer.name,
                customer_email=customer.email,
                customer_avatar=customer.avatar,
                amount=o.amount,
                status=o.status,
                created_at=o.created_at,
            )
            for o in orders
        ],
    )
