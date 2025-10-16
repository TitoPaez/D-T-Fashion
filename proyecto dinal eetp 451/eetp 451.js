import React, { createContext, useContext, useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from "react-router-dom";
import axios from "axios";
import { Card, CardContent } from "@/components/ui/card";

const CartContext = createContext();
const AuthContext = createContext();

const Home = () => {
  const { addToCart } = useContext(CartContext);
  const [products, setProducts] = useState([]);

  useEffect(() => {
    axios.get("http://localhost:5000/products")
      .then(res => setProducts(res.data))
      .catch(err => console.error("Error al cargar productos:", err));
  }, []);

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6 p-4">
      {products.map((product) => (
        <Card key={product.id} className="rounded-2xl shadow-md">
          <img src={product.image} alt={product.name} className="rounded-t-2xl" />
          <CardContent>
            <h2 className="text-xl font-semibold">{product.name}</h2>
            <p className="text-gray-600 mb-2">{product.price}</p>
            <button
              onClick={() => addToCart(product)}
              className="bg-black text-white px-4 py-2 rounded-full"
            >
              Agregar al carrito
            </button>
          </CardContent>
        </Card>
      ))}
    </div>
  );
};

const Navbar = () => {
  const { cart } = useContext(CartContext);
  const { user, logout } = useContext(AuthContext);
  return (
    <nav className="flex justify-between items-center p-4 border-b">
      <h1 className="text-2xl font-bold">D&T Fashion</h1>
      <ul className="flex gap-6 items-center">
        <li><Link to="/">Inicio</Link></li>
        <li><Link to="/hombre">Hombre</Link></li>
        <li><Link to="/mujer">Mujer</Link></li>
        <li><Link to="/bolsos">Bolsos</Link></li>
        <li><Link to="/carrito">Carrito ({cart.length})</Link></li>
        {user ? (
          <>
            <li className="text-sm text-gray-600">Hola, {user}</li>
            <li><button onClick={logout} className="text-red-600">Cerrar sesión</button></li>
          </>
        ) : (
          <>
            <li><Link to="/login">Iniciar sesión</Link></li>
            <li><Link to="/registro">Registrarse</Link></li>
          </>
        )}
      </ul>
    </nav>
  );
};

const Page = ({ title }) => (
  <div className="p-4">
    <h2 className="text-2xl font-semibold mb-4">{title}</h2>
    <p>Productos próximamente...</p>
  </div>
);

const Cart = () => {
  const { cart, removeFromCart } = useContext(CartContext);
  return (
    <div className="p-4">
      <h2 className="text-2xl font-semibold mb-4">Carrito de Compras</h2>
      {cart.length === 0 ? (
        <p>Tu carrito está vacío.</p>
      ) : (
        <ul className="space-y-4">
          {cart.map((item, index) => (
            <li key={index} className="flex items-center gap-4 border p-2 rounded-xl">
              <img src={item.image} alt={item.name} className="w-20 rounded-lg" />
              <div className="flex-1">
                <h3 className="font-semibold">{item.name}</h3>
                <p className="text-gray-600">{item.price}</p>
              </div>
              <button
                onClick={() => removeFromCart(index)}
                className="text-red-500 hover:underline"
              >
                Eliminar
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

const Login = () => {
  const { login } = useContext(AuthContext);
  const [username, setUsername] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!username.trim()) return;

    try {
      const res = await axios.get(`http://localhost:5000/users?name=${username}`);
      if (res.data.length > 0) {
        login(username);
        navigate("/");
      } else {
        alert("Usuario no encontrado. Por favor regístrate primero.");
      }
    } catch (error) {
      console.error("Error durante el login:", error);
    }
  };

  return (
    <div className="p-4 max-w-sm mx-auto">
      <h2 className="text-xl font-semibold mb-4">Iniciar sesión</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Nombre de usuario"
          className="w-full border p-2 rounded"
        />
        <button type="submit" className="w-full bg-black text-white p-2 rounded">
          Entrar
        </button>
      </form>
    </div>
  );
};

const Registro = () => {
  const { login } = useContext(AuthContext);
  const [username, setUsername] = useState("");
  const navigate = useNavigate();

  const handleRegistro = async (e) => {
    e.preventDefault();
    if (!username.trim()) return;

    try {
      const res = await axios.get(`http://localhost:5000/users?name=${username}`);
      if (res.data.length > 0) {
        alert("El usuario ya existe. Inicia sesión.");
      } else {
        await axios.post("http://localhost:5000/users", { name: username });
        login(username);
        navigate("/");
      }
    } catch (error) {
      console.error("Error durante el registro:", error);
    }
  };

  return (
    <div className="p-4 max-w-sm mx-auto">
      <h2 className="text-xl font-semibold mb-4">Registrarse</h2>
      <form onSubmit={handleRegistro} className="space-y-4">
        <input
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Nombre de usuario"
          className="w-full border p-2 rounded"
        />
        <button type="submit" className="w-full bg-black text-white p-2 rounded">
          Registrarse
        </button>
      </form>
    </div>
  );
};

export default function App() {
  const [cart, setCart] = useState([]);
  const [user, setUser] = useState(localStorage.getItem("user") || "");

  const addToCart = (product) => {
    setCart([...cart, product]);
  };

  const removeFromCart = (index) => {
    const newCart = [...cart];
    newCart.splice(index, 1);
    setCart(newCart);
  };

  const login = (username) => {
    setUser(username);
    localStorage.setItem("user", username);
  };

  const logout = () => {
    setUser("");
    localStorage.removeItem("user");
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      <CartContext.Provider value={{ cart, addToCart, removeFromCart }}>
        <Router>
          <div className="min-h-screen flex flex-col">
            <Navbar />
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/hombre" element={<Page title="Colección Hombre" />} />
              <Route path="/mujer" element={<Page title="Colección Mujer" />} />
              <Route path="/bolsos" element={<Page title="Colección Bolsos" />} />
              <Route path="/carrito" element={<Cart />} />
              <Route path="/login" element={<Login />} />
              <Route path="/registro" element={<Registro />} />
            </Routes>
            <footer className="mt-auto p-4 border-t text-center text-gray-500">
              © 2025 D&T Fashion. Todos los derechos reservados.
            </footer>
          </div>
        </Router>
      </CartContext.Provider>
    </AuthContext.Provider>
  );
}
