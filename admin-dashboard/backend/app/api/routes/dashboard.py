from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.redis_client import redis_client
from app.db.models import ActivityLog, Message, MetricSnapshot, Order, TrafficSource, User
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    KpiCard,
    OrderStatusCount,
    RevenuePoint,
    RevenueSeriesResponse,
    TrafficResponse,
    TrafficSourceOut,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

STATUS_COLORS = {
    "Completed": "#10B981",
    "Processing": "#3B82F6",
    "Shipped": "#8B5CF6",
    "Cancelled": "#EC4899",
    "Refunded": "#F59E0B",
}


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    cached = redis_client.get_json("dashboard:summary")
    if cached:
        return DashboardSummaryResponse(**cached)

    revenue_snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name == "revenue")
        .order_by(MetricSnapshot.recorded_at.asc())
        .all()
    )
    orders_snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name == "orders")
        .order_by(MetricSnapshot.recorded_at.asc())
        .all()
    )
    users_snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name == "users")
        .order_by(MetricSnapshot.recorded_at.asc())
        .all()
    )
    conv_snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name == "conversion_rate")
        .order_by(MetricSnapshot.recorded_at.asc())
        .all()
    )

    total_revenue = revenue_snaps[-1].value if revenue_snaps else float(db.query(func.coalesce(func.sum(Order.amount), 0)).scalar() or 0)
    total_orders = orders_snaps[-1].value if orders_snaps else float(db.query(func.count(Order.id)).scalar() or 0)
    total_users = users_snaps[-1].value if users_snaps else 8458.0
    conversion_rate = conv_snaps[-1].value if conv_snaps else 3.27

    unread_messages = db.query(func.count(Message.id)).filter(Message.is_read.is_(False)).scalar() or 0
    notifications_count = db.query(func.count(ActivityLog.id)).scalar() or 0

    kpis = [
        KpiCard(
            key="revenue",
            label="Revenue",
            value=total_revenue,
            formatted_value=f"${total_revenue:,.2f}",
            change_percent=12.5,
            sparkline=[s.value for s in revenue_snaps[-10:]] or [92000, 98000, 105000, 112000, total_revenue],
        ),
        KpiCard(
            key="orders",
            label="Orders",
            value=total_orders,
            formatted_value=f"{int(total_orders):,}",
            change_percent=8.3,
            sparkline=[s.value for s in orders_snaps[-10:]] or [1120, 1250, 1340, 1460, total_orders],
        ),
        KpiCard(
            key="users",
            label="Users",
            value=total_users,
            formatted_value=f"{int(total_users):,}",
            change_percent=15.7,
            sparkline=[s.value for s in users_snaps[-10:]] or [6800, 7100, 7600, 8050, total_users],
        ),
        KpiCard(
            key="conversion_rate",
            label="Conversion Rate",
            value=conversion_rate,
            formatted_value=f"{conversion_rate:.2f}%",
            change_percent=5.4,
            sparkline=[s.value for s in conv_snaps[-10:]] or [2.65, 2.81, 2.95, 3.12, conversion_rate],
        ),
    ]

    response = DashboardSummaryResponse(
        kpis=kpis,
        unread_messages=int(unread_messages),
        notifications_count=min(int(notifications_count), 99),
    )
    redis_client.set_json("dashboard:summary", response.model_dump(), ttl_seconds=15)
    return response


@router.get("/revenue", response_model=RevenueSeriesResponse)
def get_revenue_series(
    range: str = Query(default="30d"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name == "daily_revenue")
        .order_by(MetricSnapshot.recorded_at.asc())
        .all()
    )
    limit = 7 if range == "7d" else 14 if range == "14d" else 30
    selected = snaps[-limit:]
    points = [
        RevenuePoint(
            date=s.recorded_at.strftime("%Y-%m-%d"),
            label=s.recorded_at.strftime("%b %d, %Y"),
            revenue=round(s.value, 2),
        )
        for s in selected
    ]
    total = round(sum(p.revenue for p in points), 2)
    return RevenueSeriesResponse(range=range, total=total, points=points)


@router.get("/orders-by-status", response_model=List[OrderStatusCount])
def get_orders_by_status(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    snaps = (
        db.query(MetricSnapshot)
        .filter(MetricSnapshot.metric_name.like("status_%"))
        .all()
    )
    if snaps:
        order_sequence = ["Completed", "Processing", "Shipped", "Cancelled", "Refunded"]
        snap_map = {s.metric_name.replace("status_", ""): int(s.value) for s in snaps}
        return [
            OrderStatusCount(
                status=st,
                count=snap_map.get(st, 0),
                color=STATUS_COLORS.get(st, "#3B82F6"),
            )
            for st in order_sequence
        ]

    rows = db.query(Order.status, func.count(Order.id)).group_by(Order.status).all()
    counts = {status_name: count for status_name, count in rows}
    return [
        OrderStatusCount(status=st, count=counts.get(st, 0), color=col)
        for st, col in STATUS_COLORS.items()
    ]


@router.get("/traffic-by-source", response_model=TrafficResponse)
def get_traffic_by_source(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    sources = db.query(TrafficSource).order_by(TrafficSource.percentage.desc()).all()
    total_visits = sum(s.visits for s in sources)
    return TrafficResponse(
        total_visits=total_visits,
        sources=[TrafficSourceOut.model_validate(s) for s in sources],
    )
