import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { createOrder } from "../api/orders";
import { useCart } from "../contexts/CartContext";

function Cart() {
  const navigate = useNavigate();

  const {
    items,
    removeFromCart,
    updateQuantity,
    clearCart,
    totalPrice,
  } = useCart();

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function handleCheckout() {
    if (isSubmitting) return;

    const accessToken = localStorage.getItem("access_token");

    if (!accessToken) {
      navigate("/login");
      return;
    }

    setIsSubmitting(true);
    setError("");

    try {
      const orderItems = items.map((item) => ({
        product_id: item.product.id,
        quantity: item.quantity,
      }));

      const order = await createOrder(orderItems, accessToken);

      clearCart();

      navigate("/order-complete", {
        state: { order },
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "注文処理に失敗しました",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  if (items.length === 0) {
    return (
      <main className="container">
        <h1>カート</h1>
        <p>カートに商品がありません。</p>
        <Link to="/">商品一覧へ戻る</Link>
      </main>
    );
  }

  return (
    <main className="container">
      <h1>カート</h1>

      <div className="cart-items">
        {items.map((item) => (
          <article className="cart-item" key={item.product.id}>
            <div>
              <h2>
                <Link to={`/products/${item.product.id}`}>
                  {item.product.name}
                </Link>
              </h2>

              <p>
                単価：
                ¥{Number(item.product.price).toLocaleString()}
              </p>
            </div>

            <div className="cart-quantity">
              <label>
                数量
                <input
                  type="number"
                  min="1"
                  max={item.product.stock}
                  value={item.quantity}
                  disabled={isSubmitting}
                  onChange={(event) => {
                    updateQuantity(
                      item.product.id,
                      Number(event.target.value),
                    );
                  }}
                />
              </label>
            </div>

            <p className="price">
              小計：
              ¥{(
                Number(item.product.price) * item.quantity
              ).toLocaleString()}
            </p>

            <button
              type="button"
              disabled={isSubmitting}
              onClick={() => removeFromCart(item.product.id)}
            >
              削除
            </button>
          </article>
        ))}
      </div>

      <section className="cart-summary">
        <h2>合計：¥{totalPrice.toLocaleString()}</h2>

        {error && <p role="alert">{error}</p>}

        <button
          type="button"
          onClick={handleCheckout}
          disabled={isSubmitting}
        >
          {isSubmitting ? "注文処理中..." : "購入手続きへ"}
        </button>
      </section>
    </main>
  );
}

export default Cart;