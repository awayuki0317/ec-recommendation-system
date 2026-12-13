import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getProducts,
  type Product,
} from "../api/products";

import PopularProducts from "../components/PopularProducts";

function ProductList() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadProducts() {
      try {
        const data = await getProducts();

        if (!cancelled) {
          setProducts(data);
        }
      } catch (err) {
        if (cancelled) return;

        console.error(err);
        setError("商品の取得に失敗しました");
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadProducts();

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="container">
      <h1>商品一覧</h1>

      <PopularProducts limit={5} />

      <section
        className="catalog-section"
        aria-labelledby="catalog-heading"
      >
        <h2 id="catalog-heading">
          すべての商品
        </h2>

        {loading ? (
          <p role="status">読み込み中...</p>
        ) : error ? (
          <p className="error-message" role="alert">
            {error}
          </p>
        ) : products.length === 0 ? (
          <p>現在、商品はありません。</p>
        ) : (
          <div className="product-grid">
            {products.map((product) => (
              <article
                className="product-card"
                key={product.id}
              >
                {product.image_url && (
                  <img
                    className="product-image"
                    src={product.image_url}
                    alt={product.name}
                    loading="lazy"
                  />
                )}

                <h3>{product.name}</h3>

                {product.description && (
                  <p>{product.description}</p>
                )}

                <p className="price">
                  ¥{Number(product.price).toLocaleString("ja-JP")}
                </p>

                <p>在庫：{product.stock}</p>

                <Link to={`/products/${product.id}`}>
                  商品詳細を見る
                </Link>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

export default ProductList;