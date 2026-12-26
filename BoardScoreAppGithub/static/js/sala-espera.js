// -----------------------------------------------------------------------------
// SALA DE ESPERA (ANFITRIÓN Y JUGADOR)
// Actualizar la pantalla, copiar el código y confirmar el fin del torneo.
// Los participantes y el estado de la sala los arma Flask con los datos de MySQL.
// -----------------------------------------------------------------------------

const botonActualizar = document.querySelector("#btn-actualizar");
const botonCopiar = document.querySelector("#btn-copiar-codigo");
const codigoSala = document.querySelector("#codigo-sala");
const formularioTerminar = document.querySelector("#form-terminar-torneo");
const formularioSalir = document.querySelector("#form-salir-sala");

// 1. Vuelve a pedir la página a Flask para ver quién se sumó o si empezó el juego.
function actualizarSala() {
  window.location.reload();
}

// 2. Copia el código de la sala para pegarlo en un mensaje.
// navigator.clipboard.writeText() escribe un texto en el portapapeles.
async function copiarCodigo() {
  try {
    await navigator.clipboard.writeText(codigoSala.textContent.trim());
    botonCopiar.textContent = "✓ CÓDIGO COPIADO";
  } catch (error) {
    botonCopiar.textContent = "No se pudo copiar: anotá el código";
  }
}

// 3. Terminar el torneo cierra la sala: se pide confirmación antes de enviarlo.
// confirm() muestra un cuadro del navegador con Aceptar y Cancelar.
function confirmarTerminar(evento) {
  const confirmado = confirm("¿Terminar el torneo? La sala se cierra y se muestran los resultados finales.");

  if (!confirmado) {
    evento.preventDefault();
  }
}

// 4. Salir de la sala también se confirma: el jugador deja de ser participante.
function confirmarSalir(evento) {
  const confirmado = confirm("¿Salir de la sala? Dejás de ser participante. Si eras el anfitrión, el rol pasa a otro jugador.");

  if (!confirmado) {
    evento.preventDefault();
  }
}

function iniciarSalaEspera() {
  if (formularioSalir) {
    formularioSalir.addEventListener("submit", confirmarSalir);
  }

  if (botonActualizar) {
    botonActualizar.addEventListener("click", actualizarSala);
  }

  if (botonCopiar) {
    botonCopiar.addEventListener("click", copiarCodigo);
  }

  if (formularioTerminar) {
    formularioTerminar.addEventListener("submit", confirmarTerminar);
  }
}

iniciarSalaEspera();
