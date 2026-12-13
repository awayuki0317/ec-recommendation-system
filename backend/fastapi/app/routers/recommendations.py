from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
    Query,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.schemas import (
    PopularProductResponse,
    SimilarProductResponse,
)
from app.services.recommendations import (
    get_popular_products,
)
from app.services.collaborative_filtering import (
    get_similar_products,
)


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
    """
    閲覧・購入履歴に基づく人気商品を取得する。
    """

    return get_popular_products(
        db=db,
        limit=limit,
    )


@router.get(
    "/similar/{product_id}",
    response_model=list[SimilarProductResponse],
    summary="類似商品の取得",
    description=(
        "商品ベース協調フィルタリングを使用して、"
        "指定された商品に類似する商品を取得します。"
    ),
    responses={
        404: {
            "description": "商品が存在しない、または販売停止中",
        },
    },
)
def get_similar_recommendations(
    product_id: int = Path(
        ...,
        ge=1,
        le=2147483647,
        description="推薦元の商品ID",
    ),
    limit: int = Query(
        default=5,
        ge=1,
        le=50,
        description="最大推薦件数",
    ),
    db: Session = Depends(get_db),
):
    """
    指定された商品の類似商品を取得する。

    推薦条件:
    - 対象商品自身を除外
    - 販売中の商品
    - 在庫がある商品
    - コサイン類似度が0より大きい商品
    """

    # 推薦元商品の存在・販売状態を確認
    stmt = (
        select(Product.id)
        .where(
            Product.id == product_id,
            Product.is_active.is_(True),
        )
    )

    target_id = db.execute(
        stmt
    ).scalar_one_or_none()

    if target_id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    # 類似商品レコメンドサービスを実行
    return get_similar_products(
        db=db,
        product_id=product_id,
        limit=limit,
    )