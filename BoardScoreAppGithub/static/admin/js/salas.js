// -----------------------------------------------------------------------------
// BOARDSCORE ADMIN - SALAS ABIERTAS
// La pantalla es solo para mirar: no se cierra ninguna sala.
// Las salas, los jugadores y la hora de actualización los arma Flask con MySQL.
// -----------------------------------------------------------------------------

const botonActualizar = document.querySelector("#btn-actualizar");

// 1. Muestra que está cargando y vuelve a pedir la página a Flask.
function actualizarSalas() {
  botonActualizar.disabled = true;
  botonActualizar.textContent = "⏳ Actualizando...";
  window.location.reload();
}

function iniciarSalas() {
  botonActualizar.addEventListener("click", actualizarSalas);
}

iniciarSalas();
