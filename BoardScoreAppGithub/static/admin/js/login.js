// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - LOGIN
// Es el mismo login.js de la app de usuario (mismos ids en el HTML).
// Más adelante, Python va a revisar además que sea una cuenta de administrador.
// Cada función revisa un campo y devuelve true si su dato es válido.
// -----------------------------------------------------------------------------

// Los patrones están dados. test() devuelve true si el texto coincide.
const PATRON_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MINIMO_CARACTERES_CONTRASENA = 8;

const formularioLogin = document.querySelector("#form-login");
const email = document.querySelector("#email");
const contrasena = document.querySelector("#contrasena");
const errorEmail = document.querySelector("#error-email");
const errorContrasena = document.querySelector("#error-contrasena");

// 1. Valida que el mail no esté vacío y tenga un formato válido.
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

// 2. Valida que la contraseña tenga la cantidad mínima de caracteres.
function validarContrasena() {
  const textoContrasena = contrasena.value;
  let esValido = false;

  if (textoContrasena === "") {
    errorContrasena.textContent = "Ingresá tu contraseña.";
  } else if (textoContrasena.length < MINIMO_CARACTERES_CONTRASENA) {
    errorContrasena.textContent = `La contraseña debe tener al menos ${MINIMO_CARACTERES_CONTRASENA} caracteres.`;
  } else {
    errorContrasena.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 3. submit activa la validación; solo se cancela el envío si hay errores.
function validarFormulario(evento) {
  const emailValido = validarEmail();
  const contrasenaValida = validarContrasena();

  if (!emailValido || !contrasenaValida) {
    evento.preventDefault();
  }
}

// 4. Al escribir se borra el mensaje de error del campo.
function limpiarErrorEmail() {
  errorEmail.textContent = "";
}

function limpiarErrorContrasena() {
  errorContrasena.textContent = "";
}

function iniciarLogin() {
  formularioLogin.addEventListener("submit", validarFormulario);
  email.addEventListener("input", limpiarErrorEmail);
  contrasena.addEventListener("input", limpiarErrorContrasena);
}

iniciarLogin();
