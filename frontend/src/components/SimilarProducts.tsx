import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getSimilarProducts,
  type SimilarProduct,
} from "../api/recommendations";

type SimilarProductsProps = {
  productId: number;
  limit?: number;
};

type RecommendationState =
  | {
      status: "loading";
    }
  | {
      status: "success";
      products: SimilarProduct[];
    }
  | {
      status: "error";
      message: string;
    };

function SimilarProductsContent({
  productId,
  limit = 5,
}: SimilarProductsProps) {
  const [state, setState] =
    useState<RecommendationState>({
      status: "loading",
    });

  useEffect(() => {
    const controller = new AbortController();

    async function loadSimilarProducts() {
      try {
        const data = await getSimilarProducts(
          productId,
          limit,
          controller.signal,
        );

        if (!controller.signal.aborted) {
          setState({
            status: "success",
            products: data,
          });
        }
      } catch (err) {
        if (controller.signal.aborted) return;

        console.error(
          "類似商品の取得に失敗しました",
          err,
        );

        setState({
          status: "error",
          message: "おすすめ商品の取得に失敗しました。",
        });
      }
    }

    loadSimilarProducts();

    return () => {
      controller.abort();
    };
  }, [productId, limit]);

  return (
    <section
      className="popular-section similar-section"
      aria-labelledby="similar-heading"
      aria-busy={state.status === "loading"}
    >
      <div className="popular-heading">
        <span className="popular-eyebrow">
          RELATED PRODUCTS
        </span>

        <h2 id="similar-heading">
          こちらの商品もおすすめ
        </h2>

        <p>
          閲覧・購入履歴に基づくおすすめ商品
        </p>
      </div>

      {state.status === "loading" ? (
        <p role="status">
          おすすめ商品を読み込み中...
        </p>
      ) : state.status === "error" ? (
        <p className="error-message" role="alert">
          {state.message}
        </p>
      ) : state.products.length === 0 ? (
        <p role="status">
          現在、おすすめ商品はありません。
        </p>
      ) : (
        <div className="popular-grid">
          {state.products.map((product) => (
            <article
              className="popular-card"
              key={product.id}
            >
              <Link
                className="popular-product-link"
                to={`/products/${product.id}`}
              >
                <div className="popular-image-wrapper">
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
                    ¥
                    {Number(
                      product.price,
                    ).toLocaleString("ja-JP")}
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

function SimilarProducts({
  productId,
  limit = 5,
}: SimilarProductsProps) {
  return (
    <SimilarProductsContent
      key={`${productId}:${limit}`}
      productId={productId}
      limit={limit}
    />
  );
}

export default SimilarProducts;