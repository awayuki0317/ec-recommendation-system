from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, OrderItem, Product, User, UserEvent
from app.routers.auth import get_current_user
from app.schemas import OrderCreate, OrderResponse


router = APIRouter(
    prefix="/orders",
    tags=["orders"],
)


# 注文作成API
@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 注文商品が空の場合
    if not order_data.items:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one item",
        )

    total_amount = Decimal("0.00")
    order_items: list[OrderItem] = []

    # 商品ID順に処理してロック順序を統一
    sorted_items = sorted(
        order_data.items,
        key=lambda item: item.product_id,
    )

    # 同じ商品IDの重複を防止
    product_ids = [item.product_id for item in sorted_items]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate products are not allowed",
        )

    # 商品ごとに在庫確認・価格計算
    for item_data in sorted_items:
        if item_data.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than zero",
            )

        # 対象商品の行をロックして取得
        product = db.scalar(
            select(Product)
            .where(
                Product.id == item_data.product_id,
                Product.is_active.is_(True),
            )
            .with_for_update()
        )

        if product is None:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item_data.product_id} not found",
            )

        if product.stock < item_data.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}",
            )

        unit_price = product.price
        total_amount += unit_price * item_data.quantity

        # 在庫を減らす
        product.stock -= item_data.quantity

        # 注文明細を追加
        order_items.append(
            OrderItem(
                product_id=product.id,
                quantity=item_data.quantity,
                unit_price=unit_price,
            )
        )

    # すべての商品を確認した後に注文を作成
    order = Order(
        user_id=current_user.id,
        total_amount=total_amount,
        status="completed",
        items=order_items,
    )

    db.add(order)

    # 購入イベントを記録
    for item_data in sorted_items:
        event = UserEvent(
            user_id=current_user.id,
            product_id=item_data.product_id,
            event_type="purchase",
            quantity=item_data.quantity,
        )

        db.add(event)

    # 注文・在庫・購入履歴をまとめて保存
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(order)

    return order


# 自分の注文履歴取得API
@router.get(
    "/me",
    response_model=list[OrderResponse],
)
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    orders = db.scalars(
        select(Order)
        .where(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc(), Order.id.desc())
    ).all()

    return orders