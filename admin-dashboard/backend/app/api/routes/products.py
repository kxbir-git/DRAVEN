from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_db, record_audit, require_roles
from app.db.models import Product, User
from app.schemas.commerce import ProductCreate, ProductOut, ProductUpdate

router = APIRouter(prefix="/products", tags=["Products"])


def serialize_product(product: Product) -> ProductOut:
    return ProductOut(
        id=product.id,
        name=product.name,
        category_id=product.category_id,
        category_name=product.category.name if product.category else None,
        price=product.price,
        stock=product.stock,
        status=product.status,
        image_url=product.image_url,
    )


@router.get("", response_model=List[ProductOut])
def list_products(
    search: Optional[str] = Query(default=None),
    category_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Product).options(joinedload(Product.category))
    if search:
        query = query.filter(Product.name.ilike(f"%{search.strip()}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    products = query.order_by(Product.id.desc()).all()
    return [serialize_product(p) for p in products]


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    product = Product(**payload.model_dump())
    db.add(product)
    db.flush()
    record_audit(db, current_user, "CREATE_PRODUCT", f"product:{product.id}", product.name)
    db.commit()
    db.refresh(product)
    return serialize_product(product)


@router.patch("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Manager")),
):
    product = db.query(Product).options(joinedload(Product.category)).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    record_audit(db, current_user, "UPDATE_PRODUCT", f"product:{product.id}", product.name)
    db.commit()
    db.refresh(product)
    return serialize_product(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin")),
):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    record_audit(db, current_user, "DELETE_PRODUCT", f"product:{product.id}", product.name)
    db.delete(product)
    db.commit()
