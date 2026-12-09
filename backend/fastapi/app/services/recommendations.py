from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Product, UserEvent


VIEW_WEIGHT = 1
PURCHASE_WEIGHT = 5


def get_popular_products(
    db: Session,
    limit: int = 10,
):
    # 閲覧回数
    view_count = func.count(UserEvent.id).filter(
        UserEvent.event_type == "view"
    ).label("view_count")

    # 購入回数
    purchase_count = func.count(UserEvent.id).filter(
        UserEvent.event_type == "purchase"
    ).label("purchase_count")

    # 購入数量
    purchase_quantity = func.coalesce(
        func.sum(UserEvent.quantity).filter(
            UserEvent.event_type == "purchase"
        ),
        0,
    ).label("purchase_quantity")

    # 人気スコア
    popularity_score = (
        VIEW_WEIGHT * view_count
        + PURCHASE_WEIGHT * purchase_quantity
    ).label("popularity_score")

    # 商品情報と行動履歴を集計
    stmt = (
        select(
            Product,
            view_count,
            purchase_count,
            purchase_quantity,
            popularity_score,
        )
        .outerjoin(
            UserEvent,
            Product.id == UserEvent.product_id,
        )
        .where(
            Product.is_active.is_(True),
            Product.stock > 0,
        )
        .group_by(Product.id)
        .order_by(
            popularity_score.desc(),
            Product.id.asc(),
        )
        .limit(limit)
    )

    rows = db.execute(stmt).all()

    recommendations = []

    for (
        product,
        views,
        purchases,
        quantity,
        score,
    ) in rows:

        recommendations.append(
            {
                "id": product.id,
                "category_id": product.category_id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "stock": product.stock,
                "image_url": product.image_url,
                "is_active": product.is_active,
                "view_count": int(views),
                "purchase_count": int(purchases),
                "purchase_quantity": int(quantity),
                "popularity_score": int(score),
            }
        )

    return recommendations