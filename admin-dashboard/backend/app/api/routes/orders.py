from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_db, record_audit, require_roles
from app.core.events import broadcaster
from app.core.redis_client import redis_client
from app.db.models import ActivityLog, Customer, Order, OrderItem, User
from app.schemas.commerce import (
    OrderDetailOut,
    OrderItemOut,
    OrderOut,
    OrderStatusUpdate,
    PaginatedOrdersResponse,
)

router = APIRouter(prefix="/orders", tags=["Orders"])

VALID_STATUSES = {"Completed", "Processing", "Shipped", "Cancelled", "Refunded"}


def serialize_order(order: Order) -> OrderOut:
    return OrderOut(
        id=order.id,
        order_number=order.order_number,
        customer_id=order.customer_id,
        customer_name=order.customer.name if order.customer else "Unknown",
        customer_email=order.customer.email if order.customer else "",
        customer_avatar=order.customer.avatar if order.customer else None,
        amount=order.amount,
        status=order.status,
        created_at=order.created_at,
    )


@router.get("", response_model=PaginatedOrdersResponse)
def list_orders(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    customer_id: Optional[int] = Query(default=None),
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Order).options(joinedload(Order.customer)).join(Customer)

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Order.order_number.ilike(term),
                Customer.name.ilike(term),
                Customer.email.ilike(term),
            )
        )
    if status_filter and status_filter != "All":
        query = query.filter(Order.status == status_filter)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    if date_from:
        query = query.filter(Order.created_at >= date_from)
    if date_to:
        query = query.filter(Order.created_at <= date_to)

    total = query.count()
    orders = (
        query.order_by(Order.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedOrdersResponse(
        items=[serialize_order(o) for o in orders],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{order_id}", response_model=OrderDetailOut)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    order = (
        db.query(Order)
        .options(
            joinedload(Order.customer),
            joinedload(Order.items).joinedload(OrderItem.product),
        )
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    base = serialize_order(order)
    items = [
        OrderItemOut(
            id=item.id,
            product_id=item.product_id,
            product_name=item.product.name if item.product else "Archived Product",
            quantity=item.quantity,
            price=item.price,
        )
        for item in order.items
    ]
    return OrderDetailOut(**base.model_dump(), items=items)


@router.patch("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    if payload.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed: {', '.join(sorted(VALID_STATUSES))}",
        )

    order = db.query(Order).options(joinedload(Order.customer)).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    old_status = order.status
    order.status = payload.status

    activity_type = "refund_issued" if payload.status == "Refunded" else "order_shipped" if payload.status == "Shipped" else "order_updated"
    activity = ActivityLog(
        type=activity_type,
        message=f"Order {order.order_number} updated from {old_status} to {payload.status}",
    )
    db.add(activity)
    record_audit(db, current_user, "UPDATE_ORDER_STATUS", f"order:{order.order_number}", f"{old_status} -> {payload.status}")
    db.commit()
    db.refresh(order)

    redis_client.delete_prefix("dashboard:")
    broadcaster.publish_sync(
        "order_status",
        {
            "order_id": order.id,
            "order_number": order.order_number,
            "status": order.status,
            "message": activity.message,
        },
    )
    return serialize_order(order)
