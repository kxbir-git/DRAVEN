from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_db, require_roles
from app.db.models import Order, User

router = APIRouter(prefix="/finance", tags=["Finance"])


@router.get("/summary")
def finance_summary(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin", "Manager")),
):
    gross = db.query(func.coalesce(func.sum(Order.amount), 0)).filter(Order.status != "Cancelled").scalar() or 0
    refunded = db.query(func.coalesce(func.sum(Order.amount), 0)).filter(Order.status == "Refunded").scalar() or 0
    net = max(float(gross) - float(refunded), 0.0)
    return {
        "gross_revenue": round(float(gross), 2),
        "refunded_amount": round(float(refunded), 2),
        "net_revenue": round(net, 2),
        "payout_balance": round(net * 0.92, 2),
        "currency": "USD",
    }


@router.get("/transactions")
def finance_transactions(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("Admin", "Manager")),
):
    orders = db.query(Order).options(joinedload(Order.customer)).order_by(Order.created_at.desc()).limit(20).all()
    return [
        {
            "id": o.id,
            "reference": o.order_number,
            "customer": o.customer.name if o.customer else "Unknown",
            "amount": o.amount,
            "type": "Refund" if o.status == "Refunded" else "Sale",
            "status": o.status,
            "date": o.created_at.isoformat(),
        }
        for o in orders
    ]
