# -----------------------------------------------------------------------------
# BOARDSCORE - APLICACIÓN FLASK
# app.py solo tiene las rutas: revisa la sesión, lee los formularios con
# getRequest(), llama a las funciones de modulos/ y decide qué mostrar.
# Las consultas SQL están en modulos/, separadas por tema.
# -----------------------------------------------------------------------------

from datetime import datetime, timedelta

from flask import Flask, redirect, render_template, request, session, url_for

from config import (
    AVATAR_PREDETERMINADO_ID,
    CLAVE_SECRETA,
    DINERO_SUGERIDO,
    FICHAS,
    MAXIMO_CARACTERES_NOMBRE_ADMIN,
    MINIMO_CARACTERES_NOMBRE_ADMIN,
)
from modulos.fichas import (
    apostar,
    armar_tabla,
    calcular_reparto,
    formato_plata,
    leer_configuracion,
    obtener_estado_juego,
    entregar_pozo,
    repartir_fichas,
)
from modulos.juegos import (
    buscar_juego,
    buscar_juego_jugable,
    cambiar_favorito,
    cambiar_visibilidad,
    crear_juego_usuario,
    guardar_juego_admin,
    listar_biblioteca,
    listar_catalogo,
    listar_pendientes,
    listar_revisados,
    revisar_juego,
)
from modulos.partidas import (
    armar_podio,
    buscar_partida,
    contar_puestos,
    unir_nombres,
    guardar_resultados,
    calcular_estadisticas,
    crear_partida,
    guardar_posicion,
    juega_en_partida,
    listar_posiciones,
)
from modulos.salas import (
    buscar_partida_en_curso,
    buscar_sala,
    calcular_resultados,
    cerrar_sala,
    crear_sala,
    esta_en_sala,
    listar_participantes,
    listar_salas_abiertas,
    participo_en_sala,
    unirse_con_codigo,
    abandonar_sala,
)
from modulos.usuarios import (
    actualizar_perfil,
    buscar_usuario_por_id,
    cambiar_estado_avatar,
    cambiar_estado_usuario,
    crear_avatar,
    crear_usuario,
    listar_avatares,
    listar_jugadores,
    usuario_sigue_activo,
    verificar_credenciales,
)
from modulos.validaciones import validar_usuario
from utilidades.request_utils import getRequest

app = Flask(__name__)
app.config["SECRET_KEY"] = CLAVE_SECRETA


# =============================================================================
# FUNCIONES DE APOYO PARA LAS RUTAS
# =============================================================================
def usuario_conectado():
    """Devuelve True si hay una sesión iniciada y el usuario no fue bloqueado.

    Se revisa la base en cada pantalla: si un admin bloquea a alguien que ya
    estaba adentro, en su próximo clic se cierra la sesión.
    """
    conectado = False

    if "usuario_id" in session:
        if usuario_sigue_activo(session["usuario_id"]):
            conectado = True
        else:
            session.clear()
            guardar_mensaje("Tu cuenta fue bloqueada. Comunicate con un administrador.")

    return conectado


def es_administrador():
    administrador = False

    if session.get("es_admin"):
        administrador = True

    return administrador


def iniciar_sesion(usuario):
    session["usuario_id"] = usuario["id"]
    session["usuario"] = usuario["usuario"]
    session["emoji"] = usuario["emoji"]
    session["es_admin"] = bool(usuario["es_admin"])


def guardar_mensaje(texto):
    """Guarda un mensaje para mostrarlo en la próxima pantalla (después de un redirect)."""
    session["mensaje"] = texto


def tomar_mensaje():
    """Devuelve el mensaje guardado y lo borra, para que se muestre una sola vez."""
    mensaje = session.pop("mensaje", "")
    return mensaje


def error_servidor():
    respuesta = "No se pudo consultar la base de datos. Revisá que MySQL esté prendido en XAMPP.", 500
    return respuesta


def validar_nombre_admin(nombre):
    """El nombre del administrador puede tener espacios y tildes, pero no números."""
    mensaje = ""
    caracteres_validos = True

    for caracter in nombre:
        if not (caracter.isalpha() or caracter == " "):
            caracteres_validos = False

    if nombre == "":
        mensaje = "Ingresá tu nombre."
    elif len(nombre) < MINIMO_CARACTERES_NOMBRE_ADMIN or len(nombre) > MAXIMO_CARACTERES_NOMBRE_ADMIN:
        mensaje = (
            "El nombre debe tener entre " + str(MINIMO_CARACTERES_NOMBRE_ADMIN)
            + " y " + str(MAXIMO_CARACTERES_NOMBRE_ADMIN) + " caracteres."
        )
    elif not caracteres_validos:
        mensaje = "Usá solo letras y espacios."

    return mensaje


# =============================================================================
# 1. ACCESO: INICIO, LOGIN, REGISTRO Y LOGOUT
# =============================================================================
@app.route("/")
def inicio():
    respuesta = render_template("index.html")
    return respuesta


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    datos = {}
    respuesta = None

    if request.method == "POST":
        datos = getRequest()
        usuario, error = verificar_credenciales(datos.get("email", ""), datos.get("contrasena", ""))

        if usuario is not None:
            iniciar_sesion(usuario)

            if usuario["es_admin"]:
                respuesta = redirect(url_for("admin_inicio"))
            else:
                respuesta = redirect(url_for("dashboard"))

    if respuesta is None:
        mensaje = tomar_mensaje()
        respuesta = render_template("login.html", error=error, datos=datos, mensaje=mensaje)

    return respuesta


@app.route("/registro", methods=["GET", "POST"])
def registro():
    datos = {}
    errores = {}
    respuesta = None

    if request.method == "POST":
        datos = getRequest()
        exito, errores = crear_usuario(datos)

        if exito:
            # "DAR DE ALTA E INGRESAR": la cuenta nueva entra directo al Lobby.
            usuario, error = verificar_credenciales(datos["email"], datos["contrasena"])
            iniciar_sesion(usuario)
            respuesta = redirect(url_for("dashboard"))

    if respuesta is None:
        respuesta = render_template("registro.html", datos=datos, errores=errores)

    return respuesta


@app.route("/logout")
def logout():
    session.clear()
    respuesta = redirect(url_for("inicio"))
    return respuesta


# =============================================================================
# 2. PERFIL DEL JUGADOR
# =============================================================================
@app.route("/perfil", methods=["GET", "POST"])
def perfil():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        errores = {}
        mensaje = ""
        avatares = listar_avatares(True)
        usuario = buscar_usuario_por_id(session["usuario_id"])

        if request.method == "POST":
            datos = getRequest()
            exito, errores = actualizar_perfil(session["usuario_id"], datos, validar_usuario)

            if exito:
                usuario = buscar_usuario_por_id(session["usuario_id"])
                iniciar_sesion(usuario)
                mensaje = "✓ Cambios guardados."

                if datos.get("contrasena", "") != "":
                    mensaje = "✓ Cambios guardados, incluida la contraseña nueva."
            else:
                # Se muestran los datos escritos para que se puedan corregir.
                usuario["usuario"] = datos.get("usuario", "")
                usuario["email"] = datos.get("email", "")

        if avatares is None or usuario is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template(
                "perfil.html", usuario=usuario, avatares=avatares, errores=errores, mensaje=mensaje
            )

    return respuesta


# =============================================================================
# 3. LOBBY: CREAR UNA SALA O UNIRSE CON EL CÓDIGO
# =============================================================================
@app.route("/lobby")
def dashboard():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        respuesta = render_template("dashboard.html", errores={}, datos={})

    return respuesta


@app.route("/salas/crear", methods=["POST"])
def crear_sala_ruta():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        datos = getRequest()
        sala_id, error = crear_sala(session["usuario_id"], datos)

        if sala_id is None:
            respuesta = render_template("dashboard.html", errores={"nombre": error}, datos=datos)
        else:
            respuesta = redirect(url_for("sala_espera", sala_id=sala_id))

    return respuesta


@app.route("/salas/unirse", methods=["POST"])
def unirse_sala():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        datos = getRequest()
        sala_id, error = unirse_con_codigo(session["usuario_id"], datos)

        if sala_id is None:
            respuesta = render_template("dashboard.html", errores={"codigo": error}, datos=datos)
        else:
            respuesta = redirect(url_for("sala_espera", sala_id=sala_id))

    return respuesta


# =============================================================================
# 4. SALA DE ESPERA, CIERRE Y RESULTADOS
# =============================================================================
def revisar_acceso_sala(sala_id):
    """Devuelve la sala si el usuario conectado participa en ella; si no, devuelve None."""
    sala = None

    if usuario_conectado() and esta_en_sala(sala_id, session["usuario_id"]):
        sala = buscar_sala(sala_id)

    return sala


@app.route("/salas/<int:sala_id>")
def sala_espera(sala_id):
    respuesta = None
    sala = revisar_acceso_sala(sala_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif sala is None:
        respuesta = "No estás en esa sala. Entrá con el código desde el Lobby.", 404
    elif not sala["abierta"]:
        respuesta = redirect(url_for("resultados", sala_id=sala_id))
    else:
        participantes = listar_participantes(sala_id)
        partida = buscar_partida_en_curso(sala_id)
        es_anfitrion = sala["usuario_id"] == session["usuario_id"]

        if participantes is None:
            respuesta = error_servidor()
        elif es_anfitrion:
            respuesta = render_template(
                "saladeesperaA.html",
                sala=sala,
                participantes=participantes,
                cantidad_participantes=len(participantes),
                partida=partida,
                mensaje=tomar_mensaje(),
            )
        else:
            respuesta = render_template(
                "saladeesperaU.html",
                sala=sala,
                participantes=participantes,
                cantidad_participantes=len(participantes),
                partida=partida,
            )

    return respuesta


@app.route("/salas/<int:sala_id>/salir", methods=["POST"])
def salir_sala(sala_id):
    """El usuario abandona la sala. Si era el anfitrión, el rol pasa a otro jugador."""
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        abandonar_sala(sala_id, session["usuario_id"])
        respuesta = redirect(url_for("dashboard"))

    return respuesta


@app.route("/salas/<int:sala_id>/terminar", methods=["POST"])
def terminar_torneo(sala_id):
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif buscar_partida_en_curso(sala_id) is not None:
        # No se puede cerrar el torneo con una ronda a medias: alguien se quedaría sin sus puntos.
        guardar_mensaje(MENSAJE_RONDA_PENDIENTE)
        respuesta = redirect(url_for("sala_espera", sala_id=sala_id))
    elif cerrar_sala(sala_id, session["usuario_id"]):
        respuesta = redirect(url_for("resultados", sala_id=sala_id))
    else:
        respuesta = "Solo el anfitrión puede terminar el torneo.", 403

    return respuesta


@app.route("/salas/<int:sala_id>/resultados")
def resultados(sala_id):
    respuesta = None
    sala = None

    # También los ve quien jugó y después se fue de la sala.
    if usuario_conectado() and participo_en_sala(sala_id, session["usuario_id"]):
        sala = buscar_sala(sala_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif sala is None:
        respuesta = "No participaste en esa sala.", 404
    else:
        tabla = calcular_resultados(sala_id)
        # Cada puesto es una lista: si hay empate, entra más de uno.
        podio = {1: [], 2: [], 3: []}

        for fila in tabla:
            if fila["posicion"] in podio:
                podio[fila["posicion"]].append(fila)

        for puesto in podio:
            podio[puesto] = unir_nombres(podio[puesto])

        respuesta = render_template("resultados-finales.html", sala=sala, tabla=tabla, podio=podio)

    return respuesta


# =============================================================================
# 5. ELEGIR JUEGO Y EMPEZAR UNA PARTIDA
# =============================================================================
MENSAJE_RONDA_PENDIENTE = "Todavía hay una ronda sin terminar: primero guardá los resultados en el podio."


def revisar_anfitrion(sala_id):
    """Devuelve la sala si el usuario conectado es su anfitrión y la sala sigue abierta."""
    sala = revisar_acceso_sala(sala_id)
    resultado = None

    if sala is not None and sala["abierta"] and sala["usuario_id"] == session["usuario_id"]:
        resultado = sala

    return resultado


@app.route("/salas/<int:sala_id>/elegir-juego")
def elegir_juego(sala_id):
    respuesta = None
    sala = revisar_anfitrion(sala_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif sala is None:
        respuesta = "Solo el anfitrión de una sala abierta puede elegir el juego.", 403
    elif buscar_partida_en_curso(sala_id) is not None:
        guardar_mensaje(MENSAJE_RONDA_PENDIENTE)
        respuesta = redirect(url_for("sala_espera", sala_id=sala_id))
    else:
        biblioteca = listar_biblioteca(session["usuario_id"])

        if biblioteca is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template("elegir-juego.html", sala=sala, biblioteca=biblioteca)

    return respuesta


@app.route("/salas/<int:sala_id>/partidas", methods=["POST"])
def empezar_partida(sala_id):
    """Modo Podio: crea la partida y va al podio. Modo Fichas: primero configura las fichas."""
    respuesta = None
    sala = revisar_anfitrion(sala_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif sala is None:
        respuesta = "Solo el anfitrión de una sala abierta puede empezar una partida.", 403
    elif buscar_partida_en_curso(sala_id) is not None:
        guardar_mensaje(MENSAJE_RONDA_PENDIENTE)
        respuesta = redirect(url_for("sala_espera", sala_id=sala_id))
    else:
        datos = getRequest()
        juego = buscar_juego_jugable(datos.get("juego_id", "0"), session["usuario_id"])

        if juego is None:
            respuesta = "Ese juego no existe o no está disponible.", 404
        elif juego["con_fichas"]:
            respuesta = redirect(url_for("configurar_fichas", sala_id=sala_id, juego_id=juego["id"]))
        else:
            partida_id = crear_partida(sala_id, juego["id"], None)

            if partida_id is None:
                respuesta = error_servidor()
            else:
                respuesta = redirect(url_for("podio", partida_id=partida_id))

    return respuesta


# =============================================================================
# 6. FICHAS: CONFIGURACIÓN, CÁLCULO CON FETCH Y JUEGO CON POZO
# =============================================================================
@app.route("/salas/<int:sala_id>/fichas", methods=["GET", "POST"])
def configurar_fichas(sala_id):
    respuesta = None
    sala = revisar_anfitrion(sala_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif sala is None:
        respuesta = "Solo el anfitrión de una sala abierta puede configurar las fichas.", 403
    elif buscar_partida_en_curso(sala_id) is not None:
        guardar_mensaje(MENSAJE_RONDA_PENDIENTE)
        respuesta = redirect(url_for("sala_espera", sala_id=sala_id))
    else:
        datos = getRequest()
        juego = buscar_juego_jugable(datos.get("juego_id", "0"), session["usuario_id"])
        participantes = listar_participantes(sala_id)

        if juego is None or not juego["con_fichas"]:
            respuesta = "Ese juego no se juega con fichas.", 404
        elif participantes is None:
            respuesta = error_servidor()
        elif request.method == "GET":
            # Primera vez: se muestran los valores sugeridos y su reparto ya calculado.
            for ficha in FICHAS:
                datos["val_" + ficha["codigo"]] = str(ficha["valor_sugerido"])

            datos["dinero_participante"] = str(DINERO_SUGERIDO)
            respuesta = mostrar_configuracion(sala, juego, participantes, datos, "")
        else:
            # "CONFIRMAR Y EMPEZAR": Python vuelve a validar antes de guardar nada.
            valores, dinero, errores = leer_configuracion(datos)

            if errores["fichas"] != "" or errores["dinero"] != "":
                respuesta = mostrar_configuracion(
                    sala, juego, participantes, datos, "Revisá los errores marcados antes de empezar."
                )
            else:
                cantidades = calcular_reparto(valores, dinero)
                partida_id = crear_partida(sala_id, juego["id"], dinero)

                if partida_id is None or not repartir_fichas(partida_id, valores, cantidades):
                    respuesta = error_servidor()
                else:
                    respuesta = redirect(url_for("juego_fichas", partida_id=partida_id))

    return respuesta


def mostrar_configuracion(sala, juego, participantes, datos, error_confirmar):
    valores, dinero, errores = leer_configuracion(datos)
    filas = []

    if errores["fichas"] == "" and errores["dinero"] == "":
        filas = armar_tabla(participantes, calcular_reparto(valores, dinero), valores)

    respuesta = render_template(
        "fichas.html",
        sala=sala,
        juego=juego,
        participantes=participantes,
        cantidad_participantes=len(participantes),
        fichas=FICHAS,
        datos=datos,
        errores=errores,
        filas=filas,
        error_confirmar=error_confirmar,
    )
    return respuesta


@app.route("/fichas/calcular", methods=["POST"])
def calcular_fichas():
    """Responde al fetch de "CALCULAR DISTRIBUCIÓN" con la tabla en HTML (sin recargar)."""
    datos = getRequest()
    estado_http = 200
    filas = []
    errores = {"fichas": "", "dinero": ""}

    if not usuario_conectado():
        errores["fichas"] = "La sesión terminó. Volvé a iniciar sesión."
        estado_http = 401
    elif not esta_en_sala(datos.get("sala_id", "0"), session["usuario_id"]):
        errores["fichas"] = "No estás en esa sala."
        estado_http = 403
    else:
        participantes = listar_participantes(datos.get("sala_id", "0"))
        valores, dinero, errores = leer_configuracion(datos)

        if errores["fichas"] != "" or errores["dinero"] != "":
            estado_http = 400
        elif participantes is None:
            estado_http = 500
            errores["fichas"] = "No se pudo consultar la sala."
        else:
            filas = armar_tabla(participantes, calcular_reparto(valores, dinero), valores)

    respuesta = render_template("_reparto_fichas.html", filas=filas, errores=errores, fichas=FICHAS)
    return respuesta, estado_http


def revisar_acceso_partida(partida_id):
    """Devuelve la partida si el usuario conectado juega en ella; si no, None."""
    partida = None

    if usuario_conectado() and juega_en_partida(partida_id, session["usuario_id"]):
        partida = buscar_partida(partida_id)

    return partida


MENSAJE_SESION_TERMINADA = "<p class='mensaje-error'>La sesión finalizó. Volvé a iniciar sesión.</p>"


# --- Juego con fichas ---------------------------------------------------------
# La página se arma una sola vez. Después, apostar, entregar el pozo y
# "Actualizar" se hacen con fetch: Flask devuelve solo _juego_fichas.html
# (el pozo y tus fichas) y JavaScript lo reemplaza sin recargar la página.

def mostrar_juego_fichas(partida, mensaje, pagina):
    """Arma la pantalla completa (JuegoFichas.html) o solo la parte que cambia (_juego_fichas.html)."""
    respuesta = None
    estado = obtener_estado_juego(partida["id"], session["usuario_id"], int(partida["dinero_por_participante"]))
    jugadores = listar_posiciones(partida["id"])

    if estado is None or jugadores is None:
        # Solo el texto: quien llama le agrega el código de estado.
        respuesta = "<p class='mensaje-error'>No se pudo leer el juego. Probá de nuevo en un rato.</p>"
    else:
        respuesta = render_template(
            pagina,
            partida=partida,
            estado=estado,
            jugadores=jugadores,
            es_anfitrion=partida["anfitrion_id"] == session["usuario_id"],
            mensaje=mensaje,
        )

    return respuesta


@app.route("/partidas/<int:partida_id>/juego")
def juego_fichas(partida_id):
    respuesta = None
    partida = revisar_acceso_partida(partida_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif partida is None or not partida["con_fichas"]:
        respuesta = "No jugás en esa partida con fichas.", 404
    else:
        respuesta = mostrar_juego_fichas(partida, tomar_mensaje(), "JuegoFichas.html")

    return respuesta


@app.route("/partidas/<int:partida_id>/juego/estado")
def estado_juego_fichas(partida_id):
    """Botón "Actualizar": devuelve el pozo y las fichas como están ahora."""
    respuesta = None
    partida = revisar_acceso_partida(partida_id)

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    else:
        respuesta = mostrar_juego_fichas(partida, "", "_juego_fichas.html")

    return respuesta


@app.route("/partidas/<int:partida_id>/apostar", methods=["POST"])
def apostar_ruta(partida_id):
    respuesta = None
    partida = revisar_acceso_partida(partida_id)
    estado_http = 200

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    else:
        if partida["confirmada"]:
            exito = False
            mensaje = "Esta ronda ya terminó: el anfitrión guardó los resultados."
        else:
            exito, mensaje = apostar(partida_id, session["usuario_id"], getRequest())

        if not exito:
            estado_http = 400

        respuesta = mostrar_juego_fichas(partida, mensaje, "_juego_fichas.html"), estado_http

    return respuesta


@app.route("/partidas/<int:partida_id>/entregar-pozo", methods=["POST"])
def entregar_pozo_ruta(partida_id):
    """Solo el anfitrión de la sala puede entregar el pozo al que ganó la mano."""
    respuesta = None
    partida = revisar_acceso_partida(partida_id)
    estado_http = 200

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    elif partida["anfitrion_id"] != session["usuario_id"]:
        respuesta = "<p class='mensaje-error'>Solo el anfitrión puede entregar el pozo.</p>", 403
    else:
        if partida["confirmada"]:
            exito = False
            mensaje = "Esta ronda ya terminó: el anfitrión guardó los resultados."
        else:
            dinero = int(partida["dinero_por_participante"])
            jugadores = listar_posiciones(partida_id)
            exito, mensaje = entregar_pozo(partida_id, getRequest(), jugadores, dinero)

        if not exito:
            estado_http = 400

        respuesta = mostrar_juego_fichas(partida, mensaje, "_juego_fichas.html"), estado_http

    return respuesta


# --- Podio --------------------------------------------------------------------
# Igual que el juego de fichas: la página se arma una vez y después cargar la
# posición, guardar los resultados y "Actualizar" usan fetch. Flask devuelve
# solo _podio_jugador.html o _podio_anfitrion.html.

@app.route("/partidas/<int:partida_id>/podio")
def podio(partida_id):
    respuesta = None
    partida = revisar_acceso_partida(partida_id)

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    elif partida is None:
        respuesta = "No jugás en esa partida.", 404
    else:
        jugadores = listar_posiciones(partida_id)

        if jugadores is None:
            respuesta = error_servidor()
        else:
            respuesta = mostrar_podio(partida, jugadores, "", False, None, True)

    return respuesta


@app.route("/partidas/<int:partida_id>/podio/estado")
def estado_podio(partida_id):
    """Botón "Actualizar": devuelve la tabla del podio como está ahora."""
    respuesta = None
    partida = revisar_acceso_partida(partida_id)

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    else:
        jugadores = listar_posiciones(partida_id)

        if jugadores is None:
            respuesta = error_servidor()
        else:
            respuesta = mostrar_podio(partida, jugadores, "", False, None, False)

    return respuesta


@app.route("/partidas/<int:partida_id>/posicion", methods=["POST"])
def cargar_posicion(partida_id):
    """Un jugador carga el puesto en el que salió."""
    respuesta = None
    partida = revisar_acceso_partida(partida_id)
    estado_http = 200

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    else:
        jugadores = listar_posiciones(partida_id)

        if jugadores is None:
            respuesta = error_servidor()
        else:
            exito, mensaje = guardar_posicion(partida, session["usuario_id"], getRequest(), jugadores)

            if not exito:
                estado_http = 400

            jugadores = listar_posiciones(partida_id)
            respuesta = mostrar_podio(partida, jugadores, mensaje, exito, None, False), estado_http

    return respuesta


def mostrar_podio(partida, jugadores, mensaje, exito, elegidas, completa):
    """Arma la pantalla del podio (la del anfitrión o la del jugador).

    elegidas: los puestos que eligió el anfitrión en la tabla, para volver a
    mostrarlos si hubo un error al guardar. Si es None se muestran los que
    propuso cada jugador.
    completa: True arma la página entera; False, solo la parte que cambia (para fetch).
    """
    primeros, resto = armar_podio(jugadores)
    mi_posicion = None

    for jugador in jugadores:
        jugador["elegida"] = jugador["posicion"]

        if elegidas is not None and jugador["id"] in elegidas:
            jugador["elegida"] = elegidas[jugador["id"]]

        if jugador["id"] == session["usuario_id"]:
            mi_posicion = jugador["posicion"]

    es_anfitrion = partida["anfitrion_id"] == session["usuario_id"]

    if es_anfitrion and completa:
        pagina = "podioA.html"
    elif es_anfitrion:
        pagina = "_podio_anfitrion.html"
    elif completa:
        pagina = "podioU.html"
    else:
        pagina = "_podio_jugador.html"

    respuesta = render_template(
        pagina,
        partida=partida,
        jugadores=jugadores,
        primeros=primeros,
        resto=resto,
        mi_posicion=mi_posicion,
        cantidad_puestos=contar_puestos(jugadores),
        mensaje=mensaje,
        exito=exito,
    )
    return respuesta


@app.route("/partidas/<int:partida_id>/resultados", methods=["POST"])
def guardar_resultados_ruta(partida_id):
    """El anfitrión revisa los puestos, corrige trampas o errores y cierra la ronda."""
    respuesta = None
    partida = revisar_acceso_partida(partida_id)
    estado_http = 200

    if partida is None:
        respuesta = MENSAJE_SESION_TERMINADA, 401
    elif partida["anfitrion_id"] != session["usuario_id"]:
        respuesta = "<p class='mensaje-error'>Solo el anfitrión puede guardar los resultados.</p>", 403
    else:
        jugadores = listar_posiciones(partida_id)

        if jugadores is None:
            respuesta = error_servidor()
        else:
            exito, mensaje, elegidas = guardar_resultados(partida, getRequest(), jugadores)

            if exito:
                # Se vuelve a buscar la partida para que figure como confirmada.
                partida = buscar_partida(partida_id)
                jugadores = listar_posiciones(partida_id)
            else:
                estado_http = 400

            respuesta = mostrar_podio(partida, jugadores, mensaje, exito, elegidas, False), estado_http

    return respuesta


# =============================================================================
# 8. BIBLIOTECA, ESTADÍSTICAS Y GUÍA
# =============================================================================
@app.route("/biblioteca")
def biblioteca():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        juegos = listar_biblioteca(session["usuario_id"])

        if juegos is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template(
                "biblioteca.html", biblioteca=juegos, datos={}, errores={}, mensaje=tomar_mensaje()
            )

    return respuesta


@app.route("/biblioteca/juegos", methods=["POST"])
def nuevo_juego_usuario():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        datos = getRequest()
        exito, errores = crear_juego_usuario(session["usuario_id"], datos)

        if exito:
            guardar_mensaje("✓ «" + datos["nombre"].strip() + "» se guardó. Un administrador lo va a revisar.")
            respuesta = redirect(url_for("biblioteca"))
        else:
            juegos = listar_biblioteca(session["usuario_id"])
            respuesta = render_template(
                "biblioteca.html", biblioteca=juegos, datos=datos, errores=errores, mensaje=""
            )

    return respuesta


@app.route("/juegos/<int:juego_id>/favorito", methods=["POST"])
def favorito(juego_id):
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        cambiar_favorito(session["usuario_id"], juego_id)
        respuesta = redirect(url_for("biblioteca"))

    return respuesta


@app.route("/estadisticas")
def estadisticas():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        datos = calcular_estadisticas(session["usuario_id"])

        if datos is None:
            respuesta = error_servidor()
        else:
            datos["fichas"]["maximo_texto"] = formato_plata(datos["fichas"]["maximo"])
            respuesta = render_template("estadisticas.html", estadisticas=datos)

    return respuesta


@app.route("/guia")
def tutorial():
    respuesta = None

    if not usuario_conectado():
        respuesta = redirect(url_for("login"))
    else:
        respuesta = render_template("tutorial.html")

    return respuesta


# =============================================================================
# 9. PANEL DE ADMINISTRACIÓN
# Todas las rutas /admin revisan primero que la sesión sea de un administrador.
# =============================================================================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = ""
    datos = {}
    respuesta = None

    if request.method == "POST":
        datos = getRequest()
        usuario, error = verificar_credenciales(datos.get("email", ""), datos.get("contrasena", ""))

        if usuario is not None and not usuario["es_admin"]:
            error = "Esa cuenta no es de administrador."
        elif usuario is not None:
            iniciar_sesion(usuario)
            respuesta = redirect(url_for("admin_inicio"))

    if respuesta is None:
        respuesta = render_template("admin/login.html", error=error, datos=datos)

    return respuesta


@app.route("/admin")
def admin_inicio():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        pendientes = listar_pendientes()
        salas = listar_salas_abiertas()
        jugadores = listar_jugadores()
        juegos = listar_catalogo()

        if pendientes is None or salas is None or jugadores is None or juegos is None:
            respuesta = error_servidor()
        else:
            resumen = armar_resumen(jugadores, salas, juegos)
            respuesta = render_template(
                "admin/index.html",
                pendientes=pendientes,
                cantidad_pendientes=len(pendientes),
                salas=salas,
                resumen=resumen,
            )

    return respuesta


def armar_resumen(jugadores, salas, juegos):
    """Cuenta los números generales que muestra el inicio del panel."""
    hace_una_semana = datetime.now() - timedelta(days=7)
    resumen = {
        "usuarios": len(jugadores),
        "usuarios_semana": 0,
        "salas": len(salas),
        "jugadores_en_salas": 0,
        "juegos": len(juegos),
        "juegos_visibles": 0,
    }

    for jugador in jugadores:
        if jugador["fecha_registro"] >= hace_una_semana:
            resumen["usuarios_semana"] = resumen["usuarios_semana"] + 1

    for sala in salas:
        resumen["jugadores_en_salas"] = resumen["jugadores_en_salas"] + sala["jugadores"]

    for juego in juegos:
        if juego["visible"]:
            resumen["juegos_visibles"] = resumen["juegos_visibles"] + 1

    return resumen


@app.route("/admin/juegos")
def admin_juegos():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        juegos = listar_catalogo()
        editar_id = request.args.get("editar", "")
        juego_editar = None

        if editar_id.isdigit():
            juego_editar = buscar_juego(int(editar_id))

        if juegos is None:
            respuesta = error_servidor()
        else:
            respuesta = mostrar_catalogo(juegos, juego_editar, {}, {}, "catalogo", tomar_mensaje())

    return respuesta


def mostrar_catalogo(juegos, juego_editar, datos, errores, pestana, mensaje):
    respuesta = render_template(
        "admin/juegos.html",
        juegos=juegos,
        juego_editar=juego_editar,
        datos=datos,
        errores=errores,
        pestana=pestana,
        mensaje=mensaje,
    )
    return respuesta


@app.route("/admin/juegos/guardar", methods=["POST"])
def admin_guardar_juego():
    """Guarda un juego nuevo (juego_id = 0) o los cambios de uno existente."""
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        datos = getRequest()
        juego_id = int(datos.get("juego_id", "0"))
        exito, errores = guardar_juego_admin(session["usuario_id"], juego_id, datos)

        if exito and juego_id == 0:
            guardar_mensaje("✓ «" + datos["nombre"].strip() + "» se agregó al catálogo.")
            respuesta = redirect(url_for("admin_juegos"))
        elif exito:
            guardar_mensaje("✓ Los cambios de «" + datos["nombre"].strip() + "» se guardaron.")
            respuesta = redirect(url_for("admin_juegos"))
        else:
            # Vuelve a la pestaña del formulario con los errores y lo que se escribió.
            juego_editar = None
            pestana = "nuevo"

            if juego_id != 0:
                juego_editar = buscar_juego(juego_id)
                pestana = "editar"

            respuesta = mostrar_catalogo(listar_catalogo(), juego_editar, datos, errores, pestana, "")

    return respuesta


@app.route("/admin/juegos/<int:juego_id>/visibilidad", methods=["POST"])
def admin_visibilidad(juego_id):
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        juego = buscar_juego(juego_id)

        if juego is not None and cambiar_visibilidad(juego_id, not juego["visible"]):
            if juego["visible"]:
                guardar_mensaje("✓ «" + juego["nombre"] + "» ahora está oculto.")
            else:
                guardar_mensaje("✓ «" + juego["nombre"] + "» ahora está visible para los usuarios.")

        respuesta = redirect(url_for("admin_juegos"))

    return respuesta


@app.route("/admin/juegos-usuarios")
def admin_juegos_usuarios():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        pendientes = listar_pendientes()
        revisados = listar_revisados()

        if pendientes is None or revisados is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template(
                "admin/juegos-usuarios.html",
                pendientes=pendientes,
                cantidad_pendientes=len(pendientes),
                revisados=revisados,
                mensaje=tomar_mensaje(),
            )

    return respuesta


@app.route("/admin/juegos/<int:juego_id>/revisar", methods=["POST"])
def admin_revisar(juego_id):
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        datos = getRequest()
        aprobado = datos.get("accion", "") == "aprobar"
        juego = buscar_juego(juego_id)

        if juego is not None and revisar_juego(juego_id, aprobado):
            if aprobado:
                guardar_mensaje("✓ «" + juego["nombre"] + "» se aprobó y ya está en el catálogo.")
            else:
                guardar_mensaje("✓ «" + juego["nombre"] + "» se rechazó.")

        respuesta = redirect(url_for("admin_juegos_usuarios"))

    return respuesta


@app.route("/admin/usuarios")
def admin_usuarios():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        jugadores = listar_jugadores()

        if jugadores is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template(
                "admin/usuarios.html",
                jugadores=jugadores,
                cantidad_jugadores=len(jugadores),
                mensaje=tomar_mensaje(),
            )

    return respuesta


@app.route("/admin/usuarios/<int:usuario_id>/estado", methods=["POST"])
def admin_estado_usuario(usuario_id):
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        datos = getRequest()
        activo = datos.get("accion", "") == "desbloquear"
        usuario = buscar_usuario_por_id(usuario_id)

        if usuario is not None and cambiar_estado_usuario(usuario_id, activo):
            if activo:
                guardar_mensaje("✓ " + usuario["usuario"] + " fue desbloqueado y ya puede volver a jugar.")
            else:
                guardar_mensaje("✓ " + usuario["usuario"] + " fue bloqueado.")

        respuesta = redirect(url_for("admin_usuarios"))

    return respuesta


@app.route("/admin/salas")
def admin_salas():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        salas = listar_salas_abiertas()

        if salas is None:
            respuesta = error_servidor()
        else:
            jugadores = 0
            veces_por_juego = {}
            juego_mas_elegido = "—"

            for sala in salas:
                jugadores = jugadores + sala["jugadores"]

                if sala["juego_actual"] != "Todavía no eligieron":
                    nombre = sala["juego_actual"]
                    veces_por_juego[nombre] = veces_por_juego.get(nombre, 0) + 1

            for nombre in veces_por_juego:
                if juego_mas_elegido == "—" or veces_por_juego[nombre] > veces_por_juego[juego_mas_elegido]:
                    juego_mas_elegido = nombre

            respuesta = render_template(
                "admin/salas.html",
                salas=salas,
                cantidad_salas=len(salas),
                jugadores=jugadores,
                juego_mas_elegido=juego_mas_elegido,
                hora=datetime.now().strftime("%H:%M"),
            )

    return respuesta


@app.route("/admin/avatares", methods=["GET", "POST"])
def admin_avatares():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        datos = {}
        errores = {}

        if request.method == "POST":
            datos = getRequest()
            exito, errores = crear_avatar(datos)

            if exito:
                guardar_mensaje("✓ " + datos["emoji"].strip() + " " + datos["nombre"].strip() + " se agregó y ya se puede elegir.")
                datos = {}

        avatares = listar_avatares(False)

        if avatares is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template(
                "admin/avatares.html",
                avatares=avatares,
                predeterminado_id=AVATAR_PREDETERMINADO_ID,
                datos=datos,
                errores=errores,
                mensaje=tomar_mensaje(),
            )

    return respuesta


@app.route("/admin/avatares/<int:avatar_id>/estado", methods=["POST"])
def admin_estado_avatar(avatar_id):
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        datos = getRequest()
        activo = datos.get("accion", "") == "activar"

        if cambiar_estado_avatar(avatar_id, activo):
            if activo:
                guardar_mensaje("✓ " + datos.get("nombre", "El avatar") + " ya se puede elegir en Mi Perfil.")
            else:
                guardar_mensaje("✓ " + datos.get("nombre", "El avatar") + " fue desactivado.")

        respuesta = redirect(url_for("admin_avatares"))

    return respuesta


@app.route("/admin/perfil", methods=["GET", "POST"])
def admin_perfil():
    respuesta = None

    if not es_administrador():
        respuesta = redirect(url_for("admin_login"))
    else:
        errores = {}
        mensaje = ""
        usuario = buscar_usuario_por_id(session["usuario_id"])

        if request.method == "POST":
            datos = getRequest()
            exito, errores = actualizar_perfil(session["usuario_id"], datos, validar_nombre_admin)

            if exito:
                usuario = buscar_usuario_por_id(session["usuario_id"])
                iniciar_sesion(usuario)
                mensaje = "✓ Cambios guardados."

                if datos.get("contrasena", "") != "":
                    mensaje = "✓ Cambios guardados, incluida la contraseña nueva."
            else:
                usuario["usuario"] = datos.get("usuario", "")
                usuario["email"] = datos.get("email", "")

        if usuario is None:
            respuesta = error_servidor()
        else:
            respuesta = render_template("admin/perfil.html", usuario=usuario, errores=errores, mensaje=mensaje)

    return respuesta


if __name__ == "__main__":
    app.run(debug=True)
