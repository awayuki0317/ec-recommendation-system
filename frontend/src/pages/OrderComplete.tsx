import { Link, useLocation } from "react-router-dom";
import type { OrderResponse } from "../api/orders";

function OrderComplete() {
  const location = useLocation();

  const order = (
    location.state as { order?: OrderResponse } | null
  )?.order;

  if (!order) {
    return (
      <main className="container">
        <h1>注文情報がありません</h1>
        <p>注文完了情報を表示できませんでした。</p>
        <Link to="/">商品一覧へ戻る</Link>
      </main>
    );
  }

  return (
    <main className="container">
      <h1>ご注文ありがとうございます！</h1>

      <p>注文が正常に完了しました。</p>

      <section>
        <h2>注文情報</h2>

        <p>注文番号：{order.id}</p>

        <p>
          合計金額：
          ¥{Number(order.total_amount).toLocaleString()}
        </p>

        <p>注文ステータス：{order.status}</p>
      </section>

      <Link to="/">商品一覧へ戻る</Link>
    </main>
  );
}

export default OrderComplete;