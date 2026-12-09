import random
from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Category, Product


# 再現性を確保するための乱数生成器
rng = random.Random(42)


# カテゴリ別の商品データ
PRODUCT_DATA = {
    "バス・洗面用品": [
        ("泡ハンドソープ", 498),
        ("ボディソープ", 798),
        ("シャンプー", 1280),
        ("コンディショナー", 1280),
        ("バスタオル", 1980),
        ("フェイスタオル", 680),
        ("歯ブラシ", 298),
        ("歯磨き粉", 398),
        ("洗面コップ", 450),
        ("バスマット", 1480),
    ],
    "キッチン用品": [
        ("フライパン", 2980),
        ("片手鍋", 2480),
        ("まな板", 1280),
        ("包丁", 3980),
        ("計量カップ", 580),
        ("保存容器セット", 1480),
        ("シリコンヘラ", 680),
        ("キッチンばさみ", 980),
        ("食器用スポンジ", 298),
        ("水切りラック", 2980),
    ],
    "掃除用品": [
        ("フロアワイパー", 1580),
        ("掃除用クロス", 498),
        ("浴室用洗剤", 398),
        ("トイレ用洗剤", 348),
        ("ガラスクリーナー", 498),
        ("粘着クリーナー", 780),
        ("ハンディモップ", 980),
        ("掃除用ブラシ", 580),
        ("ゴミ袋セット", 398),
        ("ほうき・ちりとりセット", 1980),
    ],
    "洗濯用品": [
        ("液体洗濯洗剤", 698),
        ("柔軟剤", 798),
        ("洗濯ネット", 398),
        ("洗濯用ハンガー", 980),
        ("ランドリーバスケット", 1980),
        ("衣類用漂白剤", 498),
        ("おしゃれ着用洗剤", 598),
        ("洗濯ばさみセット", 298),
        ("衣類用消臭ミスト", 698),
        ("物干しスタンド", 3980),
    ],
    "収納用品": [
        ("収納ボックス", 1480),
        ("衣装ケース", 2980),
        ("木製ハンガー", 980),
        ("引き出し収納ケース", 1980),
        ("ファイルボックス", 680),
        ("小物収納ケース", 498),
        ("収納バスケット", 1280),
        ("アクセサリーケース", 1980),
        ("布製収納バッグ", 980),
        ("シューズラック", 3980),
    ],
    "インテリア": [
        ("クッション", 1980),
        ("クッションカバー", 980),
        ("掛け時計", 2980),
        ("テーブルランプ", 4980),
        ("ラグマット", 5980),
        ("ブランケット", 2980),
        ("フラワーベース", 1980),
        ("アートフレーム", 2480),
        ("ルームフレグランス", 2980),
        ("ティッシュケース", 1480),
    ],
    "美容・スキンケア": [
        ("保湿化粧水", 1480),
        ("保湿乳液", 1680),
        ("洗顔フォーム", 980),
        ("クレンジングジェル", 1280),
        ("保湿美容液", 2980),
        ("フェイスクリーム", 2480),
        ("日焼け止め", 1680),
        ("ハンドクリーム", 980),
        ("リップクリーム", 498),
        ("フェイスマスク", 780),
    ],
    "ヘルスケア": [
        ("不織布マスク", 698),
        ("デジタル体温計", 1980),
        ("絆創膏セット", 398),
        ("冷却ジェルシート", 598),
        ("湯たんぽ", 1980),
        ("アイマスク", 980),
        ("ネックピロー", 2480),
        ("耳栓セット", 498),
        ("携帯用ティッシュ", 298),
        ("救急用品収納ケース", 1480),
    ],
    "文房具": [
        ("A5ノート", 398),
        ("ボールペン", 198),
        ("シャープペンシル", 398),
        ("蛍光ペンセット", 598),
        ("付箋セット", 398),
        ("ペンケース", 980),
        ("クリアファイル", 298),
        ("卓上カレンダー", 980),
        ("手帳", 1980),
        ("デスクオーガナイザー", 1480),
    ],
    "生活雑貨": [
        ("エコバッグ", 980),
        ("折りたたみ傘", 2480),
        ("ステンレスボトル", 2980),
        ("マグカップ", 1280),
        ("トートバッグ", 1980),
        ("携帯用ポーチ", 980),
        ("スリッパ", 1480),
        ("キーケース", 1980),
        ("ミニミラー", 680),
        ("旅行用収納ポーチ", 1480),
    ],
}


def seed_products():
    db = SessionLocal()

    created_categories = 0
    created_products = 0
    skipped_products = 0

    try:
        for category_name, products in PRODUCT_DATA.items():

            # 既存カテゴリを検索
            category = db.scalar(
                select(Category).where(
                    Category.name == category_name
                )
            )

            # 存在しなければ作成
            if category is None:
                category = Category(name=category_name)

                db.add(category)
                db.flush()

                created_categories += 1

            # カテゴリに属する商品を登録
            for product_name, price in products:

                # 同一カテゴリ・同一商品名の重複を確認
                existing_product = db.scalar(
                    select(Product).where(
                        Product.name == product_name,
                        Product.category_id == category.id,
                    )
                )

                if existing_product is not None:
                    skipped_products += 1
                    continue

                product = Product(
                    category_id=category.id,
                    name=product_name,
                    description=(
                        f"毎日の暮らしに便利な{product_name}です。"
                    ),
                    price=Decimal(str(price)),
                    stock=rng.randint(50, 200),
                    image_url=None,
                    is_active=True,
                )

                db.add(product)
                db.flush()

                created_products += 1

        # すべてのデータをまとめて保存
        db.commit()

        print("Seed completed successfully.")
        print(f"Created categories: {created_categories}")
        print(f"Created products: {created_products}")
        print(f"Skipped products: {skipped_products}")

    except Exception:
        db.rollback()
        print("Seed failed. Changes rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_products()