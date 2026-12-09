import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, func

from app.database import SessionLocal
from app.models import Category, Product, User, UserEvent


USER_COUNT = 100
VIEW_COUNT = 50
PURCHASE_COUNT = 10
HISTORY_DAYS = 90
RANDOM_SEED = 42

PREFERRED_CATEGORIES = [
    "バス・洗面用品",
    "キッチン用品",
    "掃除用品",
    "洗濯用品",
    "収納用品",
    "インテリア",
    "美容・スキンケア",
    "ヘルスケア",
    "文房具",
    "生活雑貨",
]


def seed_events():
    db = SessionLocal()
    rng = random.Random(RANDOM_SEED)

    created_views = 0
    created_purchases = 0
    skipped_users = 0

    # 既存モデルに合わせてタイムゾーン情報を持たないUTC日時
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    try:
        # ダミーユーザーのメールアドレスを生成
        emails = [
            f"seed_user_{i:03d}@example.test"
            for i in range(1, USER_COUNT + 1)
        ]

        # ダミーユーザーのみ取得
        users = db.scalars(
            select(User)
            .where(User.email.in_(emails))
            .order_by(User.email)
        ).all()

        if len(users) != USER_COUNT:
            raise ValueError(
                f"Expected {USER_COUNT} seed users, "
                f"but found {len(users)}."
            )

        # カテゴリの取得
        categories = db.scalars(
            select(Category)
        ).all()

        category_map = {
            category.name: category.id
            for category in categories
        }

        # 必要なカテゴリの存在確認
        for category_name in PREFERRED_CATEGORIES:
            if category_name not in category_map:
                raise ValueError(
                    f"Category not found: {category_name}"
                )

        # 販売中かつ在庫のある商品を取得
        products = db.scalars(
            select(Product)
            .where(
                Product.is_active.is_(True),
                Product.stock > 0,
            )
            .order_by(Product.id)
        ).all()

        if not products:
            raise ValueError("No available products found.")

        for user in users:

            # 既存イベントがあるユーザーはスキップ
            existing_count = db.scalar(
                select(func.count(UserEvent.id))
                .where(UserEvent.user_id == user.id)
            )

            if existing_count > 0:
                skipped_users += 1
                continue

            # メールアドレスからユーザー番号を取得
            user_number = int(
                user.email.split("@")[0].split("_")[-1]
            )

            # 10人ごとに好みのカテゴリを設定
            category_index = (user_number - 1) // 10

            preferred_category = PREFERRED_CATEGORIES[
                category_index
            ]

            preferred_category_id = category_map[
                preferred_category
            ]

            # 好みの商品とその他の商品に分類
            preferred_products = [
                product
                for product in products
                if product.category_id == preferred_category_id
            ]

            other_products = [
                product
                for product in products
                if product.category_id != preferred_category_id
            ]

            if not preferred_products or not other_products:
                raise ValueError(
                    f"Insufficient products: {preferred_category}"
                )

            viewed_events = []

            # 閲覧履歴の生成
            for _ in range(VIEW_COUNT):

                if rng.random() < 0.7:
                    product = rng.choice(preferred_products)
                else:
                    product = rng.choice(other_products)

                # 購入日時を後から設定できるように
                # 閲覧日時は過去90日〜1日前とする
                viewed_at = now - timedelta(
                    seconds=rng.randint(
                        86400,
                        HISTORY_DAYS * 86400,
                    )
                )

                event = UserEvent(
                    user_id=user.id,
                    product_id=product.id,
                    event_type="view",
                    quantity=None,
                    created_at=viewed_at,
                )

                db.add(event)

                viewed_events.append(
                    (product, viewed_at)
                )

                created_views += 1

            # 閲覧済み商品をカテゴリ別に分類
            preferred_views = [
                item
                for item in viewed_events
                if item[0].category_id == preferred_category_id
            ]

            other_views = [
                item
                for item in viewed_events
                if item[0].category_id != preferred_category_id
            ]

            # 購入履歴の生成
            for _ in range(PURCHASE_COUNT):

                if preferred_views and (
                    not other_views or rng.random() < 0.8
                ):
                    product, viewed_at = rng.choice(
                        preferred_views
                    )
                else:
                    product, viewed_at = rng.choice(
                        other_views
                    )

                # 閲覧から1分〜24時間後に購入
                purchased_at = viewed_at + timedelta(
                    seconds=rng.randint(60, 86400)
                )

                event = UserEvent(
                    user_id=user.id,
                    product_id=product.id,
                    event_type="purchase",
                    quantity=rng.randint(1, 3),
                    created_at=purchased_at,
                )

                db.add(event)

                created_purchases += 1

            if user_number % 10 == 0:
                print(
                    f"Prepared events through user "
                    f"{user_number}/{USER_COUNT}...",
                    flush=True,
                )

        # すべてのイベントを保存
        db.commit()

        print("Seed completed successfully.")
        print(f"Created views: {created_views}")
        print(f"Created purchases: {created_purchases}")
        print(f"Skipped users: {skipped_users}")
        print(
            f"Total created events: "
            f"{created_views + created_purchases}"
        )

    except Exception:
        db.rollback()
        print("Seed failed. Changes rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_events()