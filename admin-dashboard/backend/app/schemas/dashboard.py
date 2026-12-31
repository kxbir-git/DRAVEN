from typing import List
from pydantic import BaseModel


class KpiCard(BaseModel):
    key: str
    label: str
    value: float
    formatted_value: str
    change_percent: float
    sparkline: List[float]


class DashboardSummaryResponse(BaseModel):
    kpis: List[KpiCard]
    unread_messages: int
    notifications_count: int


class RevenuePoint(BaseModel):
    date: str
    label: str
    revenue: float


class RevenueSeriesResponse(BaseModel):
    range: str
    total: float
    points: List[RevenuePoint]


class OrderStatusCount(BaseModel):
    status: str
    count: int
    color: str


class TrafficSourceOut(BaseModel):
    id: int
    source: str
    percentage: float
    visits: int
    color: str

    model_config = {"from_attributes": True}


class TrafficResponse(BaseModel):
    total_visits: int
    sources: List[TrafficSourceOut]
