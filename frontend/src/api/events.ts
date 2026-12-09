const API_BASE_URL = "http://localhost:8000";

export async function recordProductView(
  productId: number,
  accessToken: string,
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/events/view/${productId}`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
      },
    },
  );

  if (!response.ok) {
    throw new Error("閲覧履歴の記録に失敗しました");
  }
}