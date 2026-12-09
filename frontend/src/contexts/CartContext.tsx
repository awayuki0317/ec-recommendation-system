import {
    createContext,
    useContext,
    useState,
  } from "react";
  import type { ReactNode } from "react";
  
  import type { Product } from "../api/products";
  
  
  export type CartItem = {
    product: Product;
    quantity: number;
  };
  
  type CartContextType = {
    items: CartItem[];
    addToCart: (product: Product) => void;
    removeFromCart: (productId: number) => void;
    updateQuantity: (
      productId: number,
      quantity: number,
    ) => void;
    clearCart: () => void;
    totalQuantity: number;
    totalPrice: number;
  };
  
  
  const CartContext = createContext<CartContextType | undefined>(
    undefined,
  );
  
  
  export function CartProvider({
    children,
  }: {
    children: ReactNode;
  }) {
    const [items, setItems] = useState<CartItem[]>([]);
  
    function addToCart(product: Product) {
      setItems((currentItems) => {
        const existingItem = currentItems.find(
          (item) => item.product.id === product.id,
        );
  
        if (existingItem) {
          return currentItems.map((item) =>
            item.product.id === product.id
              ? {
                  ...item,
                  quantity: item.quantity + 1,
                }
              : item,
          );
        }
  
        return [
          ...currentItems,
          {
            product,
            quantity: 1,
          },
        ];
      });
    }
  
    function removeFromCart(productId: number) {
      setItems((currentItems) =>
        currentItems.filter(
          (item) => item.product.id !== productId,
        ),
      );
    }
  
    function updateQuantity(
      productId: number,
      quantity: number,
    ) {
      if (quantity <= 0) {
        removeFromCart(productId);
        return;
      }
  
      setItems((currentItems) =>
        currentItems.map((item) =>
          item.product.id === productId
            ? {
                ...item,
                quantity,
              }
            : item,
        ),
      );
    }
  
    function clearCart() {
      setItems([]);
    }
  
    const totalQuantity = items.reduce(
      (total, item) => total + item.quantity,
      0,
    );
  
    const totalPrice = items.reduce(
      (total, item) =>
        total +
        Number(item.product.price) * item.quantity,
      0,
    );
  
    return (
      <CartContext.Provider
        value={{
          items,
          addToCart,
          removeFromCart,
          updateQuantity,
          clearCart,
          totalQuantity,
          totalPrice,
        }}
      >
        {children}
      </CartContext.Provider>
    );
  }
  
  
  export function useCart() {
    const context = useContext(CartContext);
  
    if (context === undefined) {
      throw new Error(
        "useCart must be used within a CartProvider",
      );
    }
  
    return context;
  }