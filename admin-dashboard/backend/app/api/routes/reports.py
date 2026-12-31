import csv
import io
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_db
from app.db.models import Category, Order, Product, User

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/summary")
def reports_summary(
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Order)
    if date_from:
        query = query.filter(Order.created_at >= date_from)
    if date_to:
        query = query.filter(Order.created_at <= date_to)

    orders_count = query.count()
    revenue = query.with_entities(func.coalesce(func.sum(Order.amount), 0)).scalar() or 0
    avg_order = float(revenue) / orders_count if orders_count else 0.0
    return {
        "orders_count": orders_count,
        "total_revenue": round(float(revenue), 2),
        "average_order_value": round(avg_order, 2),
        "top_categories_count": db.query(func.count(Category.id)).scalar() or 0,
        "active_products_count": db.query(func.count(Product.id)).scalar() or 0,
    }


@router.get("/export")
def export_report(
    type: str = Query(default="orders"),
    format: str = Query(default="csv"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if format != "csv":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only csv format is supported")

    buffer = io.StringIO()
    writer = csv.writer(buffer)

    if type == "orders":
        writer.writerow(["Order Number", "Customer", "Email", "Amount", "Status", "Created At"])
        orders = db.query(Order).options(joinedload(Order.customer)).order_by(Order.created_at.desc()).all()
        for o in orders:
            writer.writerow([
                o.order_number,
                o.customer.name if o.customer else "",
                o.customer.email if o.customer else "",
                f"{o.amount:.2f}",
                o.status,
                o.created_at.isoformat(),
            ])
    elif type == "products":
        writer.writerow(["ID", "Name", "Category", "Price", "Stock", "Status"])
        products = db.query(Product).options(joinedload(Product.category)).all()
        for p in products:
            writer.writerow([
                p.id,
                p.name,
                p.category.name if p.category else "",
                f"{p.price:.2f}",
                p.stock,
                p.status,
            ])
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported report type")

    buffer.seek(0)
    filename = f"nexora-{type}-report.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
