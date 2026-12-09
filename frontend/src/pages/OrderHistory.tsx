import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { getMyOrders } from "../api/orders";
import type { OrderResponse } from "../api/orders";

function OrderHistory() {
  const navigate = useNavigate();

  const [orders, setOrders] = useState<OrderResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const accessToken = localStorage.getItem("access_token");

    if (!accessToken) {
      navigate("/login");
      return;
    }

    let cancelled = false;

    async function loadOrders(token: string) {
      try {
        const data = await getMyOrders(token);

        if (!cancelled) {
          setOrders(data);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "注文履歴の取得に失敗しました",
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadOrders(accessToken);

    return () => {
      cancelled = true;
    };
  }, [navigate]);

  if (loading) {
    return (
      <main className="container">
        <p>注文履歴を読み込み中...</p>
      </main>
    );
  }

  if (error) {
    return (
      <main className="container">
        <h1>注文履歴</h1>
        <p role="alert">{error}</p>
      </main>
    );
  }

  return (
    <main className="container">
      <h1>注文履歴</h1>

      {orders.length === 0 ? (
        <p>まだ注文履歴がありません。</p>
      ) : (
        <div className="cart-items">
          {orders.map((order) => (
            <article className="cart-item" key={order.id}>
              <div>
                <h2>注文 #{order.id}</h2>

                <p>
                  注文日時：
                  {new Date(order.created_at).toLocaleString(
                    "ja-JP",
                  )}
                </p>

                <p>
                  注文状況：
                  {order.status === "completed"
                    ? "完了"
                    : order.status}
                </p>

                <h3>注文商品</h3>

                <ul>
                  {order.items.map((item) => (
                    <li key={item.id}>
                      <Link to={`/products/${item.product_id}`}>
                        商品ID：{item.product_id}
                      </Link>
                      {" × "}
                      {item.quantity}個
                      {" — "}
                      ¥{(
                        Number(item.unit_price) * item.quantity
                      ).toLocaleString()}
                    </li>
                  ))}
                </ul>

                <p>
                  <strong>
                    合計：
                    ¥{Number(
                      order.total_amount,
                    ).toLocaleString()}
                  </strong>
                </p>
              </div>
            </article>
          ))}
        </div>
      )}

      <p>
        <Link to="/">商品一覧へ戻る</Link>
      </p>
    </main>
  );
}

export default OrderHistory;