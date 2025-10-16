let ropa = [
  { nombre: "Campera de cuero", imagen: "https://via.placeholder.com/200x250?text=Campera" },
  { nombre: "Pantalón elegante", imagen: "https://via.placeholder.com/200x250?text=Pantalon" },
];

const galeria = document.getElementById("ropaGaleria");
const admin = true; // solo vos como admin

function cargarRopa() {
  galeria.innerHTML = "";
  ropa.forEach((item, index) => {
    const div = document.createElement("div");
    div.className = "gallery-item";
    div.innerHTML = `
      <img src="${item.imagen}" alt="${item.nombre}">
      <h3>${item.nombre}</h3>
      ${admin ? `<button onclick="eliminarPrenda(${index})">Eliminar</button>` : ""}
    `;
    galeria.appendChild(div);
  });
  document.getElementById("adminControls").style.display = admin ? "block" : "none";
}

function mostrarFormulario() {
  const form = document.getElementById("formularioAgregar");
  form.style.display = form.style.display === "none" ? "block" : "none";
}

function agregarPrenda() {
  const nombre = document.getElementById("nombrePrenda").value;
  const imagen = document.getElementById("imagenPrenda").value;
  if (nombre && imagen) {
    ropa.push({ nombre, imagen });
    cargarRopa();
    mostrarFormulario(); // cerrar formulario
  }
}

function eliminarPrenda(index) {
  ropa.splice(index, 1);
  cargarRopa();
}

// Inicializa
cargarRopa();
