import numpy as np
import pandas as pd

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserEvent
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