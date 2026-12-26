// -----------------------------------------------------------------------------
// CONFIGURACIÓN DE FICHAS
// La validación y el cálculo del reparto ahora los hace Python (modulos/fichas.py).
// JavaScript solo envía los valores con fetch y muestra la tabla que arma Flask,
// sin recargar la página (igual que el ejemplo 09 - fetch de la materia).
// -----------------------------------------------------------------------------

const formularioFichas = document.querySelector("#form-fichas");
const botonCalcular = document.querySelector("#btn-calcular");
const cuerpoTabla = document.querySelector("#tabla-distribucion");
const errorFichas = document.querySelector("#error-fichas");
const errorDinero = document.querySelector("#error-dinero");
const errorConfirmar = document.querySelector("#error-confirmar");

// 1. Envía los valores a Flask y pone en la tabla el HTML que responde Python.
// FormData toma todos los campos del formulario (valores de fichas, dinero y sala).
async function calcularDistribucion() {
  errorFichas.textContent = "";
  errorDinero.textContent = "";
  errorConfirmar.textContent = "";
  cuerpoTabla.innerHTML = "<tr><td colspan='7' style='text-align: center;'>Calculando...</td></tr>";

  try {
    const respuesta = await fetch(botonCalcular.dataset.ruta, {
      method: "POST",
      body: new FormData(formularioFichas),
    });
    const html = await respuesta.text();

    cuerpoTabla.innerHTML = html;
  } catch (error) {
    cuerpoTabla.innerHTML = "<tr><td colspan='7' class='mensaje-error'>No se pudo conectar con el servidor.</td></tr>";
  }
}

// 2. Si se cambia algún valor, la tabla ya no corresponde: se avisa que hay que recalcular.
function marcarCambios() {
  errorConfirmar.textContent = "Cambiaste algún valor: tocá «Calcular distribución» para ver el reparto nuevo.";
}

function iniciarFichas() {
  botonCalcular.addEventListener("click", calcularDistribucion);
  formularioFichas.addEventListener("input", marcarCambios);
}

iniciarFichas();
