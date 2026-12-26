// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - FUNCIONES COMUNES
// Las usan varias pantallas, por eso este archivo se carga siempre ANTES que
// el JS de cada pantalla:
//   <script src="js/comun.js"></script>
//   <script src="js/juegos.js"></script>
// -----------------------------------------------------------------------------

// =============================================================================
// 1. BÚSQUEDA Y MENSAJES
// =============================================================================
// Pasa el texto a minúsculas, le saca las tildes y los espacios de los costados.
// Así "poker" encuentra "Póker" y "MARIANA" encuentra "Mariana".
// normalize("NFD") separa cada letra de su tilde, y replace() borra las tildes
// usando un patrón dado (no hace falta conocer su sintaxis).
const PATRON_TILDES = /[\u0300-\u036f]/g;

function normalizar(texto) {
  const textoNormalizado = texto.toLowerCase().normalize("NFD").replace(PATRON_TILDES, "").trim();

  return textoNormalizado;
}

// Devuelve true si el texto contiene lo que se está buscando.
// indexOf() devuelve -1 cuando no lo encuentra.
function contieneTexto(texto, textoBuscado) {
  const coincide = normalizar(texto).indexOf(normalizar(textoBuscado)) !== -1;

  return coincide;
}

// Muestra un mensaje de "todo salió bien" y lo borra solo a los 4 segundos.
// Los elementos de mensaje ya tienen el color verde en el HTML.
// setTimeout() ejecuta una función después de un tiempo (en milisegundos).
// clearTimeout() cancela la espera anterior, por si se muestran dos mensajes
// seguidos: así el mensaje nuevo dura sus 4 segundos completos.
const DURACION_MENSAJE = 4000;
let temporizadorMensaje = null;
let elementoMensaje = null;

function borrarMensaje() {
  elementoMensaje.textContent = "";
}

function mostrarMensaje(elemento, texto) {
  elemento.textContent = texto;
  elementoMensaje = elemento;
  clearTimeout(temporizadorMensaje);
  temporizadorMensaje = setTimeout(borrarMensaje, DURACION_MENSAJE);
}

// =============================================================================
// 2. CARTEL DE CONFIRMACIÓN
// El mismo estilo que el cartel de "Reclamar pozo".
// Se crea una sola vez con JavaScript y se reutiliza en todas las pantallas.
//
// Cómo se usa:
//   confirmarAccion({
//     icono: "🚫",
//     titulo: "¿Bloquear a Lucas_7?",
//     texto: "No va a poder iniciar sesión.",
//     textoBoton: "BLOQUEAR",
//     alConfirmar: bloquearUsuario,
//   });
// alConfirmar es la función que se ejecuta si se presiona el botón de confirmar.
// =============================================================================
let cartelFondo = null;
let accionPendiente = null;

// Crea un botón del cartel con su clase y su texto.
function crearBotonCartel(clase, texto) {
  const boton = document.createElement("button");

  boton.type = "button";
  boton.className = `btn-casino ${clase}`;
  boton.textContent = texto;

  return boton;
}

// "Confirmar": cierra el cartel y ejecuta la acción guardada.
function confirmarCartel() {
  const accion = accionPendiente;

  cerrarCartel();

  if (accion) {
    accion();
  }
}

// Tocar el fondo oscuro, fuera del cuadro, también cancela.
function cerrarCartelDesdeFondo(evento) {
  if (evento.target === cartelFondo) {
    cerrarCartel();
  }
}

// La tecla Escape también cancela.
function cerrarCartelConTecla(evento) {
  if (evento.key === "Escape" && cartelFondo.classList.contains("abierto")) {
    cerrarCartel();
  }
}

// Arma el cartel con createElement() y lo agrega al final de la página.
function crearCartel() {
  const caja = document.createElement("div");
  const icono = document.createElement("div");
  const titulo = document.createElement("h2");
  const texto = document.createElement("p");
  const botones = document.createElement("div");
  const botonCancelar = crearBotonCartel("btn-secundario cartel-cancelar", "CANCELAR");
  const botonConfirmar = crearBotonCartel("btn-bordeaux cartel-confirmar", "CONFIRMAR");

  cartelFondo = document.createElement("div");
  cartelFondo.className = "cartel-fondo";
  cartelFondo.setAttribute("role", "dialog");
  cartelFondo.setAttribute("aria-modal", "true");

  caja.className = "card-panel cartel-caja";
  icono.className = "cartel-icono";
  titulo.className = "cartel-titulo";
  texto.className = "cartel-texto";
  botones.className = "cartel-botones";

  botones.append(botonCancelar, botonConfirmar);
  caja.append(icono, titulo, texto, botones);
  cartelFondo.append(caja);
  document.body.append(cartelFondo);

  botonCancelar.addEventListener("click", cerrarCartel);
  botonConfirmar.addEventListener("click", confirmarCartel);
  cartelFondo.addEventListener("click", cerrarCartelDesdeFondo);
  document.addEventListener("keydown", cerrarCartelConTecla);
}

// Completa el cartel con los datos recibidos y lo muestra.
function confirmarAccion(opciones) {
  let icono = "⚠️";
  let texto = "";
  let textoBoton = "CONFIRMAR";

  if (cartelFondo === null) {
    crearCartel();
  }

  if (opciones.icono) {
    icono = opciones.icono;
  }

  if (opciones.texto) {
    texto = opciones.texto;
  }

  if (opciones.textoBoton) {
    textoBoton = opciones.textoBoton;
  }

  cartelFondo.querySelector(".cartel-icono").textContent = icono;
  cartelFondo.querySelector(".cartel-titulo").textContent = opciones.titulo;
  cartelFondo.querySelector(".cartel-texto").textContent = texto;
  cartelFondo.querySelector(".cartel-confirmar").textContent = textoBoton;

  accionPendiente = opciones.alConfirmar;
  cartelFondo.classList.add("abierto");
}

// Oculta el cartel y olvida la acción pendiente.
function cerrarCartel() {
  cartelFondo.classList.remove("abierto");
  accionPendiente = null;
}

// =============================================================================
// 3. MENSAJES QUE LLEGAN DE FLASK
// Después de guardar algo, Flask muestra un mensaje verde (clase "mensaje-temporal").
// Al cargar la página, se programa que cada uno se borre solo a los 4 segundos.
// =============================================================================
function borrarMensajesTemporales() {
  const mensajes = document.querySelectorAll(".mensaje-temporal");

  for (const mensaje of mensajes) {
    mensaje.textContent = "";
  }
}

function iniciarMensajesTemporales() {
  setTimeout(borrarMensajesTemporales, DURACION_MENSAJE);
}

iniciarMensajesTemporales();
