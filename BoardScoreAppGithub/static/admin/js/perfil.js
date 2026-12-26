// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - PERFIL
// Basado en el perfil.js de la app de usuario. La diferencia: acá es el
// NOMBRE de la persona (puede tener espacios y tildes), no un alias de jugador.
// -----------------------------------------------------------------------------

// Los patrones están dados. test() devuelve true si el texto coincide.
const PATRON_NOMBRE = /^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ ]+$/;
const PATRON_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PATRON_LETRA = /[a-zA-Z]/;
const PATRON_NUMERO = /[0-9]/;

const MINIMO_CARACTERES_NOMBRE = 2;
const MAXIMO_CARACTERES_NOMBRE = 15;
const MINIMO_CARACTERES_CONTRASENA = 8;

const formularioPerfil = document.querySelector("#form-perfil");
const nombre = document.querySelector("#usuario");
const email = document.querySelector("#email");
const contrasena = document.querySelector("#contrasena");
const confirmarContrasena = document.querySelector("#confirmar-contrasena");
const errorNombre = document.querySelector("#error-usuario");
const errorEmail = document.querySelector("#error-email");
const errorContrasena = document.querySelector("#error-contrasena");
const errorConfirmar = document.querySelector("#error-confirmar-contrasena");
const mensajePerfil = document.querySelector("#mensaje-perfil");

// 1. Valida el largo del nombre y que tenga solo letras y espacios.
function validarNombre() {
  const nombreLimpio = nombre.value.trim();
  let esValido = false;

  if (nombreLimpio === "") {
    errorNombre.textContent = "Ingresá tu nombre.";
  } else if (
    nombreLimpio.length < MINIMO_CARACTERES_NOMBRE ||
    nombreLimpio.length > MAXIMO_CARACTERES_NOMBRE
  ) {
    errorNombre.textContent = `El nombre debe tener entre ${MINIMO_CARACTERES_NOMBRE} y ${MAXIMO_CARACTERES_NOMBRE} caracteres.`;
  } else if (!PATRON_NOMBRE.test(nombreLimpio)) {
    errorNombre.textContent = "Usá solo letras y espacios.";
  } else {
    errorNombre.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 2. Valida que el mail no esté vacío y tenga un formato válido.
function validarEmail() {
  const emailLimpio = email.value.trim();
  let esValido = false;

  if (emailLimpio === "") {
    errorEmail.textContent = "Ingresá tu mail.";
  } else if (!PATRON_EMAIL.test(emailLimpio)) {
    errorEmail.textContent = "El mail no tiene un formato válido.";
  } else {
    errorEmail.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 3. La contraseña es opcional: solo se valida si se escribió una nueva.
function validarContrasena() {
  const textoContrasena = contrasena.value;
  const confirmacion = confirmarContrasena.value;
  let esValido = false;

  errorContrasena.textContent = "";
  errorConfirmar.textContent = "";

  if (textoContrasena === "" && confirmacion === "") {
    esValido = true;
  } else if (textoContrasena === "") {
    errorContrasena.textContent = "Escribí la contraseña nueva.";
  } else if (textoContrasena.length < MINIMO_CARACTERES_CONTRASENA) {
    errorContrasena.textContent = `La contraseña debe tener al menos ${MINIMO_CARACTERES_CONTRASENA} caracteres.`;
  } else if (!PATRON_LETRA.test(textoContrasena) || !PATRON_NUMERO.test(textoContrasena)) {
    errorContrasena.textContent = "La contraseña debe tener al menos una letra y un número.";
  } else if (confirmacion === "") {
    errorConfirmar.textContent = "Repetí la contraseña nueva.";
  } else if (confirmacion !== textoContrasena) {
    errorConfirmar.textContent = "Las contraseñas no coinciden.";
  } else {
    esValido = true;
  }

  return esValido;
}

// 4. submit valida todo: si hay errores no se envía; si está bien, Flask guarda
// los cambios en la base y vuelve a mostrar la página con la tarjeta actualizada.
function guardarPerfil(evento) {
  const nombreValido = validarNombre();
  const emailValido = validarEmail();
  const contrasenaValida = validarContrasena();

  mensajePerfil.textContent = "";

  if (!nombreValido || !emailValido || !contrasenaValida) {
    evento.preventDefault();
  }
}

// 6. Al escribir se borran el error del campo y el mensaje de guardado.
function limpiarErrorNombre() {
  errorNombre.textContent = "";
  mensajePerfil.textContent = "";
}

function limpiarErrorEmail() {
  errorEmail.textContent = "";
  mensajePerfil.textContent = "";
}

function limpiarErrorContrasena() {
  errorContrasena.textContent = "";
  errorConfirmar.textContent = "";
  mensajePerfil.textContent = "";
}

function limpiarErrorConfirmar() {
  errorConfirmar.textContent = "";
  mensajePerfil.textContent = "";
}

function iniciarPerfil() {
  formularioPerfil.addEventListener("submit", guardarPerfil);
  nombre.addEventListener("input", limpiarErrorNombre);
  email.addEventListener("input", limpiarErrorEmail);
  contrasena.addEventListener("input", limpiarErrorContrasena);
  confirmarContrasena.addEventListener("input", limpiarErrorConfirmar);
}

iniciarPerfil();
