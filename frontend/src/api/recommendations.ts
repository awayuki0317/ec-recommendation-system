import type { Product } from "./products";

const API_BASE_URL = "http://localhost:8000";

export type PopularProduct = Product & {
  view_count: number;
  purchase_count: number;
  purchase_quantity: number;
  popularity_score: number;
};

export async function getPopularProducts(
  limit: number = 5,
  signal?: AbortSignal
): Promise<PopularProduct[]> {
  const response = await fetch(
    `${API_BASE_URL}/recommendations/popular?limit=${limit}`,
    { signal }
  );

  if (!response.ok) {
    throw new Error("人気商品の取得に失敗しました");
  }

  return response.json();
}