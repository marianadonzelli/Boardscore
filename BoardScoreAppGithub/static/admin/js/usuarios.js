// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - USUARIOS
// Buscador por alias o mail, y confirmación antes de bloquear.
// El bloqueo lo guarda Flask en MySQL (columna usuario.activo).
// Necesita comun.js (contieneTexto, confirmarAccion).
// -----------------------------------------------------------------------------

const buscadorUsuarios = document.querySelector("#buscador-usuarios");
const tablaUsuarios = document.querySelector("#tabla-usuarios");
const sinResultados = document.querySelector("#sin-resultados-usuarios");

// Formulario de bloqueo que espera la confirmación del cartel.
let formularioPendiente = null;

// =============================================================================
// 1. BUSCADOR
// =============================================================================
// Muestra solo las filas cuyo alias o mail contiene el texto buscado.
function filtrarUsuarios() {
  const textoBuscado = buscadorUsuarios.value;
  const filas = tablaUsuarios.querySelectorAll(".fila-usuario");
  let cantidadVisibles = 0;

  for (const fila of filas) {
    const coincideAlias = contieneTexto(fila.dataset.alias, textoBuscado);
    const coincideMail = contieneTexto(fila.dataset.mail, textoBuscado);

    if (coincideAlias || coincideMail) {
      fila.classList.remove("oculto");
      cantidadVisibles = cantidadVisibles + 1;
    } else {
      fila.classList.add("oculto");
    }
  }

  if (cantidadVisibles === 0) {
    sinResultados.classList.add("mostrar");
  } else {
    sinResultados.classList.remove("mostrar");
  }
}

// =============================================================================
// 2. BLOQUEAR / DESBLOQUEAR
// =============================================================================
// Se ejecuta cuando se confirma el cartel: envía el formulario a Flask.
function enviarFormularioPendiente() {
  // submit() envía el formulario sin volver a pasar por este evento.
  formularioPendiente.submit();
}

// Delegación de eventos: el evento submit de cada formulario llega a la tabla.
// Desbloquear se envía directo; bloquear pide confirmación antes.
function manejarBloqueo(evento) {
  const formulario = evento.target;
  const accion = formulario.querySelector("input[name='accion']").value;

  if (accion === "bloquear") {
    evento.preventDefault();
    formularioPendiente = formulario;
    confirmarAccion({
      icono: "🚫",
      titulo: `¿Bloquear a ${formulario.dataset.alias}?`,
      texto: "No va a poder iniciar sesión ni unirse a salas. Lo podés desbloquear cuando quieras.",
      textoBoton: "BLOQUEAR",
      alConfirmar: enviarFormularioPendiente,
    });
  }
}

function iniciarUsuarios() {
  buscadorUsuarios.addEventListener("input", filtrarUsuarios);
  tablaUsuarios.addEventListener("submit", manejarBloqueo);
}

iniciarUsuarios();
