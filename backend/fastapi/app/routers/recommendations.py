from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import PopularProductResponse
from app.services.recommendations import get_popular_products


router = APIRouter(
    prefix="/recommendations",
    tags=["recommendations"],
)


@router.get(
    "/popular",
    response_model=list[PopularProductResponse],
)
def get_popular_recommendations(
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    ),
    db: Session = Depends(get_db),
):
    return get_popular_products(
        db=db,
        limit=limit,
    )
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
    )