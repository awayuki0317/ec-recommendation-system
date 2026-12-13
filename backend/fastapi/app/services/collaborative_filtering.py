import pandas as pd

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import UserEvent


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