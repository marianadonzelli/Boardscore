# -----------------------------------------------------------------------------
# PARTIDAS
# Crear una partida en una sala, cargar posiciones (podio) y el historial.
# -----------------------------------------------------------------------------

from datetime import datetime

from config import CONFIG_DB, PUNTOS_POR_PUESTO
from modulos.salas import listar_participantes
from modulos.validaciones import convertir_entero
from utilidades._mysql_db import insertDB, selectDB, updateDB


# =============================================================================
# 1. CREAR Y BUSCAR PARTIDAS
# =============================================================================
def crear_partida(sala_id, juego_id, dinero):
    """Crea la partida y suma a todos los participantes de la sala. Devuelve su id."""
    sql = """
        INSERT INTO partida (fecha_hora, juego_id, sala_id, dinero_por_participante)
        VALUES (%s, %s, %s, %s)
    """
    filas = insertDB(CONFIG_DB, sql, (datetime.now(), juego_id, sala_id, dinero))
    partida_id = None

    if filas is not None:
        # La partida recién creada es la última de esa sala.
        sql = "SELECT id FROM partida WHERE sala_id = %s ORDER BY id DESC LIMIT 1"
        partidas = selectDB(CONFIG_DB, sql, (sala_id,))
        partida_id = partidas[0][0]
        participantes = listar_participantes(sala_id)

        for participante in participantes:
            sql = "INSERT INTO partida_usuario (posicion, partida_id, usuario_id) VALUES (NULL, %s, %s)"
            insertDB(CONFIG_DB, sql, (partida_id, participante["id"]))

    return partida_id


def buscar_partida(partida_id):
    sql = """
        SELECT partida.id, partida.sala_id, partida.dinero_por_participante, partida.confirmada,
               juego.nombre AS juego, juego.con_fichas,
               sala.nombre AS sala, sala.usuario_id AS anfitrion_id
        FROM partida
        INNER JOIN juego ON juego.id = partida.juego_id
        INNER JOIN sala ON sala.id = partida.sala_id
        WHERE partida.id = %s
    """
    partidas = selectDB(CONFIG_DB, sql, (partida_id,), dictionary=True)
    partida = None

    if partidas:
        partida = partidas[0]

    return partida


def juega_en_partida(partida_id, usuario_id):
    sql = "SELECT id FROM partida_usuario WHERE partida_id = %s AND usuario_id = %s"
    filas = selectDB(CONFIG_DB, sql, (partida_id, usuario_id))
    resultado = False

    if filas:
        resultado = True

    return resultado


# =============================================================================
# 2. PODIO
# =============================================================================
def listar_posiciones(partida_id):
    """Jugadores de la partida con su posición.

    posicion = None: todavía no la cargó. posicion = 0: abandonó la sala en esa ronda.
    """
    sql = """
        SELECT usuario.id, usuario.usuario, avatares.emoji, partida_usuario.posicion
        FROM partida_usuario
        INNER JOIN usuario ON usuario.id = partida_usuario.usuario_id
        INNER JOIN avatares ON avatares.id = usuario.avatar_id
        WHERE partida_usuario.partida_id = %s
        ORDER BY partida_usuario.posicion IS NULL, partida_usuario.posicion = 0,
                 partida_usuario.posicion, usuario.usuario
    """
    jugadores = selectDB(CONFIG_DB, sql, (partida_id,), dictionary=True)
    return jugadores


def unir_nombres(jugadores):
    """Une los nombres de un puesto del podio: "valen" o, si hay empate, "valen y sofi"."""
    texto = ""

    for jugador in jugadores:
        if texto == "":
            texto = jugador["usuario"]
        else:
            texto = texto + " y " + jugador["usuario"]

    if texto == "":
        texto = "—"

    return texto


def armar_podio(jugadores):
    """Separa los tres primeros puestos del resto de los jugadores.

    Cada puesto del podio es una lista, porque si hay empate puede haber dos
    (o más) jugadores en el mismo lugar.
    """
    podio = {1: [], 2: [], 3: []}
    resto = []

    for jugador in jugadores:
        if jugador["posicion"] in podio:
            podio[jugador["posicion"]].append(jugador)
        else:
            resto.append(jugador)

    # En la pantalla solo se muestran los nombres de cada puesto.
    for puesto in podio:
        podio[puesto] = unir_nombres(podio[puesto])

    return podio, resto


def contar_puestos(jugadores):
    """Cantidad de puestos que se reparten: los jugadores que no abandonaron."""
    cantidad = 0

    for jugador in jugadores:
        if jugador["posicion"] != 0:
            cantidad = cantidad + 1

    return cantidad


def guardar_posicion(partida, usuario_id, datos, jugadores):
    """Guarda el puesto que propone el jugador.

    Puede elegir el mismo puesto que otro (por ejemplo, si empataron). El
    anfitrión revisa todo y corrige lo que esté mal antes de guardar la ronda.
    """
    partida_id = partida["id"]
    posicion = convertir_entero(datos.get("posicion", ""))
    resultado = False
    mensaje = ""
    abandono = False

    for jugador in jugadores:
        if jugador["id"] == usuario_id and jugador["posicion"] == 0:
            abandono = True

    if partida["confirmada"]:
        mensaje = "El anfitrión ya guardó los resultados de esta ronda."
    elif abandono:
        mensaje = "Abandonaste esta ronda, así que no podés cargar una posición."
    elif posicion is None:
        mensaje = "No elegiste ninguna posición. Seleccioná tu lugar antes de confirmar."
    elif posicion < 1 or posicion > contar_puestos(jugadores):
        mensaje = "Esa posición no existe en esta partida."
    else:
        sql = "UPDATE partida_usuario SET posicion = %s WHERE partida_id = %s AND usuario_id = %s"
        filas = updateDB(CONFIG_DB, sql, (posicion, partida_id, usuario_id))

        if filas is None:
            mensaje = "No se pudo guardar la posición."
        else:
            resultado = True
            mensaje = "✓ Posición cargada: " + str(posicion) + "° Lugar. Falta que el anfitrión guarde los resultados."

    return resultado, mensaje


def leer_posiciones_anfitrion(datos, jugadores):
    """Arma {usuario_id: posición} con lo que eligió el anfitrión en cada fila de la tabla."""
    posiciones = {}

    for jugador in jugadores:
        if jugador["posicion"] != 0:
            posiciones[jugador["id"]] = convertir_entero(datos.get("posicion_" + str(jugador["id"]), ""))

    return posiciones


def puestos_cierran(posiciones):
    """Revisa que los puestos sigan la regla de los empates.

    Quien sale en el puesto N tiene que tener exactamente N - 1 jugadores
    adelante. Por eso, si dos empatan en el 1°, el siguiente es el 3° (1°, 1°, 3°).
    """
    cierran = True

    for usuario_id in posiciones:
        adelante = 0

        for otro_id in posiciones:
            if posiciones[otro_id] < posiciones[usuario_id]:
                adelante = adelante + 1

        if adelante != posiciones[usuario_id] - 1:
            cierran = False

    return cierran


def guardar_resultados(partida, datos, jugadores):
    """El anfitrión revisa los puestos, corrige lo que haga falta y cierra la ronda.

    Recién después de esto la ronda suma puntos y se puede jugar la siguiente.
    Devuelve (resultado, mensaje, posiciones) para volver a mostrar lo elegido si hay un error.
    """
    posiciones = leer_posiciones_anfitrion(datos, jugadores)
    cantidad = contar_puestos(jugadores)
    resultado = False
    mensaje = ""
    falta_alguno = False
    fuera_de_rango = False

    for usuario_id in posiciones:
        if posiciones[usuario_id] is None:
            falta_alguno = True
        elif posiciones[usuario_id] < 1 or posiciones[usuario_id] > cantidad:
            fuera_de_rango = True

    if partida["confirmada"]:
        mensaje = "Los resultados de esta ronda ya estaban guardados."
    elif falta_alguno:
        mensaje = "Falta elegir el puesto de algún jugador."
    elif fuera_de_rango:
        mensaje = "Hay un puesto que no existe en esta partida."
    elif not puestos_cierran(posiciones):
        mensaje = ("Los puestos no cierran. Si hay empate, los empatados comparten el puesto "
                   "y se saltea el siguiente (por ejemplo: 1°, 1°, 3°).")
    else:
        resultado = True

        for usuario_id in posiciones:
            sql = "UPDATE partida_usuario SET posicion = %s WHERE partida_id = %s AND usuario_id = %s"
            filas = updateDB(CONFIG_DB, sql, (posiciones[usuario_id], partida["id"], usuario_id))

            if filas is None:
                resultado = False

        if resultado:
            sql = "UPDATE partida SET confirmada = TRUE WHERE id = %s"
            filas = updateDB(CONFIG_DB, sql, (partida["id"],))

            if filas is None:
                resultado = False

        if resultado:
            mensaje = "✓ Resultados de " + partida["juego"] + " guardados. Ya pueden elegir el próximo juego."
        else:
            mensaje = "No se pudieron guardar los resultados."

    return resultado, mensaje, posiciones


# =============================================================================
# 3. ESTADÍSTICAS DEL JUGADOR
# =============================================================================
def calcular_estadisticas(usuario_id):
    """Historial de partidas del jugador y los totales de cada modo de juego.

    Solo cuentan las rondas cuyos resultados ya guardó el anfitrión.
    """
    sql = """
        SELECT partida.id, partida.fecha_hora, juego.nombre AS juego, juego.con_fichas,
               sala.id AS sala_id, sala.nombre AS sala, partida_usuario.id AS partida_usuario_id,
               partida_usuario.posicion
        FROM partida_usuario
        INNER JOIN partida ON partida.id = partida_usuario.partida_id
        INNER JOIN juego ON juego.id = partida.juego_id
        INNER JOIN sala ON sala.id = partida.sala_id
        WHERE partida_usuario.usuario_id = %s AND partida.confirmada = TRUE
        ORDER BY partida.fecha_hora DESC
    """
    partidas = selectDB(CONFIG_DB, sql, (usuario_id,), dictionary=True)
    estadisticas = None

    if partidas is not None:
        podio = {"partidas": 0, "victorias": 0, "tasa": 0}
        fichas = {"partidas": 0, "victorias": 0, "tasa": 0, "maximo": 0}

        for partida in partidas:
            if partida["con_fichas"]:
                modo = fichas
                total_fichas = calcular_total_fichas(partida["partida_usuario_id"])
                partida["metrica"] = str(total_fichas) + " Fichas"

                if total_fichas > fichas["maximo"]:
                    fichas["maximo"] = total_fichas
            else:
                modo = podio
                puntos = PUNTOS_POR_PUESTO.get(partida["posicion"], 0)
                partida["metrica"] = "+" + str(puntos) + " Puntos"

            if partida["posicion"] == 0:
                partida["metrica"] = "Abandonó"

            modo["partidas"] = modo["partidas"] + 1

            if partida["posicion"] == 1:
                modo["victorias"] = modo["victorias"] + 1

        for modo in [podio, fichas]:
            if modo["partidas"] > 0:
                modo["tasa"] = round(modo["victorias"] * 100 / modo["partidas"])

        estadisticas = {"partidas": partidas, "podio": podio, "fichas": fichas}
        estadisticas["medallas"] = calcular_medallas(usuario_id, partidas, fichas["maximo"])

    return estadisticas


def calcular_total_fichas(partida_usuario_id):
    """Valor total de las fichas que tiene un jugador en una partida."""
    sql = """
        SELECT SUM(ficha_usuario_partida.cantidad * ficha.valor) AS total
        FROM ficha_usuario_partida
        INNER JOIN ficha ON ficha.id = ficha_usuario_partida.ficha_id
        WHERE ficha_usuario_partida.partida_usuario_id = %s
    """
    filas = selectDB(CONFIG_DB, sql, (partida_usuario_id,), dictionary=True)
    total = 0

    if filas and filas[0]["total"] is not None:
        total = int(filas[0]["total"])

    return total


# =============================================================================
# 4. MEDALLAS
# Cada medalla se calcula con datos que ya están en la base.
# =============================================================================
def calcular_medallas(usuario_id, partidas, maximo_fichas):
    """Devuelve la lista de medallas, cada una con desbloqueada = True o False."""
    victorias = 0

    for partida in partidas:
        if partida["posicion"] == 1:
            victorias = victorias + 1

    medallas = [
        {
            "icono": "👑",
            "titulo": "Mente Maestra",
            "descripcion": "Ganar 3 partidas seguidas en una misma sala.",
            "desbloqueada": tiene_racha_de_victorias(partidas, 3),
        },
        {
            "icono": "💰",
            "titulo": "Magnate de Fichas",
            "descripcion": "Terminar una partida con más de $10.000 en fichas.",
            "desbloqueada": maximo_fichas > 10000,
        },
        {
            "icono": "⭐",
            "titulo": "Leyenda del Club",
            "descripcion": "Jugar 50 partidas.",
            "desbloqueada": len(partidas) >= 50,
        },
        {
            "icono": "🥇",
            "titulo": "Primera Victoria",
            "descripcion": "Salir 1° en una partida por primera vez.",
            "desbloqueada": victorias >= 1,
        },
        {
            "icono": "🏠",
            "titulo": "Anfitrión",
            "descripcion": "Crear 5 salas.",
            "desbloqueada": contar_filas("SELECT COUNT(*) FROM sala WHERE usuario_id = %s", usuario_id) >= 5,
        },
        {
            "icono": "🛠️",
            "titulo": "Creador",
            "descripcion": "Lograr que aprueben un juego que diseñaste.",
            "desbloqueada": contar_filas(
                "SELECT COUNT(*) FROM juego WHERE usuario_id = %s AND estado_revision = 'aprobado'",
                usuario_id,
            ) >= 1,
        },
    ]

    return medallas


def tiene_racha_de_victorias(partidas, cantidad):
    """Revisa si el jugador ganó "cantidad" partidas seguidas dentro de una misma sala."""
    racha_por_sala = {}
    encontrada = False

    # partidas viene de la más nueva a la más vieja: se recorre al revés para seguir el orden en que se jugaron.
    for i in range(len(partidas) - 1, -1, -1):
        partida = partidas[i]
        sala_id = partida["sala_id"]

        if partida["posicion"] == 1:
            racha_por_sala[sala_id] = racha_por_sala.get(sala_id, 0) + 1
        elif partida["posicion"] is not None:
            racha_por_sala[sala_id] = 0

        if racha_por_sala.get(sala_id, 0) >= cantidad:
            encontrada = True

    return encontrada


def contar_filas(sql, usuario_id):
    filas = selectDB(CONFIG_DB, sql, (usuario_id,))
    cantidad = 0

    if filas:
        cantidad = filas[0][0]

    return cantidad
