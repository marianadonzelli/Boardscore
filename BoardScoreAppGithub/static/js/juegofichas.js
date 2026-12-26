// -----------------------------------------------------------------------------
// JUEGO CON FICHAS (con fetch, como en el ejemplo "09 - fetch" de la materia)
// El pozo y las fichas de cada jugador los guarda Flask en MySQL.
//
// Apostar, entregar el pozo y "Actualizar" mandan su formulario con fetch.
// Flask devuelve _juego_fichas.html (mensaje, pozo, tus fichas y formularios)
// y JavaScript lo pone dentro de #zona-juego sin recargar la página.
// Solo el anfitrión ve el botón "Entregar Pozo" (lo decide Flask al armar la página).
// -----------------------------------------------------------------------------

const zonaJuego = document.querySelector("#zona-juego");
const mensajeConexion = document.querySelector("#mensaje-conexion");
const formularioActualizar = document.querySelector("#form-actualizar");
const botonEntregar = document.querySelector("#btn-entregar-pozo");
const botonConfirmarEntrega = document.querySelector("#btn-confirmar-entrega");
const nombreGanador = document.querySelector("#nombre-ganador");
const cartel = document.querySelector("#cartel-reclamo");
const montoCartel = document.querySelector("#monto-cartel");
const botonCancelar = document.querySelector("#btn-cancelar-reclamo");

// 1. Manda un formulario a Flask con fetch y pone la respuesta en la página.
//    Si el formulario es GET ("Actualizar") no se mandan datos.
async function pedirJuego(formulario) {
  let opciones = { method: "GET" };

  if (formulario.method.toUpperCase() === "POST") {
    opciones = { method: "POST", body: new FormData(formulario) };
  }

  mensajeConexion.textContent = "";

  try {
    const respuesta = await fetch(formulario.action, opciones);
    const html = await respuesta.text();

    zonaJuego.innerHTML = html;
    // El formulario de apostar es nuevo, así que hay que volver a prepararlo.
    prepararFormularios();
  } catch (error) {
    mensajeConexion.textContent = "No se pudo conectar con el servidor.";
  }
}

// 2. Abre y cierra el cartel agregando o quitando la clase "abierto".
function abrirCartel() {
  montoCartel.textContent = document.querySelector("#total-pozo").textContent;
  cartel.classList.add("abierto");
}

function cerrarCartel() {
  cartel.classList.remove("abierto");
}

// 3. Si el pozo tiene dinero, pide confirmación mostrando quién se lo lleva.
//    El pozo y la lista de jugadores se buscan en el momento, porque fetch
//    los reemplaza cada vez que llega una respuesta.
function entregarPozo() {
  const totalPozo = document.querySelector("#total-pozo");
  const mensajePozo = document.querySelector("#mensaje-pozo");
  const selectorGanador = document.querySelector("#ganador-pozo");
  // El monto está guardado como número en el atributo data-monto.
  const monto = Number(totalPozo.dataset.monto);

  mensajePozo.classList.remove("mensaje-exito");

  if (monto === 0) {
    mensajePozo.textContent = "El pozo está vacío, no hay nada para entregar.";
  } else {
    // Busca la opción elegida para mostrar el nombre del ganador en el cartel.
    const opcionElegida = selectorGanador.querySelector(`option[value="${selectorGanador.value}"]`);

    nombreGanador.textContent = opcionElegida.textContent;
    mensajePozo.textContent = "";
    abrirCartel();
  }
}

// 4. "CONFIRMAR ENTREGA" cierra el cartel y manda el formulario a Flask,
//    que le pasa al ganador todas las fichas del pozo.
function confirmarEntrega() {
  cerrarCartel();
  pedirJuego(document.querySelector("#form-entregar"));
}

// 5. Un clic en el fondo oscuro (fuera del cuadro) también cierra el cartel.
function cerrarCartelDesdeFondo(evento) {
  if (evento.target === cartel) {
    cerrarCartel();
  }
}

// 6. La tecla Escape cierra el cartel si está abierto.
function cerrarCartelConTecla(evento) {
  if (evento.key === "Escape" && cartel.classList.contains("abierto")) {
    cerrarCartel();
  }
}

// 7. Antes de apostar se revisa que se haya escrito una cantidad (Flask vuelve a revisar).
function enviarApuesta(evento) {
  const cantidadApuesta = document.querySelector("#cantidad-apuesta");
  const mensajePozo = document.querySelector("#mensaje-pozo");
  const cantidad = Number(cantidadApuesta.value);

  evento.preventDefault();

  if (cantidadApuesta.value === "" || cantidad <= 0) {
    mensajePozo.classList.remove("mensaje-exito");
    mensajePozo.textContent = "Ingresá cuántas fichas querés apostar.";
  } else {
    pedirJuego(evento.currentTarget);
  }
}

// 8. "Actualizar" trae el pozo y las fichas como están ahora.
function actualizarJuego(evento) {
  evento.preventDefault();
  pedirJuego(evento.currentTarget);
}

// 9. El formulario de apostar viene dentro de la parte que reemplaza fetch.
function prepararFormularios() {
  const formularioApostar = document.querySelector("#form-apostar");

  if (formularioApostar !== null) {
    formularioApostar.addEventListener("submit", enviarApuesta);
  }
}

function iniciarJuegoFichas() {
  // Los jugadores que no son anfitriones no tienen estos botones.
  if (botonEntregar !== null) {
    botonEntregar.addEventListener("click", entregarPozo);
    botonConfirmarEntrega.addEventListener("click", confirmarEntrega);
  }

  formularioActualizar.addEventListener("submit", actualizarJuego);
  botonCancelar.addEventListener("click", cerrarCartel);
  cartel.addEventListener("click", cerrarCartelDesdeFondo);
  document.addEventListener("keydown", cerrarCartelConTecla);
  prepararFormularios();
}

iniciarJuegoFichas();
