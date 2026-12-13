import numpy as np
import pandas as pd

from numbers import Integral
from sqlalchemy import select
from sqlalchemy.orm import Session
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Product, UserEvent
from app.services.recommendations import (
    VIEW_WEIGHT,
    PURCHASE_WEIGHT,
)

EVENT_COLUMNS = [
    "user_id",
    "product_id",
    "event_type",
    "quantity",
    "created_at",
]

EVENT_DTYPES = {
    "user_id": "int64",
    "product_id": "int64",
    "event_type": "string",
    "quantity": "Int64",
    "created_at": "datetime64[ns]",
}


def get_user_events(db: Session) -> pd.DataFrame:
    """
    ユーザーの閲覧・購入履歴を取得し、
    pandas DataFrameとして返す。
    """

    stmt = (
        select(
            UserEvent.user_id,
            UserEvent.product_id,
            UserEvent.event_type,
            UserEvent.quantity,
            UserEvent.created_at,
        )
        .where(
            UserEvent.event_type.in_(["view", "purchase"])
        )
        .order_by(UserEvent.id.asc())
    )

    rows = db.execute(stmt).all()

    events = pd.DataFrame(
        rows,
        columns=EVENT_COLUMNS,
    )

    events = events.astype(EVENT_DTYPES)

    return events


def calculate_event_scores(
    events: pd.DataFrame,
) -> pd.DataFrame:
    """
    ユーザー行動履歴に重み付けを行い、
    scoreカラムを追加したDataFrameを返す。

    閲覧：1イベントにつきVIEW_WEIGHT
    購入：購入数量 × PURCHASE_WEIGHT
    """

    # 必須カラムの確認
    missing_columns = set(EVENT_COLUMNS) - set(events.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # 元のDataFrameを変更しない
    scored_events = events.copy()

    # イベント種別の検証
    valid_events = scored_events["event_type"].isin(
        ["view", "purchase"]
    )

    if not valid_events.all():
        raise ValueError("Invalid event type detected")

    # イベント種別ごとのマスク
    view_mask = scored_events["event_type"] == "view"

    purchase_mask = (
        scored_events["event_type"] == "purchase"
    )

    # 閲覧数量の検証
    if scored_events.loc[
        view_mask, "quantity"
    ].notna().any():
        raise ValueError("View quantity must be null")

    # 購入数量の検証
    purchase_quantities = scored_events.loc[
        purchase_mask, "quantity"
    ]

    if (
        purchase_quantities.isna().any()
        or (purchase_quantities <= 0).any()
        or (purchase_quantities % 1 != 0).any()
    ):
        raise ValueError(
            "Purchase quantity must be a positive integer"
        )

    # スコアカラムの初期化
    scored_events["score"] = pd.Series(
        0,
        index=scored_events.index,
        dtype="int64",
    )

    # 閲覧スコア
    scored_events.loc[
        view_mask, "score"
    ] = VIEW_WEIGHT

    # 購入スコア
    scored_events.loc[
        purchase_mask, "score"
    ] = (
        purchase_quantities.astype("int64")
        * PURCHASE_WEIGHT
    )

    return scored_events

def build_user_item_matrix(
    scored_events: pd.DataFrame,
) -> pd.DataFrame:
    """
    重み付け済みの行動履歴から
    ユーザー×商品行列を作成する。

    行：user_id
    列：product_id
    値：scoreの合計
    行動履歴が存在しない組み合わせ：0
    """

    required_columns = [
        "user_id",
        "product_id",
        "score",
    ]

    # 必須カラムの確認
    missing_columns = (
        set(required_columns)
        - set(scored_events.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # 空データへの対応
    if scored_events.empty:
        return pd.DataFrame(
            index=pd.Index(
                [],
                name="user_id",
                dtype="int64",
            ),
            columns=pd.Index(
                [],
                name="product_id",
                dtype="int64",
            ),
            dtype="int64",
        )

    # 必要なカラムのみコピー
    matrix_data = scored_events[
        required_columns
    ].copy()

    # 欠損値の検証
    if matrix_data.isna().any().any():
        raise ValueError(
            "Missing values detected in matrix data"
        )

    # IDの検証
    for column in ["user_id", "product_id"]:

        if not pd.api.types.is_integer_dtype(
            matrix_data[column]
        ):
            raise ValueError(
                f"{column} must contain integers"
            )

        if (matrix_data[column] <= 0).any():
            raise ValueError(
                f"{column} must be positive"
            )

    # スコアのデータ型を検証
    if (
        not pd.api.types.is_numeric_dtype(
            matrix_data["score"]
        )
        or pd.api.types.is_bool_dtype(
            matrix_data["score"]
        )
        or pd.api.types.is_complex_dtype(
            matrix_data["score"]
        )
    ):
        raise ValueError(
            "Score must be numeric"
        )

    scores = matrix_data["score"].to_numpy(
        dtype="float64"
    )

    # スコアの値を検証
    if (
        not np.isfinite(scores).all()
        or (scores <= 0).any()
        or (scores % 1 != 0).any()
    ):
        raise ValueError(
            "Score must be a positive integer"
        )

    matrix_data["score"] = (
        matrix_data["score"].astype("int64")
    )

    # ユーザー×商品行列の作成
    user_item_matrix = matrix_data.pivot_table(
        index="user_id",
        columns="product_id",
        values="score",
        aggfunc="sum",
        fill_value=0,
        sort=True,
    )

    # データ型の統一
    user_item_matrix = (
        user_item_matrix.astype("int64")
    )

    return user_item_matrix

def calculate_item_similarity(
    user_item_matrix: pd.DataFrame,
) -> pd.DataFrame:
    """
    ユーザー×商品行列から、
    商品間のコサイン類似度を計算する。

    行：product_id
    列：product_id
    値：コサイン類似度（0〜1）
    """

    # 入力形式の検証
    if not isinstance(user_item_matrix, pd.DataFrame):
        raise ValueError(
            "User-item matrix must be a DataFrame"
        )

    # 行・列の重複を検証
    if (
        not user_item_matrix.index.is_unique
        or not user_item_matrix.columns.is_unique
    ):
        raise ValueError(
            "User-item matrix must have unique IDs"
        )

    # IDの検証
    for name, ids in [
        ("user_id", user_item_matrix.index),
        ("product_id", user_item_matrix.columns),
    ]:
        if len(ids) == 0:
            continue

        if ids.hasnans:
            raise ValueError(
                f"{name} must not contain missing values"
            )

        if not pd.api.types.is_integer_dtype(ids.dtype):
            raise ValueError(
                f"{name} must contain integers"
            )

        if (ids <= 0).any():
            raise ValueError(
                f"{name} must be positive"
            )

    # スコアのデータ型を検証
    for dtype in user_item_matrix.dtypes:
        if (
            not pd.api.types.is_numeric_dtype(dtype)
            or pd.api.types.is_bool_dtype(dtype)
            or pd.api.types.is_complex_dtype(dtype)
        ):
            raise ValueError(
                "Matrix scores must be real numeric values"
            )

    # 商品IDを保持
    product_ids = user_item_matrix.columns.copy()
    product_ids = product_ids.rename("product_id")

    # 空データへの対応
    if user_item_matrix.empty:
        return pd.DataFrame(
            0.0,
            index=product_ids.copy(),
            columns=product_ids.copy(),
            dtype="float64",
        )

    # 欠損値の検証
    if user_item_matrix.isna().any().any():
        raise ValueError(
            "Matrix must not contain missing values"
        )

    # NumPy配列へ変換
    values = user_item_matrix.to_numpy(
        dtype="float64",
        copy=True,
    )

    # 無限大・負数の検証
    if not np.isfinite(values).all():
        raise ValueError(
            "Matrix scores must be finite"
        )

    if (values < 0).any():
        raise ValueError(
            "Matrix scores must be nonnegative"
        )

    # 商品間のコサイン類似度を計算
    similarity_values = cosine_similarity(
        values.T
    )

    # 浮動小数点数の計算誤差を補正
    similarity_values = np.clip(
        similarity_values,
        0.0,
        1.0,
    )

    # 商品ID付きのDataFrameに変換
    similarity_matrix = pd.DataFrame(
        similarity_values,
        index=product_ids.copy(),
        columns=product_ids.copy(),
        dtype="float64",
    )

    return similarity_matrix

def get_similar_products(
    db: Session,
    product_id: int,
    limit: int = 5,
) -> list[dict]:
    """
    商品ベース協調フィルタリングを使用して、
    指定された商品に類似する商品を取得する。

    推薦条件:
    - 対象商品自身を除外
    - 類似度が0より大きい商品
    - 販売中の商品
    - 在庫がある商品

    並び順:
    - 類似度の降順
    - 同点の場合は商品IDの昇順
    """

    # 商品IDの検証
    if (
        isinstance(product_id, bool)
        or not isinstance(product_id, Integral)
        or product_id <= 0
    ):
        raise ValueError(
            "Product ID must be a positive integer"
        )

    # 取得件数の検証
    if (
        isinstance(limit, bool)
        or not isinstance(limit, Integral)
        or not 1 <= limit <= 50
    ):
        raise ValueError(
            "Limit must be an integer between 1 and 50"
        )

    product_id = int(product_id)
    limit = int(limit)

    # 推薦元商品の存在・販売状態を確認
    target_stmt = (
        select(Product.id)
        .where(
            Product.id == product_id,
            Product.is_active.is_(True),
        )
    )

    target_id = db.execute(
        target_stmt
    ).scalar_one_or_none()

    if target_id is None:
        return []

    # ユーザー行動履歴の取得
    events = get_user_events(db)

    if events.empty:
        return []

    # 行動履歴の重み付け
    scored_events = calculate_event_scores(events)

    # ユーザー×商品行列の作成
    user_item_matrix = build_user_item_matrix(
        scored_events
    )

    # 対象商品に行動履歴がない場合
    if product_id not in user_item_matrix.columns:
        return []

    # 商品間のコサイン類似度計算
    similarity_matrix = calculate_item_similarity(
        user_item_matrix
    )

    # 対象商品に対する類似度を取得
    scores = similarity_matrix.loc[product_id]

    # 対象商品自身を除外
    scores = scores.drop(index=product_id)

    # 類似度が0より大きい商品に限定
    scores = scores[scores > 0]

    if scores.empty:
        return []

    # 類似度をPythonの辞書に変換
    score_by_product_id = {
        int(candidate_id): float(score)
        for candidate_id, score in scores.items()
    }

    candidate_ids = list(score_by_product_id)

    # 推薦可能な商品情報を一括取得
    stmt = (
        select(Product)
        .where(
            Product.id.in_(candidate_ids),
            Product.is_active.is_(True),
            Product.stock > 0,
        )
    )

    products = db.execute(stmt).scalars().all()

    # 類似度降順・商品ID昇順
    ranked_products = sorted(
        products,
        key=lambda product: (
            -score_by_product_id[product.id],
            product.id,
        ),
    )

    # 推薦結果の生成
    recommendations = []

    for product in ranked_products[:limit]:
        recommendations.append({
            "id": product.id,
            "category_id": product.category_id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "image_url": product.image_url,
            "is_active": product.is_active,
            "similarity_score": (
                score_by_product_id[product.id]
            ),
        })

    return recommendations