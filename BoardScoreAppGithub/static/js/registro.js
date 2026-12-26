// -----------------------------------------------------------------------------
// REGISTRO
// Cada función revisa un campo y devuelve true si su dato es válido.
// -----------------------------------------------------------------------------

// Los patrones están dados. test() devuelve true si el texto coincide.
const PATRON_USUARIO = /^[a-zA-Z0-9_]+$/;
const PATRON_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PATRON_LETRA = /[a-zA-Z]/;
const PATRON_NUMERO = /[0-9]/;

const MINIMO_CARACTERES_USUARIO = 3;
const MAXIMO_CARACTERES_USUARIO = 15;
const MINIMO_CARACTERES_CONTRASENA = 8;

const formularioRegistro = document.querySelector("#form-registro");
const usuario = document.querySelector("#usuario");
const email = document.querySelector("#email");
const contrasena = document.querySelector("#contrasena");
const confirmarContrasena = document.querySelector("#confirmar-contrasena");
const errorUsuario = document.querySelector("#error-usuario");
const errorEmail = document.querySelector("#error-email");
const errorContrasena = document.querySelector("#error-contrasena");
const errorConfirmar = document.querySelector("#error-confirmar-contrasena");

// 1. Valida el largo del nombre de usuario y que no tenga caracteres raros.
function validarUsuario() {
  const usuarioLimpio = usuario.value.trim();
  let esValido = false;

  if (usuarioLimpio === "") {
    errorUsuario.textContent = "Ingresá un nombre de usuario.";
  } else if (
    usuarioLimpio.length < MINIMO_CARACTERES_USUARIO ||
    usuarioLimpio.length > MAXIMO_CARACTERES_USUARIO
  ) {
    errorUsuario.textContent = `El nombre debe tener entre ${MINIMO_CARACTERES_USUARIO} y ${MAXIMO_CARACTERES_USUARIO} caracteres.`;
  } else if (!PATRON_USUARIO.test(usuarioLimpio)) {
    errorUsuario.textContent = "Usá solo letras, números y guion bajo ( _ ), sin espacios.";
  } else {
    errorUsuario.textContent = "";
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

// 3. Valida el largo de la contraseña y que tenga al menos una letra y un número.
function validarContrasena() {
  const textoContrasena = contrasena.value;
  let esValido = false;

  if (textoContrasena === "") {
    errorContrasena.textContent = "Ingresá una contraseña.";
  } else if (textoContrasena.length < MINIMO_CARACTERES_CONTRASENA) {
    errorContrasena.textContent = `La contraseña debe tener al menos ${MINIMO_CARACTERES_CONTRASENA} caracteres.`;
  } else if (!PATRON_LETRA.test(textoContrasena) || !PATRON_NUMERO.test(textoContrasena)) {
    errorContrasena.textContent = "La contraseña debe tener al menos una letra y un número.";
  } else {
    errorContrasena.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 4. Valida que las dos contraseñas sean iguales.
function validarConfirmacion() {
  const confirmacion = confirmarContrasena.value;
  let esValido = false;

  if (confirmacion === "") {
    errorConfirmar.textContent = "Repetí la contraseña.";
  } else if (confirmacion !== contrasena.value) {
    errorConfirmar.textContent = "Las contraseñas no coinciden.";
  } else {
    errorConfirmar.textContent = "";
    esValido = true;
  }

  return esValido;
}

// 5. submit activa la validación; solo se cancela el envío si hay errores.
function validarFormulario(evento) {
  const usuarioValido = validarUsuario();
  const emailValido = validarEmail();
  const contrasenaValida = validarContrasena();
  const confirmacionValida = validarConfirmacion();

  if (!usuarioValido || !emailValido || !contrasenaValida || !confirmacionValida) {
    evento.preventDefault();
  }
}

// 6. Al escribir se borra el mensaje de error del campo.
function limpiarErrorUsuario() {
  errorUsuario.textContent = "";
}

function limpiarErrorEmail() {
  errorEmail.textContent = "";
}

function limpiarErrorContrasena() {
  errorContrasena.textContent = "";
  errorConfirmar.textContent = "";
}

function limpiarErrorConfirmar() {
  errorConfirmar.textContent = "";
}

function iniciarRegistro() {
  formularioRegistro.addEventListener("submit", validarFormulario);
  usuario.addEventListener("input", limpiarErrorUsuario);
  email.addEventListener("input", limpiarErrorEmail);
  contrasena.addEventListener("input", limpiarErrorContrasena);
  confirmarContrasena.addEventListener("input", limpiarErrorConfirmar);
}

iniciarRegistro();
