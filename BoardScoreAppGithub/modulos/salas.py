# -----------------------------------------------------------------------------
# SALAS
# Crear una sala, unirse con el código, participantes, cierre y resultados.
# -----------------------------------------------------------------------------

import random
from datetime import datetime

from config import (
    CANTIDAD_DIGITOS_CODIGO,
    CONFIG_DB,
    MAXIMO_CARACTERES_NOMBRE_SALA,
    PUNTOS_POR_PUESTO,
)
from utilidades._mysql_db import deleteDB, insertDB, selectDB, updateDB


# =============================================================================
# 1. CREAR Y BUSCAR SALAS
# =============================================================================
def generar_codigo():
    """Genera un código de 6 números que ninguna otra sala esté usando."""
    codigo = ""
    disponible = False

    while not disponible:
        codigo = ""

        for posicion in range(CANTIDAD_DIGITOS_CODIGO):
            codigo = codigo + str(random.randint(0, 9))

        salas = selectDB(CONFIG_DB, "SELECT id FROM sala WHERE codigo = %s", (codigo,))

        if salas is not None and len(salas) == 0:
            disponible = True

    return codigo


def crear_sala(usuario_id, datos):
    """Crea la sala, suma al anfitrión como participante y devuelve el id de la sala."""
    nombre = datos.get("nombre-sala", "").strip()
    sala_id = None
    error = ""

    if nombre == "":
        error = "Ponele un nombre a la sala."
    elif len(nombre) > MAXIMO_CARACTERES_NOMBRE_SALA:
        error = "El nombre puede tener hasta " + str(MAXIMO_CARACTERES_NOMBRE_SALA) + " caracteres."
    else:
        codigo = generar_codigo()
        sql = """
            INSERT INTO sala (nombre, codigo, usuario_id, fecha_creacion, abierta)
            VALUES (%s, %s, %s, %s, TRUE)
        """
        filas = insertDB(CONFIG_DB, sql, (nombre, codigo, usuario_id, datetime.now()))

        if filas is None:
            error = "No se pudo crear la sala. Probá de nuevo."
        else:
            # El código es único, así que sirve para encontrar la sala recién creada.
            sala = buscar_sala_por_codigo(codigo)
            sala_id = sala["id"]
            unirse_a_sala(sala_id, usuario_id)

    return sala_id, error


def buscar_sala(sala_id):
    sql = """
        SELECT sala.id, sala.nombre, sala.codigo, sala.usuario_id, sala.abierta,
               sala.fecha_creacion, usuario.usuario AS anfitrion
        FROM sala
        INNER JOIN usuario ON usuario.id = sala.usuario_id
        WHERE sala.id = %s
    """
    salas = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    sala = None

    if salas:
        sala = salas[0]

    return sala


def buscar_sala_por_codigo(codigo):
    sql = "SELECT id, nombre, codigo, usuario_id, abierta FROM sala WHERE codigo = %s"
    salas = selectDB(CONFIG_DB, sql, (codigo,), dictionary=True)
    sala = None

    if salas:
        sala = salas[0]

    return sala


# =============================================================================
# 2. PARTICIPANTES
# =============================================================================
def unirse_con_codigo(usuario_id, datos):
    """Busca la sala abierta con ese código y suma al usuario. Devuelve el id de la sala."""
    codigo = datos.get("codigo-sala", "").strip()
    sala_id = None
    error = ""

    if len(codigo) != CANTIDAD_DIGITOS_CODIGO or not codigo.isdigit():
        error = "El código tiene que tener " + str(CANTIDAD_DIGITOS_CODIGO) + " números."
    else:
        sala = buscar_sala_por_codigo(codigo)

        if sala is None:
            error = "No hay ninguna sala con ese código."
        elif not sala["abierta"]:
            error = "Esa sala ya terminó su torneo."
        elif unirse_a_sala(sala["id"], usuario_id):
            sala_id = sala["id"]
        else:
            error = "No se pudo entrar a la sala. Probá de nuevo."

    return sala_id, error


def unirse_a_sala(sala_id, usuario_id):
    """Suma al usuario a la sala si todavía no estaba. Devuelve True si quedó adentro."""
    resultado = True

    if not esta_en_sala(sala_id, usuario_id):
        sql = "INSERT INTO sala_usuario (sala_id, usuario_id, fecha_union) VALUES (%s, %s, %s)"
        filas = insertDB(CONFIG_DB, sql, (sala_id, usuario_id, datetime.now()))

        if filas is None:
            resultado = False

    return resultado


def esta_en_sala(sala_id, usuario_id):
    sql = "SELECT id FROM sala_usuario WHERE sala_id = %s AND usuario_id = %s"
    filas = selectDB(CONFIG_DB, sql, (sala_id, usuario_id))
    resultado = False

    if filas:
        resultado = True

    return resultado


def listar_participantes(sala_id):
    """Devuelve los participantes con su avatar; el anfitrión queda primero."""
    sql = """
        SELECT usuario.id, usuario.usuario, avatares.emoji,
               sala.usuario_id = usuario.id AS es_anfitrion
        FROM sala_usuario
        INNER JOIN usuario ON usuario.id = sala_usuario.usuario_id
        INNER JOIN avatares ON avatares.id = usuario.avatar_id
        INNER JOIN sala ON sala.id = sala_usuario.sala_id
        WHERE sala_usuario.sala_id = %s
        ORDER BY es_anfitrion DESC, sala_usuario.fecha_union
    """
    participantes = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    return participantes


# =============================================================================
# 3. ESTADO DE LA SALA
# =============================================================================
def buscar_partida_en_curso(sala_id):
    """Devuelve la partida de la sala cuyos resultados el anfitrión todavía no guardó."""
    sql = """
        SELECT partida.id, juego.nombre AS juego, juego.con_fichas
        FROM partida
        INNER JOIN juego ON juego.id = partida.juego_id
        WHERE partida.sala_id = %s AND partida.confirmada = FALSE
        ORDER BY partida.id DESC
        LIMIT 1
    """
    partidas = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    partida = None

    if partidas:
        partida = partidas[0]

    return partida


def abandonar_sala(sala_id, usuario_id):
    """El usuario se va de la sala ("Salir de la sala").

    1. Si tenía una partida sin terminar, queda marcado como "abandonó" en esa
       ronda: no suma puntos y la partida no queda trabada esperándolo. Si era
       de fichas, las que apostó siguen en el pozo.
    2. Deja de ser participante de la sala.
    3. Si era el anfitrión, el rol pasa al que entró antes a la sala.
    4. Si no queda nadie, la sala se cierra.
    """
    sala = buscar_sala(sala_id)
    resultado = False

    if sala is not None and esta_en_sala(sala_id, usuario_id):
        marcar_abandono(sala_id, usuario_id)

        sql = "DELETE FROM sala_usuario WHERE sala_id = %s AND usuario_id = %s"
        filas = deleteDB(CONFIG_DB, sql, (sala_id, usuario_id))
        resultado = filas is not None

        if resultado and sala["usuario_id"] == usuario_id:
            participantes = listar_por_orden_de_llegada(sala_id)

            if participantes:
                sql = "UPDATE sala SET usuario_id = %s WHERE id = %s"
                updateDB(CONFIG_DB, sql, (participantes[0]["usuario_id"], sala_id))

        if resultado and listar_por_orden_de_llegada(sala_id) == []:
            updateDB(CONFIG_DB, "UPDATE sala SET abierta = FALSE WHERE id = %s", (sala_id,))

    return resultado


def listar_por_orden_de_llegada(sala_id):
    sql = """
        SELECT usuario_id
        FROM sala_usuario
        WHERE sala_id = %s
        ORDER BY fecha_union, id
    """
    participantes = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    return participantes


def marcar_abandono(sala_id, usuario_id):
    """En cada partida sin terminar de la sala, marca al usuario como "abandonó".

    Se guarda posicion = 0: no es un puesto real, no suma puntos y el anfitrión
    ya no tiene que elegirle un puesto (aunque haya propuesto uno antes de irse).
    """
    sql = """
        SELECT partida_usuario.id
        FROM partida_usuario
        INNER JOIN partida ON partida.id = partida_usuario.partida_id
        WHERE partida.sala_id = %s
          AND partida_usuario.usuario_id = %s
          AND partida.confirmada = FALSE
    """
    pendientes = selectDB(CONFIG_DB, sql, (sala_id, usuario_id))

    if pendientes:
        for pendiente in pendientes:
            sql = "UPDATE partida_usuario SET posicion = 0 WHERE id = %s"
            updateDB(CONFIG_DB, sql, (pendiente[0],))


def participo_en_sala(sala_id, usuario_id):
    """True si el usuario está en la sala o jugó alguna partida en ella (aunque se haya ido)."""
    sql = """
        SELECT partida_usuario.id
        FROM partida_usuario
        INNER JOIN partida ON partida.id = partida_usuario.partida_id
        WHERE partida.sala_id = %s AND partida_usuario.usuario_id = %s
    """
    filas = selectDB(CONFIG_DB, sql, (sala_id, usuario_id))
    resultado = esta_en_sala(sala_id, usuario_id)

    if filas:
        resultado = True

    return resultado


def cerrar_sala(sala_id, usuario_id):
    """Termina el torneo. Solo puede hacerlo el anfitrión."""
    sql = "UPDATE sala SET abierta = FALSE WHERE id = %s AND usuario_id = %s"
    filas = updateDB(CONFIG_DB, sql, (sala_id, usuario_id))
    resultado = False

    if filas:
        resultado = True

    return resultado


def calcular_resultados(sala_id):
    """Suma los puntos de cada jugador en todas las partidas de la sala.

    Los puntos salen de PUNTOS_POR_PUESTO (config.py). Una ronda abandonada
    (posicion = 0) suma 0, pero los puntos de las rondas anteriores se mantienen.
    Devuelve la tabla ordenada de mayor a menor puntaje, con la posición final.
    """
    sql = """
        SELECT usuario.usuario, partida_usuario.posicion
        FROM partida_usuario
        INNER JOIN partida ON partida.id = partida_usuario.partida_id
        INNER JOIN usuario ON usuario.id = partida_usuario.usuario_id
        WHERE partida.sala_id = %s AND partida.confirmada = TRUE
    """
    filas = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    tabla = []

    if filas is not None:
        puntos = {}
        abandonos = {}

        for fila in filas:
            nombre = fila["usuario"]

            if nombre not in puntos:
                puntos[nombre] = 0
                abandonos[nombre] = False

            puntos[nombre] = puntos[nombre] + PUNTOS_POR_PUESTO.get(fila["posicion"], 0)

            if fila["posicion"] == 0:
                abandonos[nombre] = True

        for nombre in puntos:
            tabla.append({"usuario": nombre, "puntos": puntos[nombre], "abandono": abandonos[nombre]})

        tabla.sort(key=obtener_puntos, reverse=True)

        # Con los mismos puntos comparten el puesto, y se saltea el siguiente (1°, 2°, 2°, 4°).
        numero = 1
        for fila in tabla:
            if numero > 1 and fila["puntos"] == tabla[numero - 2]["puntos"]:
                fila["posicion"] = tabla[numero - 2]["posicion"]
            else:
                fila["posicion"] = numero

            numero = numero + 1

    return tabla


def obtener_puntos(fila):
    return fila["puntos"]


# =============================================================================
# 4. ADMINISTRACIÓN
# =============================================================================
def listar_salas_abiertas():
    """Salas abiertas con su anfitrión, cantidad de jugadores y último juego."""
    sql = """
        SELECT sala.id, sala.nombre, sala.codigo, sala.fecha_creacion,
               usuario.usuario AS anfitrion,
               COUNT(sala_usuario.id) AS jugadores
        FROM sala
        INNER JOIN usuario ON usuario.id = sala.usuario_id
        LEFT JOIN sala_usuario ON sala_usuario.sala_id = sala.id
        WHERE sala.abierta = TRUE
        GROUP BY sala.id, sala.nombre, sala.codigo, sala.fecha_creacion, usuario.usuario
        ORDER BY sala.fecha_creacion DESC
    """
    salas = selectDB(CONFIG_DB, sql, dictionary=True)

    if salas is not None:
        for sala in salas:
            sala["juego_actual"] = buscar_ultimo_juego(sala["id"])
            sala["abierta_hace"] = calcular_tiempo_abierta(sala["fecha_creacion"])

    return salas


def buscar_ultimo_juego(sala_id):
    sql = """
        SELECT juego.nombre
        FROM partida
        INNER JOIN juego ON juego.id = partida.juego_id
        WHERE partida.sala_id = %s
        ORDER BY partida.id DESC
        LIMIT 1
    """
    juegos = selectDB(CONFIG_DB, sql, (sala_id,), dictionary=True)
    nombre = "Todavía no eligieron"

    if juegos:
        nombre = juegos[0]["nombre"]

    return nombre


def calcular_tiempo_abierta(fecha_creacion):
    """Devuelve un texto como "25 min", "3 h" o "2 días"."""
    minutos = int((datetime.now() - fecha_creacion).total_seconds() // 60)
    texto = str(minutos) + " min"

    if minutos >= 60 * 24:
        texto = str(minutos // (60 * 24)) + " días"
    elif minutos >= 60:
        texto = str(minutos // 60) + " h"

    return texto
