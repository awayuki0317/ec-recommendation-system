import { Route, Routes } from "react-router-dom";

import "./App.css";
import Login from "./pages/Login";
import ProductDetail from "./pages/ProductDetail";
import ProductList from "./pages/ProductList";
import Header from "./components/Header";
import Register from "./pages/Register";
import Cart from "./pages/Cart";
import OrderComplete from "./pages/OrderComplete";
import OrderHistory from "./pages/OrderHistory";

function App() {
  return (
    <>
      <Header />
  
      <Routes>
        <Route
          path="/"
          element={<ProductList />}
        />
  
        <Route
          path="/products/:productId"
          element={<ProductDetail />}
        />
  
        <Route
          path="/login"
          element={<Login />}
        />

        <Route
          path="/register"
          element={<Register />}
        />

        <Route
          path="/cart"
          element={<Cart />}
        />

        <Route
          path="/order-complete"
          element={<OrderComplete />}
        />

        <Route
          path="/orders"
          element={<OrderHistory />}
        />

      </Routes>
    </>
  );
}

export default App;