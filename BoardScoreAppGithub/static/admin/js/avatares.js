// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - AVATARES
// Valida el avatar nuevo y pide confirmación antes de desactivar uno.
// Los avatares se guardan en MySQL a través de Flask.
// Necesita comun.js (confirmarAccion).
// -----------------------------------------------------------------------------

// El patrón está dado: test() devuelve true si el texto tiene un emoji.
const PATRON_EMOJI = /\p{Extended_Pictographic}/u;
const MINIMO_CARACTERES_NOMBRE_AVATAR = 2;
const MAXIMO_CARACTERES_NOMBRE_AVATAR = 20;

const grillaAvatares = document.querySelector("#grid-avatares");
const formularioAvatar = document.querySelector("#form-avatar");
const emojiAvatar = document.querySelector("#avatar-emoji");
const nombreAvatar = document.querySelector("#avatar-nombre");
const errorEmoji = document.querySelector("#error-avatar-emoji");
const errorNombreAvatar = document.querySelector("#error-avatar-nombre");

// Formulario que espera la confirmación del cartel.
let formularioPendiente = null;

// =============================================================================
// 1. ACTIVAR / DESACTIVAR
// =============================================================================
// Se ejecuta cuando se confirma el cartel: envía el formulario a Flask.
function enviarFormularioPendiente() {
  // submit() envía el formulario sin volver a pasar por este evento.
  formularioPendiente.submit();
}

// Delegación de eventos: activar se envía directo; desactivar pide confirmación.
function manejarEstadoAvatar(evento) {
  const formulario = evento.target;
  const accion = formulario.querySelector("input[name='accion']").value;

  if (accion === "desactivar") {
    evento.preventDefault();
    formularioPendiente = formulario;
    confirmarAccion({
      icono: formulario.dataset.emoji,
      titulo: `¿Desactivar ${formulario.dataset.nombre}?`,
      texto: "Deja de aparecer en Mi Perfil. Quien ya lo tenía pasa al avatar predeterminado.",
      textoBoton: "DESACTIVAR",
      alConfirmar: enviarFormularioPendiente,
    });
  }
}

// =============================================================================
// 2. AGREGAR UN AVATAR NUEVO
// =============================================================================
// Devuelve true si el emoji ya está en la grilla.
function emojiRepetido(emoji) {
  const avatares = grillaAvatares.querySelectorAll(".emoji-tile");
  let repetido = false;

  for (const avatar of avatares) {
    if (avatar.dataset.emoji === emoji) {
      repetido = true;
    }
  }

  return repetido;
}

// Valida que se haya escrito un emoji y que no esté repetido.
function validarEmoji() {
  const emoji = emojiAvatar.value.trim();
  let esValido = false;

  if (emoji === "") {
    errorEmoji.textContent = "Pegá o escribí un emoji.";
  } else if (!PATRON_EMOJI.test(emoji)) {
    errorEmoji.textContent = "Eso no parece un emoji. Probá con uno como 🐉 o 🎯.";
  } else if (emojiRepetido(emoji)) {
    errorEmoji.textContent = "Ese emoji ya está en la lista.";
  } else {
    errorEmoji.textContent = "";
    esValido = true;
  }

  return esValido;
}

// Valida el largo del nombre del avatar.
function validarNombreAvatar() {
  const nombreLimpio = nombreAvatar.value.trim();
  let esValido = false;

  if (
    nombreLimpio.length >= MINIMO_CARACTERES_NOMBRE_AVATAR &&
    nombreLimpio.length <= MAXIMO_CARACTERES_NOMBRE_AVATAR
  ) {
    errorNombreAvatar.textContent = "";
    esValido = true;
  } else {
    errorNombreAvatar.textContent = `El nombre tiene que tener entre ${MINIMO_CARACTERES_NOMBRE_AVATAR} y ${MAXIMO_CARACTERES_NOMBRE_AVATAR} caracteres.`;
  }

  return esValido;
}

// submit solo se cancela si hay errores; si está bien, Flask guarda el avatar.
function agregarAvatar(evento) {
  const emojiValido = validarEmoji();
  const nombreValido = validarNombreAvatar();

  if (!emojiValido || !nombreValido) {
    evento.preventDefault();
  }
}

// Al escribir se borra el mensaje de error del campo.
function limpiarErrorEmoji() {
  errorEmoji.textContent = "";
}

function limpiarErrorNombreAvatar() {
  errorNombreAvatar.textContent = "";
}

function iniciarAvatares() {
  grillaAvatares.addEventListener("submit", manejarEstadoAvatar);
  formularioAvatar.addEventListener("submit", agregarAvatar);
  emojiAvatar.addEventListener("input", limpiarErrorEmoji);
  nombreAvatar.addEventListener("input", limpiarErrorNombreAvatar);
}

iniciarAvatares();
