import secrets

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


USER_COUNT = 100
EMAIL_DOMAIN = "example.test"


def seed_users():
    db = SessionLocal()

    created_users = 0
    skipped_users = 0

    try:
        for i in range(1, USER_COUNT + 1):

            # メールアドレスを生成
            email = f"seed_user_{i:03d}@{EMAIL_DOMAIN}"

            # 既存ユーザーの確認
            existing_user = db.scalar(
                select(User).where(
                    User.email == email
                )
            )

            if existing_user is not None:
                skipped_users += 1
                continue

            # ランダムなパスワードを生成
            password = secrets.token_urlsafe(32)

            # ユーザーを作成
            user = User(
                email=email,
                password_hash=hash_password(password),
                is_active=True,
            )

            db.add(user)
            db.flush()

            created_users += 1

            # 10人ごとに進捗を表示
            if created_users % 10 == 0:
                print(
                    f"Prepared {created_users} users...",
                    flush=True,
                )

        # すべてのユーザーを保存
        db.commit()

        print("Seed completed successfully.")
        print(f"Created users: {created_users}")
        print(f"Skipped users: {skipped_users}")

    except Exception:
        db.rollback()
        print("Seed failed. Changes rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_users()