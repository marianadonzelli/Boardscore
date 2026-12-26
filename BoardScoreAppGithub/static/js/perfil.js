// -----------------------------------------------------------------------------
// PERFIL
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

const formularioPerfil = document.querySelector("#form-perfil");
const usuario = document.querySelector("#usuario");
const email = document.querySelector("#email");
const contrasena = document.querySelector("#contrasena");
const confirmarContrasena = document.querySelector("#confirmar-contrasena");
const errorUsuario = document.querySelector("#error-usuario");
const errorEmail = document.querySelector("#error-email");
const errorContrasena = document.querySelector("#error-contrasena");
const errorConfirmar = document.querySelector("#error-confirmar-contrasena");
const mensajePerfil = document.querySelector("#mensaje-perfil");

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
// los cambios en la base y vuelve a mostrar la página con el mensaje.
function guardarPerfil(evento) {
  const usuarioValido = validarUsuario();
  const emailValido = validarEmail();
  const contrasenaValida = validarContrasena();

  mensajePerfil.textContent = "";

  if (!usuarioValido || !emailValido || !contrasenaValida) {
    evento.preventDefault();
  }
}

// 5. Al escribir se borran el error del campo y el mensaje de guardado.
function limpiarErrorUsuario() {
  errorUsuario.textContent = "";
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
  usuario.addEventListener("input", limpiarErrorUsuario);
  email.addEventListener("input", limpiarErrorEmail);
  contrasena.addEventListener("input", limpiarErrorContrasena);
  confirmarContrasena.addEventListener("input", limpiarErrorConfirmar);
}

iniciarPerfil();
