// -----------------------------------------------------------------------------
// BUSCADOR DE JUEGOS
// Filtra las tarjetas de cada sector mientras se escribe en su buscador.
// -----------------------------------------------------------------------------

// Pasa el texto a minúsculas, le saca las tildes y los espacios de los costados.
// Así "poker" encuentra "Póker".
// normalize("NFD") separa cada letra de su tilde, y replace() borra las tildes
// usando un patrón dado (no hace falta conocer su sintaxis).
const PATRON_TILDES = /[\u0300-\u036f]/g;

function normalizar(texto) {
  const textoNormalizado = texto.toLowerCase().normalize("NFD").replace(PATRON_TILDES, "").trim();

  return textoNormalizado;
}

// 1. Muestra solo las tarjetas cuyo nombre contiene el texto buscado.
function filtrarJuegos(evento) {
  const buscador = evento.currentTarget;
  // parentElement devuelve el sector que contiene el buscador y sus tarjetas.
  const sector = buscador.parentElement;
  const tarjetas = sector.querySelectorAll(".game-card");
  const mensajeVacio = sector.querySelector(".empty-search-msg");
  const textoBuscado = normalizar(buscador.value);
  let cantidadVisibles = 0;

  for (const tarjeta of tarjetas) {
    const nombreJuego = normalizar(tarjeta.querySelector("h3").textContent);

    // indexOf() devuelve -1 si el texto buscado no aparece en el nombre.
    if (nombreJuego.indexOf(textoBuscado) !== -1) {
      tarjeta.classList.remove("oculto");
      cantidadVisibles = cantidadVisibles + 1;
    } else {
      tarjeta.classList.add("oculto");
    }
  }

  if (mensajeVacio) {
    if (cantidadVisibles === 0) {
      mensajeVacio.classList.add("mostrar");
    } else {
      mensajeVacio.classList.remove("mostrar");
    }
  }
}

// 2. Al hacer clic en una tarjeta de "Elegir Juego" se envía el juego elegido a Flask.
// data-juego tiene el id del juego. El formulario oculto lo manda por POST, y Flask
// crea la partida (Modo Podio) o abre la configuración de fichas (Modo Fichas).
function elegirJuego(evento) {
  const tarjeta = evento.currentTarget;
  const formulario = document.querySelector("#form-elegir-juego");

  document.querySelector("#juego-elegido").value = tarjeta.dataset.juego;
  // submit() envía el formulario igual que si se tocara un botón de tipo submit.
  formulario.submit();
}

function iniciarBuscador() {
  const buscadores = document.querySelectorAll(".picker-search");
  const tarjetas = document.querySelectorAll(".game-card[data-juego]");

  for (const buscador of buscadores) {
    buscador.addEventListener("input", filtrarJuegos);
  }

  for (const tarjeta of tarjetas) {
    tarjeta.addEventListener("click", elegirJuego);
  }
}

iniciarBuscador();
