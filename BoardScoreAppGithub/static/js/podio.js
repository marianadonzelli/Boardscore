// -----------------------------------------------------------------------------
// PODIO (con fetch, como en el ejemplo "09 - fetch" de la materia)
// Jugador: carga el puesto en el que salió.
// Anfitrión: revisa los puestos, corrige si hace falta y guarda la ronda.
// "Actualizar": trae lo que cargaron los demás.
//
// En los tres casos JavaScript manda el formulario con fetch, Flask devuelve
// un pedazo de HTML (_podio_jugador.html o _podio_anfitrion.html) y se pone
// dentro de #zona-podio sin recargar la página.
// -----------------------------------------------------------------------------

const zonaPodio = document.querySelector("#zona-podio");
const mensajeConexion = document.querySelector("#mensaje-conexion");
const formularioActualizar = document.querySelector("#form-actualizar");

// 1. Pide a Flask la parte nueva del podio y la pone en la página.
//    Si el formulario es GET ("Actualizar") no se mandan datos.
async function pedirPodio(formulario) {
  let opciones = { method: "GET" };

  if (formulario.method.toUpperCase() === "POST") {
    opciones = { method: "POST", body: new FormData(formulario) };
  }

  mensajeConexion.textContent = "";

  try {
    const respuesta = await fetch(formulario.action, opciones);
    const html = await respuesta.text();

    zonaPodio.innerHTML = html;
    // Los formularios son nuevos, así que hay que volver a prepararlos.
    prepararFormularios();
  } catch (error) {
    mensajeConexion.textContent = "No se pudo conectar con el servidor.";
  }
}

// 2. Jugador: si no eligió ningún puesto, avisa; si no, lo manda a Flask.
function enviarPosicion(evento) {
  const selector = document.querySelector("#posicionSelect");
  const mensaje = document.querySelector("#mensaje-posicion");

  evento.preventDefault();

  if (selector.value === "") {
    mensaje.classList.remove("mensaje-exito");
    mensaje.textContent = "No elegiste ninguna posición. Seleccioná tu lugar antes de confirmar.";
  } else {
    pedirPodio(evento.currentTarget);
  }
}

// 3. Anfitrión: tiene que elegir el puesto de todos antes de guardar.
//    Flask vuelve a revisar todo, incluida la regla de los empates.
function enviarResultados(evento) {
  const formulario = evento.currentTarget;
  const selectores = formulario.querySelectorAll(".select-puesto");
  const mensaje = document.querySelector("#mensaje-resultados");
  let esValido = true;

  evento.preventDefault();

  for (const selector of selectores) {
    if (selector.value === "") {
      esValido = false;
    }
  }

  if (esValido) {
    pedirPodio(formulario);
  } else {
    mensaje.textContent = "Falta elegir el puesto de algún jugador.";
  }
}

// 4. "Actualizar" trae la tabla como está ahora (lo que cargaron los demás).
function actualizarPodio(evento) {
  evento.preventDefault();
  pedirPodio(evento.currentTarget);
}

// 5. Busca los formularios que haya en la zona del podio y les asigna su función.
//    Cada formulario existe solo en una de las dos pantallas (y no si la ronda ya se guardó).
function prepararFormularios() {
  const formularioPosicion = document.querySelector("#form-posicion");
  const formularioResultados = document.querySelector("#form-resultados");

  if (formularioPosicion !== null) {
    formularioPosicion.addEventListener("submit", enviarPosicion);
  }

  if (formularioResultados !== null) {
    formularioResultados.addEventListener("submit", enviarResultados);
  }
}

function iniciarPodio() {
  formularioActualizar.addEventListener("submit", actualizarPodio);
  prepararFormularios();
}

iniciarPodio();
