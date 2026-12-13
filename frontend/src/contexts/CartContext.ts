import { createContext } from "react";
import type { Product } from "../api/products";

export type CartItem = {
  product: Product;
  quantity: number;
};

export type CartContextType = {
  items: CartItem[];

  addToCart: (product: Product) => void;

  removeFromCart: (productId: number) => void;

  updateQuantity: (
    productId: number,
    quantity: number
  ) => void;

  clearCart: () => void;

  totalQuantity: number;

  totalPrice: number;
};

export const CartContext =
  createContext<CartContextType | undefined>(
    undefined
  );