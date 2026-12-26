// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - JUEGOS DE USUARIOS
// Pide confirmación antes de aprobar o rechazar un juego.
// La revisión la guarda Flask en MySQL (estado_revision, visible, fecha_revision).
// Necesita comun.js (confirmarAccion).
// -----------------------------------------------------------------------------

const listaPendientes = document.querySelector("#lista-pendientes");

// Formulario que espera la confirmación del cartel.
let formularioPendiente = null;

// 1. Se ejecuta cuando se confirma el cartel: envía el formulario a Flask.
function enviarFormularioPendiente() {
  // submit() envía el formulario sin volver a pasar por este evento.
  formularioPendiente.submit();
}

// 2. Delegación de eventos: el evento submit de cada formulario llega a la lista.
function manejarRevision(evento) {
  const formulario = evento.target;
  const accion = formulario.querySelector("input[name='accion']").value;
  const nombre = formulario.dataset.nombre;

  evento.preventDefault();
  formularioPendiente = formulario;

  if (accion === "aprobar") {
    confirmarAccion({
      icono: "✅",
      titulo: `¿Aprobar ${nombre}?`,
      texto: "Pasa al Catálogo de Juegos y lo van a poder elegir todos los usuarios.",
      textoBoton: "APROBAR",
      alConfirmar: enviarFormularioPendiente,
    });
  } else {
    confirmarAccion({
      icono: "✕",
      titulo: `¿Rechazar ${nombre}?`,
      texto: `No se suma al catálogo. ${formulario.dataset.creador} lo va a seguir teniendo en su biblioteca.`,
      textoBoton: "RECHAZAR",
      alConfirmar: enviarFormularioPendiente,
    });
  }
}

function iniciarJuegosUsuarios() {
  listaPendientes.addEventListener("submit", manejarRevision);
}

iniciarJuegosUsuarios();
