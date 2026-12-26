// -----------------------------------------------------------------------------
// DASHBOARD
// Validación de los formularios para crear una sala y para unirse a una sala.
// -----------------------------------------------------------------------------

// El patrón está dado: el código de sala son exactamente 6 números.
const PATRON_CODIGO_SALA = /^\d{6}$/;
const MAXIMO_CARACTERES_NOMBRE_SALA = 40;

const formularioCrearSala = document.querySelector("#form-crear-sala");
const nombreSala = document.querySelector("#nombre-sala");
const errorNombreSala = document.querySelector("#error-nombre-sala");

const formularioUnirseSala = document.querySelector("#form-unirse-sala");
const codigoSala = document.querySelector("#codigo-sala");
const errorCodigoSala = document.querySelector("#error-codigo-sala");

// 1. Valida que la sala tenga nombre y que no sea demasiado largo.
function validarNombreSala() {
  const nombreLimpio = nombreSala.value.trim();
  let esValido = false;

  if (nombreLimpio === "") {
    errorNombreSala.textContent = "Ponele un nombre a la sala.";
  } else if (nombreLimpio.length > MAXIMO_CARACTERES_NOMBRE_SALA) {
    errorNombreSala.textContent = `El nombre puede tener hasta ${MAXIMO_CARACTERES_NOMBRE_SALA} caracteres.`;
  } else {
    errorNombreSala.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 2. Valida que el código tenga exactamente 6 números.
function validarCodigoSala() {
  const codigoLimpio = codigoSala.value.trim();
  let esValido = false;

  if (codigoLimpio === "") {
    errorCodigoSala.textContent = "Ingresá el código de la sala.";
  } else if (!PATRON_CODIGO_SALA.test(codigoLimpio)) {
    errorCodigoSala.textContent = "El código tiene que tener 6 números.";
  } else {
    errorCodigoSala.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 3. submit solo se cancela si el dato del formulario no es válido.
function enviarCrearSala(evento) {
  const nombreValido = validarNombreSala();

  if (!nombreValido) {
    evento.preventDefault();
  }
}

function enviarUnirseSala(evento) {
  const codigoValido = validarCodigoSala();

  if (!codigoValido) {
    evento.preventDefault();
  }
}

// 4. Al escribir se borra el mensaje de error del campo.
function limpiarErrorNombreSala() {
  errorNombreSala.textContent = "";
}

function limpiarErrorCodigoSala() {
  errorCodigoSala.textContent = "";
}

function iniciarDashboard() {
  formularioCrearSala.addEventListener("submit", enviarCrearSala);
  formularioUnirseSala.addEventListener("submit", enviarUnirseSala);
  nombreSala.addEventListener("input", limpiarErrorNombreSala);
  codigoSala.addEventListener("input", limpiarErrorCodigoSala);
}

iniciarDashboard();
