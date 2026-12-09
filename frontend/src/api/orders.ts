const API_BASE_URL = "http://localhost:8000";

export type OrderItemCreate = {
  product_id: number;
  quantity: number;
};

export type OrderResponse = {
  id: number;
  user_id: number;
  total_amount: string;
  status: string;
  created_at: string;
  items: {
    id: number;
    product_id: number;
    quantity: number;
    unit_price: string;
  }[];
};

export async function createOrder(
  items: OrderItemCreate[],
  accessToken: string,
): Promise<OrderResponse> {
  const response = await fetch(`${API_BASE_URL}/orders`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${accessToken}`,
    },
    body: JSON.stringify({ items }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      typeof error?.detail === "string"
        ? error.detail
        : "注文処理に失敗しました",
    );
  }

  return response.json();
}

export async function getMyOrders(
    accessToken: string,
  ): Promise<OrderResponse[]> {
    const response = await fetch(`${API_BASE_URL}/orders/me`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    });
  
    if (!response.ok) {
      throw new Error("注文履歴の取得に失敗しました");
    }
  
    return response.json();
  }