// -----------------------------------------------------------------------------
// NUEVO JUEGO
// Cada función revisa un campo y devuelve true si su dato es válido.
// -----------------------------------------------------------------------------

// El patrón está dado: el link tiene que empezar con http:// o https://
const PATRON_URL = /^https?:\/\/\S+$/;
const MAXIMO_CARACTERES_NOMBRE_JUEGO = 40;
const MINIMO_CARACTERES_DESCRIPCION = 10;
const MAXIMO_CARACTERES_DESCRIPCION = 300;

const formularioNuevoJuego = document.querySelector("#form-nuevo-juego");
const nombreJuego = document.querySelector("#nombre-juego");
const descripcionJuego = document.querySelector("#descripcion-juego");
const imagenJuego = document.querySelector("#imagen-juego");
const contadorDescripcion = document.querySelector("#contador-descripcion");
const errorNombreJuego = document.querySelector("#error-nombre-juego");
const errorDescripcion = document.querySelector("#error-descripcion-juego");
const errorImagen = document.querySelector("#error-imagen-juego");
const mensajeNuevoJuego = document.querySelector("#mensaje-nuevo-juego");

// 1. Valida que el juego tenga nombre y que no sea demasiado largo.
function validarNombreJuego() {
  const nombreLimpio = nombreJuego.value.trim();
  let esValido = false;

  if (nombreLimpio === "") {
    errorNombreJuego.textContent = "Ponele un nombre al juego.";
  } else if (nombreLimpio.length > MAXIMO_CARACTERES_NOMBRE_JUEGO) {
    errorNombreJuego.textContent = `El nombre puede tener hasta ${MAXIMO_CARACTERES_NOMBRE_JUEGO} caracteres.`;
  } else {
    errorNombreJuego.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 2. Valida que la descripción tenga entre 10 y 300 caracteres.
function validarDescripcion() {
  const descripcionLimpia = descripcionJuego.value.trim();
  let esValido = false;

  if (descripcionLimpia === "") {
    errorDescripcion.textContent = "Explicá brevemente cómo se juega.";
  } else if (descripcionLimpia.length < MINIMO_CARACTERES_DESCRIPCION) {
    errorDescripcion.textContent = `La descripción tiene que tener al menos ${MINIMO_CARACTERES_DESCRIPCION} caracteres.`;
  } else if (descripcionLimpia.length > MAXIMO_CARACTERES_DESCRIPCION) {
    errorDescripcion.textContent = `La descripción puede tener hasta ${MAXIMO_CARACTERES_DESCRIPCION} caracteres.`;
  } else {
    errorDescripcion.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 3. La imagen es opcional: solo se valida si se escribió un link.
function validarImagen() {
  const imagenLimpia = imagenJuego.value.trim();
  let esValido = false;

  if (imagenLimpia === "" || PATRON_URL.test(imagenLimpia)) {
    errorImagen.textContent = "";
    esValido = true;
  } else {
    errorImagen.textContent = "El link de la imagen tiene que empezar con http:// o https://";
  }

  return esValido;
}

// 4. Muestra cuántos caracteres lleva la descripción.
function actualizarContador() {
  const cantidad = descripcionJuego.value.trim().length;

  contadorDescripcion.textContent = `${cantidad} / ${MAXIMO_CARACTERES_DESCRIPCION}`;

  if (cantidad > MAXIMO_CARACTERES_DESCRIPCION) {
    contadorDescripcion.classList.add("contador-excedido");
  } else {
    contadorDescripcion.classList.remove("contador-excedido");
  }
}

// 5. submit valida todo: si hay errores no se envía; si está bien, Flask guarda
// el juego en la base (queda pendiente hasta que lo revise un administrador).
function guardarNuevoJuego(evento) {
  const nombreValido = validarNombreJuego();
  const descripcionValida = validarDescripcion();
  const imagenValida = validarImagen();

  mensajeNuevoJuego.textContent = "";

  if (!nombreValido || !descripcionValida || !imagenValida) {
    evento.preventDefault();
  }
}

// 6. Al escribir se borran el error del campo y el mensaje de guardado.
function limpiarErrorNombre() {
  errorNombreJuego.textContent = "";
  mensajeNuevoJuego.textContent = "";
}

function limpiarErrorDescripcion() {
  errorDescripcion.textContent = "";
  mensajeNuevoJuego.textContent = "";
  actualizarContador();
}

function limpiarErrorImagen() {
  errorImagen.textContent = "";
  mensajeNuevoJuego.textContent = "";
}

function iniciarNuevoJuego() {
  formularioNuevoJuego.addEventListener("submit", guardarNuevoJuego);
  nombreJuego.addEventListener("input", limpiarErrorNombre);
  descripcionJuego.addEventListener("input", limpiarErrorDescripcion);
  imagenJuego.addEventListener("input", limpiarErrorImagen);
  actualizarContador();
}

iniciarNuevoJuego();
