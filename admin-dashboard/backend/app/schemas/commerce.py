from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    revenue: float = Field(default=0.0, ge=0)
    percentage: float = Field(default=0.0, ge=0, le=100)
    color: str = Field(default="#3B82F6")


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    revenue: Optional[float] = Field(default=None, ge=0)
    percentage: Optional[float] = Field(default=None, ge=0, le=100)
    color: Optional[str] = None


class CategoryOut(CategoryBase):
    id: int

    model_config = {"from_attributes": True}


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=160)
    category_id: Optional[int] = None
    price: float = Field(..., gt=0)
    stock: int = Field(default=0, ge=0)
    status: str = Field(default="Active")
    image_url: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=160)
    category_id: Optional[int] = None
    price: Optional[float] = Field(default=None, gt=0)
    stock: Optional[int] = Field(default=None, ge=0)
    status: Optional[str] = None
    image_url: Optional[str] = None


class ProductOut(ProductBase):
    id: int
    category_name: Optional[str] = None

    model_config = {"from_attributes": True}


class OrderItemOut(BaseModel):
    id: int
    product_id: Optional[int]
    product_name: str
    quantity: int
    price: float


class CustomerSummary(BaseModel):
    id: int
    name: str
    email: str
    avatar: Optional[str] = None

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    order_number: str
    customer_id: int
    customer_name: str
    customer_email: str
    customer_avatar: Optional[str] = None
    amount: float
    status: str
    created_at: datetime


class OrderDetailOut(OrderOut):
    items: List[OrderItemOut]


class OrderStatusUpdate(BaseModel):
    status: str


class PaginatedOrdersResponse(BaseModel):
    items: List[OrderOut]
    total: int
    page: int
    page_size: int


class CustomerOut(BaseModel):
    id: int
    name: str
    email: str
    avatar: Optional[str] = None
    created_at: datetime
    orders_count: int = 0
    total_spent: float = 0.0


class CustomerDetailOut(CustomerOut):
    orders: List[OrderOut]
