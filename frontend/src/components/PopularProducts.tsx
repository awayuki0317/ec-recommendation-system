import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getPopularProducts,
  type PopularProduct,
} from "../api/recommendations";

type PopularProductsProps = {
  limit?: number;
};

function PopularProducts({
  limit = 5,
}: PopularProductsProps) {
  const [products, setProducts] = useState<PopularProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    async function loadPopularProducts() {
      setLoading(true);
      setError(null);

      try {
        const data = await getPopularProducts(
          limit,
          controller.signal
        );

        if (!controller.signal.aborted) {
          setProducts(data);
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        console.error(err);
        setError("人気商品の取得に失敗しました");
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadPopularProducts();

    return () => {
      controller.abort();
    };
  }, [limit]);

  return (
    <section
      className="popular-section"
      aria-labelledby="popular-heading"
    >
      <div className="popular-heading">
        <span className="popular-eyebrow">
          POPULAR ITEMS
        </span>

        <h2 id="popular-heading">
          人気商品ランキング
        </h2>

        <p>
          みんなが閲覧・購入している人気商品
        </p>
      </div>

      {loading ? (
        <p role="status">人気商品を読み込み中...</p>
      ) : error ? (
        <p className="error-message" role="alert">
          {error}
        </p>
      ) : products.length === 0 ? (
        <p>現在、おすすめ商品はありません。</p>
      ) : (
        <div className="popular-grid">
          {products.map((product, index) => (
            <article
              className="popular-card"
              key={product.id}
            >
              <Link
                className="popular-product-link"
                to={`/products/${product.id}`}
              >
                <div className="popular-image-wrapper">
                  <span
                    className={`popular-rank rank-${index + 1}`}
                  >
                    No. {index + 1}
                  </span>

                  {product.image_url ? (
                    <img
                      className="popular-image"
                      src={product.image_url}
                      alt={product.name}
                      loading="lazy"
                    />
                  ) : (
                    <div className="popular-placeholder">
                      NO IMAGE
                    </div>
                  )}
                </div>

                <div className="popular-card-body">
                  <h3>{product.name}</h3>

                  <p className="popular-price">
                    ¥{Number(product.price).toLocaleString("ja-JP")}
                  </p>

                  <span className="popular-detail-link">
                    商品詳細を見る
                  </span>
                </div>
              </Link>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

export default PopularProducts;