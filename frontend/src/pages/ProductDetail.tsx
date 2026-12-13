import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { useCart } from "../hooks/useCart";
import { recordProductView } from "../api/events";
import SimilarProducts from "../components/SimilarProducts";

import {
  getProduct,
  type Product,
} from "../api/products";

// React開発モードでの短時間の重複記録を抑制
const recentViews = new Map<string, number>();

const VIEW_DEDUP_MS = 3000;

function ProductDetail() {
  const { productId } = useParams();

  const { addToCart } = useCart();

  const [product, setProduct] =
    useState<Product | null>(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] =
    useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadProduct() {
      const id = Number(productId);

      setLoading(true);
      setError(null);
      setProduct(null);

      if (!Number.isInteger(id) || id <= 0) {
        setError("商品IDが正しくありません");
        setLoading(false);
        return;
      }

      try {
        const data = await getProduct(id);

        if (cancelled) return;

        setProduct(data);

        const accessToken =
          localStorage.getItem("access_token");

        if (accessToken) {
          // 同じトークン・商品への短時間の重複送信を防ぐ
          const viewKey = `${accessToken}:${id}`;

          const now = Date.now();

          const lastViewed = recentViews.get(viewKey);

          if (
            lastViewed === undefined ||
            now - lastViewed >= VIEW_DEDUP_MS
          ) {
            recentViews.set(viewKey, now);

            recordProductView(id, accessToken).catch(
              (err) => {
                console.error(
                  "閲覧履歴の記録に失敗しました",
                  err,
                );

                recentViews.delete(viewKey);
              },
            );
          }
        }
      } catch (err) {
        if (cancelled) return;

        console.error(err);

        setError("商品が見つかりませんでした");
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadProduct();

    return () => {
      cancelled = true;
    };
  }, [productId]);

  if (
    loading ||
    (product !== null &&
      product.id !== Number(productId))
  ) {
    return <p>読み込み中...</p>;
  }

  if (error || !product) {
    return (
      <main className="container">
        <p>
          {error ?? "商品が見つかりませんでした"}
        </p>

        <Link to="/">商品一覧へ戻る</Link>
      </main>
    );
  }

  return (
    <main className="container">
      <Link to="/">← 商品一覧へ戻る</Link>

      <article className="product-detail">
        {product.image_url && (
          <img
            className="product-image"
            src={product.image_url}
            alt={product.name}
          />
        )}

        <h1>{product.name}</h1>

        <p className="price">
          ¥{Number(product.price).toLocaleString()}
        </p>

        {product.description && (
          <p>{product.description}</p>
        )}

        <p>在庫：{product.stock}</p>

        <button
          type="button"
          onClick={() => addToCart(product)}
          disabled={product.stock <= 0}
        >
          {product.stock > 0
            ? "カートに入れる"
            : "在庫切れ"}
        </button>
      </article>

      <SimilarProducts
        productId={product.id}
        limit={5}
      />
    </main>
  );
}

export default ProductDetail;