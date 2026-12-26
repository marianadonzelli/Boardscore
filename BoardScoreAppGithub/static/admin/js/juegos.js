// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - CATÁLOGO DE JUEGOS
// Buscador, confirmación antes de ocultar y validación de los formularios.
// Los juegos se guardan en MySQL a través de Flask.
// Necesita comun.js (normalizar, contieneTexto, confirmarAccion).
// -----------------------------------------------------------------------------

// Reglas: las mismas que en "Diseñar juego" de la biblioteca (y que revisa Python).
// El patrón está dado: el link tiene que empezar con http:// o https://
const PATRON_URL = /^https?:\/\/\S+$/;
const MAXIMO_CARACTERES_NOMBRE_JUEGO = 40;
const MINIMO_CARACTERES_DESCRIPCION = 10;
const MAXIMO_CARACTERES_DESCRIPCION = 300;

const grillaJuegos = document.querySelector("#grid-juegos");
const buscador = document.querySelector("#buscador-juegos");
const sinResultados = document.querySelector("#sin-resultados-juegos");

// Formulario que espera la confirmación del cartel.
let formularioPendiente = null;

// =============================================================================
// 1. BUSCADOR
// =============================================================================
// Muestra solo las tarjetas cuyo nombre contiene el texto buscado.
function filtrarJuegos() {
  const tarjetas = grillaJuegos.querySelectorAll(".game-card");
  let cantidadVisibles = 0;

  for (const tarjeta of tarjetas) {
    const nombre = tarjeta.querySelector("h3").textContent;

    if (contieneTexto(nombre, buscador.value)) {
      tarjeta.classList.remove("oculto");
      cantidadVisibles = cantidadVisibles + 1;
    } else {
      tarjeta.classList.add("oculto");
    }
  }

  if (cantidadVisibles === 0) {
    sinResultados.classList.add("mostrar");
  } else {
    sinResultados.classList.remove("mostrar");
  }
}

// =============================================================================
// 2. OCULTAR / MOSTRAR UN JUEGO
// =============================================================================
// Se ejecuta cuando se confirma el cartel: envía el formulario a Flask.
function enviarFormularioPendiente() {
  // submit() envía el formulario sin volver a pasar por este evento.
  formularioPendiente.submit();
}

// Delegación de eventos: mostrar se envía directo; ocultar pide confirmación.
function manejarVisibilidad(evento) {
  const formulario = evento.target;

  if (formulario.dataset.visible === "si") {
    evento.preventDefault();
    formularioPendiente = formulario;
    confirmarAccion({
      icono: "🙈",
      titulo: `¿Ocultar ${formulario.dataset.nombre}?`,
      texto: "Deja de aparecer en Elegir Juego para todos los usuarios. Lo podés volver a mostrar cuando quieras.",
      textoBoton: "OCULTAR",
      alConfirmar: enviarFormularioPendiente,
    });
  }
}

// =============================================================================
// 3. VALIDAR LOS FORMULARIOS (sirve para "Nuevo" y para "Editar")
// prefijo es "nuevo-juego" o "editar-juego", según el formulario.
// =============================================================================
function validarJuego(prefijo) {
  const nombre = document.querySelector(`#${prefijo}-nombre`).value.trim();
  const descripcion = document.querySelector(`#${prefijo}-descripcion`).value.trim();
  const imagen = document.querySelector(`#${prefijo}-imagen`).value.trim();
  const errorNombre = document.querySelector(`#error-${prefijo}-nombre`);
  const errorDescripcion = document.querySelector(`#error-${prefijo}-descripcion`);
  const errorImagen = document.querySelector(`#error-${prefijo}-imagen`);
  let todoBien = true;

  errorNombre.textContent = "";
  errorDescripcion.textContent = "";
  errorImagen.textContent = "";

  if (nombre === "") {
    errorNombre.textContent = "Ponele un nombre al juego.";
    todoBien = false;
  } else if (nombre.length > MAXIMO_CARACTERES_NOMBRE_JUEGO) {
    errorNombre.textContent = `El nombre puede tener hasta ${MAXIMO_CARACTERES_NOMBRE_JUEGO} caracteres.`;
    todoBien = false;
  }

  if (descripcion.length < MINIMO_CARACTERES_DESCRIPCION) {
    errorDescripcion.textContent = `La descripción tiene que tener al menos ${MINIMO_CARACTERES_DESCRIPCION} caracteres.`;
    todoBien = false;
  } else if (descripcion.length > MAXIMO_CARACTERES_DESCRIPCION) {
    errorDescripcion.textContent = `La descripción puede tener hasta ${MAXIMO_CARACTERES_DESCRIPCION} caracteres.`;
    todoBien = false;
  }

  if (imagen !== "" && !PATRON_URL.test(imagen)) {
    errorImagen.textContent = "El link tiene que empezar con http:// o https://";
    todoBien = false;
  }

  return todoBien;
}

// submit solo se cancela si hay errores; si está bien, Flask guarda el juego.
function enviarJuegoNuevo(evento) {
  if (!validarJuego("nuevo-juego")) {
    evento.preventDefault();
  }
}

function enviarJuegoEditado(evento) {
  if (!validarJuego("editar-juego")) {
    evento.preventDefault();
  }
}

// Al escribir se borra el error del campo. Cada error tiene el id "error-" + id del campo.
function limpiarErrorCampo(evento) {
  const error = document.querySelector(`#error-${evento.target.id}`);

  if (error) {
    error.textContent = "";
  }
}

function iniciarJuegos() {
  const formularioNuevo = document.querySelector("#form-nuevo-juego");
  const formularioEditar = document.querySelector("#form-editar-juego");

  buscador.addEventListener("input", filtrarJuegos);
  grillaJuegos.addEventListener("submit", manejarVisibilidad);
  formularioNuevo.addEventListener("submit", enviarJuegoNuevo);
  formularioNuevo.addEventListener("input", limpiarErrorCampo);

  // El formulario de edición solo existe si se tocó "Editar" en alguna tarjeta.
  if (formularioEditar) {
    formularioEditar.addEventListener("submit", enviarJuegoEditado);
    formularioEditar.addEventListener("input", limpiarErrorCampo);
  }
}

iniciarJuegos();
