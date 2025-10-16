// Backend en Node.js con Express
const express = require('express');
const cors = require('cors');
const session = require('express-session');
const app = express();
const PORT = 3000;

// Middleware
app.use(cors({ origin: true, credentials: true }));
app.use(express.json());
app.use(session({
  secret: 'clave_secreta_segura',
  resave: false,
  saveUninitialized: true,
}));

app.get("/", (req,res) => {res.send("¡Servidor funcionando!");});


// Base de datos temporal (en memoria)
let ropa = [];
let idCounter = 1;

// Credenciales del administrador
const ADMIN_USER = {
  username: 'admin',
  password: 'admin123'
};

// Ruta para login
app.post('/api/login', (req, res) => {
  const { username, password } = req.body;
  if (username === ADMIN_USER.username && password === ADMIN_USER.password) {
    req.session.isAdmin = true;
    res.json({ success: true });
  } else {
    res.json({ success: false });
  }
});

// Ruta pública para obtener ropa
app.get('/api/ropa', (req, res) => {
  res.json(ropa);
});

// Middleware de protección
function soloAdmin(req, res, next) {
  if (req.session.isAdmin) {
    next();
  } else {
    res.status(403).json({ error: 'No autorizado' });
  }
}

// Ruta para agregar ropa (solo admin)
app.post('/api/ropa', soloAdmin, (req, res) => {
  const { nombre, imagen, precio, descripcion } = req.body;
  const nuevaPrenda = { id: String(idCounter++), nombre, imagen, precio, descripcion };
  ropa.push(nuevaPrenda);
  res.json({ success: true });
});

// Ruta para eliminar ropa (solo admin)
app.delete('/api/ropa/:id', soloAdmin, (req, res) => {
  const id = req.params.id;
  ropa = ropa.filter(item => item.id !== id);
  res.json({ success: true });
});

// Iniciar servidor
app.listen(PORT, () => {
  console.log(`Servidor backend escuchando en http://localhost:${PORT}`);
});


