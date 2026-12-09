from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product, User, UserEvent
from app.routers.auth import get_current_user


router = APIRouter(
    prefix="/events",
    tags=["events"],
)


@router.post(
    "/view/{product_id}",
    status_code=status.HTTP_201_CREATED,
)
def record_product_view(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = db.get(Product, product_id)

    if product is None or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    event = UserEvent(
        user_id=current_user.id,
        product_id=product_id,
        event_type="view",
        quantity=None,
    )

    db.add(event)
    db.commit()

    return {
        "message": "View event recorded",
        "product_id": product_id,
    }